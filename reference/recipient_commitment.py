"""Chain-scoped Address Binding recipient commitment for draft v0.1."""
import hashlib


RECIPIENT_COMMITMENT_DOMAIN = b"CLOUDCHAINPAY-RECIPIENT-COMMITMENT-V1"


def _encode_field(tag, value):
    if not isinstance(tag, int) or not 0 <= tag <= 255:
        raise ValueError("field tag must fit in one byte")
    if not isinstance(value, bytes):
        raise TypeError("field value must be bytes")
    if len(value) > 0xFFFFFFFF:
        raise ValueError("field value exceeds uint32 length")
    return bytes((tag,)) + len(value).to_bytes(4, "big") + value


def encode_recipient_commitment_preimage(chain_ref, canonical_recipient):
    if not isinstance(chain_ref, str) or not chain_ref:
        raise ValueError("chain_ref must be a non-empty canonical string")
    if not isinstance(canonical_recipient, str) or not canonical_recipient:
        raise ValueError("canonical_recipient must be a non-empty string")
    return b"".join((
        _encode_field(0x01, RECIPIENT_COMMITMENT_DOMAIN),
        _encode_field(0x02, chain_ref.encode("utf-8")),
        _encode_field(0x03, canonical_recipient.encode("utf-8")),
    ))


def derive_recipient_commitment(chain_ref, canonical_recipient):
    """Return lowercase SHA-256 hex; AssetRef is deliberately not an input."""
    return hashlib.sha256(
        encode_recipient_commitment_preimage(chain_ref, canonical_recipient)
    ).hexdigest()
