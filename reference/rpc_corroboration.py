"""Deterministic cross-source comparison for assembled chain evidence.

This helper compares provider-assembled evidence snapshots. It does not authenticate
source provenance, upgrade E1 to E2, prove consensus finality, or establish truth.
"""
import hashlib
import json

from reference.source_independence import assess_source_set, classify_source_set


class CorroborationError(ValueError):
    """Provider evidence snapshots cannot be safely compared."""


_REQUIRED_PAYLOAD_FIELDS = {"chain_ref", "transaction_id", "block_ref", "candidates"}


def _validate_json_value(value, path="$"):
    if value is None or type(value) in (str, bool, int):
        return
    if type(value) is float:
        raise CorroborationError(path + " must not contain floating-point values")
    if isinstance(value, list):
        for index, item in enumerate(value):
            _validate_json_value(item, path + "[" + str(index) + "]")
        return
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise CorroborationError(path + " object keys must be strings")
        for key, item in value.items():
            _validate_json_value(item, path + "." + key)
        return
    raise CorroborationError(path + " contains a non-JSON value")


def _payload_commitment(payload):
    if not isinstance(payload, dict) or set(payload) != _REQUIRED_PAYLOAD_FIELDS:
        raise CorroborationError(
            "each evidence payload must contain exactly chain_ref, transaction_id, block_ref, candidates"
        )
    if not all(isinstance(payload[field], str) and payload[field] for field in
               ("chain_ref", "transaction_id", "block_ref")):
        raise CorroborationError("chain_ref, transaction_id, and block_ref must be non-empty strings")
    if not isinstance(payload["candidates"], list):
        raise CorroborationError("candidates must be an array")
    _validate_json_value(payload)
    encoded = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(b"CCP-RPC-CORROBORATION-V1\x00" + encoded).hexdigest()


def compare_provider_evidence(observations, source_records, evidence_item_id,
                              verification_policy_id, minimum_level="S2",
                              minimum_distinct_operators=2,
                              assessed_at="1970-01-01T00:00:00Z",
                              verifier_implementation_id="reference-corroboration/0.1"):
    """Compare identical evidence payloads while keeping provenance untrusted.

    observations entries are {source_id, endpoint_origin, payload}. Source records
    are provenance assertions; callers must not treat their fields as authenticated
    merely because this function can classify them.
    """
    observations = list(observations)
    source_records = list(source_records)
    if len(observations) < 2:
        raise CorroborationError("at least two provider observations are required")
    if len(source_records) != len(observations):
        raise CorroborationError("one source record is required for each observation")

    source_ids = []
    origins = []
    commitments = []
    for item in observations:
        if not isinstance(item, dict) or set(item) != {"source_id", "endpoint_origin", "payload"}:
            raise CorroborationError("observation must contain exactly source_id, endpoint_origin, payload")
        source_id = item["source_id"]
        origin = item["endpoint_origin"]
        if not isinstance(source_id, str) or not source_id.strip():
            raise CorroborationError("source_id must be a non-empty string")
        if not isinstance(origin, str) or not origin.startswith(("https://", "http://localhost", "http://127.0.0.1")):
            raise CorroborationError("endpoint_origin must be an explicit HTTPS or localhost origin")
        source_ids.append(source_id)
        origins.append(origin.rstrip("/"))
        commitments.append(_payload_commitment(item["payload"]))

    if len(set(source_ids)) != len(source_ids):
        raise CorroborationError("provider observations must have distinct source_id values")
    if len(set(origins)) != len(origins):
        raise CorroborationError("provider observations must have distinct endpoint origins")

    record_ids = set()
    for record, source_id in zip(source_records, source_ids):
        if not isinstance(record, dict) or record.get("source_id") != source_id:
            raise CorroborationError("source record order and source_id must match observations")
        record_id = record.get("source_record_id")
        if not isinstance(record_id, str) or not record_id or record_id in record_ids:
            raise CorroborationError("source_record_id values must be present and unique")
        record_ids.add(record_id)

    matching = len(set(commitments)) == 1
    level = classify_source_set(source_records)
    assessment = assess_source_set(
        source_records, evidence_item_id, verification_policy_id,
        minimum_level, minimum_distinct_operators, assessed_at,
        verifier_implementation_id,
    )
    return {
        "comparison_version": "0.1",
        "status": "MATCHED" if matching else "CONFLICT",
        "evidence_payload_commitments": commitments,
        "source_ids": source_ids,
        "source_independence_level": level,
        "source_independence_assessment": assessment,
        "evidence_assurance_level": "E1",
        "evidence_assurance_upgrade": False,
        "promotion_eligible": False,
        "finality_satisfied": False,
        "limitations": [
            "Source records are caller-supplied provenance assertions, not authenticated operator attestations.",
            "Matching RPC responses do not prove chain truth or cryptographic block inclusion.",
            "This comparison cannot upgrade E1 to E2 or establish finality.",
            "A conflict requires INDETERMINATE or CONFLICT handling by the full verifier; no provider is selected by majority vote.",
        ],
    }
