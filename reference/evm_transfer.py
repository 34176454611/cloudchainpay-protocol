"""Strict EVM receipt log decoder for ERC-20 Transfer candidates.

This is an offline evidence decoder. It does not fetch RPC data, prove receipt
authenticity, establish canonicality/finality, or certify a token contract.
"""
import re


TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
HEX_20 = re.compile(r"^(?:0x)?[0-9a-fA-F]{40}$")
HEX_32 = re.compile(r"^(?:0x)?[0-9a-fA-F]{64}$")


def _hex_bytes(value, pattern, name):
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(name + " has a non-canonical hexadecimal representation")
    return bytes.fromhex(value[2:] if value.startswith("0x") else value)


def _address_bytes(value, name):
    return _hex_bytes(value, HEX_20, name)


def _word_address(topic, name):
    raw = _hex_bytes(topic, HEX_32, name)
    if raw[:12] != b"\x00" * 12:
        raise ValueError(name + " has non-zero address padding")
    return raw[12:]


def decode_erc20_transfer_candidates(receipt, chain_ref, asset_identifier,
                                     expected_recipient, expected_amount):
    """Return exact matching Transfer logs, preserving receipt log ordinals."""
    if not isinstance(receipt, dict):
        raise ValueError("transaction receipt must be an object")
    if not isinstance(chain_ref, str) or not re.fullmatch(r"eip155:[1-9][0-9]*", chain_ref):
        raise ValueError("chain_ref must be a canonical EVM eip155 ChainRef")
    status = receipt.get("status")
    if status not in ("0x1", "0x01"):
        raise ValueError("transaction receipt is not explicitly successful")
    tx_hash = _hex_bytes(receipt.get("transactionHash"), HEX_32, "transactionHash")
    contract = _address_bytes(asset_identifier, "asset_identifier")
    recipient = _address_bytes(expected_recipient, "expected_recipient")
    if (
        isinstance(expected_amount, bool)
        or not isinstance(expected_amount, int)
        or not 1 <= expected_amount < 2**256
    ):
        raise ValueError("expected_amount must be a positive uint256")
    logs = receipt.get("logs")
    if not isinstance(logs, list):
        raise ValueError("receipt logs must be an array")

    matches = []
    for ordinal, log in enumerate(logs):
        if not isinstance(log, dict):
            raise ValueError("receipt log must be an object")
        topics = log.get("topics")
        if not isinstance(topics, list) or not topics:
            continue
        topic0 = topics[0]
        if not isinstance(topic0, str) or topic0.lower() != TRANSFER_TOPIC:
            continue
        emitter = _address_bytes(log.get("address"), "log address")
        if emitter != contract:
            continue
        if len(topics) != 3:
            raise ValueError("ERC-20 Transfer log must contain exactly three topics")
        _word_address(topics[1], "Transfer sender topic")
        actual_recipient = _word_address(topics[2], "Transfer recipient topic")
        data = _hex_bytes(log.get("data"), HEX_32, "Transfer data")
        amount = int.from_bytes(data, "big")
        if actual_recipient == recipient and amount == expected_amount:
            matches.append({
                "chain_ref": chain_ref,
                "transaction_id": "0x" + tx_hash.hex(),
                "event_index": ordinal,
                "asset_identifier": "0x" + contract.hex(),
                "recipient": "0x" + actual_recipient.hex(),
                "amount_base_units": amount,
                "event_signature": "Transfer(address,address,uint256)",
            })
    return matches
