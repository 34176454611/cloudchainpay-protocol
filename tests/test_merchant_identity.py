import base64
import copy
import unittest
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parents[1]
IDENTITY_SCHEMA = json.loads((ROOT / "schemas/merchant-identity-record.schema.json").read_text())


from reference.merchant_identity import (
    compute_identity_record_hash,
    derive_merchant_id_hash,
    identity_signature_message,
    merchant_id_hash_hex,
    validate_identity_record,
    validate_identity_record_chain,
    validate_registry_identity_event,
)


ANCHOR_SEED = bytes.fromhex("31" * 32)
SIGNING_SEED_1 = bytes.fromhex("41" * 32)
SIGNING_SEED_2 = bytes.fromhex("42" * 32)


def pub_hex(seed):
    return Ed25519PrivateKey.from_private_bytes(seed).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    ).hex()


def signed_record(version, previous_hash, authority, epoch, authority_status,
                  keys, challenge_id, challenge_value, observed, expires, issued):
    anchor_key = Ed25519PrivateKey.from_private_bytes(ANCHOR_SEED)
    record = {
        "record_version": "0.1",
        "merchant_id": "dns:merchant.example",
        "identity_version": version,
        "previous_record_hash": previous_hash,
        "identity_anchor": {
            "algorithm": "Ed25519",
            "key_id": "identity-anchor-1",
            "public_key": pub_hex(ANCHOR_SEED),
        },
        "registry_authority": {
            "chain_ref": "eip155:1",
            "registry_namespace_id": "aa" * 32,
            "registry_address": "0x" + "bb" * 20,
            "authority_address": authority,
            "authority_epoch": epoch,
            "authority_status": authority_status,
        },
        "domain_binding": {
            "challenge_id": challenge_id,
            "challenge_value": challenge_value,
            "methods": ["https", "dns_txt"],
            "observed_at": observed,
            "expires_at": expires,
            "evidence_item_ids": ["https-" + challenge_id, "dns-" + challenge_id],
        },
        "merchant_signing_keys": copy.deepcopy(keys),
        "issued_at": issued,
    }
    digest = compute_identity_record_hash(record)
    signature = anchor_key.sign(identity_signature_message(digest, "identity-anchor-1"))
    record["signature"] = {
        "algorithm": "Ed25519",
        "key_id": "identity-anchor-1",
        "signature": base64.b64encode(signature).decode("ascii"),
    }
    return record


