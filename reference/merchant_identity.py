"""Merchant ID commitment and signed identity-record validation.

Domain-control challenges and Registry event authenticity remain separate inputs;
this module validates the portable identity record and its cryptographic history.
"""
import base64
import hashlib
import re
from datetime import datetime

import rfc8785
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


IDENTITY_HASH_DOMAIN = b"CCP-MERCHANT-IDENTITY-RECORD-HASH-V1\x00"
IDENTITY_SIGN_DOMAIN = b"CCP-MERCHANT-IDENTITY-SIGN-V1\x00"
MERCHANT_ID_PATTERN = re.compile(
    r"^dns:(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$"
)
HEX_32 = re.compile(r"^[0-9a-f]{64}$")
KEY_ID = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
UTC_SECOND = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")


def _encode(tag, value):
    return bytes([tag]) + len(value).to_bytes(4, "big") + value


def validate_merchant_id(merchant_id):
    if not isinstance(merchant_id, str) or not MERCHANT_ID_PATTERN.fullmatch(merchant_id):
        raise ValueError("Merchant ID must be a canonical lowercase ASCII dns: hostname")
    return merchant_id


def derive_merchant_id_hash(merchant_id):
    validate_merchant_id(merchant_id)
    preimage = (
        _encode(0x01, b"CLOUDCHAINPAY-MERCHANT-ID-V1")
        + _encode(0x02, merchant_id.encode("ascii"))
    )
    return hashlib.sha256(preimage).digest()


def merchant_id_hash_hex(merchant_id):
    return derive_merchant_id_hash(merchant_id).hex()


def _parse_timestamp(value, field):
    if not isinstance(value, str) or not UTC_SECOND.fullmatch(value):
        raise ValueError(field + " must use whole-second UTC timestamp format")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError(field + " is not a valid calendar timestamp") from exc


def compute_identity_record_hash(record):
    if not isinstance(record, dict):
        raise TypeError("identity record must be an object")
    unsigned = {key: value for key, value in record.items() if key != "signature"}
    try:
        canonical = rfc8785.dumps(unsigned)
    except Exception as exc:
        raise ValueError("identity record cannot be canonicalized with JCS") from exc
    return hashlib.sha256(IDENTITY_HASH_DOMAIN + canonical).digest()


def identity_signature_message(record_hash, key_id):
    if isinstance(record_hash, str):
        if not HEX_32.fullmatch(record_hash):
            raise ValueError("identity record hash must be 64 lowercase hexadecimal characters")
        digest = bytes.fromhex(record_hash)
    elif isinstance(record_hash, bytes) and len(record_hash) == 32:
        digest = record_hash
    else:
        raise ValueError("identity record hash must be 32 bytes")
    if not isinstance(key_id, str) or not KEY_ID.fullmatch(key_id):
        raise ValueError("identity signature key_id is invalid")
    key = key_id.encode("ascii")
    return IDENTITY_SIGN_DOMAIN + digest + len(key).to_bytes(2, "big") + key


