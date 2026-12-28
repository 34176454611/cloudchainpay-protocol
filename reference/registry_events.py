"""Strict decoder for CloudChainPay Registry EVM logs.

The decoder checks log shape, exact event topics, ABI word widths, and the
expected Registry contract address. It does not authenticate the RPC response,
block inclusion, canonicality, or finality.
"""
import re

from reference.registry_encoding import keccak256


_HEX = re.compile(r"^0x[0-9a-fA-F]*$")
_ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")
_HASH32 = re.compile(r"^0x[0-9a-fA-F]{64}$")
_PAYMENT_STATUS = {
    0: "NONE",
    1: "REGISTERED",
    2: "EXPIRED",
    3: "CANCELLED",
    4: "SUPERSEDED",
    5: "INVALIDATED",
    6: "SETTLED",
}


# (event signature, indexed fields, non-indexed fields)
# Field tuples are (normalized_name, ABI type).
_EVENT_LAYOUTS = {
    "MerchantAuthorityRegistered": (
        "MerchantAuthorityRegistered(bytes32,address,uint32,uint64,bytes32)",
        (("merchant_id_hash", "bytes32"), ("authority_address", "address")),
        (("authority_epoch", "uint32"), ("identity_version", "uint64"),
         ("identity_record_hash", "bytes32")),
    ),
    "MerchantAuthorityRotated": (
        "MerchantAuthorityRotated(bytes32,address,address,uint32,uint64,bytes32)",
        (("merchant_id_hash", "bytes32"), ("previous_authority", "address"),
         ("new_authority", "address")),
        (("authority_epoch", "uint32"), ("identity_version", "uint64"),
         ("identity_record_hash", "bytes32")),
    ),
    "MerchantIdentityRecordUpdated": (
        "MerchantIdentityRecordUpdated(bytes32,bytes32,bytes32,uint64,uint32)",
        (("merchant_id_hash", "bytes32"),),
        (("previous_identity_record_hash", "bytes32"),
         ("identity_record_hash", "bytes32"), ("identity_version", "uint64"),
         ("authority_epoch", "uint32")),
    ),
    "MerchantAuthorityRevoked": (
        "MerchantAuthorityRevoked(bytes32,address,uint32,uint64,bytes32,bytes32)",
        (("merchant_id_hash", "bytes32"), ("previous_authority", "address")),
        (("authority_epoch", "uint32"), ("identity_version", "uint64"),
         ("identity_record_hash", "bytes32"), ("reason_code_hash", "bytes32")),
    ),
    "PaymentRecipientReserved": (
        "PaymentRecipientReserved(bytes32,bytes32)",
        (("recipient_commitment", "bytes32"), ("payment_id_hash", "bytes32")),
        (),
    ),
    "PaymentRegistered": (
        "PaymentRegistered(bytes32,bytes32,bytes32,bytes32,uint64,uint32)",
        (("payment_id_hash", "bytes32"), ("merchant_id_hash", "bytes32")),
        (("intent_hash", "bytes32"), ("options_commitment", "bytes32"),
         ("expires_at", "uint64"), ("authority_epoch", "uint32")),
    ),
    "PaymentExpired": (
        "PaymentExpired(bytes32)",
        (("payment_id_hash", "bytes32"),),
        (),
    ),
    "PaymentCancelled": (
        "PaymentCancelled(bytes32,bytes32)",
        (("payment_id_hash", "bytes32"),),
        (("reason_code_hash", "bytes32"),),
    ),
    "PaymentSuperseded": (
        "PaymentSuperseded(bytes32,bytes32)",
        (("previous_payment_id_hash", "bytes32"),
         ("replacement_payment_id_hash", "bytes32")),
        (),
    ),
    "PaymentInvalidated": (
        "PaymentInvalidated(bytes32,bytes32)",
        (("payment_id_hash", "bytes32"),),
        (("reason_code_hash", "bytes32"),),
    ),
    "PaymentIntentReplacementLinked": (
        "PaymentIntentReplacementLinked(bytes32,bytes32,bytes32,bytes32,bytes32,uint8,uint64)",
        (("previous_payment_id_hash", "bytes32"),
         ("replacement_payment_id_hash", "bytes32"),
         ("merchant_id_hash", "bytes32")),
        (("order_reference_hash", "bytes32"),
         ("replacement_reason_code_hash", "bytes32"),
         ("previous_registration_state", "uint8"), ("link_block_number", "uint64")),
    ),
    "SettlementClaimed": (
        "SettlementClaimed(bytes32,bytes32,bytes32,address,uint32)",
        (("payment_id_hash", "bytes32"), ("transfer_locator_hash", "bytes32"),
         ("claimant", "address")),
        (("option_id_hash", "bytes32"), ("authority_epoch", "uint32")),
    ),
    "SettlementClaimInvalidated": (
        "SettlementClaimInvalidated(bytes32,bytes32,bytes32)",
        (("payment_id_hash", "bytes32"), ("transfer_locator_hash", "bytes32")),
        (("reason_code_hash", "bytes32"),),
    ),
}
_TOPIC_TO_EVENT = {
    "0x" + keccak256(signature.encode("ascii")).hex(): (name, indexed, data)
    for name, (signature, indexed, data) in _EVENT_LAYOUTS.items()
}


