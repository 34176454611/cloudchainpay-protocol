import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]


class ChainProfileCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = ROOT / "schemas" / "chain-profile.schema.json"
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)
        cls.profile_paths = sorted(
            path for path in (ROOT / "profiles" / "candidates").glob("*.json")
            if path.name in {
                "eip155.ethereum-mainnet.json",
                "eip155.bnb-smart-chain-mainnet.json",
                "tron.mainnet.json",
            }
        )

    def test_candidate_profiles_exist_and_validate(self):
        self.assertEqual(len(self.profile_paths), 3)
        for path in self.profile_paths:
            with self.subTest(profile=path.name):
                profile = json.loads(path.read_text(encoding="utf-8"))
                self.validator.validate(profile)
                self.assertEqual(profile["status"], "candidate")

    def test_network_candidates_are_not_claimed_as_frozen(self):
        profiles = {
            json.loads(path.read_text(encoding="utf-8"))["network_name"]: json.loads(
                path.read_text(encoding="utf-8")
            )
            for path in self.profile_paths
        }
        self.assertEqual(
            set(profiles),
            {"Ethereum Mainnet", "BNB Smart Chain Mainnet", "TRON Mainnet"},
        )
        self.assertEqual(profiles["Ethereum Mainnet"]["chain_ref"], "eip155:1")
        self.assertEqual(profiles["BNB Smart Chain Mainnet"]["chain_ref"], "eip155:56")
        self.assertEqual(profiles["TRON Mainnet"]["chain_ref"], "tron:728126428")
        for profile in profiles.values():
            self.assertNotEqual(profile["finality_profile"]["status"], "reviewed")
            self.assertRegex(profile["network_identity"]["genesis_hash"], r"^[0-9a-f]{64}$")
            observations = profile["network_identity"]["genesis_hash_observations"]
            self.assertGreaterEqual(len(observations), 2)
            self.assertEqual(
                len({item["source_url"] for item in observations}),
                len(observations),
            )
            self.assertTrue(all(
                item["observed_hash"].removeprefix("0x").lower() ==
                profile["network_identity"]["genesis_hash"].removeprefix("0x").lower()
                for item in observations
            ))
            self.assertEqual(profile["network_identity"]["identity_verification"], "partially_verified")

    def test_frozen_status_requires_all_profile_freeze_gates(self):
        profile = json.loads(self.profile_paths[0].read_text(encoding="utf-8"))
        profile["status"] = "frozen"
        self.assertFalse(self.validator.is_valid(profile))


if __name__ == "__main__":
    unittest.main()
