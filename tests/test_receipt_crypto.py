import copy
import json
import unittest
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from reference.receipt_crypto import (
    canonicalize_receipt_content,
    compute_receipt_content_hash,
    create_receipt_issuer_attestation,
    parse_json_document,
    receipt_issuer_signature_message,
    verify_receipt_issuer_attestation,
)


ROOT = Path(__file__).resolve().parents[1]
VECTOR = json.loads((ROOT / "tests/vectors/receipt-crypto-v0.1.json").read_text())


class ReceiptCryptoTests(unittest.TestCase):
    def test_receipt_jcs_and_content_hash_vector(self):
        receipt = VECTOR["receipt"]
        self.assertEqual(
            canonicalize_receipt_content(receipt).decode("utf-8"),
            VECTOR["canonical_receipt_content_utf8"],
        )
        self.assertEqual(
            compute_receipt_content_hash(receipt).hex(),
            VECTOR["content_hash"],
        )

    def test_issuer_signature_message_and_ed25519_vector(self):
        message = receipt_issuer_signature_message(
            VECTOR["content_hash"], VECTOR["issuer_id"], VECTOR["key_id"]
        )
        self.assertEqual(message.hex(), VECTOR["signature_input_hex"])
        seed = bytes.fromhex(VECTOR["test_only_private_seed_hex"])
        private_key = Ed25519PrivateKey.from_private_bytes(seed)
        public_key = private_key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        )
        self.assertEqual(public_key.hex(), VECTOR["public_key_hex"])
        attestation = create_receipt_issuer_attestation(
            VECTOR["receipt"], VECTOR["issuer_id"], VECTOR["key_id"], seed
        )
        self.assertEqual(attestation["issuer_signature"]["signature"], VECTOR["signature_base64"])
        complete = copy.deepcopy(VECTOR["receipt"])
        complete.update(attestation)
        self.assertTrue(verify_receipt_issuer_attestation(complete, public_key))

    def test_content_hash_excludes_hash_and_issuer_signature_fields(self):
        receipt = copy.deepcopy(VECTOR["receipt"])
        original = compute_receipt_content_hash(receipt)
        receipt["content_hash"]["value"] = "0" * 64
        receipt["issuer_signature"]["signature"] = "changed"
        self.assertEqual(compute_receipt_content_hash(receipt), original)

    def test_issuer_and_key_identifiers_are_signature_bound(self):
        receipt = copy.deepcopy(VECTOR["receipt"])
        receipt["issuer_signature"]["issuer_id"] = "other-issuer"
        self.assertFalse(verify_receipt_issuer_attestation(
            receipt, bytes.fromhex(VECTOR["public_key_hex"])
        ))

    def test_tampered_manifest_is_rejected(self):
        receipt = copy.deepcopy(VECTOR["receipt"])
        receipt["evidence_manifest"]["entries"][0]["path"] = "evidence/changed.json"
        with self.assertRaises(ValueError):
            verify_receipt_issuer_attestation(
                receipt, bytes.fromhex(VECTOR["public_key_hex"])
            )

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(ValueError):
            parse_json_document(b'{"receipt_id":"a","receipt_id":"b"}')

    def test_floating_point_values_are_rejected(self):
        receipt = copy.deepcopy(VECTOR["receipt"])
        receipt["unexpected"] = 0.5
        with self.assertRaises(ValueError):
            canonicalize_receipt_content(receipt)


if __name__ == "__main__":
    unittest.main()
