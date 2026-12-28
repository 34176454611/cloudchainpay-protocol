"""Reference validation for direct ERC-20/TRC-20 decimals() read evidence.

This module validates supplied call records and source provenance. It does not
perform RPC calls or authenticate a provider's response.
"""
import re
from datetime import datetime

from reference.source_independence import assess_source_set, evaluate_source_policy


DECIMALS_SELECTOR = "0x313ce567"
HEX_32 = re.compile(r"^(?:0x)?[0-9a-fA-F]{64}$")


def decode_abi_uint8(return_data):
    if not isinstance(return_data, str) or not HEX_32.fullmatch(return_data):
        raise ValueError("decimals() return data must be exactly one 32-byte ABI word")
    raw = bytes.fromhex(return_data[2:] if return_data.startswith("0x") else return_data)
    if any(raw[:-1]):
        raise ValueError("decimals() ABI uint8 word has non-zero high-order bytes")
    return raw[-1]


def validate_decimals_read(read, chain_ref, asset_standard, asset_identifier):
    if not isinstance(read, dict):
        raise ValueError("decimals read evidence must be an object")
    if not isinstance(chain_ref, str) or not chain_ref:
        raise ValueError("expected ChainRef must be a non-empty string")
    if asset_standard not in ("erc20", "trc20"):
        raise ValueError("asset_standard must be erc20 or trc20")
    if not isinstance(asset_identifier, str) or not asset_identifier:
        raise ValueError("expected Asset Identifier must be a non-empty string")
    if read.get("chain_ref") != chain_ref:
        raise ValueError("decimals read ChainRef mismatch")
    if read.get("asset_standard") != asset_standard:
        raise ValueError("decimals read Asset Standard mismatch")
    if read.get("asset_identifier") != asset_identifier:
        raise ValueError("decimals read Asset Identifier mismatch")
    if chain_ref.startswith("eip155:"):
        expected_method, expected_standard = "eth_call", "erc20"
    elif chain_ref.startswith("tron:"):
        expected_method, expected_standard = "tron_triggerconstantcontract", "trc20"
    else:
        raise ValueError("decimals read uses an unsupported ChainRef family")
    if asset_standard != expected_standard:
        raise ValueError("Asset Standard does not match the ChainRef family")
    if read.get("call_method") != expected_method:
        raise ValueError("decimals read method does not match Chain Profile")
    if read.get("call_data") != DECIMALS_SELECTOR:
        raise ValueError("decimals read must call the decimals() selector")
    decoded = decode_abi_uint8(read.get("return_data"))
    if read.get("decimals") != decoded:
        raise ValueError("declared decimals does not match raw ABI return data")
    for field in ("block_hash", "contract_code_hash"):
        value = read.get(field)
        if not isinstance(value, str) or not HEX_32.fullmatch(value):
            raise ValueError(field + " must be a 32-byte block/code hash")
    block_number = read.get("block_number")
    if (
        isinstance(block_number, bool)
        or not isinstance(block_number, int)
        or not 0 <= block_number <= 9007199254740991
    ):
        raise ValueError("block_number must be a non-negative I-JSON safe integer")
    if not isinstance(read.get("read_id"), str) or not read["read_id"]:
        raise ValueError("read_id is required")
    if not isinstance(read.get("source_record_id"), str) or not read["source_record_id"]:
        raise ValueError("source_record_id is required")
    observed_at = read.get("observed_at")
    if not isinstance(observed_at, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", observed_at):
        raise ValueError("observed_at must be a whole-second UTC timestamp")
    try:
        datetime.strptime(observed_at, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError("observed_at is not a valid UTC calendar timestamp") from exc
    return decoded


def assess_decimals_corroboration(
    reads,
    source_records,
    chain_ref,
    asset_standard,
    asset_identifier,
    expected_decimals,
    minimum_source_independence_level="S2",
    minimum_distinct_verified_operator_count=2,
    verification_policy_id="asset-decimals/0.1",
    assessed_at="1970-01-01T00:00:00Z",
    verifier_implementation_id="cloudchainpay-reference/0.1",
):
    """Assess same-block raw decimals reads and source provenance."""
    reads = list(reads)
    source_records = list(source_records)
    if len(reads) < 2:
        raise ValueError("at least two direct decimals reads are required")
    if (
        isinstance(expected_decimals, bool)
        or not isinstance(expected_decimals, int)
        or not 0 <= expected_decimals <= 255
    ):
        raise ValueError("expected_decimals must be an integer from 0 through 255")
    read_ids = [read.get("read_id") if isinstance(read, dict) else None for read in reads]
    if any(not isinstance(value, str) or not value for value in read_ids):
        raise ValueError("every decimals read must have a non-empty read_id")
    if len(set(read_ids)) != len(read_ids):
        raise ValueError("decimals read identifiers must be unique")
    validated = [
        validate_decimals_read(read, chain_ref, asset_standard, asset_identifier)
        for read in reads
    ]
    if any(value != expected_decimals for value in validated):
        raise ValueError("direct decimals reads do not match expected Asset Profile decimals")
    block_numbers = {read["block_number"] for read in reads}
    block_hashes = {read["block_hash"].lower().removeprefix("0x") for read in reads}
    code_hashes = {read["contract_code_hash"].lower().removeprefix("0x") for read in reads}
    if len(block_numbers) != 1 or len(block_hashes) != 1 or len(code_hashes) != 1:
        raise ValueError("decimals corroboration reads must share block number, block hash, and contract code hash")
    source_record_ids = [
        record.get("source_record_id") if isinstance(record, dict) else None
        for record in source_records
    ]
    if any(not isinstance(value, str) or not value for value in source_record_ids):
        raise ValueError("every source record must have a non-empty source_record_id")
    if len(set(source_record_ids)) != len(source_record_ids):
        raise ValueError("source_record_id values must be unique")
    source_map = dict(zip(source_record_ids, source_records))
    source_ids = [read["source_record_id"] for read in reads]
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("each decimals read must reference a distinct source record")
    if any(source_id not in source_map for source_id in source_ids):
        raise ValueError("a decimals read references a missing Evidence Source Record")
    selected_sources = [source_map[source_id] for source_id in source_ids]
    independence = assess_source_set(
        selected_sources,
        evidence_item_id="asset-decimals:" + asset_identifier,
        verification_policy_id=verification_policy_id,
        minimum_level=minimum_source_independence_level,
        minimum_distinct_operators=minimum_distinct_verified_operator_count,
        assessed_at=assessed_at,
        verifier_implementation_id=verifier_implementation_id,
    )
    satisfied = evaluate_source_policy(
        selected_sources,
        minimum_source_independence_level,
        minimum_distinct_verified_operator_count,
    )
    return {
        "status": "PASS" if satisfied else "INDETERMINATE",
        "chain_ref": chain_ref,
        "asset_standard": asset_standard,
        "asset_identifier": asset_identifier,
        "decimals": expected_decimals,
        "block_number": next(iter(block_numbers)),
        "block_hash": next(iter(block_hashes)),
        "contract_code_hash": next(iter(code_hashes)),
        "read_ids": [read.get("read_id") for read in reads],
        "source_independence_assessment": independence,
        "limitations": [
            "This helper validates supplied call records; it does not perform or authenticate RPC calls.",
            "The caller must independently authenticate block identity, contract address, proxy implementation, and source provenance.",
            "A PASS means the supplied records meet the declared source policy; it is not a live-chain proof or complete Asset Profile freeze approval.",
        ],
    }
