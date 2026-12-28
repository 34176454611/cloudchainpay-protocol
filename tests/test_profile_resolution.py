import copy
import unittest

from reference.profile_resolution import (
    ProfileResolutionError,
    compute_asset_profile_hash,
    compute_chain_profile_hash,
    resolve_asset_profile,
    resolve_chain_profile,
)


class AssetProfileResolutionTests(unittest.TestCase):
    def setUp(self):
        self.profile = {
            "profile_id": "asset.usdc.ethereum",
            "profile_version": "0.1.0",
            "status": "frozen",
            "chain_ref": "eip155:1",
            "asset_identifier": "0x" + "11" * 20,
            "asset_standard": "erc20",
            "decimals": 6,
            "open_items": [],
            "transfer_event": {"event_name": "Transfer", "signature": "0x" + "aa" * 32},
            "transfer_semantics": {"fee_on_transfer": "reject", "rebasing": "reject"},
        }
        self.asset_ref = {
            "profile_id": "asset.usdc.ethereum",
            "profile_version": "0.1.0",
            "profile_hash": compute_asset_profile_hash(self.profile),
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
        ref = copy.deepcopy(self.asset_ref)
        ref["profile_hash"] = compute_asset_profile_hash(candidate)
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([candidate], ref, "eip155:1")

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
        ref = copy.deepcopy(self.asset_ref)
        ref["profile_hash"] = compute_asset_profile_hash(profile)
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([profile], ref, "eip155:1")

    def test_boolean_decimals_are_rejected(self):
        changed = copy.deepcopy(self.asset_ref)
        changed["decimals"] = True
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([self.profile], changed, "eip155:1")

    def test_asset_profile_content_hash_is_verified(self):
        changed = copy.deepcopy(self.asset_ref)
        changed["profile_hash"] = "0" * 64
        with self.assertRaises(ProfileResolutionError):
            resolve_asset_profile([self.profile], changed, "eip155:1")

    def test_exact_frozen_chain_profile_resolves(self):
        profile = {
            "profile_id": "chain.test.ethereum",
            "profile_version": "0.1.0",
            "status": "frozen",
            "chain_ref": "eip155:1",
            "transaction_format": {
                "display_encoding": "hex", "raw_length_bytes": 32,
                "prefix": "0x", "execution_status_source": "receipt status",
            },
            "address_format": {
                "display_encoding": "hex", "canonical_form": "20 bytes",
                "checksum_rule": "decoded bytes", "raw_length_bytes": 20,
            },
            "event_model": {
                "model": "EVM logs", "canonical_collection": "receipt.logs",
                "event_index_semantics": "zero-based receipt log ordinal",
                "failed_execution_event_handling": "reject failed receipts",
            },
            "network_identity": {
                "identity_verification": "verified",
                "genesis_hash": "0x" + "ab" * 32,
                "genesis_hash_observations": [
                    {"source": "node-a", "source_url": "https://node-a.example/block/0", "observed_hash": "0x" + "ab" * 32},
                    {"source": "node-b", "source_url": "https://node-b.example/block/0", "observed_hash": "0x" + "ab" * 32},
                ],
            },
            "finality_profile": {
                "status": "reviewed", "mechanism": "finalized checkpoint",
                "acceptance_rule": "require finalized block",
                "reorg_handling": "reassess conflicting views",
            },
            "evidence_requirements": {
                "minimum_evidence_level": "E2",
                "minimum_source_independence_level": "S2",
                "minimum_distinct_verified_operator_count": 2,
            },
            "open_items": [],
        }
        ref = {
            "profile_id": "chain.test.ethereum",
            "profile_version": "0.1.0",
            "profile_hash": compute_chain_profile_hash(profile),
        }
        self.assertIs(resolve_chain_profile([profile], ref, "eip155:1"), profile)
        tampered_ref = dict(ref, profile_hash="0" * 64)
        with self.assertRaises(ProfileResolutionError):
            resolve_chain_profile([profile], tampered_ref, "eip155:1")

    def test_candidate_chain_profile_is_not_production_eligible(self):
        profile = {
            "profile_id": "chain.test.ethereum",
            "profile_version": "0.1.0",
            "status": "candidate",
            "chain_ref": "eip155:1",
        }
        ref = {
            "profile_id": "chain.test.ethereum",
            "profile_version": "0.1.0",
            "profile_hash": compute_chain_profile_hash(profile),
        }
        with self.assertRaises(ProfileResolutionError):
            resolve_chain_profile([profile], ref, "eip155:1")

    def test_chain_profile_must_pin_exact_version_and_chain(self):
        profile = {
            "profile_id": "chain.test.ethereum",
            "profile_version": "0.1.0",
            "status": "frozen",
            "chain_ref": "eip155:1",
            "network_identity": {
                "identity_verification": "verified",
                "genesis_hash": "ab" * 32,
                "genesis_hash_observations": [
                    {"source_url": "https://node-a.example/block/0", "observed_hash": "ab" * 32},
                    {"source_url": "https://node-b.example/block/0", "observed_hash": "ab" * 32},
                ],
            },
            "finality_profile": {"status": "reviewed"},
            "evidence_requirements": {
                "minimum_evidence_level": "E2",
                "minimum_source_independence_level": "S2",
                "minimum_distinct_verified_operator_count": 2,
            },
            "open_items": [],
        }
        ref = {
            "profile_id": "chain.test.ethereum",
            "profile_version": "0.1.1",
            "profile_hash": compute_chain_profile_hash(profile),
        }
        with self.assertRaises(ProfileResolutionError):
            resolve_chain_profile([profile], ref, "eip155:1")
        ref["profile_version"] = "0.1.0"
        with self.assertRaises(ProfileResolutionError):
            resolve_chain_profile([profile], ref, "eip155:56")


if __name__ == "__main__":
    unittest.main()