def _hex_bytes(value, field, exact_length=None):
    if not isinstance(value, str) or not _HEX.fullmatch(value):
        raise ValueError(field + " must be 0x-prefixed hexadecimal")
    raw_hex = value[2:]
    if len(raw_hex) % 2:
        raise ValueError(field + " must contain whole bytes")
    raw = bytes.fromhex(raw_hex)
    if exact_length is not None and len(raw) != exact_length:
        raise ValueError(field + " must be exactly " + str(exact_length) + " bytes")
    return raw


def _decode_word(raw, abi_type, field):
    if len(raw) != 32:
        raise ValueError(field + " ABI word must be 32 bytes")
    if abi_type == "bytes32":
        return raw.hex()
    if abi_type == "address":
        if raw[:12] != b"\x00" * 12:
            raise ValueError(field + " address has non-zero ABI padding")
        return "0x" + raw[12:].hex()
    if abi_type.startswith("uint"):
        bits = int(abi_type[4:])
        value = int.from_bytes(raw, "big")
        if value >= 1 << bits:
            raise ValueError(field + " exceeds " + abi_type + " width")
        if abi_type == "uint8" and field == "previous_registration_state":
            if value not in _PAYMENT_STATUS:
                raise ValueError("unknown previous PaymentStatus enum value")
            if value not in (1, 2):
                raise ValueError("replacement link previous state must be REGISTERED or EXPIRED")
            return {"value": value, "name": _PAYMENT_STATUS[value]}
        return value
    raise ValueError("unsupported ABI type " + abi_type)


def _rpc_quantity(value, field):
    if not isinstance(value, str) or not re.fullmatch(r"0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)", value):
        raise ValueError(field + " must be a canonical 0x-prefixed RPC quantity")
    parsed = int(value, 16)
    if parsed >= 1 << 256:
        raise ValueError(field + " exceeds uint256 range")
    return parsed


