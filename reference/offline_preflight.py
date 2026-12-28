"""Offline Receipt package preflight.

This is not a complete Independent Verifier. It verifies locally available
cryptographic commitments, signed profile artifacts, receipt structure and
integrity, and manifest bytes. It deliberately leaves identity, live chain,
Registry, settlement, finality, and source-independence predicates unresolved.
"""
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from reference.intent_crypto import (
    canonicalize_intent,
    intent_hash_hex,
    parse_json_document,
    verify_signature_envelope,
)
from reference.profile_resolution import (
    ProfileResolutionError,
    resolve_asset_profile,
    resolve_chain_profile,
)
from reference.receipt_crypto import verify_receipt_issuer_attestation
from reference.receipt_validation import (
    validate_receipt_revision_chain,
    verify_manifest_files,
)
from reference.verification_report import REQUIRED_PREDICATES, derive_final_status


SCHEMA_ROOT = Path(__file__).resolve().parents[1] / "schemas"
RECEIPT_SCHEMA_PATH = SCHEMA_ROOT / "payment-receipt.schema.json"
INTENT_SCHEMA_PATH = SCHEMA_ROOT / "payment-intent.schema.json"


def validate_receipt_structure(receipt):
    """Validate the complete Receipt envelope against the repository schema."""
    if not isinstance(receipt, dict):
        raise ValueError("receipt must be an object")
    schema = json.loads(RECEIPT_SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(receipt),
        key=lambda error: (tuple(str(part) for part in error.absolute_path), error.message),
    )
    if errors:
        error = errors[0]
        location = ".".join(str(part) for part in error.absolute_path) or "$"
        raise ValueError("Receipt schema violation at " + location + ": " + error.message)
    return True


EXTERNAL_PREDICATES = (
    "merchant_identity",
    "receipt_issuer_authorization",
    "registry_registration",
    "transfer_execution",
    "transfer_event",
    "payment_binding",
    "settlement_claim",
    "uniqueness",
    "finality",
    "evidence_assurance",
    "source_independence",
)


def validate_intent_envelope(intent, signature):
    """Validate embedded Intent and Merchant Signature against the normative schema."""
    schema = json.loads(INTENT_SCHEMA_PATH.read_text(encoding="utf-8"))
    envelope = {"intent": intent, "signature": signature}
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(envelope),
        key=lambda error: (tuple(str(part) for part in error.absolute_path), error.message),
    )
    if errors:
        error = errors[0]
        location = ".".join(str(part) for part in error.absolute_path) or "$"
        raise ValueError("Payment Intent schema violation at " + location + ": " + error.message)
    return True


def preflight_receipt_document(
    raw_receipt,
    files,
    merchant_public_key_raw,
    issuer_public_key_raw,
    chain_profiles,
    asset_profiles,
    revision_history=None,
):
    """Strictly parse UTF-8 JSON bytes/text before running offline preflight."""
    receipt = parse_json_document(raw_receipt)
    if not isinstance(receipt, dict):
        raise ValueError("Receipt document root must be a JSON object")
    return preflight_receipt_package(
        receipt,
        files,
        merchant_public_key_raw,
        issuer_public_key_raw,
        chain_profiles,
        asset_profiles,
        revision_history=revision_history,
    )


