"""Offline TRON TRC-20 Transfer decoder over TransactionInfo log collections.

The helper assumes its caller has selected and preserved the appropriate
TransactionInfo response. It does not authenticate RPC providers, solidification,
block inclusion, finality, or the canonical provider-to-log mapping.
"""
import hashlib
import re


TRANSFER_TOPIC = "ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
HEX_32 = re.compile(r"^(?:0x)?[0-9a-fA-F]{64}$")
HEX_21 = re.compile(r"^(?:0x)?41[0-9a-fA-F]{40}$")
HEX_20 = re.compile(r"^(?:0x)?[0-9a-fA-F]{40}$")
BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _base58check_decode(value):
    if not isinstance(value, str) or not value:
        raise ValueError("TRON address must be a non-empty Base58Check string")
    number = 0
    for char in value:
        try:
            digit = BASE58_ALPHABET.index(char)
        except ValueError as exc:
            raise ValueError("TRON address contains an invalid Base58 character") from exc
        number = number * 58 + digit
    body = number.to_bytes((number.bit_length() + 7) // 8, "big") if number else b""
    leading_zeroes = len(value) - len(value.lstrip("1"))
    decoded = b"\x00" * leading_zeroes + body
    if len(decoded) != 25:
        raise ValueError("TRON Base58Check address must decode to 25 bytes")
    payload, checksum = decoded[:-4], decoded[-4:]
    expected = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    if checksum != expected:
        raise ValueError("TRON address Base58Check checksum is invalid")
    if len(payload) != 21 or payload[0] != 0x41:
        raise ValueError("TRON address must contain the 0x41 network prefix")
    return payload


def _tron_address_bytes(value, field):
    if isinstance(value, str) and HEX_21.fullmatch(value):
        raw = bytes.fromhex(value[2:] if value.startswith("0x") else value)
        return raw
    try:
        return _base58check_decode(value)
    except ValueError as exc:
        raise ValueError(field + " is not a canonical TRON Base58Check or 21-byte hex address") from exc


def _topic_address(value, field):
    if not isinstance(value, str) or not HEX_32.fullmatch(value):
        raise ValueError(field + " must be a 32-byte ABI topic")
    raw = bytes.fromhex(value[2:] if value.startswith("0x") else value)
    if raw[:12] != b"\x00" * 12:
        raise ValueError(field + " has non-zero ABI address padding")
    return b"\x41" + raw[12:]


def _raw_hex(value, pattern, field):
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(field + " has invalid hexadecimal representation")
    return bytes.fromhex(value[2:] if value.startswith("0x") else value)


def decode_trc20_transfer_candidates(transaction_info, chain_ref,
                                      asset_identifier, expected_recipient,
                                      expected_amount):
    """Return every exact TRC-20 Transfer log match with original log ordinal."""
    if not isinstance(transaction_info, dict):
        raise ValueError("TransactionInfo must be an object")
    if not isinstance(chain_ref, str) or not re.fullmatch(r"tron:[1-9][0-9]*", chain_ref):
        raise ValueError("chain_ref must be a canonical TRON ChainRef")
    if transaction_info.get("result") == "FAILED":
        raise ValueError("TRON transaction execution result is FAILED")
    receipt = transaction_info.get("receipt")
    if not isinstance(receipt, dict) or receipt.get("result") != "SUCCESS":
        raise ValueError("TRON contract receipt must explicitly report SUCCESS")
    txid = _raw_hex(transaction_info.get("id"), HEX_32, "TransactionInfo.id")
    contract = _tron_address_bytes(asset_identifier, "asset_identifier")
    recipient = _tron_address_bytes(expected_recipient, "expected_recipient")
    if (
        isinstance(expected_amount, bool)
        or not isinstance(expected_amount, int)
        or not 1 <= expected_amount < 2**256
    ):
        raise ValueError("expected_amount must be a positive uint256")
    logs = transaction_info.get("log")
    if not isinstance(logs, list):
        raise ValueError("TransactionInfo.log must be an array")

    matches = []
    for ordinal, log in enumerate(logs):
        if not isinstance(log, dict):
            raise ValueError("TransactionInfo log entry must be an object")
        topics = log.get("topics")
        if not isinstance(topics, list) or not topics:
            continue
        topic0 = topics[0]
        if not isinstance(topic0, str) or topic0.lower().removeprefix("0x") != TRANSFER_TOPIC:
            continue
        emitter = _tron_address_bytes(log.get("address"), "log address")
        if emitter != contract:
            continue
        if len(topics) != 3:
            raise ValueError("TRC-20 Transfer log must contain exactly three topics")
        _topic_address(topics[1], "Transfer sender topic")
        actual_recipient = _topic_address(topics[2], "Transfer recipient topic")
        data = _raw_hex(log.get("data"), HEX_32, "Transfer data")
        amount = int.from_bytes(data, "big")
        if actual_recipient == recipient and amount == expected_amount:
            matches.append({
                "chain_ref": chain_ref,
                "transaction_id": txid.hex(),
                "event_index": ordinal,
                "asset_identifier": contract.hex(),
                "recipient": recipient.hex(),
                "amount_base_units": amount,
                "event_signature": "Transfer(address,address,uint256)",
            })
    return matches
