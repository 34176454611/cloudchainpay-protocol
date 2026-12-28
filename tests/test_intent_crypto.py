import copy
import json
import unittest
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from reference.payment_id import derive_payment_id
from reference.intent_crypto import (
    canonicalize_intent,
    compute_intent_hash,
    create_signature_envelope,
    intent_hash_hex,
    parse_json_document,
    signature_message,
    verify_signature_envelope,
)


ROOT = Path(__file__).resolve().parents[1]
VECTOR = json.loads((ROOT / "tests/vectors/payment-intent-crypto-v0.1.json").read_text())


class IntentCryptoTests(unittest.TestCase):
    def test_jcs_known_vector(self):
        intent = VECTOR["intent"]
        canonical = canonicalize_intent(intent)
        self.assertEqual(canonical.decode("utf-8"), VECTOR["canonical_intent_utf8"])
        self.assertEqual(compute_intent_hash(intent).hex(), VECTOR["intent_hash"])

    def test_signature_message_and_ed25519_known_vector(self):
        intent = VECTOR["intent"]
        key_id = VECTOR["signature_key_id"]
        message = signature_message(VECTOR["intent_hash"], key_id)
        self.assertEqual(message.hex(), VECTOR["signature_input_hex"])
        private_seed = bytes.fromhex(VECTOR["test_only_private_seed_hex"])
        private_key = Ed25519PrivateKey.from_private_bytes(private_seed)
        public_key = private_key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        )
        self.assertEqual(public_key.hex(), VECTOR["public_key_hex"])
        envelope = create_signature_envelope(intent, key_id, private_seed)
        self.assertEqual(envelope["signature"], VECTOR["signature_base64"])
        self.assertTrue(verify_signature_envelope(intent, envelope, public_key))

    def test_tampered_intent_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["amount_base_units"] = "1250001"
        envelope = {
            "signature_version": "0.1",
            "signature_algorithm": "Ed25519",
            "key_id": VECTOR["signature_key_id"],
            "intent_hash": VECTOR["intent_hash"],
            "signature": VECTOR["signature_base64"],
        }
        with self.assertRaises(ValueError):
            verify_signature_envelope(
                changed, envelope, bytes.fromhex(VECTOR["public_key_hex"])
            )

    def test_wrong_signature_returns_false(self):
        envelope = {
            "signature_version": "0.1",
            "signature_algorithm": "Ed25519",
            "key_id": VECTOR["signature_key_id"],
            "intent_hash": VECTOR["intent_hash"],
            "signature": "A" * 86 + "==",
        }
        self.assertFalse(verify_signature_envelope(
            VECTOR["intent"], envelope, bytes.fromhex(VECTOR["public_key_hex"])
        ))

    def test_utf8_bom_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_json_document(b"\xef\xbb\xbf{}")

    def test_unpaired_surrogate_is_rejected_before_canonicalization(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["order_reference"] = "\ud800"
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(ValueError):
            parse_json_document(b'{"intent":{"x":"a","x":"b"}}')

    def test_floating_point_values_are_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["unexpected_number"] = 1.25
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_non_nfc_order_reference_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["order_reference"] = "café"  # e + COMBINING ACUTE ACCENT
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_recipient_commitment_mismatch_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["recipient_commitment"] = "0" * 64
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_payment_intent_rejects_more_than_sixteen_options(self):
        changed = copy.deepcopy(VECTOR["intent"])
        template = changed["payment_options"][0]
        changed["payment_options"] = []
        for index in range(17):
            option = copy.deepcopy(template)
            option["option_id"] = "option-" + str(index)
            changed["payment_options"].append(option)
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_payment_option_amount_must_be_positive_canonical_integer_string(self):
        for amount in ("0", "00", "01", "1.0", "-1", ""):
            changed = copy.deepcopy(VECTOR["intent"])
            changed["payment_options"][0]["amount_base_units"] = amount
            with self.subTest(amount=amount):
                with self.assertRaises(ValueError):
                    canonicalize_intent(changed)

    def test_unknown_intent_and_option_fields_are_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["unrecognized"] = "extension"
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["unrecognized"] = "extension"
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_chain_reference_must_be_canonical_ascii(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["chain_ref"] = "eip155:é"
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_noncanonical_merchant_id_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["merchant_id"] = "dns:merchant"
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_asset_profile_reference_is_signed_and_versioned(self):
        asset_ref = VECTOR["intent"]["payment_options"][0]["asset_ref"]
        self.assertEqual(asset_ref["profile_id"], "asset.test.ethereum")
        self.assertEqual(asset_ref["profile_version"], "0.1.0")
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["asset_ref"]["profile_version"] = "0.1.1"
        self.assertNotEqual(compute_intent_hash(changed), compute_intent_hash(VECTOR["intent"]))

    def test_chain_profile_reference_is_signed_and_versioned(self):
        chain_ref = VECTOR["intent"]["payment_options"][0]["chain_profile_ref"]
        self.assertEqual(chain_ref["profile_id"], "chain.test.ethereum")
        self.assertEqual(chain_ref["profile_version"], "0.1.0")
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["chain_profile_ref"]["profile_version"] = "0.1.1"
        self.assertNotEqual(compute_intent_hash(changed), compute_intent_hash(VECTOR["intent"]))

    def test_malformed_chain_profile_reference_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["chain_profile_ref"]["profile_version"] = "latest"
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_malformed_profile_content_hash_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["asset_ref"]["profile_hash"] = "A" * 64
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_malformed_asset_profile_reference_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_options"][0]["asset_ref"]["profile_version"] = "latest"
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_replaces_payment_id_cannot_reference_itself(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["replaces_payment_id"] = changed["payment_id"]
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)

    def test_payment_id_mismatch_is_rejected(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["payment_id"] = "ccp1_" + "0" * 64
        with self.assertRaises(ValueError):
            canonicalize_intent(changed)


    def test_canonical_dns_merchant_id_is_accepted(self):
        changed = copy.deepcopy(VECTOR["intent"])
        changed["merchant_id"] = "dns:shop.example"
        changed["payment_id"] = derive_payment_id(
            changed["merchant_id"],
            changed["order_reference"],
            bytes.fromhex(changed["order_nonce"]),
        )
        self.assertTrue(canonicalize_intent(changed))

    def test_noncanonical_dns_merchant_ids_are_rejected(self):
        for merchant_id in (
            "dns:Merchant.example",
            "dns:-merchant.example",
            "dns:merchant-.example",
            "dns:merchant..example",
            "dns:merchant.example.",
            "dns:merchant",
            "dns:merchant.example/path",
        ):
            changed = copy.deepcopy(VECTOR["intent"])
            changed["merchant_id"] = merchant_id
            with self.subTest(merchant_id=merchant_id):
                with self.assertRaises(ValueError):
                    canonicalize_intent(changed)


if __name__ == "__main__":
    unittest.main()