def validate_identity_record(record):
    """Validate one signed record and return its content hash and key snapshot."""
    if not isinstance(record, dict):
        raise ValueError("identity record must be an object")
    if record.get("record_version") != "0.1":
        raise ValueError("unsupported Merchant Identity Record version")
    merchant_id = validate_merchant_id(record.get("merchant_id"))
    version = record.get("identity_version")
    if (
        isinstance(version, bool)
        or not isinstance(version, int)
        or not 1 <= version <= 9007199254740991
    ):
        raise ValueError("identity_version must be a positive I-JSON safe integer")
    previous_hash = record.get("previous_record_hash")
    if version == 1 and previous_hash is not None:
        raise ValueError("identity version 1 must not have a predecessor")
    if version > 1 and (not isinstance(previous_hash, str) or not HEX_32.fullmatch(previous_hash)):
        raise ValueError("identity versions after 1 must link to a previous record hash")

    anchor = record.get("identity_anchor")
    if not isinstance(anchor, dict) or anchor.get("algorithm") != "Ed25519":
        raise ValueError("identity anchor must be an Ed25519 key")
    anchor_key_id = anchor.get("key_id")
    if not isinstance(anchor_key_id, str) or not KEY_ID.fullmatch(anchor_key_id):
        raise ValueError("identity anchor key_id is invalid")
    public_hex = anchor.get("public_key")
    if not isinstance(public_hex, str) or not HEX_32.fullmatch(public_hex):
        raise ValueError("identity anchor public key must be 32 raw bytes as lowercase hex")

    registry = record.get("registry_authority")
    if not isinstance(registry, dict) or registry.get("chain_ref") != "eip155:1":
        raise ValueError("identity record must identify the Ethereum Mainnet Registry Host")
    for field in ("registry_namespace_id",):
        if not isinstance(registry.get(field), str) or not HEX_32.fullmatch(registry[field]):
            raise ValueError("registry " + field + " must be 32-byte lowercase hex")
        if registry[field] == "0" * 64:
            raise ValueError("registry " + field + " must not be zero")
    for field in ("registry_address", "authority_address"):
        value = registry.get(field)
        if not isinstance(value, str) or not re.fullmatch(r"0x[0-9a-f]{40}", value):
            raise ValueError("registry " + field + " must be a lowercase 20-byte EVM address")
        if value == "0x" + "0" * 40:
            raise ValueError("registry " + field + " must not be the zero address")
    epoch = registry.get("authority_epoch")
    if isinstance(epoch, bool) or not isinstance(epoch, int) or not 1 <= epoch <= 0xFFFFFFFF:
        raise ValueError("authority_epoch must be a positive uint32")
    if registry.get("authority_status") not in ("ACTIVE", "REVOKED"):
        raise ValueError("authority_status must be ACTIVE or REVOKED")

    domain = record.get("domain_binding")
    if not isinstance(domain, dict):
        raise ValueError("domain_binding must be an object")
    if (
        not isinstance(domain.get("challenge_id"), str)
        or not 1 <= len(domain["challenge_id"]) <= 128
    ):
        raise ValueError("domain challenge_id must contain 1 through 128 characters")
    if not isinstance(domain.get("challenge_value"), str) or not HEX_32.fullmatch(domain["challenge_value"]):
        raise ValueError("domain challenge_value must be 256-bit lowercase hex")
    methods = domain.get("methods")
    if not isinstance(methods, list) or set(methods) != {"https", "dns_txt"} or len(methods) != 2:
        raise ValueError("v0.1 domain binding requires both HTTPS and DNS TXT methods")
    evidence_ids = domain.get("evidence_item_ids")
    if (
        not isinstance(evidence_ids, list)
        or len(evidence_ids) < 2
        or not all(isinstance(item, str) and item for item in evidence_ids)
        or len(set(evidence_ids)) != len(evidence_ids)
    ):
        raise ValueError("domain challenge must reference at least two unique evidence items")
    observed = _parse_timestamp(domain.get("observed_at"), "domain_binding.observed_at")
    expires = _parse_timestamp(domain.get("expires_at"), "domain_binding.expires_at")
    issued = _parse_timestamp(record.get("issued_at"), "issued_at")
    if expires <= observed or issued < observed or issued > expires:
        raise ValueError("domain challenge or identity issuance time is inconsistent")

    signing_keys = record.get("merchant_signing_keys")
    if not isinstance(signing_keys, list) or not signing_keys:
        raise ValueError("merchant_signing_keys must be a non-empty array")
    key_map = {}
    for key in signing_keys:
        if not isinstance(key, dict):
            raise ValueError("merchant signing key entry must be an object")
        key_id = key.get("key_id")
        if not isinstance(key_id, str) or not KEY_ID.fullmatch(key_id) or key_id in key_map:
            raise ValueError("merchant signing key IDs must be valid and unique")
        if key.get("algorithm") != "Ed25519" or not isinstance(key.get("public_key"), str) or not HEX_32.fullmatch(key["public_key"]):
            raise ValueError("merchant signing key must contain a 32-byte Ed25519 public key")
        if key.get("status") not in ("ACTIVE", "SUPERSEDED", "REVOKED"):
            raise ValueError("merchant signing key status is invalid")
        valid_from = _parse_timestamp(key.get("valid_from"), "merchant_signing_key.valid_from")
        if valid_from > issued:
            raise ValueError("merchant signing key cannot become valid after identity record issuance")
        effective = key.get("status_effective_at")
        if key["status"] == "ACTIVE" and (
            "status_effective_at" in key or "reason_code" in key
        ):
            raise ValueError("ACTIVE signing key must not have status_effective_at or reason_code")
        if key["status"] != "ACTIVE":
            effective_time = _parse_timestamp(effective, "merchant_signing_key.status_effective_at")
            if effective_time < valid_from or effective_time > issued:
                raise ValueError("signing key status effective time is inconsistent with identity record issuance")
            if not isinstance(key.get("reason_code"), str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{2,63}", key["reason_code"]):
                raise ValueError("superseded or revoked signing keys require a reason code")
        key_map[key_id] = key

    signature = record.get("signature")
    if not isinstance(signature, dict) or signature.get("algorithm") != "Ed25519":
        raise ValueError("identity record signature must use Ed25519")
    if signature.get("key_id") != anchor_key_id:
        raise ValueError("identity record must be signed by its declared identity anchor")
    encoded = signature.get("signature")
    if not isinstance(encoded, str):
        raise ValueError("identity record signature must be Base64")
    try:
        raw_signature = base64.b64decode(encoded, validate=True)
    except Exception as exc:
        raise ValueError("identity record signature is not valid Base64") from exc
    if len(raw_signature) != 64 or base64.b64encode(raw_signature).decode("ascii") != encoded:
        raise ValueError("identity record signature must be canonical 64-byte padded Base64")
    digest = compute_identity_record_hash(record)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_hex)).verify(
            raw_signature, identity_signature_message(digest, anchor_key_id)
        )
    except InvalidSignature as exc:
        raise ValueError("identity record anchor signature is invalid") from exc

    return {
        "merchant_id": merchant_id,
        "identity_version": version,
        "identity_record_hash": digest.hex(),
        "identity_anchor_key_id": anchor_key_id,
        "identity_anchor_public_key": public_hex,
        "registry_authority": registry,
        "merchant_signing_keys": key_map,
        "domain_binding_status": "EVIDENCE_REFERENCES_RECORDED_NOT_INDEPENDENTLY_VERIFIED",
    }


