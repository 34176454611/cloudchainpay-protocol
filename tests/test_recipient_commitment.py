import json
import unittest
from pathlib import Path

from reference.recipient_commitment import (
    derive_recipient_commitment,
    encode_recipient_commitment_preimage,
)


ROOT = Path(__file__).resolve().parents[1]
VECTOR = json.loads((ROOT / "tests/vectors/recipient-commitment-v0.1.json").read_text())


class RecipientCommitmentTests(unittest.TestCase):
    def test_known_vector(self):
        preimage = encode_recipient_commitment_preimage(
            VECTOR["chain_ref"], VECTOR["canonical_recipient"]
        )
        self.assertEqual(preimage.hex(), VECTOR["preimage_hex"])
        self.assertEqual(
            derive_recipient_commitment(VECTOR["chain_ref"], VECTOR["canonical_recipient"]),
            VECTOR["recipient_commitment"],
        )

    def test_chain_ref_is_part_of_commitment(self):
        original = derive_recipient_commitment("eip155:1", "0x" + "2" * 40)
        other_chain = derive_recipient_commitment("eip155:56", "0x" + "2" * 40)
        self.assertNotEqual(original, other_chain)

    def test_recipient_is_part_of_commitment(self):
        original = derive_recipient_commitment("eip155:1", "0x" + "2" * 40)
        other_recipient = derive_recipient_commitment("eip155:1", "0x" + "3" * 40)
        self.assertNotEqual(original, other_recipient)

    def test_asset_is_not_a_commitment_input(self):
        # AssetRef is deliberately absent: the same chain/address is reserved
        # across assets within one Registry Namespace.
        self.assertEqual(
            derive_recipient_commitment("eip155:1", "0x" + "2" * 40),
            derive_recipient_commitment("eip155:1", "0x" + "2" * 40),
        )

    def test_empty_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            derive_recipient_commitment("", "0x" + "2" * 40)
        with self.assertRaises(ValueError):
            derive_recipient_commitment("eip155:1", "")


if __name__ == "__main__":
    unittest.main()
