"""Deterministic Verification Report outcome selection.

This decision helper evaluates supplied predicate snapshots. It does not
perform the underlying cryptographic, chain, Registry, or identity checks.
"""
from collections.abc import Mapping
import re


REQUIRED_PREDICATES = frozenset({
    "intent_structure",
    "payment_id",
    "intent_hash",
    "merchant_signature",
    "merchant_identity",
    "registry_registration",
    "transfer_execution",
    "transfer_event",
    "chain_profile",
    "asset_profile",
    "payment_binding",
    "settlement_claim",
    "uniqueness",
    "finality",
    "evidence_assurance",
    "source_independence",
    "receipt_integrity",
    "receipt_issuer_authorization",
    "evidence_manifest",
    "receipt_revision_chain",
})

PREDICATE_STATES = frozenset({
    "PASS", "FAIL", "PENDING", "INDETERMINATE",
    "AMBIGUOUS", "CONFLICT", "UNSUPPORTED",
})


def derive_final_status(predicates, required_predicates=REQUIRED_PREDICATES):
    """Derive a bounded report status using the normative precedence order."""
    if not isinstance(predicates, Mapping):
        raise TypeError("predicates must be a mapping of predicate ID to state")
    normalized = {}
    for predicate_id, state in predicates.items():
        if not isinstance(predicate_id, str) or not predicate_id:
            raise ValueError("predicate IDs must be non-empty strings")
        if not isinstance(state, str) or state not in PREDICATE_STATES:
            raise ValueError("unknown predicate state: " + str(state))
        normalized[predicate_id] = state

    required = set(required_predicates)
    if not required.issubset(normalized):
        return "INDETERMINATE"

    states = [normalized[key] for key in required]
    if "FAIL" in states:
        return "REJECTED"
    if "CONFLICT" in states:
        return "CONFLICT"
    if "AMBIGUOUS" in states:
        return "AMBIGUOUS"
    if "UNSUPPORTED" in states:
        return "UNSUPPORTED"
    if "PENDING" in states:
        return "PENDING"
    if "INDETERMINATE" in states:
        return "INDETERMINATE"
    return "VERIFIED"


def build_predicate_snapshot(results):
    """Validate and normalize predicate records for portable report creation."""
    if not isinstance(results, list) or not results:
        raise ValueError("predicate results must be a non-empty list")
    seen = set()
    normalized = []
    for item in results:
        if not isinstance(item, dict):
            raise ValueError("each predicate result must be an object")
        allowed_fields = {"predicate_id", "status", "evidence_item_ids", "reason_codes", "details"}
        if not set(item).issubset(allowed_fields):
            raise ValueError("predicate result contains unsupported fields")
        predicate_id = item.get("predicate_id")
        state = item.get("status")
        if not isinstance(predicate_id, str) or not predicate_id:
            raise ValueError("predicate_id must be a non-empty string")
        if predicate_id in seen:
            raise ValueError("duplicate predicate_id")
        if not isinstance(state, str) or state not in PREDICATE_STATES:
            raise ValueError("unknown predicate state")
        evidence_ids = item.get("evidence_item_ids", [])
        reason_codes = item.get("reason_codes", [])
        if not isinstance(evidence_ids, list) or not all(
            isinstance(value, str) and value for value in evidence_ids
        ):
            raise ValueError("evidence_item_ids must be an array of non-empty strings")
        if not isinstance(reason_codes, list) or not all(
            isinstance(value, str) and re.fullmatch(r"[A-Z][A-Z0-9_]{2,63}", value)
            for value in reason_codes
        ):
            raise ValueError("reason_codes must contain canonical protocol reason codes")
        details = item.get("details")
        if details is not None and (not isinstance(details, str) or len(details) > 2048):
            raise ValueError("details must be a string of at most 2048 characters")
        seen.add(predicate_id)
        normalized_item = {
            "predicate_id": predicate_id,
            "status": state,
            "evidence_item_ids": sorted(set(evidence_ids)),
            "reason_codes": sorted(set(reason_codes)),
        }
        if details is not None:
            normalized_item["details"] = details
        normalized.append(normalized_item)
    return normalized
