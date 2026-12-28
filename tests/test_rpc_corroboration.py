import unittest

from reference.rpc_corroboration import (
    CorroborationError,
    compare_provider_evidence,
)


def payload(amount=123):
    return {
        "chain_ref": "eip155:1",
        "transaction_id": "0x" + "11" * 32,
        "block_ref": "0x" + "22" * 32,
        "candidates": [{
            "event_index": 0,
            "recipient": "0x" + "33" * 20,
            "amount": amount,
        }],
    }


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


class RpcCorroborationTests(unittest.TestCase):
    def observations(self, second_payload=None):
        return [
            {"source_id": "node-a", "endpoint_origin": "https://a.example", "payload": payload()},
            {"source_id": "node-b", "endpoint_origin": "https://b.example",
             "payload": second_payload if second_payload is not None else payload()},
        ]

    def records(self):
        return [source("node-a", "operator-a"), source("node-b", "operator-b")]

    def compare(self, observations=None, records=None, **kwargs):
        return compare_provider_evidence(
            observations if observations is not None else self.observations(),
            records if records is not None else self.records(),
            "tx-evidence-1", "policy-v0.1", **kwargs
        )

    def test_matching_snapshots_are_compared_but_remain_e1(self):
        result = self.compare()
        self.assertEqual(result["status"], "MATCHED")
        self.assertEqual(result["source_independence_level"], "S2")
        self.assertEqual(result["evidence_assurance_level"], "E1")
        self.assertFalse(result["evidence_assurance_upgrade"])
        self.assertFalse(result["promotion_eligible"])
        self.assertFalse(result["finality_satisfied"])

    def test_conflicting_snapshot_is_not_majority_resolved(self):
        result = self.compare(self.observations(payload(amount=124)))
        self.assertEqual(result["status"], "CONFLICT")
        self.assertFalse(result["promotion_eligible"])

    def test_same_operator_is_s1_not_s2(self):
        records = [source("node-a", "operator-a"), source("node-b", "operator-a")]
        result = self.compare(records=records)
        self.assertEqual(result["source_independence_level"], "S1")
        self.assertFalse(result["source_independence_assessment"]["thresholds_satisfied"])

    def test_unverified_operator_identity_remains_unknown(self):
        records = [source("node-a", None), source("node-b", "operator-b")]
        result = self.compare(records=records)
        self.assertEqual(result["source_independence_level"], "UNKNOWN")

    def test_same_origin_rejected_even_with_different_source_ids(self):
        observations = self.observations()
        observations[1]["endpoint_origin"] = observations[0]["endpoint_origin"]
        with self.assertRaises(CorroborationError):
            self.compare(observations)

    def test_duplicate_source_id_rejected(self):
        observations = self.observations()
        observations[1]["source_id"] = observations[0]["source_id"]
        with self.assertRaises(CorroborationError):
            self.compare(observations)

    def test_source_record_must_bind_to_observation(self):
        records = self.records()
        records[1]["source_id"] = "unrelated"
        with self.assertRaises(CorroborationError):
            self.compare(records=records)

    def test_float_amount_rejected(self):
        observations = self.observations()
        observations[0]["payload"]["candidates"][0]["amount"] = 1.25
        with self.assertRaises(CorroborationError):
            self.compare(observations)

    def test_missing_payload_fields_rejected(self):
        observations = self.observations()
        del observations[0]["payload"]["block_ref"]
        with self.assertRaises(CorroborationError):
            self.compare(observations)

    def test_payload_field_order_does_not_change_commitment(self):
        left = payload()
        right = {"candidates": left["candidates"], "block_ref": left["block_ref"],
                 "transaction_id": left["transaction_id"], "chain_ref": left["chain_ref"]}
        observations = self.observations(right)
        result = self.compare(observations)
        self.assertEqual(result["status"], "MATCHED")


if __name__ == "__main__":
    unittest.main()
