import copy
import unittest

from reference.profile_resolution import (
    ProfileResolutionError,
    resolve_asset_profile,
)


class AssetProfileResolutionTests(unittest.TestCase):
    def setUp(self):
        self.profile = {
            "profile_id": "asset.usdc.ethereum",
            "profile_version": "0.1.0",
            "status": "frozen",
            "chain_ref": "eip155:1",
            "asset_standard": "erc20",
            "asset_identifier": "0x" + "11" * 20,
            "decimals": 6,
        }
        self.asset_ref = {
            "profile_id": "asset.usdc.ethereum",
            "profile_version": "0.1.0",
            "standard": "erc20",
            "identifier": "0x" + "11" * 20,
            "decimals": 6,
        }

    def test_exact_frozen_profile_resolves(self):
        self.assertIs(
            resolve_asset_profile([self.profile], self.asset_ref, "eip155:1"),
            self.profile,
        )

    def test_candidate_profile_is_not_production_eligible(self):
        candidate = copy.deepcopy(self.profile)
        candidate["status"] = "candidate"
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([candidate], self.asset_ref, "eip155:1")

    def test_chain_standard_identifier_and_decimals_are_bound(self):
        for field, value in [
            ("standard", "trc20"),
            ("identifier", "0x" + "22" * 20),
            ("decimals", 18),
        ]:
            changed = copy.deepcopy(self.asset_ref)
            changed[field] = value
            with self.subTest(field=field):
                with self.assertRaises(ProfileResolutionError):
                    resolve_asset_profile([self.profile], changed, "eip155:1")
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([self.profile], self.asset_ref, "eip155:56")

    def test_missing_duplicate_and_wrong_version_are_rejected(self):
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([], self.asset_ref, "eip155:1")
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([self.profile, self.profile], self.asset_ref, "eip155:1")
        changed = copy.deepcopy(self.asset_ref)
        changed["profile_version"] = "0.1.1"
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([self.profile], changed, "eip155:1")

    def test_unverified_decimals_are_rejected(self):
        profile = copy.deepcopy(self.profile)
        profile["decimals"] = None
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([profile], self.asset_ref, "eip155:1")

    def test_boolean_decimals_are_rejected(self):
        changed = copy.deepcopy(self.asset_ref)
        changed["decimals"] = True
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([self.profile], changed, "eip155:1")


if __name__ == "__main__":
    unittest.main()