def decode_registry_log(log, expected_registry_address, expected_chain_id):
    """Decode one normalized EVM Registry log without claiming chain authenticity."""
    if not isinstance(log, dict):
        raise TypeError("Registry log must be an object")
    if (not isinstance(expected_chain_id, int) or isinstance(expected_chain_id, bool)
            or expected_chain_id < 1 or expected_chain_id >= 1 << 256):
        raise ValueError("expected_chain_id must be a positive uint256")
    if (
        not isinstance(expected_registry_address, str)
        or not _ADDRESS.fullmatch(expected_registry_address)
        or expected_registry_address.lower() == "0x" + "0" * 40
    ):
        raise ValueError("expected_registry_address must be a non-zero 20-byte EVM address")
    registry_address = expected_registry_address.lower()
    log_address = log.get("address")
    if not isinstance(log_address, str) or not _ADDRESS.fullmatch(log_address) or log_address.lower() != registry_address:
        raise ValueError("Registry log address does not match the expected contract")

    if "removed" in log and log["removed"] is not False:
        raise ValueError("removed/reorged or malformed Registry log is not acceptable evidence")
    block_hash = log.get("blockHash")
    transaction_hash = log.get("transactionHash")
    if (
        not isinstance(block_hash, str)
        or not _HASH32.fullmatch(block_hash)
        or block_hash.lower() == "0x" + "0" * 64
    ):
        raise ValueError("blockHash must be a non-zero 32-byte hash")
    if (
        not isinstance(transaction_hash, str)
        or not _HASH32.fullmatch(transaction_hash)
        or transaction_hash.lower() == "0x" + "0" * 64
    ):
        raise ValueError("transactionHash must be a non-zero 32-byte hash")

    block_number = _rpc_quantity(log.get("blockNumber"), "blockNumber")
    transaction_index = _rpc_quantity(log.get("transactionIndex"), "transactionIndex")
    log_index = _rpc_quantity(log.get("logIndex"), "logIndex")

    topics = log.get("topics")
    if not isinstance(topics, list) or not topics:
        raise ValueError("Registry log topics must be a non-empty array")
    topic_values = []
    for index, topic in enumerate(topics):
        raw = _hex_bytes(topic, "topics[" + str(index) + "]", 32)
        topic_values.append("0x" + raw.hex())
    event = _TOPIC_TO_EVENT.get(topic_values[0])
    if event is None:
        raise ValueError("unknown Registry event signature")
    event_name, indexed_fields, data_fields = event
    if len(topic_values) != len(indexed_fields) + 1:
        raise ValueError("Registry event indexed topic count is incorrect")

    indexed = {}
    for index, (field, abi_type) in enumerate(indexed_fields, start=1):
        indexed[field] = _decode_word(bytes.fromhex(topic_values[index][2:]), abi_type, field)

    data_raw = _hex_bytes(log.get("data"), "data")
    if len(data_raw) != len(data_fields) * 32:
        raise ValueError("Registry event data length does not match its ABI layout")
    decoded_data = {}
    for index, (field, abi_type) in enumerate(data_fields):
        start = index * 32
        decoded_data[field] = _decode_word(data_raw[start:start + 32], abi_type, field)

    result = {
        "event_type": event_name,
        "chain_id": expected_chain_id,
        "registry_address": registry_address,
        "block_number": block_number,
        "block_hash": block_hash.lower(),
        "transaction_hash": transaction_hash.lower(),
        "transaction_index": transaction_index,
        "log_index": log_index,
    }
    result.update(indexed)
    result.update(decoded_data)
    if event_name == "PaymentIntentReplacementLinked":
        if result["link_block_number"] != block_number:
            raise ValueError("replacement link block number does not match the containing log block")
    if event_name == "MerchantAuthorityRotated":
        result["authority_address"] = result["new_authority"]
    elif event_name == "MerchantAuthorityRevoked":
        result["authority_address"] = result["previous_authority"]
    return result


def bind_registry_identity_event(decoded_event, registry_namespace_id):
    """Attach the independently read Namespace ID and normalize identity-event state."""
    if not isinstance(decoded_event, dict):
        raise TypeError("decoded Registry event must be an object")
    if (
        not isinstance(registry_namespace_id, str)
        or not re.fullmatch(r"[0-9a-f]{64}", registry_namespace_id)
        or registry_namespace_id == "0" * 64
    ):
        raise ValueError("registry_namespace_id must be non-zero 32-byte lowercase hex")
    event_type = decoded_event.get("event_type")
    if event_type not in {
        "MerchantAuthorityRegistered",
        "MerchantAuthorityRotated",
        "MerchantIdentityRecordUpdated",
        "MerchantAuthorityRevoked",
    }:
        raise ValueError("event is not a Merchant Identity Registry event")
    result = dict(decoded_event)
    result["registry_namespace_id"] = registry_namespace_id
    result["authority_status"] = (
        "REVOKED" if event_type == "MerchantAuthorityRevoked" else "ACTIVE"
    )
    return result



