import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
INTENT_SCHEMA = json.loads((ROOT / "schemas/payment-intent.schema.json").read_text())
RECEIPT_SCHEMA = json.loads((ROOT / "schemas/payment-receipt.schema.json").read_text())
SOURCE_RECORD_SCHEMA = json.loads((ROOT / "schemas/evidence-source-record.schema.json").read_text())
VERIFICATION_REPORT_SCHEMA = json.loads((ROOT / "schemas/verification-report.schema.json").read_text())
MERCHANT_IDENTITY_SCHEMA = json.loads((ROOT / "schemas/merchant-identity-record.schema.json").read_text())
ASSET_DECIMALS_READ_SCHEMA = json.loads((ROOT / "schemas/asset-decimals-read.schema.json").read_text())
RPC_OBSERVATION_SCHEMA = json.loads((ROOT / "schemas/rpc-observation.schema.json").read_text())


class SchemaTests(unittest.TestCase):
    def test_schemas_are_valid_draft_2020_12_schemas(self):
        Draft202012Validator.check_schema(INTENT_SCHEMA)
        Draft202012Validator.check_schema(RECEIPT_SCHEMA)
        Draft202012Validator.check_schema(SOURCE_RECORD_SCHEMA)
        Draft202012Validator.check_schema(VERIFICATION_REPORT_SCHEMA)
        Draft202012Validator.check_schema(MERCHANT_IDENTITY_SCHEMA)
        Draft202012Validator.check_schema(ASSET_DECIMALS_READ_SCHEMA)
        Draft202012Validator.check_schema(RPC_OBSERVATION_SCHEMA)
        self.assertEqual(INTENT_SCHEMA["$schema"],
                         "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(RECEIPT_SCHEMA["$schema"],
                         "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(RPC_OBSERVATION_SCHEMA["$schema"],
                         "https://json-schema.org/draft/2020-12/schema")

    def test_valid_payment_intent_envelope(self):
        sample = {
            "intent": {
                "protocol_version": "0.1",
                "merchant_id": "dns:merchant.example",
                "payment_id": "ccp1_" + "a" * 64,
                "order_reference": "order-123",
                "order_nonce": "01" * 16,
                "payment_nonce": "02" * 16,
                "payment_options": [{
                    "option_id": "evm-usdc",
                    "chain_ref": "candidate:ethereum-mainnet",
                    "chain_profile_ref": {
                        "profile_id": "eip155.ethereum-mainnet",
                        "profile_version": "0.1.0",
                        "profile_hash": "a" * 64
                    },
                    "asset_ref": {
                        "profile_id": "asset.usdc.ethereum",
                        "profile_version": "0.1.0",
                        "profile_hash": "b" * 64,
                        "standard": "erc20",
                        "identifier": "0x" + "1" * 40,
                        "decimals": 6
                    },
                    "recipient": "0x" + "2" * 40,
                    "recipient_commitment": "8c8fa6c38d21f9e54303db87559724edf01b0cdf067735b2a86defadf1d66bfb",
                    "amount_base_units": "1000000",
                    "binding_profile": "address-binding/0.1",
                    "finality_profile": "ethereum-finality/draft"
                }],
                "issued_at": "2026-12-28T00:00:00Z",
                "expires_at": "2026-12-29T00:00:00Z"
            },
            "signature": {
                "signature_version": "0.1",
                "signature_algorithm": "Ed25519",
                "key_id": "merchant-key-1",
                "intent_hash": "b" * 64,
                "signature": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=="
            }
        }
        Draft202012Validator(INTENT_SCHEMA, format_checker=FormatChecker()).validate(sample)
        intent_vector = json.loads((ROOT / "tests/vectors/payment-intent-crypto-v0.1.json").read_text())
        Draft202012Validator(INTENT_SCHEMA, format_checker=FormatChecker()).validate({"intent": intent_vector["intent"], "signature": {"signature_version": "0.1", "signature_algorithm": "Ed25519", "key_id": intent_vector["signature_key_id"], "intent_hash": intent_vector["intent_hash"], "signature": intent_vector["signature_base64"]}})

    def test_payment_intent_schema_caps_alternative_options_at_sixteen(self):
        vector = json.loads(
            (ROOT / "tests/vectors/payment-intent-crypto-v0.1.json").read_text()
        )
        intent = dict(vector["intent"])
        option = intent["payment_options"][0]
        intent["payment_options"] = []
        for index in range(17):
            item = dict(option)
            item["option_id"] = "option-" + str(index)
            intent["payment_options"].append(item)
        envelope = {
            "intent": intent,
            "signature": {
                "signature_version": "0.1",
                "signature_algorithm": "Ed25519",
                "key_id": vector["signature_key_id"],
                "intent_hash": vector["intent_hash"],
                "signature": vector["signature_base64"],
            },
        }
        with self.assertRaises(Exception):
            Draft202012Validator(INTENT_SCHEMA).validate(envelope)

    def test_payment_intent_schema_rejects_noncanonical_chain_reference(self):
        vector = json.loads(
            (ROOT / "tests/vectors/payment-intent-crypto-v0.1.json").read_text()
        )
        intent = dict(vector["intent"])
        intent["payment_options"] = [dict(vector["intent"]["payment_options"][0])]
        intent["payment_options"][0]["chain_ref"] = "eip155:é"
        envelope = {
            "intent": intent,
            "signature": {
                "signature_version": "0.1",
                "signature_algorithm": "Ed25519",
                "key_id": vector["signature_key_id"],
                "intent_hash": vector["intent_hash"],
                "signature": vector["signature_base64"],
            },
        }
        with self.assertRaises(Exception):
            Draft202012Validator(INTENT_SCHEMA).validate(envelope)

    def test_rejects_malformed_nonce(self):
        sample = {
            "intent": {
                "protocol_version": "0.1",
                "merchant_id": "dns:merchant.example",
                "payment_id": "ccp1_" + "a" * 64,
                "order_reference": "order-123",
                "order_nonce": "abcd",
                "payment_nonce": "02" * 16,
                "payment_options": [],
                "issued_at": "2026-12-28T00:00:00Z",
                "expires_at": "2026-12-29T00:00:00Z"
            },
            "signature": {
                "signature_version": "0.1",
                "signature_algorithm": "Ed25519",
                "key_id": "merchant-key-1",
                "intent_hash": "b" * 64,
                "signature": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=="
            }
        }
        with self.assertRaises(Exception):
            Draft202012Validator(INTENT_SCHEMA, format_checker=FormatChecker()).validate(sample)

    def test_valid_evidence_source_record(self):
        sample = {
            "source_record_version": "0.1",
            "source_record_id": "source-record-a",
            "source_id": "rpc-endpoint-a",
            "operator_id": "operator-a",
            "operator_identity_verified": True,
            "source_type": "RPC_PROVIDER",
            "acquisition_method": "eth_getTransactionReceipt",
            "direct_node_operation": True,
            "observation_time": "2026-12-28T00:00:00Z",
            "evidence_item_id": "tx-receipt-1",
            "evidence_assurance_level": "E1",
            "source_independence_level": "S2",
            "dependency_ids": ["backend-cluster:a"]
        }
        Draft202012Validator(SOURCE_RECORD_SCHEMA, format_checker=FormatChecker()).validate(sample)

    def test_evidence_source_schema_rejects_unsubstantiated_operator_or_s3(self):
        sample = {
            "source_record_version": "0.1",
            "source_record_id": "source-record-invalid",
            "source_id": "rpc-endpoint-a",
            "operator_identity_verified": True,
            "source_type": "RPC_PROVIDER",
            "acquisition_method": "eth_getTransactionReceipt",
            "observation_time": "2026-12-28T00:00:00Z",
            "evidence_item_id": "tx-receipt-1",
            "evidence_assurance_level": "E1",
            "source_independence_level": "S3",
            "direct_node_operation": True,
            "independent_infrastructure": True,
            "dependency_review_complete": True
        }
        with self.assertRaises(Exception):
            Draft202012Validator(SOURCE_RECORD_SCHEMA, format_checker=FormatChecker()).validate(sample)

    def test_valid_minimal_receipt_structure(self):
        sample = {
            "receipt_version": "0.1",
            "protocol_version": "0.1",
            "receipt_id": "receipt-1",
            "receipt_revision": 1,
            "payment_id": "ccp1_" + "a" * 64,
            "merchant_id": "dns:merchant.example",
            "intent_hash": "b" * 64,
            "content_hash": {"algorithm": "SHA-256", "value": "c" * 64},
            "issuer_signature": {
                "issuer_id": "issuer-1",
                "key_id": "issuer-key-1",
                "algorithm": "Ed25519",
                "signature": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=="
            },
            "evidence_manifest": {
                "manifest_version": "0.1",
                "hash_algorithm": "SHA-256",
                "entries": []
            },
            "source_independence_assessments": [{
                "assessment_version": "0.1",
                "evidence_item_id": "tx-receipt-1",
                "verification_policy_id": "policy-v0.1",
                "source_record_ids": ["source-a", "source-b"],
                "aggregate_level": "S2",
                "pairwise_assessments": [{
                    "source_record_id_a": "source-a",
                    "source_record_id_b": "source-b",
                    "level": "S2",
                    "basis": "distinct verified operators; independent infrastructure not fully documented"
                }],
                "distinct_verified_operator_count": 2,
                "minimum_source_independence_level": "S2",
                "minimum_distinct_verified_operator_count": 2,
                "thresholds_satisfied": True,
                "assessed_at": "2026-12-28T00:00:00Z",
                "verifier_implementation_id": "reference-test/0.1",
                "known_shared_dependencies": [],
                "known_limitations": ["shared upstream infrastructure not fully ruled out"]
            }],
            "issued_at": "2026-12-28T00:00:00Z"
        }
        Draft202012Validator(RECEIPT_SCHEMA, format_checker=FormatChecker()).validate(sample)
        receipt_vector = json.loads((ROOT / "tests/vectors/receipt-crypto-v0.1.json").read_text())
        Draft202012Validator(RECEIPT_SCHEMA, format_checker=FormatChecker()).validate(receipt_vector["receipt"])
        invalid = dict(sample)
        invalid["issuer_signature"] = dict(sample["issuer_signature"])
        invalid["issuer_signature"]["signature"] = "AQID"
        with self.assertRaises(Exception):
            Draft202012Validator(RECEIPT_SCHEMA, format_checker=FormatChecker()).validate(invalid)


if __name__ == "__main__":
    unittest.main()
