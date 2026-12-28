import unittest

from reference.payment_id import (
    derive_payment_id,
    encode_payment_id_preimage,
)


class PaymentIdTests(unittest.TestCase):
    def test_cp_enc_1_known_vector(self):
        nonce = bytes(range(16))
        preimage = encode_payment_id_preimage(
            "dns:merchant.example", "order-123", nonce
        )
        self.assertEqual(len(preimage), 92)
        self.assertEqual(
            preimage.hex(),
            "010000001b434c4f5544434841494e5041592d5041594d454e542d49442d5631"
            "0200000014646e733a6d65726368616e742e6578616d706c65"
            "03000000096f726465722d313233"
            "0400000010000102030405060708090a0b0c0d0e0f",
        )
        self.assertEqual(
            derive_payment_id("dns:merchant.example", "order-123", nonce),
            "ccp1_64129b0ee8958e9f0e1ff793f5cfece21f3f8649ef61469a3930d3012b81fbe8",
        )

    def test_order_reference_is_nfc_normalized(self):
        nonce = bytes(range(16))
        composed = "caf\u00e9"
        decomposed = "cafe\u0301"
        self.assertEqual(
            derive_payment_id("dns:merchant.example", composed, nonce),
            derive_payment_id("dns:merchant.example", decomposed, nonce),
        )

    def test_nonce_must_be_exactly_16_raw_bytes(self):
        with self.assertRaises(ValueError):
            derive_payment_id("dns:merchant.example", "order-123", b"short")

    def test_order_nonce_changes_payment_id(self):
        a = derive_payment_id("dns:merchant.example", "order-123", bytes(16))
        b = derive_payment_id("dns:merchant.example", "order-123", bytes([1]) + bytes(15))
        self.assertNotEqual(a, b)


if __name__ == "__main__":
    unittest.main()
