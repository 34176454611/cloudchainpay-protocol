import copy
import hashlib
import io
import json
import zipfile
import unittest
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from reference.intent_crypto import create_signature_envelope
from reference.offline_preflight import preflight_receipt_document, preflight_receipt_package
from reference.receipt_archive import preflight_receipt_archive
from reference.profile_resolution import (
    compute_asset_profile_hash,
    compute_chain_profile_hash,
)
from reference.receipt_crypto import create_receipt_issuer_attestation


ROOT = Path(__file__).resolve().parents[1]
VECTOR = json.loads((ROOT / "tests/vectors/payment-intent-crypto-v0.1.json").read_text())


def raw_public_key(private_seed):
    return Ed25519PrivateKey.from_private_bytes(private_seed).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )


class OfflinePreflightTests(unittest.TestCase):
    def setUp(self):
        self.merchant_seed = bytes.fromhex(VECTOR["test_only_private_seed_hex"])
        self.issuer_seed = bytes.fromhex("11" * 32)
        self.chain_profile = {
            "profile_id": "chain.test.ethereum",
            "profile_version": "0.1.0",
            "status": "frozen",
            "network_name": "Synthetic Test Network",
            "chain_ref": "eip155:1",
            "network_identity": {
                "namespace": "eip155", "chain_id": 1,
                "genesis_hash": "0x" + "ab" * 32,
                "genesis_hash_observations": [
                    {"source": "node-a", "source_url": "https://node-a.example/block/0", "observed_hash": "0x" + "ab" * 32},
                    {"source": "node-b", "source_url": "https://node-b.example/block/0", "observed_hash": "0x" + "ab" * 32},
                ],
                "identity_verification": "verified",
            },
            "transaction_format": {
                "display_encoding": "hex", "raw_length_bytes": 32,
                "prefix": "0x", "execution_status_source": "receipt status",
            },
            "address_format": {
                "display_encoding": "hex", "canonical_form": "20 bytes",
                "checksum_rule": "decoded bytes", "raw_length_bytes": 20,
                "network_prefix": None,
            },
            "event_model": {
                "model": "EVM logs", "canonical_collection": "receipt.logs",
                "event_index_semantics": "zero-based receipt log ordinal",
                "failed_execution_event_handling": "reject failed receipts",
            },
            "finality_profile": {
                "mechanism": "synthetic", "acceptance_rule": "test only",
                "reorg_handling": "test only", "status": "reviewed",
            },
            "evidence_requirements": {
                "minimum_evidence_level": "E1",
                "minimum_source_independence_level": "S0",
                "minimum_distinct_verified_operator_count": 1,
                "required_artifacts": ["receipt"],
            },
            "open_items": [],
        }
        self.asset_profile = {
            "profile_id": "asset.test.ethereum",
            "profile_version": "0.1.0",
            "status": "frozen",
            "asset_name": "Synthetic Test Asset",
            "asset_symbol": "TST",
            "chain_ref": "eip155:1",
            "asset_standard": "erc20",
            "asset_identifier": "0x1111111111111111111111111111111111111111",
            "decimals": 6,
            "transfer_event": {
                "event_name": "Transfer",
                "signature": "0x" + "dd" * 32,
                "decoding_rule": "synthetic",
            },
            "transfer_semantics": {
                "fee_on_transfer": "reject",
                "rebasing": "reject",
            },
            "open_items": [],
        }
        self.intent = copy.deepcopy(VECTOR["intent"])
        option = self.intent["payment_options"][0]
        option["chain_profile_ref"]["profile_hash"] = compute_chain_profile_hash(self.chain_profile)
        option["asset_ref"]["profile_hash"] = compute_asset_profile_hash(self.asset_profile)
        self.merchant_signature = create_signature_envelope(
            self.intent, VECTOR["signature_key_id"], self.merchant_seed
        )
        self.raw_file = b"synthetic evidence fixture"
        manifest = {
            "manifest_version": "0.1",
            "hash_algorithm": "SHA-256",
            "entries": [{
                "item_id": "fixture-1",
                "path": "evidence/fixture.bin",
                "byte_length": len(self.raw_file),
                "hash_algorithm": "SHA-256",
                "content_hash": hashlib.sha256(self.raw_file).hexdigest(),
            }],
        }
        self.receipt = {
            "receipt_version": "0.1",
            "protocol_version": "0.1",
            "receipt_id": "synthetic-receipt",
            "receipt_revision": 1,
            "previous_revision_hash": None,
            "payment_id": self.intent["payment_id"],
            "merchant_id": self.intent["merchant_id"],
            "intent": self.intent,
            "intent_hash": self.merchant_signature["intent_hash"],
            "merchant_signature": self.merchant_signature,
            "evidence_manifest": manifest,
            "issued_at": "2026-12-28T00:00:00Z",
        }
        self.receipt.update(create_receipt_issuer_attestation(
            self.receipt, "test-issuer", "issuer-key-1", self.issuer_seed
        ))

    def preflight(self, receipt=None, files=None, history=None):
        return preflight_receipt_package(
            self.receipt if receipt is None else receipt,
            {"evidence/fixture.bin": self.raw_file} if files is None else files,
            raw_public_key(self.merchant_seed),
            raw_public_key(self.issuer_seed),
            [self.chain_profile],
            [self.asset_profile],
            revision_history=history,
        )

    def test_valid_local_package_preflight_remains_indeterminate(self):
        result = self.preflight()
        self.assertEqual(result["final_status"], "INDETERMINATE")
        self.assertEqual(result["predicates"]["intent_structure"], "PASS")
        self.assertEqual(result["predicates"]["merchant_signature"], "PASS")
        self.assertEqual(result["predicates"]["chain_profile"], "PASS")
        self.assertEqual(result["predicates"]["asset_profile"], "PASS")
        self.assertEqual(result["predicates"]["receipt_integrity"], "PASS")
        self.assertEqual(result["predicates"]["evidence_manifest"], "PASS")
        self.assertEqual(result["predicates"]["transfer_execution"], "INDETERMINATE")

    def test_tampered_embedded_evidence_is_rejected(self):
        result = self.preflight(files={"evidence/fixture.bin": b"tampered"})
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["evidence_manifest"], "FAIL")

    def test_duplicate_manifest_item_ids_fail_preflight(self):
        changed = copy.deepcopy(self.receipt)
        duplicate = copy.deepcopy(changed["evidence_manifest"]["entries"][0])
        duplicate["path"] = "evidence/second.bin"
        changed["evidence_manifest"]["entries"].append(duplicate)
        changed.pop("content_hash", None)
        changed.pop("issuer_signature", None)
        changed.update(create_receipt_issuer_attestation(
            changed, "test-issuer", "issuer-key-1", self.issuer_seed
        ))
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["evidence_manifest"], "FAIL")
        self.assertTrue(any(
            item["reason_code"] == "EVIDENCE_MANIFEST_INVALID"
            for item in result["reason_details"]
        ))

    def test_non_mapping_manifest_files_fail_preflight(self):
        result = self.preflight(files=[])
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["evidence_manifest"], "FAIL")

    def test_unavailable_manifest_file_is_indeterminate(self):
        result = self.preflight(files={})
        self.assertEqual(result["final_status"], "INDETERMINATE")
        self.assertEqual(result["predicates"]["evidence_manifest"], "INDETERMINATE")

    def test_intent_schema_rejects_unknown_signed_fields(self):
        changed = copy.deepcopy(self.receipt)
        changed["intent"]["unrecognized_extension"] = "not-defined-in-v0.1"
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["intent_structure"], "FAIL")

    def test_intent_schema_rejects_noncanonical_amount(self):
        changed = copy.deepcopy(self.receipt)
        changed["intent"]["payment_options"][0]["amount_base_units"] = "01"
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["intent_structure"], "FAIL")

    def test_intent_schema_rejects_more_than_sixteen_options(self):
        changed = copy.deepcopy(self.receipt)
        option = changed["intent"]["payment_options"][0]
        changed["intent"]["payment_options"] = []
        for index in range(17):
            item = copy.deepcopy(option)
            item["option_id"] = "option-" + str(index)
            changed["intent"]["payment_options"].append(item)
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["intent_structure"], "FAIL")

    def test_tampered_intent_signature_is_rejected(self):
        changed = copy.deepcopy(self.receipt)
        changed["intent"]["payment_options"][0]["amount_base_units"] = "1250001"
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["intent_hash"], "FAIL")

    def test_raw_receipt_document_uses_strict_parser(self):
        raw = json.dumps(self.receipt, separators=(",", ":")).encode("utf-8")
        result = preflight_receipt_document(
            raw,
            {"evidence/fixture.bin": self.raw_file},
            raw_public_key(self.merchant_seed),
            raw_public_key(self.issuer_seed),
            [self.chain_profile],
            [self.asset_profile],
        )
        self.assertEqual(result["final_status"], "INDETERMINATE")

    def test_raw_receipt_document_rejects_duplicate_json_keys(self):
        with self.assertRaises(ValueError):
            preflight_receipt_document(
                b'{"receipt_version":"0.1","receipt_version":"0.1"}',
                {},
                raw_public_key(self.merchant_seed),
                raw_public_key(self.issuer_seed),
                [],
                [],
            )

    def test_raw_receipt_document_rejects_utf8_bom(self):
        with self.assertRaises(ValueError):
            preflight_receipt_document(
                b"\xef\xbb\xbf{}",
                {},
                raw_public_key(self.merchant_seed),
                raw_public_key(self.issuer_seed),
                [],
                [],
            )

    def test_offline_preflight_never_claims_verified(self):
        result = self.preflight()
        self.assertNotEqual(result["final_status"], "VERIFIED")
        self.assertTrue(any("No live RPC" in item for item in result["limitations"]))


    def test_receipt_schema_rejects_unknown_top_level_fields(self):
        changed = copy.deepcopy(self.receipt)
        changed["unrecognized_field"] = "must not be ignored"
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["receipt_integrity"], "FAIL")
        self.assertTrue(any(
            item["reason_code"] == "RECEIPT_SCHEMA_INVALID"
            for item in result["reason_details"]
        ))

    def test_receipt_schema_rejects_invalid_timestamp(self):
        changed = copy.deepcopy(self.receipt)
        changed["issued_at"] = "not-a-timestamp"
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["receipt_integrity"], "FAIL")


    def test_receipt_schema_rejects_unknown_manifest_fields(self):
        changed = copy.deepcopy(self.receipt)
        changed["evidence_manifest"]["entries"][0]["unrecognized"] = "ambiguous extension"
        result = self.preflight(receipt=changed)
        self.assertEqual(result["final_status"], "REJECTED")
        self.assertEqual(result["predicates"]["receipt_integrity"], "FAIL")
        self.assertTrue(any(
            item["reason_code"] == "RECEIPT_SCHEMA_INVALID"
            for item in result["reason_details"]
        ))


    def test_zip_archive_rejects_unreferenced_files(self):
        output = io.BytesIO()
        raw_receipt = json.dumps(self.receipt, separators=(",", ":")).encode("utf-8")
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("receipt.json", raw_receipt)
            archive.writestr("evidence/fixture.bin", self.raw_file)
            archive.writestr("unreferenced.bin", b"not-in-manifest")
        with self.assertRaises(ValueError):
            preflight_receipt_archive(
                output.getvalue(),
                raw_public_key(self.merchant_seed),
                raw_public_key(self.issuer_seed),
                [self.chain_profile],
                [self.asset_profile],
            )

    def test_zip_receipt_archive_preflight(self):
        output = io.BytesIO()
        raw_receipt = json.dumps(self.receipt, separators=(",", ":")).encode("utf-8")
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("receipt.json", raw_receipt)
            archive.writestr("evidence/fixture.bin", self.raw_file)
        result = preflight_receipt_archive(
            output.getvalue(),
            raw_public_key(self.merchant_seed),
            raw_public_key(self.issuer_seed),
            [self.chain_profile],
            [self.asset_profile],
        )
        self.assertEqual(result["final_status"], "INDETERMINATE")
        self.assertEqual(result["archive"]["file_count"], 2)
        self.assertEqual(result["predicates"]["evidence_manifest"], "PASS")


    def test_zip_archive_rejects_receipt_json_as_manifest_item(self):
        changed = copy.deepcopy(self.receipt)
        changed["evidence_manifest"]["entries"][0]["path"] = "receipt.json"
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("receipt.json", json.dumps(changed).encode("utf-8"))
            archive.writestr("evidence/fixture.bin", self.raw_file)
        with self.assertRaises(ValueError):
            preflight_receipt_archive(
                output.getvalue(),
                raw_public_key(self.merchant_seed),
                raw_public_key(self.issuer_seed),
                [self.chain_profile],
                [self.asset_profile],
            )

    def test_zip_archive_rejects_unmanifested_files(self):
        output = io.BytesIO()
        raw_receipt = json.dumps(self.receipt, separators=(",", ":")).encode("utf-8")
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("receipt.json", raw_receipt)
            archive.writestr("evidence/fixture.bin", self.raw_file)
            archive.writestr("evidence/unreferenced.bin", b"not covered by manifest")
        with self.assertRaises(ValueError):
            preflight_receipt_archive(
                output.getvalue(),
                raw_public_key(self.merchant_seed),
                raw_public_key(self.issuer_seed),
                [self.chain_profile],
                [self.asset_profile],
            )


if __name__ == "__main__":
    unittest.main()
