"""Draft v0.1 Payment Intent commitment and Ed25519 reference helpers.

This module implements the byte-level cryptographic profile in CCP-SPEC-004.
It is a test/reference component, not a production payment verifier.
"""
import base64
import hashlib
import json
import re
import unicodedata
from datetime import datetime

import rfc8785
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from reference.payment_id import derive_payment_id
from reference.recipient_commitment import derive_recipient_commitment


HASH_DOMAIN = b"CCP-INTENT-HASH-V1\x00"
SIGN_DOMAIN = b"CCP-INTENT-SIGN-V1\x00"
KEY_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
NONCE_RE = re.compile(r"^[0-9a-f]{32}$")
PAYMENT_ID_RE = re.compile(r"^ccp1_[0-9a-f]{64}$")
MERCHANT_ID_RE = re.compile(
    r"^dns:(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$"
)
UTC_SECOND_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")


def _reject_duplicate_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("non-JSON numeric constant is not permitted: " + value)


def _reject_float(value):
    raise ValueError("JSON floating-point numbers are not permitted in Payment Intent v0.1")


def _parse_safe_integer(value):
    parsed = int(value)
    if abs(parsed) > 9007199254740991:
        raise ValueError("JSON integer exceeds the I-JSON safe integer range")
    return parsed


def parse_json_document(raw):
    """Parse strict UTF-8 JSON and reject duplicate keys and non-I-JSON numbers."""
    if isinstance(raw, bytes):
        text = raw.decode("utf-8", errors="strict")
    elif isinstance(raw, str):
        text = raw
    else:
        raise TypeError("raw document must be bytes or str")
    if text.startswith("\ufeff"):
        raise ValueError("UTF-8 BOM is not permitted")
    return json.loads(
        text,
        object_pairs_hook=_reject_duplicate_pairs,
        parse_constant=_reject_constant,
        parse_float=_reject_float,
        parse_int=_parse_safe_integer,
    )


