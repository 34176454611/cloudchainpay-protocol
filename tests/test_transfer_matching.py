import copy
import unittest

from reference.transfer_matching import evaluate_payment_option_candidates


class TransferMatchingTests(unittest.TestCase):
    def setUp(self):
        self.option = {
            "option_id": "eth-usdc",
            "chain_ref": "eip155:1",
            "asset_ref": {
                "standard": "erc20",
                "identifier": "0x" + "a" * 40,
                "profile_id": "asset.usdc.ethereum",
                "profile_version": "0.1.0",
                "profile_hash": "b" * 64,
                "decimals": 6,
            },
            "recipient": "0x" + "c" * 40,
            "amount_base_units": "1000000",
            "binding_profile": "evm-erc20-transfer-v1",
            "finality_profile": "ethereum-finality-v1",
        }
        self.transfer = {
            "chain_ref": "eip155:1",
            "asset_standard": "erc20",
            "asset_identifier": "0x" + "a" * 40,
            "asset_profile_id": "asset.usdc.ethereum",
            "asset_profile_version": "0.1.0",
            "asset_profile_hash": "b" * 64,
            "decimals": 6,
            "recipient": "0x" + "c" * 40,
            "amount_base_units": 1000000,
            "transaction_id": "0x" + "d" * 64,
            "event_index": 2,
            "finalized": True,
            "evidence_level": "E2",
            "source_independence": "S2",
        }

    def test_exact_assetref_match(self):
        result = evaluate_payment_option_candidates([self.option], [self.transfer])
        self.assertEqual(result.status, "MATCHED")
        self.assertEqual(result.option_id, "eth-usdc")

    def test_same_ticker_or_contract_with_different_profile_hash_does_not_match(self):
        changed = copy.deepcopy(self.transfer)
        changed["asset_profile_hash"] = "e" * 64
        self.assertEqual(
            evaluate_payment_option_candidates([self.option], [changed]).status,
            "NO_MATCH",
        )

    def test_wrong_decimals_does_not_match(self):
        changed = copy.deepcopy(self.transfer)
        changed["decimals"] = 18
        self.assertEqual(
            evaluate_payment_option_candidates([self.option], [changed]).status,
            "NO_MATCH",
        )

    def test_unfinalized_exact_candidate_is_indeterminate(self):
        changed = copy.deepcopy(self.transfer)
        changed["finalized"] = False
        self.assertEqual(
            evaluate_payment_option_candidates([self.option], [changed]).status,
            "INDETERMINATE",
        )

    def test_two_exact_candidates_are_ambiguous(self):
        second = copy.deepcopy(self.transfer)
        second["transaction_id"] = "0x" + "e" * 64
        self.assertEqual(
            evaluate_payment_option_candidates([self.option], [self.transfer, second]).status,
            "AMBIGUOUS",
        )

    def test_malformed_candidate_fails_closed(self):
        changed = copy.deepcopy(self.transfer)
        del changed["asset_profile_hash"]
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([self.option], [changed])

    def test_profile_hash_must_be_canonical(self):
        changed = copy.deepcopy(self.option)
        changed["asset_ref"]["profile_hash"] = "A" * 64
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([changed], [self.transfer])

    def test_options_are_alternatives_and_duplicate_ids_rejected(self):
        duplicate = copy.deepcopy(self.option)
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([self.option, duplicate], [self.transfer])


    def test_duplicate_semantic_option_binding_is_rejected(self):
        duplicate = copy.deepcopy(self.option)
        duplicate["option_id"] = "same-payment-different-label"
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([self.option, duplicate], [self.transfer])

    def test_noncanonical_transfer_id_is_rejected(self):
        changed = copy.deepcopy(self.transfer)
        changed["transaction_id"] = "0x" + "D" * 64
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([self.option], [changed])

    def test_malformed_transfer_profile_metadata_is_rejected(self):
        changed = copy.deepcopy(self.transfer)
        changed["asset_profile_version"] = "latest"
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([self.option], [changed])

    def test_non_string_evidence_level_is_rejected(self):
        changed = copy.deepcopy(self.transfer)
        changed["evidence_level"] = []
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([self.option], [changed])

    def test_noncanonical_option_chain_ref_is_rejected(self):
        changed = copy.deepcopy(self.option)
        changed["chain_ref"] = "EIP155:1"
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([changed], [self.transfer])

    def test_amount_above_uint256_is_rejected(self):
        changed = copy.deepcopy(self.option)
        changed["amount_base_units"] = str(2**256)
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([changed], [self.transfer])

    def test_transfer_amount_above_uint256_is_rejected(self):
        changed = copy.deepcopy(self.transfer)
        changed["amount_base_units"] = 2**256
        with self.assertRaises(ValueError):
            evaluate_payment_option_candidates([self.option], [changed])


if __name__ == "__main__":
    unittest.main()
