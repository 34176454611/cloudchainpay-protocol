"""Operational source-independence classification for the v0.1 draft.

Classifies the relationship among evidence-source records. It does not prove
that any source is truthful or that blockchain data is correct.
"""
from itertools import combinations


_LEVELS = {"S0": 0, "S1": 1, "S2": 2, "S3": 3}


def _known_id(record, field):
    value = record.get(field)
    return value if isinstance(value, str) and value.strip() else None


def classify_source_pair(left, right):
    """Classify the relationship between two source records."""
    left_id = _known_id(left, "source_id")
    right_id = _known_id(right, "source_id")
    if left_id is None or right_id is None:
        return "UNKNOWN", "source identity missing"
    if left_id == right_id:
        return "S0", "same source identifier"

    left_backend = _known_id(left, "backend_group_id")
    right_backend = _known_id(right, "backend_group_id")
    if left_backend is not None and left_backend == right_backend:
        return "S0", "same backend group"

    left_dependencies = set(left.get("dependency_ids") or [])
    right_dependencies = set(right.get("dependency_ids") or [])
    shared = left_dependencies.intersection(right_dependencies)
    if shared:
        return "S0", "known shared upstream dependency"

    left_operator = _known_id(left, "operator_id")
    right_operator = _known_id(right, "operator_id")
    left_verified = left.get("operator_identity_verified") is True
    right_verified = right.get("operator_identity_verified") is True
    if not left_verified or not right_verified or left_operator is None or right_operator is None:
        return "UNKNOWN", "operator identity is not established"
    if left_operator == right_operator:
        return "S1", "same verified operator"

    if left.get("direct_node_operation") is not True or right.get("direct_node_operation") is not True:
        return "UNKNOWN", "independent direct-node operation is not established"

    left_infra = _known_id(left, "infrastructure_owner_id")
    right_infra = _known_id(right, "infrastructure_owner_id")
    independently_documented = (
        left.get("independent_infrastructure") is True
        and right.get("independent_infrastructure") is True
        and left_infra is not None
        and right_infra is not None
        and left_infra != right_infra
        and bool(_known_id(left, "independence_evidence_ref"))
        and bool(_known_id(right, "independence_evidence_ref"))
        and left.get("dependency_review_complete") is True
        and right.get("dependency_review_complete") is True
    )
    if independently_documented:
        return "S3", "distinct operators and documented independent infrastructure"
    return "S2", "distinct verified operators; shared infrastructure not fully ruled out"


def classify_source_set(records):
    """Return the weakest pairwise independence class for an evidence set.

    No records is UNKNOWN. A single identifiable source is S0. For multiple
    sources, every pair must be assessable; the weakest pair controls.
    """
    records = list(records)
    if not records:
        return "UNKNOWN"
    if len(records) == 1:
        return "S0" if _known_id(records[0], "source_id") else "UNKNOWN"

    pair_levels = []
    for left, right in combinations(records, 2):
        level, _basis = classify_source_pair(left, right)
        if level == "UNKNOWN":
            return "UNKNOWN"
        pair_levels.append(level)
    return min(pair_levels, key=_LEVELS.__getitem__)


def evaluate_source_policy(records, minimum_level="S0", minimum_distinct_operators=1):
    """Return whether a source set satisfies an explicit policy threshold."""
    if minimum_level not in _LEVELS:
        return False
    if not isinstance(minimum_distinct_operators, int) or minimum_distinct_operators < 1:
        return False
    records = list(records)
    level = classify_source_set(records)
    if level == "UNKNOWN" or _LEVELS[level] < _LEVELS[minimum_level]:
        return False
    operators = {
        _known_id(record, "operator_id")
        for record in records
        if record.get("operator_identity_verified") is True
    }
    return len(operators) >= minimum_distinct_operators


def assess_source_set(records, evidence_item_id, verification_policy_id,
                      minimum_level, minimum_distinct_operators,
                      assessed_at, verifier_implementation_id):
    """Build the portable assessment object defined by the Receipt schema."""
    records = list(records)
    if minimum_level not in _LEVELS:
        raise ValueError("minimum_level must be S0, S1, S2, or S3")
    if not isinstance(minimum_distinct_operators, int) or isinstance(minimum_distinct_operators, bool) or minimum_distinct_operators < 1:
        raise ValueError("minimum_distinct_operators must be a positive integer")
    if not isinstance(evidence_item_id, str) or not evidence_item_id:
        raise ValueError("evidence_item_id is required")
    if not isinstance(verification_policy_id, str) or not verification_policy_id:
        raise ValueError("verification_policy_id is required")
    if not isinstance(assessed_at, str) or not assessed_at:
        raise ValueError("assessed_at is required")
    if not isinstance(verifier_implementation_id, str) or not verifier_implementation_id:
        raise ValueError("verifier_implementation_id is required")
    record_ids = [_known_id(record, "source_record_id") for record in records]
    if any(record_id is None for record_id in record_ids):
        raise ValueError("each source record must have a stable source_record_id")
    if len(record_ids) != len(set(record_ids)):
        raise ValueError("source_record_id values must be unique")

    pairwise = []
    shared_dependencies = set()
    limitations = []
    if not records:
        limitations.append("no source records available")
    elif len(records) == 1:
        limitations.append("single source observation; no corroboration pair exists")
    for left, right in combinations(records, 2):
        level, basis = classify_source_pair(left, right)
        pairwise.append({
            "source_record_id_a": left["source_record_id"],
            "source_record_id_b": right["source_record_id"],
            "level": level,
            "basis": basis,
        })
        shared_dependencies.update(
            set(left.get("dependency_ids") or []).intersection(
                set(right.get("dependency_ids") or [])
            )
        )
        if level in ("S0", "S1", "S2", "UNKNOWN"):
            limitations.append(basis)

    aggregate = classify_source_set(records)
    operators = {
        _known_id(record, "operator_id")
        for record in records
        if record.get("operator_identity_verified") is True
    }
    return {
        "assessment_version": "0.1",
        "evidence_item_id": evidence_item_id,
        "verification_policy_id": verification_policy_id,
        "source_record_ids": record_ids,
        "aggregate_level": aggregate,
        "pairwise_assessments": pairwise,
        "distinct_verified_operator_count": len(operators),
        "minimum_source_independence_level": minimum_level,
        "minimum_distinct_verified_operator_count": minimum_distinct_operators,
        "thresholds_satisfied": evaluate_source_policy(
            records, minimum_level, minimum_distinct_operators
        ),
        "assessed_at": assessed_at,
        "verifier_implementation_id": verifier_implementation_id,
        "known_shared_dependencies": sorted(shared_dependencies),
        "known_limitations": sorted(set(limitations)),
    }
