import unittest

from reference.recipient_reservations import reserve_recipient_commitments


class RecipientReservationTests(unittest.TestCase):
    def test_same_payment_id_can_reserve_same_commitment_for_alternative_options(self):
        state = {}
        commitment = "a" * 64
        reserve_recipient_commitments(state, "payment-1", [commitment, commitment])
        self.assertEqual(state, {commitment: "payment-1"})

    def test_same_commitment_cannot_be_reused_by_another_payment_id(self):
        state = {}
        commitment = "b" * 64
        reserve_recipient_commitments(state, "payment-1", [commitment])
        with self.assertRaises(ValueError):
            reserve_recipient_commitments(state, "payment-2", [commitment])
        self.assertEqual(state[commitment], "payment-1")

    def test_multi_option_reservation_is_atomic_on_conflict(self):
        state = {"c" * 64: "payment-existing"}
        new_commitment = "d" * 64
        with self.assertRaises(ValueError):
            reserve_recipient_commitments(
                state, "payment-new", [new_commitment, "c" * 64]
            )
        self.assertNotIn(new_commitment, state)
        self.assertEqual(state["c" * 64], "payment-existing")

    def test_reservation_is_idempotent_for_same_payment_id(self):
        state = {}
        commitment = "e" * 64
        reserve_recipient_commitments(state, "payment-1", [commitment])
        reserve_recipient_commitments(state, "payment-1", [commitment])
        self.assertEqual(state[commitment], "payment-1")

    def test_invalid_commitment_is_rejected(self):
        with self.assertRaises(ValueError):
            reserve_recipient_commitments({}, "payment-1", ["not-a-hash"])


if __name__ == "__main__":
    unittest.main()