def validate_identity_record_chain(records):
    """Validate ordered, anchor-signed identity history and key/authority transitions."""
    if not isinstance(records, list) or not records:
        raise ValueError("identity record history must be a non-empty ordered list")
    validated = [validate_identity_record(record) for record in records]
    first = validated[0]
    merchant_id = first["merchant_id"]
    anchor_id = first["identity_anchor_key_id"]
    anchor_public = first["identity_anchor_public_key"]
    previous_hash = None
    previous_authority = None
    previous_keys = {}
    previous_issued_at = None
    previous_challenge_ids = set()
    previous_challenge_values = set()
    expected_registry_event_type = None

    for index, (record, result) in enumerate(zip(records, validated), start=1):
        if result["merchant_id"] != merchant_id:
            raise ValueError("Merchant ID must remain stable across identity history")
        if result["identity_version"] != index:
            raise ValueError("identity versions must be contiguous and start at one")
        if result["identity_anchor_key_id"] != anchor_id or result["identity_anchor_public_key"] != anchor_public:
            raise ValueError("identity anchor rotation is not supported by this v0.1 profile")
        if record.get("previous_record_hash") != previous_hash:
            raise ValueError("identity record predecessor hash does not match prior record")
        issued_at = _parse_timestamp(record.get("issued_at"), "issued_at")
        if previous_issued_at is not None and issued_at < previous_issued_at:
            raise ValueError("identity record issued_at must not move backwards")
        authority = result["registry_authority"]
        challenge = record["domain_binding"]
        if challenge["challenge_id"] in previous_challenge_ids or challenge["challenge_value"] in previous_challenge_values:
            raise ValueError("domain challenge IDs and values must never be reused in one identity history")
        previous_challenge_ids.add(challenge["challenge_id"])
        previous_challenge_values.add(challenge["challenge_value"])
        if index == 1 and authority["authority_status"] != "ACTIVE":
            raise ValueError("initial Registry Authority must be ACTIVE")
        if previous_authority is None:
            expected_registry_event_type = "MerchantAuthorityRegistered"
        elif authority["authority_status"] == "REVOKED":
            expected_registry_event_type = "MerchantAuthorityRevoked"
        elif authority["authority_address"] != previous_authority["authority_address"]:
            expected_registry_event_type = "MerchantAuthorityRotated"
        else:
            expected_registry_event_type = "MerchantIdentityRecordUpdated"

        if previous_authority is not None:
            if previous_authority["authority_status"] == "REVOKED":
                raise ValueError("a revoked Registry Authority has no v0.1 recovery transition")
            if authority["authority_status"] == "REVOKED":
                if authority["authority_address"] != previous_authority["authority_address"] or authority["authority_epoch"] != previous_authority["authority_epoch"]:
                    raise ValueError("Registry Authority revocation cannot rotate the authority or epoch")
            else:
                changed = authority["authority_address"] != previous_authority["authority_address"]
                expected_epoch = previous_authority["authority_epoch"] + (1 if changed else 0)
                if authority["authority_epoch"] != expected_epoch:
                    raise ValueError("Registry Authority epoch does not match authority rotation history")
            if authority["registry_namespace_id"] != previous_authority["registry_namespace_id"] or authority["registry_address"] != previous_authority["registry_address"]:
                raise ValueError("Registry deployment identity must remain stable in one identity history")

        current_keys = result["merchant_signing_keys"]
        for key_id, current_key in current_keys.items():
            if key_id not in previous_keys:
                if current_key["status"] != "ACTIVE":
                    raise ValueError("new Merchant Signing Keys must enter history as ACTIVE")
                valid_from = _parse_timestamp(
                    current_key["valid_from"], "merchant_signing_key.valid_from"
                )
                if previous_issued_at is not None and valid_from < previous_issued_at:
                    raise ValueError("new Merchant Signing Key valid_from cannot be backdated before the preceding identity record")
        for key_id, previous_key in previous_keys.items():
            if key_id not in current_keys:
                raise ValueError("historical signing keys must remain in subsequent identity records")
            current_key = current_keys[key_id]
            if current_key["public_key"] != previous_key["public_key"]:
                raise ValueError("a Merchant Signing Key ID cannot be rebound to another public key")
            if current_key["valid_from"] != previous_key["valid_from"]:
                raise ValueError("historical signing-key valid_from cannot be rewritten")
            if previous_key["status"] != "ACTIVE":
                if current_key["status"] != previous_key["status"]:
                    raise ValueError("superseded or revoked signing keys cannot be reactivated or rewritten")
                if current_key.get("status_effective_at") != previous_key.get("status_effective_at") or current_key.get("reason_code") != previous_key.get("reason_code"):
                    raise ValueError("historical signing-key status evidence cannot be rewritten")
            if previous_key["status"] == "ACTIVE" and current_key["status"] not in ("ACTIVE", "SUPERSEDED", "REVOKED"):
                raise ValueError("invalid Merchant Signing Key lifecycle transition")
            if previous_key["status"] == "ACTIVE" and current_key["status"] != "ACTIVE":
                effective_time = _parse_timestamp(
                    current_key.get("status_effective_at"),
                    "merchant_signing_key.status_effective_at",
                )
                if previous_issued_at is not None and effective_time < previous_issued_at:
                    raise ValueError("Merchant Signing Key status transition cannot be backdated before the preceding identity record")
        previous_keys = current_keys
        previous_authority = authority
        previous_hash = result["identity_record_hash"]
        previous_issued_at = issued_at

    return {
        "merchant_id": merchant_id,
        "merchant_id_hash": merchant_id_hash_hex(merchant_id),
        "identity_version": validated[-1]["identity_version"],
        "identity_record_hash": validated[-1]["identity_record_hash"],
        "identity_anchor_key_id": anchor_id,
        "identity_anchor_public_key": anchor_public,
        "registry_authority": validated[-1]["registry_authority"],
        "merchant_signing_keys": validated[-1]["merchant_signing_keys"],
        "expected_registry_event_type": expected_registry_event_type,
        "domain_control_status": "NOT_INDEPENDENTLY_VERIFIED_BY_THIS_HELPER",
    }



