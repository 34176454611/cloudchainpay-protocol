import unittest

from reference.source_independence import (
    classify_source_pair,
    classify_source_set,
    evaluate_source_policy,
    assess_source_set,
)


def source(source_id, operator_id, **kwargs):
    record = {
        "source_record_id": "record-" + source_id,
        "source_id": source_id,
        "operator_id": operator_id,
        "operator_identity_verified": operator_id is not None,
        "direct_node_operation": True,
        "dependency_ids": [],
    }
    record.update(kwargs)
    return record


class SourceIndependenceTests(unittest.TestCase):
    def test_same_source_is_s0(self):
        a = source("endpoint-a", "operator-a")
        b = source("endpoint-a", "operator-a")
        self.assertEqual(classify_source_pair(a, b)[0], "S0")

    def test_shared_upstream_is_s0_even_for_different_brands(self):
        a = source("brand-a", "operator-a", dependency_ids=["upstream:vendor-x"])
        b = source("brand-b", "operator-b", dependency_ids=["upstream:vendor-x"])
        self.assertEqual(classify_source_pair(a, b)[0], "S0")

    def test_same_operator_different_endpoints_is_s1(self):
        a = source("endpoint-a", "operator-a")
        b = source("endpoint-b", "operator-a")
        self.assertEqual(classify_source_pair(a, b)[0], "S1")

    def test_distinct_direct_node_operators_without_infra_proof_is_s2(self):
        a = source("endpoint-a", "operator-a")
        b = source("endpoint-b", "operator-b")
        self.assertEqual(classify_source_pair(a, b)[0], "S2")

    def test_documented_distinct_infrastructure_is_s3(self):
        a = source("endpoint-a", "operator-a", infrastructure_owner_id="infra-a",
                   independent_infrastructure=True, independence_evidence_ref="evidence:a",
                   dependency_review_complete=True)
        b = source("endpoint-b", "operator-b", infrastructure_owner_id="infra-b",
                   independent_infrastructure=True, independence_evidence_ref="evidence:b",
                   dependency_review_complete=True)
        self.assertEqual(classify_source_pair(a, b)[0], "S3")

    def test_s3_requires_completed_dependency_review(self):
        a = source("endpoint-a", "operator-a", infrastructure_owner_id="infra-a",
                   independent_infrastructure=True, independence_evidence_ref="evidence:a")
        b = source("endpoint-b", "operator-b", infrastructure_owner_id="infra-b",
                   independent_infrastructure=True, independence_evidence_ref="evidence:b")
        self.assertEqual(classify_source_pair(a, b)[0], "S2")

    def test_missing_operator_identity_is_unknown(self):
        a = source("endpoint-a", None)
        b = source("endpoint-b", "operator-b")
        self.assertEqual(classify_source_pair(a, b)[0], "UNKNOWN")
        self.assertEqual(classify_source_set([a, b]), "UNKNOWN")

    def test_source_set_uses_weakest_pair(self):
        a = source("endpoint-a", "operator-a")
        b = source("endpoint-b", "operator-b")
        c = source("endpoint-c", "operator-a")
        self.assertEqual(classify_source_set([a, b, c]), "S1")

    def test_empty_and_single_source_sets(self):
        self.assertEqual(classify_source_set([]), "UNKNOWN")
        self.assertEqual(classify_source_set([source("one", "operator-one")]), "S0")

    def test_portable_assessment_snapshot_contains_pairwise_and_policy_data(self):
        a = source("endpoint-a", "operator-a")
        b = source("endpoint-b", "operator-b")
        assessment = assess_source_set(
            [a, b], "tx-receipt-1", "policy-v0.1", "S2", 2,
            "2026-12-28T00:00:00Z", "reference-verifier/0.1"
        )
        self.assertEqual(assessment["aggregate_level"], "S2")
        self.assertEqual(assessment["distinct_verified_operator_count"], 2)
        self.assertTrue(assessment["thresholds_satisfied"])
        self.assertEqual(len(assessment["pairwise_assessments"]), 1)
        self.assertEqual(assessment["source_record_ids"], ["record-endpoint-a", "record-endpoint-b"])

    def test_policy_requires_both_level_and_operator_count(self):
        a = source("endpoint-a", "operator-a")
        b = source("endpoint-b", "operator-b")
        self.assertTrue(evaluate_source_policy([a, b], "S2", 2))
        self.assertFalse(evaluate_source_policy([a, b], "S3", 2))
        self.assertFalse(evaluate_source_policy([a, a], "S1", 2))
        self.assertFalse(evaluate_source_policy([a, b], "S2", 3))


if __name__ == "__main__":
    unittest.main()