def _check_json_tree(value):
    if isinstance(value, float):
        raise ValueError("floating-point values are not permitted")
    if isinstance(value, int) and not isinstance(value, bool):
        if abs(value) > 9007199254740991:
            raise ValueError("integer exceeds the I-JSON safe integer range")
    elif isinstance(value, list):
        for item in value:
            _check_json_tree(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError("JSON object keys must be strings")
            _check_json_tree(item)
    elif value is not None and not isinstance(value, (str, bool)):
        raise ValueError("value is not representable in the Payment Intent JSON data model")


def validate_intent_crypto_fields(intent):
    if not isinstance(intent, dict):
        raise ValueError("intent must be a JSON object")
    required = {
        "protocol_version", "merchant_id", "payment_id", "order_reference",
        "order_nonce", "payment_nonce", "payment_options", "issued_at", "expires_at",
    }
    missing = required.difference(intent)
    if missing:
        raise ValueError("missing required intent fields: " + ", ".join(sorted(missing)))
    allowed_intent_fields = required | {"replaces_payment_id"}
    if set(intent) != allowed_intent_fields and set(intent) != required:
        raise ValueError("Payment Intent contains fields outside the v0.1 schema")
    if intent["protocol_version"] != "0.1":
        raise ValueError("unsupported Payment Intent protocol version")
    merchant_id = intent["merchant_id"]
    if not isinstance(merchant_id, str) or not MERCHANT_ID_RE.fullmatch(merchant_id):
        raise ValueError("v0.1 Merchant ID must be a canonical lowercase ASCII DNS hostname")
    try:
        merchant_id.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("canonical v0.1 Merchant ID must be ASCII") from exc
    if merchant_id != merchant_id.lower():
        raise ValueError("canonical v0.1 Merchant ID must be lowercase")
    order_reference = intent["order_reference"]
    if not isinstance(order_reference, str) or not order_reference:
        raise ValueError("order_reference must be a non-empty string")
    if unicodedata.normalize("NFC", order_reference) != order_reference:
        raise ValueError("order_reference must already be Unicode NFC")
    if len(order_reference.encode("utf-8")) > 256:
        raise ValueError("order_reference exceeds 256 UTF-8 bytes")
    for field in ("order_nonce", "payment_nonce"):
        value = intent[field]
        if not isinstance(value, str) or not NONCE_RE.fullmatch(value):
            raise ValueError(field + " must be exactly 32 lowercase hexadecimal characters")
    expected_payment_id = derive_payment_id(
        merchant_id, order_reference, bytes.fromhex(intent["order_nonce"])
    )
    if not isinstance(intent["payment_id"], str) or not PAYMENT_ID_RE.fullmatch(intent["payment_id"]):
        raise ValueError("payment_id has an invalid representation")
    if intent["payment_id"] != expected_payment_id:
        raise ValueError("payment_id does not match CP-ENC-1 derivation")
    if "replaces_payment_id" in intent:
        replacement_source = intent["replaces_payment_id"]
        if not isinstance(replacement_source, str) or not PAYMENT_ID_RE.fullmatch(replacement_source):
            raise ValueError("replaces_payment_id has an invalid representation")
        if replacement_source == intent["payment_id"]:
            raise ValueError("replacement Payment ID must differ from replaces_payment_id")
    options = intent["payment_options"]
    if not isinstance(options, list) or not 1 <= len(options) <= 16:
        raise ValueError("payment_options must contain between 1 and 16 alternative options")
    option_ids = []
    allowed_option_fields = {
        "option_id", "chain_ref", "chain_profile_ref", "asset_ref", "recipient",
        "recipient_commitment", "amount_base_units", "binding_profile", "finality_profile",
    }
    for option in options:
        if not isinstance(option, dict):
            raise ValueError("each payment option must be an object")
        if set(option) != allowed_option_fields:
            raise ValueError("payment option contains fields outside the v0.1 schema")
        option_id = option.get("option_id")
        if not isinstance(option_id, str) or not 1 <= len(option_id) <= 128:
            raise ValueError("option_id must contain 1 through 128 characters")
        option_ids.append(option_id)
        chain_ref = option.get("chain_ref")
        chain_profile_ref = option.get("chain_profile_ref")
        recipient = option.get("recipient")
        commitment = option.get("recipient_commitment")
        asset_ref = option.get("asset_ref")
        amount = option.get("amount_base_units")
        binding_profile = option.get("binding_profile")
        finality_profile = option.get("finality_profile")
        if (
            not isinstance(chain_ref, str)
            or not re.fullmatch(r"[a-z0-9][a-z0-9:._-]{0,127}", chain_ref)
        ):
            raise ValueError("chain_ref must be canonical lowercase ASCII ChainRef syntax")
        if not isinstance(recipient, str) or not 1 <= len(recipient) <= 512:
            raise ValueError("recipient must contain 1 through 512 characters")
        if (
            not isinstance(amount, str)
            or len(amount) > 128
            or not re.fullmatch(r"[1-9][0-9]*", amount)
        ):
            raise ValueError("amount_base_units must be a positive canonical integer string")
        for field, value in (
            ("binding_profile", binding_profile),
            ("finality_profile", finality_profile),
        ):
            if not isinstance(value, str) or not 1 <= len(value) <= 256:
                raise ValueError(field + " must contain 1 through 256 characters")
        if not isinstance(chain_profile_ref, dict) or set(chain_profile_ref) != {"profile_id", "profile_version", "profile_hash"}:
            raise ValueError("each payment option must contain an exact Chain Profile reference")
        if not isinstance(chain_profile_ref["profile_id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,63}", chain_profile_ref["profile_id"]):
            raise ValueError("Chain Profile profile_id is not canonical")
        if not isinstance(chain_profile_ref["profile_version"], str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", chain_profile_ref["profile_version"]):
            raise ValueError("Chain Profile version must be semantic version MAJOR.MINOR.PATCH")
        if not isinstance(chain_profile_ref["profile_hash"], str) or not re.fullmatch(r"[0-9a-f]{64}", chain_profile_ref["profile_hash"]):
            raise ValueError("Chain Profile hash must be 64 lowercase hexadecimal characters")
        if not isinstance(asset_ref, dict):
            raise ValueError("each payment option must contain an AssetRef object")
        required_asset_fields = {"profile_id", "profile_version", "profile_hash", "standard", "identifier", "decimals"}
        if set(asset_ref) != required_asset_fields:
            raise ValueError("AssetRef must contain exactly profile_id, profile_version, standard, identifier, and decimals")
        if not isinstance(asset_ref["profile_id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,95}", asset_ref["profile_id"]):
            raise ValueError("AssetRef profile_id is not canonical")
        if not isinstance(asset_ref["profile_version"], str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", asset_ref["profile_version"]):
            raise ValueError("AssetRef profile_version must be semantic version MAJOR.MINOR.PATCH")
        if not isinstance(asset_ref["profile_hash"], str) or not re.fullmatch(r"[0-9a-f]{64}", asset_ref["profile_hash"]):
            raise ValueError("AssetRef profile_hash must be 64 lowercase hexadecimal characters")
        if asset_ref["standard"] not in ("erc20", "trc20", "native"):
            raise ValueError("AssetRef standard is unsupported by the v0.1 intent model")
        if not isinstance(asset_ref["identifier"], str) or not 1 <= len(asset_ref["identifier"]) <= 512:
            raise ValueError("AssetRef identifier must contain 1 through 512 canonical profile characters")
        if isinstance(asset_ref["decimals"], bool) or not isinstance(asset_ref["decimals"], int) or not 0 <= asset_ref["decimals"] <= 255:
            raise ValueError("AssetRef decimals must be an integer from 0 through 255")
        if not isinstance(commitment, str) or not re.fullmatch(r"[0-9a-f]{64}", commitment):
            raise ValueError("recipient_commitment must be 64 lowercase hexadecimal characters")
        if commitment != derive_recipient_commitment(chain_ref, recipient):
            raise ValueError("recipient_commitment does not match ChainRef and canonical recipient")
    if len(option_ids) != len(set(option_ids)):
        raise ValueError("payment option identifiers must be unique")
    for field in ("issued_at", "expires_at"):
        value = intent[field]
        if not isinstance(value, str) or not UTC_SECOND_RE.fullmatch(value):
            raise ValueError(field + " must use YYYY-MM-DDTHH:MM:SSZ UTC format")
        try:
            datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        except ValueError as exc:
            raise ValueError(field + " is not a valid UTC calendar timestamp") from exc
    if intent["expires_at"] <= intent["issued_at"]:
        raise ValueError("expires_at must be later than issued_at")


def canonicalize_intent(intent):
    """Return RFC 8785 JCS UTF-8 bytes for the inner intent object only."""
    validate_intent_crypto_fields(intent)
    _check_json_tree(intent)
    try:
        return rfc8785.dumps(intent)
    except Exception as exc:
        raise ValueError("Payment Intent cannot be represented using RFC 8785 JCS") from exc


def compute_intent_hash(intent):
    canonical = canonicalize_intent(intent)
    return hashlib.sha256(HASH_DOMAIN + canonical).digest()


def intent_hash_hex(intent):
    return compute_intent_hash(intent).hex()


def signature_message(intent_hash, key_id):
    if isinstance(intent_hash, str):
        if not re.fullmatch(r"[0-9a-f]{64}", intent_hash):
            raise ValueError("intent_hash must be 64 lowercase hexadecimal characters")
        digest = bytes.fromhex(intent_hash)
    elif isinstance(intent_hash, bytes) and len(intent_hash) == 32:
        digest = intent_hash
    else:
        raise ValueError("intent_hash must be a 32-byte digest or 64-character lowercase hex")
    if not isinstance(key_id, str) or not KEY_ID_RE.fullmatch(key_id):
        raise ValueError("key_id must match [A-Za-z0-9._:-]{1,128}")
    key_id_bytes = key_id.encode("ascii")
    return SIGN_DOMAIN + digest + len(key_id_bytes).to_bytes(2, "big") + key_id_bytes


def create_signature_envelope(intent, key_id, private_key_raw):
    if not isinstance(private_key_raw, bytes) or len(private_key_raw) != 32:
        raise ValueError("Ed25519 private key must be exactly 32 raw bytes")
    digest = compute_intent_hash(intent)
    private_key = Ed25519PrivateKey.from_private_bytes(private_key_raw)
    signature = private_key.sign(signature_message(digest, key_id))
    return {
        "signature_version": "0.1",
        "signature_algorithm": "Ed25519",
        "key_id": key_id,
        "intent_hash": digest.hex(),
        "signature": base64.b64encode(signature).decode("ascii"),
    }


def verify_signature_envelope(intent, envelope, public_key_raw):
    if not isinstance(envelope, dict):
        raise ValueError("signature envelope must be an object")
    if envelope.get("signature_version") != "0.1":
        raise ValueError("unsupported signature envelope version")
    if envelope.get("signature_algorithm") != "Ed25519":
        raise ValueError("unsupported signature algorithm")
    digest = compute_intent_hash(intent)
    if envelope.get("intent_hash") != digest.hex():
        raise ValueError("signature envelope Intent Hash does not match the Intent")
    if not isinstance(public_key_raw, bytes) or len(public_key_raw) != 32:
        raise ValueError("Ed25519 public key must be exactly 32 raw bytes")
    key_id = envelope.get("key_id")
    message = signature_message(digest, key_id)
    encoded = envelope.get("signature")
    if not isinstance(encoded, str):
        raise ValueError("signature must be a Base64 string")
    try:
        signature = base64.b64decode(encoded, validate=True)
    except Exception as exc:
        raise ValueError("signature is not valid standard Base64") from exc
    if len(signature) != 64 or base64.b64encode(signature).decode("ascii") != encoded:
        raise ValueError("signature must be canonical padded Base64 of exactly 64 bytes")
    try:
        Ed25519PublicKey.from_public_bytes(public_key_raw).verify(signature, message)
    except InvalidSignature:
        return False
    return True
