import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]


class AssetProfileCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = ROOT / "schemas" / "asset-profile.schema.json"
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)
        cls.profile_paths = sorted((ROOT / "profiles" / "candidates").glob("asset.*.json"))

    def test_candidate_asset_profiles_exist_and_validate(self):
        self.assertEqual(len(self.profile_paths), 3)
        for path in self.profile_paths:
            with self.subTest(profile=path.name):
                profile = json.loads(path.read_text(encoding="utf-8"))
                self.validator.validate(profile)
                self.assertEqual(profile["status"], "candidate")

    def test_asset_identity_is_chain_scoped_and_exact(self):
        profiles = {
            json.loads(path.read_text(encoding="utf-8"))["profile_id"]: json.loads(
                path.read_text(encoding="utf-8")
            )
            for path in self.profile_paths
        }
        self.assertEqual(
            set(profiles),
            {"asset.usdt.ethereum", "asset.usdt.tron", "asset.usdc.ethereum"},
        )
        self.assertEqual(profiles["asset.usdt.ethereum"]["chain_ref"], "eip155:1")
        self.assertEqual(profiles["asset.usdt.tron"]["chain_ref"], "tron:728126428")
        self.assertEqual(profiles["asset.usdc.ethereum"]["chain_ref"], "eip155:1")
        self.assertNotEqual(
            profiles["asset.usdt.ethereum"]["asset_identifier"],
            profiles["asset.usdt.tron"]["asset_identifier"],
        )

    def test_explorer_decimal_observations_do_not_freeze_profiles(self):
        for path in self.profile_paths:
            profile = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(profile=path.name):
                self.assertEqual(profile["decimals"], 6)
                self.assertEqual(profile["status"], "candidate")
                self.assertTrue(profile["open_items"])
                self.assertTrue(profile["decimals_observations"])
                self.assertTrue(all(
                    item["evidence_class"] == "explorer_metadata"
                    for item in profile["decimals_observations"]
                ))

    def test_frozen_status_requires_verified_asset_fields_and_no_open_items(self):
        profile = json.loads(self.profile_paths[0].read_text(encoding="utf-8"))
        profile["status"] = "frozen"
        self.assertFalse(self.validator.is_valid(profile))


if __name__ == "__main__":
    unittest.main()
