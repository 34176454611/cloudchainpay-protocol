"""Canonical Transfer Locator commitment for CloudChainPay draft v0.1."""
import hashlib
import re


TRANSFER_LOCATOR_DOMAIN = b"CLOUDCHAINPAY-TRANSFER-LOCATOR-V1"
_ACCOUNT_EVENT = "account_event"
_UTXO_OUTPUT = "utxo_output"
_CHAIN_REF_RE = re.compile(r"^[a-z0-9][a-z0-9:._-]{0,127}$")


def _encode_field(tag, value):
    if not isinstance(tag, int) or not 0 <= tag <= 255:
        raise ValueError("field tag must fit in one byte")
    if not isinstance(value, bytes):
        raise TypeError("field value must be bytes")
    if len(value) > 0xFFFFFFFF:
        raise ValueError("field value exceeds uint32 length")
    return bytes((tag,)) + len(value).to_bytes(4, "big") + value


def encode_transfer_locator_preimage(
    chain_ref, locator_type, transaction_id_raw, index
):
    """Encode CP-TL-1. The caller validates tx-id text against its Chain Profile."""
    if not isinstance(chain_ref, str) or not _CHAIN_REF_RE.fullmatch(chain_ref):
        raise ValueError("chain_ref must be a canonical ASCII Chain Reference")
    if locator_type not in (_ACCOUNT_EVENT, _UTXO_OUTPUT):
        raise ValueError("unsupported locator_type")
    if not isinstance(transaction_id_raw, bytes) or not transaction_id_raw:
        raise ValueError("transaction_id_raw must be non-empty bytes")
    if not isinstance(index, int) or isinstance(index, bool):
        raise TypeError("index must be an integer")
    if not 0 <= index <= 0xFFFFFFFF:
        raise ValueError("index must fit in uint32")

    index_tag = 0x05 if locator_type == _ACCOUNT_EVENT else 0x06
    return b"".join((
        _encode_field(0x01, TRANSFER_LOCATOR_DOMAIN),
        _encode_field(0x02, chain_ref.encode("ascii")),
        _encode_field(0x03, locator_type.encode("ascii")),
        _encode_field(0x04, transaction_id_raw),
        _encode_field(index_tag, index.to_bytes(4, "big")),
    ))


def derive_transfer_locator_hash(
    chain_ref, locator_type, transaction_id_raw, index
):
    """Return the CP-TL-1 SHA-256 commitment as lowercase hexadecimal."""
    preimage = encode_transfer_locator_preimage(
        chain_ref, locator_type, transaction_id_raw, index
    )
    return hashlib.sha256(preimage).hexdigest()