def preflight_receipt_package(
    receipt,
    files,
    merchant_public_key_raw,
    issuer_public_key_raw,
    chain_profiles,
    asset_profiles,
    revision_history=None,
):
    """Return local preflight predicates and a bounded non-success status."""
    predicates = {name: "INDETERMINATE" for name in REQUIRED_PREDICATES}
    reasons = []
    manifest_results = []

    def fail(predicate, code, detail):
        predicates[predicate] = "FAIL"
        reasons.append({"predicate_id": predicate, "reason_code": code, "detail": detail})

    try:
        try:
            validate_receipt_structure(receipt)
        except ValueError as exc:
            fail("receipt_integrity", "RECEIPT_SCHEMA_INVALID", str(exc))
            raise
        intent = receipt.get("intent")
        merchant_signature = receipt.get("merchant_signature")
        validate_intent_envelope(intent, merchant_signature)
        canonicalize_intent(intent)
        predicates["intent_structure"] = "PASS"
        predicates["payment_id"] = "PASS"

        computed_intent_hash = intent_hash_hex(intent)
        if receipt.get("intent_hash") != computed_intent_hash:
            raise ValueError("Receipt intent_hash does not match embedded Payment Intent")
        if receipt.get("payment_id") != intent.get("payment_id"):
            fail("payment_id", "PAYMENT_ID_MISMATCH", "Receipt Payment ID does not match embedded Intent")
            raise ValueError("Receipt Payment ID does not match embedded Intent")
        if receipt.get("merchant_id") != intent.get("merchant_id"):
            fail("merchant_identity", "MERCHANT_IDENTITY_MISMATCH", "Receipt Merchant ID does not match embedded Intent")
            raise ValueError("Receipt Merchant ID does not match embedded Intent")
        predicates["intent_hash"] = "PASS"

        if not verify_signature_envelope(intent, merchant_signature, merchant_public_key_raw):
            raise ValueError("Merchant Payment Intent signature is invalid")
        predicates["merchant_signature"] = "PASS"

        for option in intent["payment_options"]:
            try:
                resolve_chain_profile(
                    chain_profiles, option["chain_profile_ref"], option["chain_ref"]
                )
            except ProfileResolutionError as exc:
                message = str(exc)
                if "non-frozen" in message or "not been reviewed" in message or "unresolved" in message:
                    predicates["chain_profile"] = "UNSUPPORTED"
                else:
                    predicates["chain_profile"] = "FAIL"
                raise ValueError("Chain Profile resolution failed: " + message) from exc
            try:
                resolve_asset_profile(asset_profiles, option["asset_ref"], option["chain_ref"])
            except ProfileResolutionError as exc:
                message = str(exc)
                if "non-frozen" in message or "unresolved" in message or "not eligible" in message:
                    predicates["asset_profile"] = "UNSUPPORTED"
                else:
                    predicates["asset_profile"] = "FAIL"
                raise ValueError("Asset Profile resolution failed: " + message) from exc
        predicates["chain_profile"] = "PASS"
        predicates["asset_profile"] = "PASS"

        if not verify_receipt_issuer_attestation(receipt, issuer_public_key_raw):
            raise ValueError("Receipt Content Hash or Issuer Signature is invalid")
        predicates["receipt_integrity"] = "PASS"

        manifest = receipt.get("evidence_manifest")
        try:
            manifest_results = verify_manifest_files(manifest, files)
        except (TypeError, ValueError) as exc:
            fail("evidence_manifest", "EVIDENCE_MANIFEST_INVALID", str(exc))
            raise
        states = {item["status"] for item in manifest_results}
        allowed_manifest_states = {
            "VERIFIED", "MISSING", "EXTERNAL_UNAVAILABLE", "INTEGRITY_MISMATCH"
        }
        if not states.issubset(allowed_manifest_states):
            fail(
                "evidence_manifest",
                "EVIDENCE_MANIFEST_STATUS_INVALID",
                "Manifest verifier returned an unknown evidence status",
            )
            raise ValueError("Evidence Manifest contains an unknown evidence status")
        if "INTEGRITY_MISMATCH" in states:
            fail("evidence_manifest", "EVIDENCE_INTEGRITY_FAILURE", "An embedded manifest item failed length/hash verification")
            raise ValueError("Evidence Manifest integrity check failed")
        if "MISSING" in states or "EXTERNAL_UNAVAILABLE" in states:
            predicates["evidence_manifest"] = "INDETERMINATE"
        else:
            predicates["evidence_manifest"] = "PASS"

        history = revision_history if revision_history is not None else [receipt]
        try:
            validate_receipt_revision_chain(history)
            if history[-1].get("content_hash") != receipt.get("content_hash"):
                raise ValueError("revision history does not end at the supplied receipt")
            predicates["receipt_revision_chain"] = "PASS"
        except ValueError as exc:
            if receipt.get("receipt_revision", 1) > 1 and revision_history is None:
                predicates["receipt_revision_chain"] = "INDETERMINATE"
                reasons.append({
                    "predicate_id": "receipt_revision_chain",
                    "reason_code": "REVISION_HISTORY_UNAVAILABLE",
                    "detail": "Prior receipt revisions were not supplied",
                })
            else:
                fail("receipt_revision_chain", "RECEIPT_REVISION_INVALID", str(exc))
                raise

    except Exception as exc:
        if "FAIL" in predicates.values() or "UNSUPPORTED" in predicates.values():
            pass
        elif predicates["intent_structure"] != "PASS":
            fail("intent_structure", "INTENT_INVALID", str(exc))
        elif predicates["intent_hash"] != "PASS":
            fail("intent_hash", "INTENT_HASH_MISMATCH", str(exc))
        elif predicates["merchant_signature"] != "PASS":
            fail("merchant_signature", "MERCHANT_SIGNATURE_INVALID", str(exc))
        elif predicates["chain_profile"] != "PASS":
            fail("chain_profile", "CHAIN_PROFILE_INVALID", str(exc))
        elif predicates["asset_profile"] != "PASS":
            fail("asset_profile", "ASSET_PROFILE_INVALID", str(exc))
        elif predicates["receipt_integrity"] != "PASS":
            fail("receipt_integrity", "RECEIPT_INTEGRITY_FAILURE", str(exc))
        elif predicates["evidence_manifest"] not in ("PASS", "INDETERMINATE"):
            fail("evidence_manifest", "EVIDENCE_INTEGRITY_FAILURE", str(exc))
        elif predicates["receipt_revision_chain"] not in ("PASS", "INDETERMINATE"):
            fail("receipt_revision_chain", "RECEIPT_REVISION_INVALID", str(exc))

    for name in EXTERNAL_PREDICATES:
        if predicates[name] == "INDETERMINATE":
            reasons.append({
                "predicate_id": name,
                "reason_code": "LIVE_VERIFICATION_NOT_PERFORMED",
                "detail": "Offline preflight does not perform this mandatory verification predicate",
            })

    return {
        "final_status": derive_final_status(predicates),
        "predicates": predicates,
        "manifest_results": manifest_results,
        "reason_details": reasons,
        "limitations": [
            "Offline package preflight only; not a complete Independent Verifier.",
            "Merchant identity and Receipt Issuer key authorization/history are not evaluated.",
            "No live RPC, transaction authenticity, Registry state, uniqueness history, or finality is evaluated.",
            "No source-provider topology or source independence is established.",
            "This operation MUST NOT return VERIFIED.",
        ],
    }
