"""CP-OR-1 deterministic Merchant Order Reference commitment."""
import hashlib


DOMAIN = b"CLOUDCHAINPAY-ORDER-REFERENCE-V1"


def _encode(tag, value):
    if not isinstance(tag, int) or not 0 <= tag <= 255:
        raise ValueError("tag must fit in one byte")
    if not isinstance(value, bytes):
        raise TypeError("value must be bytes")
    if len(value) > 0xFFFFFFFF:
        raise ValueError("value exceeds uint32 length")
    return bytes((tag,)) + len(value).to_bytes(4, "big") + value


def encode_order_reference_preimage(order_reference):
    if not isinstance(order_reference, str) or not order_reference:
        raise ValueError("order_reference must be a non-empty string")
    import unicodedata
    if unicodedata.normalize("NFC", order_reference) != order_reference:
        raise ValueError("order_reference must already be Unicode NFC")
    return _encode(0x01, DOMAIN) + _encode(0x02, order_reference.encode("utf-8"))


def derive_order_reference_commitment(order_reference):
    return hashlib.sha256(encode_order_reference_preimage(order_reference)).hexdigest()
