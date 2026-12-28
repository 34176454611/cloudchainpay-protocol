import unittest

from reference.verification_report import (
    REQUIRED_PREDICATES,
    build_predicate_snapshot,
    derive_final_status,
)


class VerificationReportTests(unittest.TestCase):
    def setUp(self):
        self.passing = {key: "PASS" for key in REQUIRED_PREDICATES}

    def test_all_mandatory_predicates_pass_is_verified(self):
        self.assertEqual(derive_final_status(self.passing), "VERIFIED")

    def test_missing_predicate_is_indeterminate(self):
        changed = dict(self.passing)
        changed.pop("merchant_identity")
        self.assertEqual(derive_final_status(changed), "INDETERMINATE")

    def test_status_precedence(self):
        cases = [
            ("FAIL", "REJECTED"),
            ("CONFLICT", "CONFLICT"),
            ("AMBIGUOUS", "AMBIGUOUS"),
            ("UNSUPPORTED", "UNSUPPORTED"),
            ("PENDING", "PENDING"),
            ("INDETERMINATE", "INDETERMINATE"),
        ]
        for state, expected in cases:
            changed = dict(self.passing)
            changed["finality"] = state
            with self.subTest(state=state):
                self.assertEqual(derive_final_status(changed), expected)

    def test_rejection_precedes_other_unresolved_states(self):
        changed = dict(self.passing)
        changed["payment_id"] = "FAIL"
        changed["finality"] = "PENDING"
        changed["transfer_event"] = "CONFLICT"
        self.assertEqual(derive_final_status(changed), "REJECTED")

    def test_conflict_precedes_ambiguity(self):
        changed = dict(self.passing)
        changed["payment_id"] = "AMBIGUOUS"
        changed["finality"] = "CONFLICT"
        self.assertEqual(derive_final_status(changed), "CONFLICT")

    def test_duplicate_predicate_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            build_predicate_snapshot([
                {"predicate_id": "intent_hash", "status": "PASS"},
                {"predicate_id": "intent_hash", "status": "PASS"},
            ])

    def test_snapshot_sorts_and_deduplicates_references(self):
        result = build_predicate_snapshot([{
            "predicate_id": "transfer_event",
            "status": "PASS",
            "evidence_item_ids": ["b", "a", "a"],
            "reason_codes": ["Z_REASON", "A_REASON", "Z_REASON"],
        }])
        self.assertEqual(result[0]["evidence_item_ids"], ["a", "b"])
        self.assertEqual(result[0]["reason_codes"], ["A_REASON", "Z_REASON"])

    def test_snapshot_preserves_details(self):
        result = build_predicate_snapshot([{
            "predicate_id": "transfer_event",
            "status": "INDETERMINATE",
            "details": "receipt block hash has not been corroborated",
        }])
        self.assertEqual(
            result[0]["details"],
            "receipt block hash has not been corroborated",
        )

    def test_snapshot_rejects_unknown_fields(self):
        with self.assertRaises(ValueError):
            build_predicate_snapshot([{
                "predicate_id": "transfer_event",
                "status": "PASS",
                "unrecognized": "must not be silently discarded",
            }])

    def test_snapshot_rejects_noncanonical_reason_codes(self):
        with self.assertRaises(ValueError):
            build_predicate_snapshot([{
                "predicate_id": "transfer_event",
                "status": "FAIL",
                "reason_codes": ["lowercase_reason"],
            }])

    def test_snapshot_rejects_null_details(self):
        with self.assertRaises(ValueError):
            build_predicate_snapshot([{
                "predicate_id": "transfer_event",
                "status": "PASS",
                "details": None,
            }])

    def test_derive_final_status_rejects_non_string_state(self):
        changed = dict(self.passing)
        changed["finality"] = []
        with self.assertRaises(ValueError):
            derive_final_status(changed)

    def test_snapshot_rejects_overlong_details(self):
        with self.assertRaises(ValueError):
            build_predicate_snapshot([{
                "predicate_id": "transfer_event",
                "status": "FAIL",
                "details": "x" * 2049,
            }])

    def test_snapshot_rejects_malformed_reference_arrays(self):
        with self.assertRaises(ValueError):
            build_predicate_snapshot([{
                "predicate_id": "transfer_event",
                "status": "PASS",
                "evidence_item_ids": "not-an-array",
            }])


if __name__ == "__main__":
    unittest.main()