def verify_registry_log_in_receipt(log, receipt, expected_registry_address, expected_chain_id):
    """Require a decoded Registry log to appear exactly once in a successful transaction receipt.

    This checks RPC-object consistency only. It does not authenticate receipt inclusion
    against a canonical block header or establish finality.
    """
    decoded = decode_registry_log(log, expected_registry_address, expected_chain_id)
    if not isinstance(receipt, dict):
        raise TypeError("transaction receipt must be an object")
    if _rpc_quantity(receipt.get("status"), "receipt.status") != 1:
        raise ValueError("Registry event transaction receipt is not successful")
    receipt_tx_hash = receipt.get("transactionHash")
    receipt_block_hash = receipt.get("blockHash")
    if not isinstance(receipt_tx_hash, str) or not _HASH32.fullmatch(receipt_tx_hash):
        raise ValueError("receipt transactionHash must be a 32-byte hash")
    if not isinstance(receipt_block_hash, str) or not _HASH32.fullmatch(receipt_block_hash):
        raise ValueError("receipt blockHash must be a 32-byte hash")
    if receipt_tx_hash.lower() != decoded["transaction_hash"]:
        raise ValueError("Registry log transaction hash does not match its receipt")
    if receipt_block_hash.lower() != decoded["block_hash"]:
        raise ValueError("Registry log block hash does not match its receipt")
    if _rpc_quantity(receipt.get("blockNumber"), "receipt.blockNumber") != decoded["block_number"]:
        raise ValueError("Registry log block number does not match its receipt")

    receipt_logs = receipt.get("logs")
    if not isinstance(receipt_logs, list):
        raise ValueError("receipt.logs must be an array")
    target_address = log["address"].lower()
    target_topics = [topic.lower() for topic in log["topics"]]
    target_data = log["data"].lower()
    target_log_index = decoded["log_index"]
    matches = []
    for candidate in receipt_logs:
        if not isinstance(candidate, dict):
            continue
        if not isinstance(candidate.get("address"), str):
            continue
        if candidate["address"].lower() != target_address:
            continue
        if "removed" in candidate and candidate["removed"] is not False:
            continue
        candidate_block_hash = candidate.get("blockHash")
        candidate_tx_hash = candidate.get("transactionHash")
        if (
            not isinstance(candidate_block_hash, str)
            or not _HASH32.fullmatch(candidate_block_hash)
            or candidate_block_hash.lower() != receipt_block_hash.lower()
        ):
            continue
        if (
            not isinstance(candidate_tx_hash, str)
            or not _HASH32.fullmatch(candidate_tx_hash)
            or candidate_tx_hash.lower() != receipt_tx_hash.lower()
        ):
            continue
        if _rpc_quantity(candidate.get("blockNumber"), "receipt log blockNumber") != decoded["block_number"]:
            continue
        topics = candidate.get("topics")
        data = candidate.get("data")
        if not isinstance(topics, list) or not all(isinstance(item, str) for item in topics):
            continue
        if [item.lower() for item in topics] != target_topics:
            continue
        if not isinstance(data, str) or data.lower() != target_data:
            continue
        if _rpc_quantity(candidate.get("logIndex"), "receipt logIndex") != target_log_index:
            continue
        matches.append(candidate)
    if len(matches) != 1:
        raise ValueError("Registry log must appear exactly once in its transaction receipt")
    return decoded
