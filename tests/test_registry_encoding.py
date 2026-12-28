import copy
import json
import unittest
from pathlib import Path

from reference.registry_encoding import (
    derive_option_commitment,
    derive_options_commitment,
    keccak256,
    option_commitment_preimage,
    options_commitment_preimage,
    derive_registry_namespace_id,
    registry_namespace_preimage,
)


ROOT = Path(__file__).resolve().parents[1]
VECTOR = json.loads((ROOT / "tests/vectors/registry-encoding-v0.1.json").read_text())


class RegistryEncodingTests(unittest.TestCase):
    def test_ethereum_keccak_empty_known_vector(self):
        self.assertEqual(keccak256(b"").hex(), VECTOR["keccak256_empty"])

    def test_cp_reg_1_option_and_options_known_vector(self):
        option = VECTOR["option"]
        expected = VECTOR["expected"]
        self.assertEqual(option_commitment_preimage(option).hex(), expected["option_abi_preimage"])
        self.assertEqual(derive_option_commitment(option).hex(), expected["option_commitment_hash"])
        self.assertEqual(options_commitment_preimage([option]).hex(), expected["options_abi_preimage"])
        self.assertEqual(derive_options_commitment([option]).hex(), expected["options_commitment"])

    def test_registry_namespace_known_vector(self):
        namespace = VECTOR["namespace"]
        expected = VECTOR["expected"]
        preimage = registry_namespace_preimage(
            namespace["chain_id"],
            namespace["registry_address"],
            namespace["schema_version"],
            namespace["protocol_version"],
        )
        self.assertEqual(preimage.hex(), expected["namespace_abi_preimage"])
        self.assertEqual(
            derive_registry_namespace_id(
                namespace["chain_id"],
                namespace["registry_address"],
                namespace["schema_version"],
                namespace["protocol_version"],
            ).hex(),
            expected["registry_namespace_id"],
        )

    def test_registry_namespace_rejects_invalid_parameters(self):
        address = VECTOR["namespace"]["registry_address"]
        with self.assertRaises(ValueError):
            derive_registry_namespace_id(0, address)
        with self.assertRaises(ValueError):
            derive_registry_namespace_id(1, "0x" + "GG" * 20)
        with self.assertRaises(ValueError):
            derive_registry_namespace_id(1, address, 0)
        with self.assertRaises(ValueError):
            derive_registry_namespace_id(1, address, 1, "0.１")

    def test_chain_profile_reference_changes_option_commitment(self):
        changed = copy.deepcopy(VECTOR["option"])
        changed["chain_profile_ref"]["profile_version"] = "0.1.1"
        self.assertNotEqual(
            derive_option_commitment(changed), derive_option_commitment(VECTOR["option"])
        )

    def test_asset_reference_changes_option_commitment(self):
        changed = copy.deepcopy(VECTOR["option"])
        changed["asset_ref"]["decimals"] = 18
        self.assertNotEqual(
            derive_option_commitment(changed), derive_option_commitment(VECTOR["option"])
        )

    def test_recipient_commitment_changes_option_commitment(self):
        changed = copy.deepcopy(VECTOR["option"])
        changed["recipient_commitment"] = "00" * 32
        self.assertNotEqual(
            derive_option_commitment(changed), derive_option_commitment(VECTOR["option"])
        )

    def test_options_array_order_is_committed(self):
        second = copy.deepcopy(VECTOR["option"])
        second["option_id"] = "second-option"
        self.assertNotEqual(
            derive_options_commitment([VECTOR["option"], second]),
            derive_options_commitment([second, VECTOR["option"]]),
        )

    def test_duplicate_option_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            derive_options_commitment([VECTOR["option"], VECTOR["option"]])

    def test_more_than_sixteen_options_are_rejected(self):
        options = []
        for index in range(17):
            item = copy.deepcopy(VECTOR["option"])
            item["option_id"] = "option-" + str(index)
            options.append(item)
        with self.assertRaises(ValueError):
            derive_options_commitment(options)

    def test_non_ascii_chain_reference_is_rejected(self):
        changed = copy.deepcopy(VECTOR["option"])
        changed["chain_ref"] = "eip155:é"
        with self.assertRaises(ValueError):
            derive_option_commitment(changed)


if __name__ == "__main__":
    unittest.main()
