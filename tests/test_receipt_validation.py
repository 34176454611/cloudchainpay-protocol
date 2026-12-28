import hashlib
import unittest

from reference.receipt_validation import (
    validate_evidence_manifest,
    validate_receipt_revision_chain,
    verify_manifest_files,
)


class ReceiptValidationTests(unittest.TestCase):
    def setUp(self):
        self.raw = b"portable evidence"
        self.manifest = {
            "manifest_version": "0.1",
            "hash_algorithm": "SHA-256",
            "entries": [{
                "item_id": "tx-receipt",
                "path": "settlement/receipt.json",
                "byte_length": len(self.raw),
                "hash_algorithm": "SHA-256",
                "content_hash": hashlib.sha256(self.raw).hexdigest(),
            }],
        }

    def test_manifest_file_integrity(self):
        self.assertTrue(validate_evidence_manifest(self.manifest))
        result = verify_manifest_files(
            self.manifest, {"settlement/receipt.json": self.raw}
        )
        self.assertEqual(result[0]["status"], "VERIFIED")

    def test_missing_and_tampered_files_are_not_verified(self):
        missing = verify_manifest_files(self.manifest, {})
        self.assertEqual(missing[0]["status"], "MISSING")
        tampered = verify_manifest_files(
            self.manifest, {"settlement/receipt.json": b"changed"}
        )
        self.assertEqual(tampered[0]["status"], "INTEGRITY_MISMATCH")

    def test_external_reference_is_explicitly_unavailable(self):
        manifest = {
            "manifest_version": "0.1",
            "hash_algorithm": "SHA-256",
            "entries": [{
                "item_id": "external-rpc",
                "path": "external/rpc-response.json",
                "byte_length": 10,
                "hash_algorithm": "SHA-256",
                "content_hash": "a" * 64,
                "external_reference": True,
            }],
        }
        result = verify_manifest_files(manifest, {})
        self.assertEqual(result[0]["status"], "EXTERNAL_UNAVAILABLE")

    def test_path_traversal_is_rejected(self):
        manifest = dict(self.manifest)
        manifest["entries"] = [dict(self.manifest["entries"][0], path="../secret")]
        with self.assertRaises(ValueError):
            validate_evidence_manifest(manifest)

    def test_duplicate_paths_are_rejected(self):
        entry = dict(self.manifest["entries"][0], item_id="another")
        manifest = dict(self.manifest, entries=self.manifest["entries"] + [entry])
        with self.assertRaises(ValueError):
            validate_evidence_manifest(manifest)

    def test_revision_chain_links_content_hashes(self):
        revisions = [
            {
                "receipt_id": "receipt-1", "payment_id": "ccp1_" + "1" * 64,
                "receipt_revision": 1, "previous_revision_hash": None,
                "content_hash": {"algorithm": "SHA-256", "value": "a" * 64},
            },
            {
                "receipt_id": "receipt-1", "payment_id": "ccp1_" + "1" * 64,
                "receipt_revision": 2, "previous_revision_hash": "a" * 64,
                "content_hash": {"algorithm": "SHA-256", "value": "b" * 64},
            },
        ]
        self.assertTrue(validate_receipt_revision_chain(revisions))
        revisions[1]["previous_revision_hash"] = "c" * 64
        with self.assertRaises(ValueError):
            validate_receipt_revision_chain(revisions)

    def test_revision_sequence_must_be_contiguous(self):
        receipt = {
            "receipt_id": "receipt-1", "payment_id": "ccp1_" + "1" * 64,
            "receipt_revision": 2, "previous_revision_hash": None,
            "content_hash": {"algorithm": "SHA-256", "value": "a" * 64},
        }
        with self.assertRaises(ValueError):
            validate_receipt_revision_chain([receipt])

    def test_boolean_revision_number_is_rejected(self):
        receipt = {
            "receipt_id": "receipt-1", "payment_id": "ccp1_" + "1" * 64,
            "receipt_revision": True, "previous_revision_hash": None,
            "content_hash": {"algorithm": "SHA-256", "value": "a" * 64},
        }
        with self.assertRaises(ValueError):
            validate_receipt_revision_chain([receipt])

    def test_first_revision_requires_null_previous_hash(self):
        receipt = {
            "receipt_id": "receipt-1", "payment_id": "ccp1_" + "1" * 64,
            "receipt_revision": 1, "previous_revision_hash": "",
            "content_hash": {"algorithm": "SHA-256", "value": "a" * 64},
        }
        with self.assertRaises(ValueError):
            validate_receipt_revision_chain([receipt])


if __name__ == "__main__":
    unittest.main()
