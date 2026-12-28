"""Draft v0.1 Receipt Content Hash and issuer-signature helpers."""
import base64
import hashlib
import re

import rfc8785
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from reference.intent_crypto import _check_json_tree, parse_json_document


CONTENT_HASH_DOMAIN = b"CCP-RECEIPT-CONTENT-HASH-V1\\x00"
ISSUER_SIGN_DOMAIN = b"CCP-RECEIPT-ISSUER-SIGN-V1\\x00"
IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
HEX_32_RE = re.compile(r"^[0-9a-f]{64}$")


def canonicalize_receipt_content(receipt):
    """JCS-encode receipt content after excluding the two detached fields."""
    if not isinstance(receipt, dict):
        raise ValueError("receipt must be a JSON object")
    required = {
        "receipt_version", "protocol_version", "receipt_id", "receipt_revision",
        "payment_id", "merchant_id", "intent_hash", "evidence_manifest", "issued_at",
    }
    missing = required.difference(receipt)
    if missing:
        raise ValueError("missing required receipt fields: " + ", ".join(sorted(missing)))
    if receipt["receipt_version"] != "0.1" or receipt["protocol_version"] != "0.1":
        raise ValueError("unsupported receipt or protocol version")
    revision = receipt["receipt_revision"]
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        raise ValueError("receipt_revision must be a positive integer")
    if not isinstance(receipt["receipt_id"], str) or not receipt["receipt_id"]:
        raise ValueError("receipt_id must be a non-empty string")
    if not isinstance(receipt["evidence_manifest"], dict):
        raise ValueError("evidence_manifest must be an object")

    content = {
        key: value for key, value in receipt.items()
        if key not in ("content_hash", "issuer_signature")
    }
    _check_json_tree(content)
    try:
        return rfc8785.dumps(content)
    except Exception as exc:
        raise ValueError("Receipt content cannot be represented using RFC 8785 JCS") from exc


def compute_receipt_content_hash(receipt):
    return hashlib.sha256(
        CONTENT_HASH_DOMAIN + canonicalize_receipt_content(receipt)
    ).digest()


def receipt_issuer_signature_message(content_hash, issuer_id, key_id):
    if isinstance(content_hash, str):
        if not HEX_32_RE.fullmatch(content_hash):
            raise ValueError("content_hash must be 64 lowercase hexadecimal characters")
        digest = bytes.fromhex(content_hash)
    elif isinstance(content_hash, bytes) and len(content_hash) == 32:
        digest = content_hash
    else:
        raise ValueError("content_hash must be a 32-byte digest or 64-character lowercase hex")
    for name, value in (("issuer_id", issuer_id), ("key_id", key_id)):
        if not isinstance(value, str) or not IDENTIFIER_RE.fullmatch(value):
            raise ValueError(name + " must match [A-Za-z0-9._:-]{1,128}")
    issuer_bytes = issuer_id.encode("ascii")
    key_bytes = key_id.encode("ascii")
    return (
        ISSUER_SIGN_DOMAIN + digest
        + len(issuer_bytes).to_bytes(2, "big") + issuer_bytes
        + len(key_bytes).to_bytes(2, "big") + key_bytes
    )


def create_receipt_issuer_attestation(receipt, issuer_id, key_id, private_key_raw):
    if not isinstance(private_key_raw, bytes) or len(private_key_raw) != 32:
        raise ValueError("Ed25519 private key must be exactly 32 raw bytes")
    digest = compute_receipt_content_hash(receipt)
    private_key = Ed25519PrivateKey.from_private_bytes(private_key_raw)
    signature = private_key.sign(
        receipt_issuer_signature_message(digest, issuer_id, key_id)
    )
    return {
        "content_hash": {"algorithm": "SHA-256", "value": digest.hex()},
        "issuer_signature": {
            "issuer_id": issuer_id,
            "key_id": key_id,
            "algorithm": "Ed25519",
            "signature": base64.b64encode(signature).decode("ascii"),
        },
    }


def verify_receipt_issuer_attestation(receipt, public_key_raw):
    if not isinstance(receipt, dict):
        raise ValueError("receipt must be an object")
    content_hash = receipt.get("content_hash")
    if not isinstance(content_hash, dict) or content_hash.get("algorithm") != "SHA-256":
        raise ValueError("Receipt Content Hash must use SHA-256")
    digest = compute_receipt_content_hash(receipt)
    if content_hash.get("value") != digest.hex():
        raise ValueError("Receipt Content Hash does not match canonical receipt content")

    envelope = receipt.get("issuer_signature")
    if not isinstance(envelope, dict) or envelope.get("algorithm") != "Ed25519":
        raise ValueError("Receipt Issuer signature envelope must specify Ed25519")
    if not isinstance(public_key_raw, bytes) or len(public_key_raw) != 32:
        raise ValueError("Ed25519 public key must be exactly 32 raw bytes")
    message = receipt_issuer_signature_message(
        digest, envelope.get("issuer_id"), envelope.get("key_id")
    )
    encoded = envelope.get("signature")
    if not isinstance(encoded, str):
        raise ValueError("issuer signature must be a Base64 string")
    try:
        signature = base64.b64decode(encoded, validate=True)
    except Exception as exc:
        raise ValueError("issuer signature is not valid standard Base64") from exc
    if len(signature) != 64 or base64.b64encode(signature).decode("ascii") != encoded:
        raise ValueError("issuer signature must be canonical padded Base64 of exactly 64 bytes")
    try:
        Ed25519PublicKey.from_public_bytes(public_key_raw).verify(signature, message)
    except InvalidSignature:
        return False
    return True


__all__ = [
    "canonicalize_receipt_content",
    "compute_receipt_content_hash",
    "create_receipt_issuer_attestation",
    "parse_json_document",
    "receipt_issuer_signature_message",
    "verify_receipt_issuer_attestation",
]
