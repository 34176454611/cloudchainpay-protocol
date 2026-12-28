import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from reference.transfer_locator import (
    derive_transfer_locator_hash,
    encode_transfer_locator_preimage,
)


class TransferLocatorTests(unittest.TestCase):
    def test_json_schema_accepts_account_event_and_rejects_ambiguous_locator(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "schemas/transfer-locator.schema.json").read_text())
        validator = Draft202012Validator(schema)
        valid = {
            "chain_ref": "eip155:1",
            "locator_type": "account_event",
            "transaction_id": "11" * 32,
            "event_index": 0,
        }
        self.assertTrue(validator.is_valid(valid))
        self.assertFalse(validator.is_valid({**valid, "output_index": 0}))
        self.assertFalse(validator.is_valid({**valid, "event_index": -1}))
        self.assertFalse(validator.is_valid({**valid, "transaction_id": "0xGG"}))

    def test_published_json_vector_matches_reference_implementation(self):
        root = Path(__file__).resolve().parents[1]
        vector = json.loads(
            (root / "tests/vectors/transfer-locator-v0.1.json").read_text()
        )
        txid = bytes.fromhex(vector["transaction_id_hex"])
        preimage = encode_transfer_locator_preimage(
            vector["chain_ref"], vector["locator_type"], txid, vector["event_index"]
        )
        self.assertEqual(preimage.hex(), vector["preimage_hex"])
        self.assertEqual(
            derive_transfer_locator_hash(
                vector["chain_ref"], vector["locator_type"], txid, vector["event_index"]
            ),
            vector["transfer_locator_hash"],
        )

    def test_cp_tl_1_reference_vector(self):
        txid = bytes.fromhex("11" * 32)
        preimage = encode_transfer_locator_preimage(
            "eip155:1", "account_event", txid, 2
        )
        self.assertEqual(
            preimage.hex(),
            "0100000021434c4f5544434841494e5041592d5452414e534645522d4c4f4341544f522d5631"
            "02000000086569703135353a31"
            "030000000d6163636f756e745f6576656e74"
            "0400000020" + "11" * 32 +
            "050000000400000002",
        )
        self.assertEqual(
            derive_transfer_locator_hash("eip155:1", "account_event", txid, 2),
            "711a80941403c496d50d3814b8fde52fd00cec21ead424ac06fa78daa56097e8",
        )

    def test_chain_reference_is_part_of_commitment(self):
        txid = bytes.fromhex("22" * 32)
        a = derive_transfer_locator_hash("eip155:1", "account_event", txid, 0)
        b = derive_transfer_locator_hash("eip155:56", "account_event", txid, 0)
        self.assertNotEqual(a, b)

    def test_index_is_part_of_commitment(self):
        txid = bytes.fromhex("33" * 32)
        a = derive_transfer_locator_hash("eip155:1", "account_event", txid, 0)
        b = derive_transfer_locator_hash("eip155:1", "account_event", txid, 1)
        self.assertNotEqual(a, b)

    def test_locator_type_uses_distinct_index_tag(self):
        txid = bytes.fromhex("44" * 32)
        event = derive_transfer_locator_hash("eip155:1", "account_event", txid, 7)
        output = derive_transfer_locator_hash("eip155:1", "utxo_output", txid, 7)
        self.assertNotEqual(event, output)

    def test_transaction_id_bytes_are_part_of_commitment(self):
        a = derive_transfer_locator_hash(
            "eip155:1", "account_event", bytes.fromhex("55" * 32), 0
        )
        b = derive_transfer_locator_hash(
            "eip155:1", "account_event", bytes.fromhex("56" * 32), 0
        )
        self.assertNotEqual(a, b)

    def test_rejects_invalid_inputs(self):
        txid = bytes.fromhex("66" * 32)
        invalid = [
            ("EIP155:1", "account_event", txid, 0),
            ("eip155:1", "unknown", txid, 0),
            ("eip155:1", "account_event", b"", 0),
            ("eip155:1", "account_event", txid, -1),
            ("eip155:1", "account_event", txid, 2**32),
            ("eip155:1", "account_event", txid, True),
        ]
        for args in invalid:
            with self.subTest(args=args), self.assertRaises((TypeError, ValueError)):
                derive_transfer_locator_hash(*args)


if __name__ == "__main__":
    unittest.main()
