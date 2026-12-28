import unittest

from reference.registry_state import RegistryStateModel


PAYMENT_A = "payment-a"
PAYMENT_B = "payment-b"
INTENT_A = "a" * 64
INTENT_B = "b" * 64
RECIPIENT_A = "1" * 64
RECIPIENT_B = "2" * 64
LOCATOR_A = "3" * 64
LOCATOR_B = "4" * 64
AUTHORITY = "0xmerchant-authority"


def option(option_id, commitment):
    return {"option_id": option_id, "recipient_commitment": commitment}


def register(model, payment_id=PAYMENT_A, intent_hash=INTENT_A,
             order_reference="order-1", commitments=None, expires_at=200):
    commitments = commitments or [RECIPIENT_A]
    model.register_payment(
        payment_id, intent_hash, "dns:merchant.example", order_reference,
        AUTHORITY, [option("option-" + str(i), c) for i, c in enumerate(commitments)],
        expires_at, now=100
    )


class RegistryStateTests(unittest.TestCase):
    def test_registration_atomically_reserves_all_recipient_commitments(self):
        model = RegistryStateModel()
        register(model, commitments=[RECIPIENT_A, RECIPIENT_B])
        self.assertEqual(model.recipient_owners[RECIPIENT_A], PAYMENT_A)
        self.assertEqual(model.recipient_owners[RECIPIENT_B], PAYMENT_A)
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "REGISTERED")

    def test_duplicate_payment_id_is_rejected(self):
        model = RegistryStateModel()
        register(model)
        with self.assertRaises(ValueError):
            register(model)

    def test_recipient_commitment_cannot_be_reused_by_another_payment(self):
        model = RegistryStateModel()
        register(model)
        with self.assertRaises(ValueError):
            register(model, PAYMENT_B, INTENT_B)

    def test_registration_conflict_does_not_leave_partial_reservation(self):
        model = RegistryStateModel()
        register(model)
        with self.assertRaises(ValueError):
            register(model, PAYMENT_B, INTENT_B, commitments=[RECIPIENT_B, RECIPIENT_A])
        self.assertNotIn(RECIPIENT_B, model.recipient_owners)

    def test_claim_is_atomic_and_sets_registry_claim_state(self):
        model = RegistryStateModel()
        register(model)
        claim = model.claim_settlement(
            PAYMENT_A, INTENT_A, "option-0", LOCATOR_A, AUTHORITY, now=150
        )
        self.assertEqual(claim["status"], "CLAIMED")
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "SETTLED")
        self.assertEqual(model.transfer_owners[LOCATOR_A], PAYMENT_A)

    def test_claim_rejects_wrong_intent_option_or_authority(self):
        model = RegistryStateModel()
        register(model)
        with self.assertRaises(ValueError):
            model.claim_settlement(PAYMENT_A, INTENT_B, "option-0", LOCATOR_A, AUTHORITY, 150)
        with self.assertRaises(ValueError):
            model.claim_settlement(PAYMENT_A, INTENT_A, "missing", LOCATOR_A, AUTHORITY, 150)
        with self.assertRaises(ValueError):
            model.claim_settlement(PAYMENT_A, INTENT_A, "option-0", LOCATOR_A, "attacker", 150)
        self.assertNotIn(PAYMENT_A, model.claims)
        self.assertNotIn(LOCATOR_A, model.transfer_owners)

    def test_payment_id_and_transfer_locator_can_each_be_claimed_only_once(self):
        model = RegistryStateModel()
        register(model)
        model.claim_settlement(PAYMENT_A, INTENT_A, "option-0", LOCATOR_A, AUTHORITY, 150)
        with self.assertRaises(ValueError):
            model.claim_settlement(PAYMENT_A, INTENT_A, "option-0", LOCATOR_B, AUTHORITY, 150)
        register(model, PAYMENT_B, INTENT_B, commitments=[RECIPIENT_B])
        with self.assertRaises(ValueError):
            model.claim_settlement(PAYMENT_B, INTENT_B, "option-0", LOCATOR_A, AUTHORITY, 150)

    def test_expiration_cutoff_is_exclusive_and_reservation_is_retained(self):
        model = RegistryStateModel()
        register(model, expires_at=200)
        self.assertEqual(model.effective_status(PAYMENT_A, 199), "REGISTERED")
        self.assertEqual(model.effective_status(PAYMENT_A, 200), "EXPIRED")
        with self.assertRaises(ValueError):
            model.claim_settlement(PAYMENT_A, INTENT_A, "option-0", LOCATOR_A, AUTHORITY, 200)
        model.expire_payment(PAYMENT_A, now=200)
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "EXPIRED")
        self.assertEqual(model.recipient_owners[RECIPIENT_A], PAYMENT_A)

    def test_cancel_requires_authority_and_pre_cutoff_state(self):
        model = RegistryStateModel()
        register(model)
        with self.assertRaises(ValueError):
            model.cancel_payment(PAYMENT_A, "attacker", now=150)
        model.cancel_payment(PAYMENT_A, AUTHORITY, now=150)
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "CANCELLED")
        self.assertEqual(model.recipient_owners[RECIPIENT_A], PAYMENT_A)

    def test_registration_invalidation_requires_active_state_and_authority(self):
        model = RegistryStateModel()
        register(model)
        with self.assertRaises(ValueError):
            model.invalidate_registration(PAYMENT_A, "attacker", "bad", now=150)
        model.invalidate_registration(PAYMENT_A, AUTHORITY, "merchant-correction", now=150)
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "INVALIDATED")
        self.assertEqual(model.recipient_owners[RECIPIENT_A], PAYMENT_A)

    def test_claim_invalidation_does_not_release_payment_or_locator(self):
        model = RegistryStateModel()
        register(model)
        model.claim_settlement(PAYMENT_A, INTENT_A, "option-0", LOCATOR_A, AUTHORITY, 150)
        model.invalidate_settlement_claim(PAYMENT_A, AUTHORITY, "merchant-correction")
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "INVALIDATED")
        self.assertEqual(model.claims[PAYMENT_A]["status"], "INVALIDATED")
        self.assertEqual(model.transfer_owners[LOCATOR_A], PAYMENT_A)
        with self.assertRaises(ValueError):
            model.claim_settlement(PAYMENT_A, INTENT_A, "option-0", LOCATOR_B, AUTHORITY, 150)

    def test_replacement_supersedes_active_old_registration_without_releasing_address(self):
        model = RegistryStateModel()
        register(model, PAYMENT_A, INTENT_A, commitments=[RECIPIENT_A])
        register(model, PAYMENT_B, INTENT_B, commitments=[RECIPIENT_B])
        link = model.replace_payment(PAYMENT_A, PAYMENT_B, PAYMENT_A, INTENT_B, "dns:merchant.example", "order-1", AUTHORITY, [option("option-0", RECIPIENT_B)], 300, "customer-request", now=150)
        self.assertEqual(link["previous_registration_state"], "REGISTERED")
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "SUPERSEDED")
        self.assertEqual(model.recipient_owners[RECIPIENT_A], PAYMENT_A)

    def test_replacement_of_expired_registration_preserves_expired_state(self):
        model = RegistryStateModel()
        register(model, PAYMENT_A, INTENT_A, commitments=[RECIPIENT_A], expires_at=200)
        register(model, PAYMENT_B, INTENT_B, commitments=[RECIPIENT_B], expires_at=300)
        link = model.replace_payment(PAYMENT_A, PAYMENT_B, PAYMENT_A, INTENT_B, "dns:merchant.example", "order-1", AUTHORITY, [option("option-0", RECIPIENT_B)], 300, "retry", now=200)
        self.assertEqual(link["previous_registration_state"], "EXPIRED")
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "EXPIRED")

    def test_replacement_is_atomic_when_new_recipient_conflicts(self):
        model = RegistryStateModel()
        register(model, PAYMENT_A, INTENT_A, commitments=[RECIPIENT_A])
        with self.assertRaises(ValueError):
            model.replace_payment(
                PAYMENT_A, PAYMENT_B, PAYMENT_A, INTENT_B, "dns:merchant.example",
                "order-1", AUTHORITY, [option("option-0", RECIPIENT_A)],
                300, "replacement-conflict", now=150
            )
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "REGISTERED")
        self.assertNotIn(PAYMENT_B, model.registrations)
        self.assertEqual(model.recipient_owners[RECIPIENT_A], PAYMENT_A)

    def test_replacement_requires_replaces_payment_id_reference(self):
        model = RegistryStateModel()
        register(model, PAYMENT_A, INTENT_A, commitments=[RECIPIENT_A])
        with self.assertRaises(ValueError):
            model.replace_payment(
                PAYMENT_A, PAYMENT_B, "wrong-previous-id", INTENT_B,
                "dns:merchant.example", "order-1", AUTHORITY,
                [option("option-0", RECIPIENT_B)], 300, "bad-link", now=150
            )
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "REGISTERED")
        self.assertNotIn(PAYMENT_B, model.registrations)

    def test_replacement_requires_same_order_reference_commitment(self):
        model = RegistryStateModel()
        register(model, PAYMENT_A, INTENT_A, commitments=[RECIPIENT_A])
        with self.assertRaises(ValueError):
            model.replace_payment(
                PAYMENT_A, PAYMENT_B, PAYMENT_A, INTENT_B,
                "dns:merchant.example", "order-2", AUTHORITY,
                [option("option-0", RECIPIENT_B)], 300, "bad-order-ref", now=150
            )
        self.assertEqual(model.registrations[PAYMENT_A]["status"], "REGISTERED")
        self.assertNotIn(PAYMENT_B, model.registrations)

    def test_replacement_requires_same_merchant_and_order_reference(self):
        model = RegistryStateModel()
        register(model, PAYMENT_A, INTENT_A, commitments=[RECIPIENT_A])
        model.register_payment(
            PAYMENT_B, INTENT_B, "dns:other.example", "order-1", AUTHORITY,
            [option("option-0", RECIPIENT_B)], 300, now=100
        )
        with self.assertRaises(ValueError):
            model.replace_payment(
                PAYMENT_A, PAYMENT_B, PAYMENT_A, INTENT_B, "dns:other.example",
                "order-1", AUTHORITY, [option("option-0", RECIPIENT_B)],
                300, "bad-link", now=150
            )


if __name__ == "__main__":
    unittest.main()
