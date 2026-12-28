import json
import unittest
from pathlib import Path

from reference.order_reference import (
    derive_order_reference_commitment,
    encode_order_reference_preimage,
)


ROOT = Path(__file__).resolve().parents[1]
VECTOR = json.loads((ROOT / "tests/vectors/order-reference-commitment-v0.1.json").read_text())


class OrderReferenceCommitmentTests(unittest.TestCase):
    def test_known_vector(self):
        self.assertEqual(
            encode_order_reference_preimage(VECTOR["order_reference"]).hex(),
            VECTOR["preimage_hex"],
        )
        self.assertEqual(
            derive_order_reference_commitment(VECTOR["order_reference"]),
            VECTOR["order_reference_commitment"],
        )

    def test_non_nfc_order_reference_is_rejected(self):
        with self.assertRaises(ValueError):
            derive_order_reference_commitment("café")

    def test_different_order_references_have_different_commitments(self):
        self.assertNotEqual(
            derive_order_reference_commitment("order-123"),
            derive_order_reference_commitment("order-124"),
        )


if __name__ == "__main__":
    unittest.main()
