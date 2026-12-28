"""Fail-closed assembly of EVM/TRON transfer candidates from portable RPC observations.

This module binds provider observations to decoder inputs. It does not authenticate
the provider, prove block inclusion cryptographically, classify independent operators,
or make a production finality decision.
"""
import re

from reference.evm_transfer import decode_erc20_transfer_candidates
from reference.tron_transfer import decode_trc20_transfer_candidates
from reference.rpc_observation import validate_rpc_observation


class ChainEvidenceError(ValueError):
    """RPC observations cannot safely be assembled into a transfer candidate."""


def _validated(observation, method):
    try:
        validate_rpc_observation(observation)
    except (KeyError, TypeError, ValueError) as exc:
        raise ChainEvidenceError("invalid RPC Observation: " + str(exc)) from exc
    if observation["method"] != method:
        raise ChainEvidenceError("unexpected RPC method; expected " + method)
    return observation


def _same_source(observations):
    source_ids = {item["source_id"] for item in observations}
    origins = {item["endpoint_origin"] for item in observations}
    if len(source_ids) != 1 or len(origins) != 1:
        raise ChainEvidenceError("single-provider assembly requires one source_id and one endpoint origin")


def _quantity(value, field):
    if not isinstance(value, str) or not re.fullmatch(r"0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)", value):
        raise ChainEvidenceError(field + " must be a canonical EVM quantity")
    return int(value, 16)