def validate_registry_identity_event(identity_history, event):
    """Compare a verified identity-history snapshot with a normalized Registry event.

    The caller remains responsible for authenticating the event against the
    correct canonical Registry deployment and finalized block.
    """
    if not isinstance(identity_history, dict) or not isinstance(event, dict):
        raise TypeError("identity history and Registry event must be objects")
    authority = identity_history["registry_authority"]
    expected = {
        "merchant_id_hash": identity_history["merchant_id_hash"],
        "authority_address": authority["authority_address"],
        "authority_epoch": authority["authority_epoch"],
        "registry_namespace_id": authority["registry_namespace_id"],
        "registry_address": authority["registry_address"],
        "authority_status": authority["authority_status"],
        "identity_record_hash": identity_history["identity_record_hash"],
        "identity_version": identity_history["identity_version"],
    }
    event_type = event.get("event_type")
    if event_type != identity_history.get("expected_registry_event_type"):
        raise ValueError("Registry event type does not match the final identity-history transition")
    for field, value in expected.items():
        if field == "authority_address" and event_type == "MerchantIdentityRecordUpdated" and field not in event:
            continue
        if event.get(field) != value:
            raise ValueError("Registry event " + field + " does not match signed identity history")
    if event.get("identity_record_hash") != identity_history["identity_record_hash"]:
        raise ValueError("Registry event identity_record_hash does not match signed identity record")
    return True



