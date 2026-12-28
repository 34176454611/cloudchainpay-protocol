"""CP-ENC-1 Payment ID reference implementation.

This module implements only the byte-level Payment ID derivation defined in
CCP-SPEC-004. It does not validate Merchant ID policy, merchant signatures,
Payment Intent JCS, Registry state, or blockchain evidence.
"""
import hashlib
import unicodedata


PROTOCOL_DOMAIN = b"CLOUDCHAINPAY-PAYMENT-ID-V1"


def _encode_field(tag: int, value: bytes) -> bytes:
    if not 0 <= tag <= 255:
        raise ValueError("field tag must fit in one byte")
    if len(value) > 0xFFFFFFFF:
        raise ValueError("field value exceeds uint32 length")
    return bytes((tag,)) + len(value).to_bytes(4, "big") + value


def encode_payment_id_preimage(merchant_id: str, order_reference: str,
                                order_nonce: bytes) -> bytes:
    if not isinstance(order_nonce, bytes) or len(order_nonce) != 16:
        raise ValueError("order_nonce must be exactly 16 raw bytes")
    merchant_bytes = merchant_id.encode("utf-8")
    order_bytes = unicodedata.normalize("NFC", order_reference).encode("utf-8")
    return b"".join((
        _encode_field(0x01, PROTOCOL_DOMAIN),
        _encode_field(0x02, merchant_bytes),
        _encode_field(0x03, order_bytes),
        _encode_field(0x04, order_nonce),
    ))


def derive_payment_id(merchant_id: str, order_reference: str,
                      order_nonce: bytes) -> str:
    preimage = encode_payment_id_preimage(merchant_id, order_reference, order_nonce)
    return "ccp1_" + hashlib.sha256(preimage).hexdigest()