def assemble_evm_transfer_candidates(chain_id_observation, receipt_observation,
                                     block_observation, expected_chain_id,
                                     chain_ref, asset_identifier,
                                     expected_recipient, expected_amount,
                                     finalized_block_observation=None,
                                     canonical_height_observation=None):
    """Bind EVM transfer data and optionally record a finalized-tag RPC signal."""
    chain_obs = _validated(chain_id_observation, "eth_chainId")
    receipt_obs = _validated(receipt_observation, "eth_getTransactionReceipt")
    block_obs = _validated(block_observation, "eth_getBlockByHash")
    observations = [chain_obs, receipt_obs, block_obs]
    finalized_obs = None
    canonical_obs = None
    if (finalized_block_observation is None) != (canonical_height_observation is None):
        raise ChainEvidenceError("finalized and canonical-height observations must be supplied together")
    if finalized_block_observation is not None:
        finalized_obs = _validated(finalized_block_observation, "eth_getBlockByNumber")
        canonical_obs = _validated(canonical_height_observation, "eth_getBlockByNumber")
        observations.extend([finalized_obs, canonical_obs])
    _same_source(observations)

    if isinstance(expected_chain_id, bool) or not isinstance(expected_chain_id, int) or expected_chain_id < 1:
        raise ChainEvidenceError("expected_chain_id must be a positive integer")
    if _quantity(chain_obs["response"], "eth_chainId result") != expected_chain_id:
        raise ChainEvidenceError("RPC endpoint chain ID does not match selected Chain Profile")
    if chain_ref != "eip155:" + str(expected_chain_id):
        raise ChainEvidenceError("ChainRef does not correspond to expected EVM chain ID")

    receipt_request = receipt_obs["request"].get("params")
    if not isinstance(receipt_request, list) or len(receipt_request) != 1:
        raise ChainEvidenceError("receipt request must contain exactly one transaction hash")
    tx_hash = receipt_request[0]
    if not isinstance(tx_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", tx_hash):
        raise ChainEvidenceError("receipt request transaction hash is malformed")
    receipt = receipt_obs["response"]
    block = block_obs["response"]
    if not isinstance(receipt, dict) or not isinstance(block, dict):
        raise ChainEvidenceError("receipt and block results must be objects")
    receipt_tx_hash = receipt.get("transactionHash")
    if not isinstance(receipt_tx_hash, str) or receipt_tx_hash.lower() != tx_hash.lower():
        raise ChainEvidenceError("receipt transaction hash does not match request")
    block_hash = receipt.get("blockHash")
    if not isinstance(block_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", block_hash):
        raise ChainEvidenceError("receipt blockHash is missing or malformed")
    block_params = block_obs["request"].get("params")
    if (
        not isinstance(block_params, list) or len(block_params) != 2
        or not isinstance(block_params[0], str)
        or block_params[0].lower() != block_hash.lower()
        or block_params[1] is not False
    ):
        raise ChainEvidenceError("block request does not target receipt's block hash")
    returned_block_hash = block.get("hash")
    if not isinstance(returned_block_hash, str) or returned_block_hash.lower() != block_hash.lower():
        raise ChainEvidenceError("returned block hash does not match receipt")
    receipt_number = _quantity(receipt.get("blockNumber"), "receipt blockNumber")
    block_number = _quantity(block.get("number"), "block number")
    if receipt_number != block_number:
        raise ChainEvidenceError("receipt and containing block heights differ")
    finality_signal = "UNRESOLVED"
    if finalized_obs is not None and canonical_obs is not None:
        finalized_params = finalized_obs["request"].get("params")
        canonical_params = canonical_obs["request"].get("params")
        if finalized_params != ["finalized", False]:
            raise ChainEvidenceError("finalized-block request must use the finalized tag and hash-only mode")
        if canonical_params != [receipt.get("blockNumber"), False]:
            raise ChainEvidenceError("canonical-height request must target the receipt block number")
        finalized_block = finalized_obs["response"]
        canonical_block = canonical_obs["response"]
        if not isinstance(finalized_block, dict) or not isinstance(canonical_block, dict):
            raise ChainEvidenceError("finalized and canonical-height block results must be objects")
        finalized_number = _quantity(finalized_block.get("number"), "finalized block number")
        finalized_hash = finalized_block.get("hash")
        canonical_hash = canonical_block.get("hash")
        if not isinstance(finalized_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", finalized_hash):
            raise ChainEvidenceError("finalized block hash is missing or malformed")
        if not isinstance(canonical_hash, str) or canonical_hash.lower() != block_hash.lower():
            raise ChainEvidenceError("canonical block at receipt height does not match receipt block hash")
        if finalized_number < receipt_number:
            finality_signal = "NOT_YET_FINALIZED"
        elif finalized_number == receipt_number and finalized_hash.lower() != block_hash.lower():
            raise ChainEvidenceError("finalized block conflicts with receipt block at the same height")
        else:
            finality_signal = "ETHEREUM_FINALIZED_TAG_SIGNAL_ONLY"
    transactions = block.get("transactions")
    if not isinstance(transactions, list) or not all(isinstance(value, str) for value in transactions):
        raise ChainEvidenceError("block transaction list must contain transaction hashes")
    if sum(value.lower() == tx_hash.lower() for value in transactions) != 1:
        raise ChainEvidenceError("transaction must occur exactly once in the returned block")

    try:
        decoded = decode_erc20_transfer_candidates(
            receipt, chain_ref, asset_identifier, expected_recipient, expected_amount
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ChainEvidenceError("EVM receipt log decoding failed: " + str(exc)) from exc
    return {
        "chain_ref": chain_ref,
        "transaction_id": tx_hash.lower(),
        "candidates": decoded,
        "evidence_level": "E1",
        "source_independence": "UNKNOWN",
        "finality_assessment": finality_signal,
        "finality_satisfied": False,
        "source_ids": [chain_obs["source_id"]],
        "observation_hashes": [
            chain_obs["response_sha256"], receipt_obs["response_sha256"],
            block_obs["response_sha256"],
        ],
        "limitations": [
            "RPC observations are provider assertions, not cryptographic inclusion proofs.",
            "One provider observation set is E1 and does not establish source independence.",
            "Chain Profile finality policy is not frozen; no candidate is marked finalized.",
            "An optional finalized-tag signal is a single-provider assertion and does not prove independent finality.",
        ],
    }


def assemble_tron_transfer_candidates(transaction_observation,
                                      solidified_info_observation,
                                      chain_ref, asset_identifier,
                                      expected_recipient, expected_amount):
    """Bind transaction body to solidified TransactionInfo before decoding logs."""
    transaction_obs = _validated(transaction_observation, "/wallet/gettransactionbyid")
    info_obs = _validated(
        solidified_info_observation, "/walletsolidity/gettransactioninfobyid"
    )
    _same_source([transaction_obs, info_obs])
    if chain_ref != "tron:728126428":
        raise ChainEvidenceError("TRON observation adapter requires the selected TRON Mainnet ChainRef")
    tx_request = transaction_obs["request"].get("value")
    info_request = info_obs["request"].get("value")
    if not isinstance(tx_request, str) or not re.fullmatch(r"[0-9a-f]{64}", tx_request):
        raise ChainEvidenceError("TRON transaction request ID is malformed")
    if info_request != tx_request:
        raise ChainEvidenceError("transaction and solidified-info requests target different IDs")
    transaction = transaction_obs["response"]
    info = info_obs["response"]
    if not isinstance(transaction, dict) or not isinstance(info, dict):
        raise ChainEvidenceError("TRON transaction and TransactionInfo results must be objects")
    txid = transaction.get("txID")
    info_id = info.get("id")
    if not isinstance(txid, str) or txid.lower() != tx_request:
        raise ChainEvidenceError("TRON transaction body ID does not match request")
    if not isinstance(info_id, str) or info_id.lower() != tx_request:
        raise ChainEvidenceError("solidified TransactionInfo ID does not match request")
    raw_data = transaction.get("raw_data")
    if not isinstance(raw_data, dict):
        raise ChainEvidenceError("TRON transaction body is missing raw_data")
    if not isinstance(info.get("blockNumber"), int) or isinstance(info.get("blockNumber"), bool) or info["blockNumber"] < 0:
        raise ChainEvidenceError("solidified TransactionInfo blockNumber is missing or invalid")
    try:
        decoded = decode_trc20_transfer_candidates(
            info, chain_ref, asset_identifier, expected_recipient, expected_amount
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ChainEvidenceError("TRON solidified log decoding failed: " + str(exc)) from exc
    return {
        "chain_ref": chain_ref,
        "transaction_id": tx_request,
        "block_number": info["blockNumber"],
        "candidates": decoded,
        "evidence_level": "E1",
        "source_independence": "UNKNOWN",
        "finality_assessment": "SOLIDIFIED_ENDPOINT_SIGNAL_ONLY",
        "finality_satisfied": False,
        "source_ids": [transaction_obs["source_id"]],
        "observation_hashes": [
            transaction_obs["response_sha256"], info_obs["response_sha256"]
        ],
        "limitations": [
            "Solidified-endpoint response is a provider assertion, not a cryptographic proof.",
            "One provider does not establish source independence.",
            "TRON finality acceptance and independent corroboration policy are not frozen.",
        ],
    }
