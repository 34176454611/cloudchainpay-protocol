import unittest

from reference.nonce import generate_nonce, generate_payment_nonces


class NonceTests(unittest.TestCase):
    def test_generate_nonce_returns_128_bit_lowercase_hex(self):
        nonce = generate_nonce(lambda size: b"\x01" * size)
        self.assertEqual(nonce, "01" * 16)
        self.assertEqual(len(nonce), 32)

    def test_payment_nonces_use_two_independent_random_calls(self):
        values = [b"\x11" * 16, b"\x22" * 16]
        calls = []

        def random_bytes(size):
            calls.append(size)
            return values.pop(0)

        order_nonce, payment_nonce = generate_payment_nonces(random_bytes)
        self.assertEqual(calls, [16, 16])
        self.assertEqual(order_nonce, "11" * 16)
        self.assertEqual(payment_nonce, "22" * 16)
        self.assertNotEqual(order_nonce, payment_nonce)

    def test_invalid_random_source_output_is_rejected(self):
        for output in (b"short", bytearray(b"\x00" * 16), "not-bytes"):
            with self.subTest(output=type(output).__name__):
                with self.assertRaises(ValueError):
                    generate_nonce(lambda _size: output)


if __name__ == "__main__":
    unittest.main()