class MerchantIdentityTests(unittest.TestCase):
    def setUp(self):
        self.key1 = {
            "key_id": "merchant-key-1",
            "algorithm": "Ed25519",
            "public_key": pub_hex(SIGNING_SEED_1),
            "status": "ACTIVE",
            "valid_from": "2026-12-01T00:00:00Z",
        }
        self.record1 = signed_record(
            1, None, "0x" + "11" * 20, 1, "ACTIVE", [self.key1],
            "challenge-1", "01" * 32,
            "2026-12-28T00:00:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:05:00Z",
        )

    def test_cp_mid_1_canonical_hash_vector(self):
        self.assertEqual(
            merchant_id_hash_hex("dns:merchant.example"),
            "29cb86df73e010879418e07cce0071da9bcb17d25b9d33e3f8e8327fd5dc3184",
        )
        self.assertEqual(len(derive_merchant_id_hash("dns:merchant.example")), 32)

    def test_noncanonical_merchant_ids_are_rejected(self):
        for value in ["dns:Merchant.example", "dns:merchant.example.", "https://merchant.example", "dns:localhost"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    derive_merchant_id_hash(value)

    def test_single_signed_identity_record_validates(self):
        Draft202012Validator(IDENTITY_SCHEMA).validate(self.record1)
        result = validate_identity_record(self.record1)
        self.assertEqual(result["merchant_id"], "dns:merchant.example")
        self.assertEqual(result["identity_version"], 1)
        self.assertEqual(result["domain_binding_status"], "EVIDENCE_REFERENCES_RECORDED_NOT_INDEPENDENTLY_VERIFIED")

    def test_active_signing_key_rejects_revocation_metadata(self):
        changed = copy.deepcopy(self.record1)
        changed["merchant_signing_keys"][0]["reason_code"] = "KEY_ROTATED"
        digest = compute_identity_record_hash(changed)
        signature = Ed25519PrivateKey.from_private_bytes(ANCHOR_SEED).sign(
            identity_signature_message(digest, "identity-anchor-1")
        )
        changed["signature"]["signature"] = base64.b64encode(signature).decode("ascii")
        with self.assertRaises(ValueError):
            validate_identity_record(changed)

    def test_zero_registry_namespace_and_addresses_are_rejected(self):
        for field, value in (
            ("registry_namespace_id", "0" * 64),
            ("registry_address", "0x" + "0" * 40),
            ("authority_address", "0x" + "0" * 40),
        ):
            changed = copy.deepcopy(self.record1)
            changed["registry_authority"][field] = value
            with self.subTest(field=field):
                expected_message = (
                    "must not be zero"
                    if field == "registry_namespace_id"
                    else "must not be the zero address"
                )
                with self.assertRaisesRegex(ValueError, expected_message):
                    validate_identity_record(changed)

    def test_identity_record_signature_detects_tampering(self):
        changed = copy.deepcopy(self.record1)
        changed["registry_authority"]["authority_address"] = "0x" + "22" * 20
        with self.assertRaises(ValueError):
            validate_identity_record(changed)

    def test_identity_history_links_records_and_rotates_authority(self):
        key1 = copy.deepcopy(self.key1)
        key1.update({
            "status": "SUPERSEDED",
            "status_effective_at": "2026-12-28T00:30:00Z",
            "reason_code": "KEY_ROTATED",
        })
        key2 = {
            "key_id": "merchant-key-2",
            "algorithm": "Ed25519",
            "public_key": pub_hex(SIGNING_SEED_2),
            "status": "ACTIVE",
            "valid_from": "2026-12-28T00:30:00Z",
        }
        first_hash = compute_identity_record_hash(self.record1).hex()
        record2 = signed_record(
            2, first_hash, "0x" + "22" * 20, 2, "ACTIVE", [key1, key2],
            "challenge-2", "02" * 32,
            "2026-12-28T00:35:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:40:00Z",
        )
        result = validate_identity_record_chain([self.record1, record2])
        self.assertEqual(result["identity_version"], 2)
        self.assertEqual(result["registry_authority"]["authority_epoch"], 2)
        self.assertEqual(result["merchant_signing_keys"]["merchant-key-1"]["status"], "SUPERSEDED")

    def test_wrong_predecessor_hash_is_rejected(self):
        record2 = signed_record(
            2, "ff" * 32, "0x" + "11" * 20, 1, "ACTIVE", [self.key1],
            "challenge-2", "02" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2])

    def test_authority_rotation_requires_epoch_increment(self):
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "22" * 20, 1, "ACTIVE", [self.key1],
            "challenge-2", "02" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2])

    def test_domain_challenge_cannot_be_reused(self):
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [self.key1],
            "challenge-1", "01" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2])

    def test_registry_event_must_match_signed_identity_history(self):
        result = validate_identity_record_chain([self.record1])
        event = {
            "merchant_id_hash": result["merchant_id_hash"],
            "identity_record_hash": result["identity_record_hash"],
            "authority_address": result["registry_authority"]["authority_address"],
            "authority_epoch": result["registry_authority"]["authority_epoch"],
            "registry_namespace_id": result["registry_authority"]["registry_namespace_id"],
            "registry_address": result["registry_authority"]["registry_address"],
            "authority_status": result["registry_authority"]["authority_status"],
            "identity_version": result["identity_version"],
            "event_type": "MerchantAuthorityRegistered",
        }
        self.assertTrue(validate_registry_identity_event(result, event))
        event["authority_address"] = "0x" + "22" * 20
        with self.assertRaises(ValueError):
            validate_registry_identity_event(result, event)

    def test_new_signing_key_cannot_be_backdated_before_prior_identity_record(self):
        new_key = {
            "key_id": "merchant-key-2",
            "algorithm": "Ed25519",
            "public_key": pub_hex(SIGNING_SEED_2),
            "status": "ACTIVE",
            "valid_from": "2026-12-28T00:04:00Z",
        }
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [self.key1, new_key],
            "challenge-2", "02" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2])

    def test_signing_key_revocation_cannot_be_backdated_before_prior_record(self):
        revoked_key = copy.deepcopy(self.key1)
        revoked_key.update({
            "status": "REVOKED",
            "status_effective_at": "2026-12-28T00:04:00Z",
            "reason_code": "KEY_COMPROMISED",
        })
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [revoked_key],
            "challenge-2", "02" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2])

    def test_identity_record_issuance_time_cannot_move_backwards(self):
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [self.key1],
            "challenge-2", "02" * 32,
            "2026-12-28T00:01:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:04:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2])

    def test_identity_update_event_uses_previously_anchored_authority(self):
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [self.key1],
            "challenge-2", "02" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        result = validate_identity_record_chain([self.record1, record2])
        event = {
            "merchant_id_hash": result["merchant_id_hash"],
            "authority_epoch": result["registry_authority"]["authority_epoch"],
            "registry_namespace_id": result["registry_authority"]["registry_namespace_id"],
            "registry_address": result["registry_authority"]["registry_address"],
            "authority_status": result["registry_authority"]["authority_status"],
            "identity_record_hash": result["identity_record_hash"],
            "identity_version": result["identity_version"],
            "event_type": "MerchantIdentityRecordUpdated",
        }
        self.assertTrue(validate_registry_identity_event(result, event))

    def test_registry_event_type_must_match_exact_identity_transition(self):
        key1 = copy.deepcopy(self.key1)
        key1.update({
            "status": "SUPERSEDED",
            "status_effective_at": "2026-12-28T00:30:00Z",
            "reason_code": "KEY_ROTATED",
        })
        key2 = {
            "key_id": "merchant-key-2",
            "algorithm": "Ed25519",
            "public_key": pub_hex(SIGNING_SEED_2),
            "status": "ACTIVE",
            "valid_from": "2026-12-28T00:30:00Z",
        }
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "22" * 20, 2, "ACTIVE", [key1, key2],
            "challenge-2", "02" * 32,
            "2026-12-28T00:35:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:40:00Z",
        )
        result = validate_identity_record_chain([self.record1, record2])
        self.assertEqual(result["expected_registry_event_type"], "MerchantAuthorityRotated")
        event = {
            "merchant_id_hash": result["merchant_id_hash"],
            "identity_record_hash": result["identity_record_hash"],
            "authority_address": result["registry_authority"]["authority_address"],
            "authority_epoch": result["registry_authority"]["authority_epoch"],
            "registry_namespace_id": result["registry_authority"]["registry_namespace_id"],
            "registry_address": result["registry_authority"]["registry_address"],
            "authority_status": result["registry_authority"]["authority_status"],
            "identity_version": result["identity_version"],
            "event_type": "MerchantIdentityRecordUpdated",
        }
        with self.assertRaises(ValueError):
            validate_registry_identity_event(result, event)

    def test_revoked_registry_authority_cannot_be_reactivated(self):
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "11" * 20, 1, "REVOKED", [self.key1],
            "challenge-2", "02" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        record3 = signed_record(
            3, compute_identity_record_hash(record2).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [self.key1],
            "challenge-3", "03" * 32,
            "2026-12-28T00:20:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:25:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2, record3])

    def test_revoked_signing_key_cannot_be_reactivated(self):
        revoked_key = copy.deepcopy(self.key1)
        revoked_key.update({
            "status": "REVOKED",
            "status_effective_at": "2026-12-28T00:10:00Z",
            "reason_code": "KEY_COMPROMISED",
        })
        record2 = signed_record(
            2, compute_identity_record_hash(self.record1).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [revoked_key],
            "challenge-2", "02" * 32,
            "2026-12-28T00:10:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:15:00Z",
        )
        record3 = signed_record(
            3, compute_identity_record_hash(record2).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [self.key1],
            "challenge-3", "03" * 32,
            "2026-12-28T00:20:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:25:00Z",
        )
        with self.assertRaises(ValueError):
            validate_identity_record_chain([self.record1, record2, record3])


    def _intent_and_vector_seed(self):
        VECTOR = json.loads((ROOT / "tests/vectors/payment-intent-crypto-v0.1.json").read_text())
        private_seed = bytes.fromhex(VECTOR["test_only_private_seed_hex"])
        key = copy.deepcopy(self.key1)
        key["public_key"] = VECTOR["public_key_hex"]
        return VECTOR, private_seed, key

    def test_intent_signature_is_authorized_by_identity_snapshot_at_issued_at(self):
        from reference.intent_crypto import create_signature_envelope
        from reference.merchant_identity import authorize_intent_signature
        from reference.payment_id import derive_payment_id

        VECTOR, private_seed, key = self._intent_and_vector_seed()
        record = signed_record(
            1, None, "0x" + "11" * 20, 1, "ACTIVE", [key],
            "challenge-auth-1", "11" * 32,
            "2026-12-28T00:00:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:05:00Z",
        )
        intent = copy.deepcopy(VECTOR["intent"])
        intent["issued_at"] = "2026-12-28T00:06:00Z"
        intent["payment_id"] = derive_payment_id(
            intent["merchant_id"], intent["order_reference"], bytes.fromhex(intent["order_nonce"])
        )
        envelope = create_signature_envelope(intent, "merchant-key-1", private_seed)
        result = authorize_intent_signature(intent, envelope, [record])
        self.assertTrue(result["authorized"])
        self.assertEqual(result["identity_snapshot_version"], 1)
        self.assertFalse(result["trusted_issuance_time"])
        self.assertEqual(result["domain_control_status"], "NOT_INDEPENDENTLY_VERIFIED")

    def test_intent_signature_rejects_unknown_key_id(self):
        from reference.intent_crypto import create_signature_envelope
        from reference.merchant_identity import authorize_intent_signature
        from reference.payment_id import derive_payment_id

        VECTOR, private_seed, key = self._intent_and_vector_seed()
        record = signed_record(
            1, None, "0x" + "11" * 20, 1, "ACTIVE", [key],
            "challenge-auth-2", "12" * 32,
            "2026-12-28T00:00:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:05:00Z",
        )
        intent = copy.deepcopy(VECTOR["intent"])
        intent["issued_at"] = "2026-12-28T00:06:00Z"
        intent["payment_id"] = derive_payment_id(
            intent["merchant_id"], intent["order_reference"], bytes.fromhex(intent["order_nonce"])
        )
        envelope = create_signature_envelope(intent, "unregistered-key", private_seed)
        with self.assertRaisesRegex(ValueError, "absent from the identity snapshot"):
            authorize_intent_signature(intent, envelope, [record])

    def test_intent_signature_requires_identity_snapshot_at_or_before_issued_at(self):
        from reference.intent_crypto import create_signature_envelope
        from reference.merchant_identity import authorize_intent_signature
        from reference.payment_id import derive_payment_id

        VECTOR, private_seed, key = self._intent_and_vector_seed()
        key["valid_from"] = "2026-12-28T00:07:00Z"
        record = signed_record(
            1, None, "0x" + "11" * 20, 1, "ACTIVE", [key],
            "challenge-auth-3", "13" * 32,
            "2026-12-28T00:00:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:08:00Z",
        )
        intent = copy.deepcopy(VECTOR["intent"])
        intent["issued_at"] = "2026-12-28T00:06:00Z"
        intent["payment_id"] = derive_payment_id(
            intent["merchant_id"], intent["order_reference"], bytes.fromhex(intent["order_nonce"])
        )
        envelope = create_signature_envelope(intent, "merchant-key-1", private_seed)
        with self.assertRaisesRegex(ValueError, "no anchor-signed Merchant Identity snapshot"):
            authorize_intent_signature(intent, envelope, [record])

    def test_superseded_key_remains_authorized_before_effective_time(self):
        from reference.intent_crypto import create_signature_envelope
        from reference.merchant_identity import authorize_intent_signature
        from reference.payment_id import derive_payment_id

        VECTOR, private_seed, key = self._intent_and_vector_seed()
        first_record = signed_record(
            1, None, "0x" + "11" * 20, 1, "ACTIVE", [key],
            "challenge-auth-4", "14" * 32,
            "2026-12-28T00:00:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:05:00Z",
        )
        superseded = copy.deepcopy(key)
        superseded.update({
            "status": "SUPERSEDED",
            "status_effective_at": "2026-12-28T00:30:00Z",
            "reason_code": "KEY_ROTATED",
        })
        second_record = signed_record(
            2, compute_identity_record_hash(first_record).hex(),
            "0x" + "11" * 20, 1, "ACTIVE", [superseded],
            "challenge-auth-5", "15" * 32,
            "2026-12-28T00:35:00Z", "2026-12-29T00:00:00Z",
            "2026-12-28T00:40:00Z",
        )
        intent = copy.deepcopy(VECTOR["intent"])
        intent["issued_at"] = "2026-12-28T00:20:00Z"
        intent["payment_id"] = derive_payment_id(
            intent["merchant_id"], intent["order_reference"], bytes.fromhex(intent["order_nonce"])
        )
        envelope = create_signature_envelope(intent, "merchant-key-1", private_seed)
        result = authorize_intent_signature(intent, envelope, [first_record, second_record])
        self.assertTrue(result["authorized"])
        self.assertEqual(result["identity_snapshot_version"], 1)


if __name__ == "__main__":
    unittest.main()