def authorize_intent_signature(intent, signature_envelope, identity_records):
    """Verify an Intent signature against the anchor-signed identity snapshot at issued_at.

    This checks cryptographic key authorization history only. It does not prove
    trusted time, DNS/HTTPS control, Registry event inclusion/finality, or initial
    trustworthy enrollment of the identity anchor.
    """
    from reference.intent_crypto import verify_signature_envelope

    if not isinstance(intent, dict):
        raise TypeError("Payment Intent must be an object")
    issued_at = _parse_timestamp(intent.get("issued_at"), "intent.issued_at")
    history = validate_identity_record_chain(identity_records)
    if intent.get("merchant_id") != history["merchant_id"]:
        raise ValueError("Payment Intent Merchant ID does not match signed identity history")

    validated_records = [validate_identity_record(record) for record in identity_records]
    eligible = [
        (record, result)
        for record, result in zip(identity_records, validated_records)
        if _parse_timestamp(record["issued_at"], "identity.issued_at") <= issued_at
    ]
    if not eligible:
        raise ValueError("no anchor-signed Merchant Identity snapshot exists at Intent issued_at")
    _, snapshot = eligible[-1]
    key_id = signature_envelope.get("key_id") if isinstance(signature_envelope, dict) else None
    key = snapshot["merchant_signing_keys"].get(key_id)
    if key is None:
        raise ValueError("Intent signature key_id is absent from the identity snapshot at issued_at")

    valid_from = _parse_timestamp(key["valid_from"], "merchant_signing_key.valid_from")
    if valid_from > issued_at:
        raise ValueError("Intent signature key was not yet valid at issued_at")
    if key["status"] != "ACTIVE":
        effective = _parse_timestamp(
            key["status_effective_at"], "merchant_signing_key.status_effective_at"
        )
        if effective <= issued_at:
            raise ValueError("Intent signature key was superseded or revoked at issued_at")
    if not verify_signature_envelope(
        intent, signature_envelope, bytes.fromhex(key["public_key"])
    ):
        raise ValueError("Payment Intent Ed25519 signature is invalid")

    return {
        "authorized": True,
        "merchant_id": history["merchant_id"],
        "identity_snapshot_version": snapshot["identity_version"],
        "identity_snapshot_record_hash": snapshot["identity_record_hash"],
        "signing_key_id": key_id,
        "signing_key_status_at_issued_at": "ACTIVE",
        "domain_control_status": "NOT_INDEPENDENTLY_VERIFIED",
        "trusted_issuance_time": False,
        "limitations": [
            "Intent issued_at is a merchant assertion, not a trusted timestamp.",
            "This helper does not independently verify HTTPS or DNS TXT challenge evidence.",
            "This helper does not authenticate the Registry identity event or prove its canonical inclusion/finality.",
            "The identity anchor's initial enrollment and real-world domain ownership remain external trust assumptions.",
        ],
    }
