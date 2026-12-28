import unittest

from reference.verifier import PaymentOption, Transfer, evaluate_options, claim_once


class VerifierModelTests(unittest.TestCase):
    def setUp(self):
        self.option = PaymentOption("tron-usdt", "tron:mainnet", "trc20:TOKEN",
                                    "TRecipient", 1000)
        self.transfer = Transfer("tron:mainnet", "trc20:TOKEN", "TRecipient",
                                 1000, "tx-1", 2, True, "E2", "S2")

    def test_exact_match(self):
        self.assertEqual(evaluate_options([self.option], [self.transfer]).status, "MATCHED")

    def test_wrong_amount(self):
        t = Transfer("tron:mainnet", "trc20:TOKEN", "TRecipient", 999,
                     "tx-1", 2, True, "E2", "S2")
        self.assertEqual(evaluate_options([self.option], [t]).status, "NO_MATCH")

    def test_wrong_chain(self):
        t = Transfer("ethereum:mainnet", "trc20:TOKEN", "TRecipient", 1000,
                     "tx-1", 2, True, "E2", "S2")
        self.assertEqual(evaluate_options([self.option], [t]).status, "NO_MATCH")

    def test_unfinalized(self):
        t = Transfer("tron:mainnet", "trc20:TOKEN", "TRecipient", 1000,
                     "tx-1", 2, False, "E2", "S2")
        self.assertEqual(evaluate_options([self.option], [t]).status, "INDETERMINATE")

    def test_ambiguous(self):
        t2 = Transfer("tron:mainnet", "trc20:TOKEN", "TRecipient", 1000,
                      "tx-2", 1, True, "E2", "S2")
        self.assertEqual(evaluate_options([self.option], [self.transfer, t2]).status,
                         "AMBIGUOUS")

    def test_unresolved_matching_candidate_prevents_unique_match(self):
        pending = Transfer("tron:mainnet", "trc20:TOKEN", "TRecipient", 1000,
                           "tx-2", 1, False, "E2", "S2")
        self.assertEqual(
            evaluate_options([self.option], [self.transfer, pending]).status,
            "INDETERMINATE",
        )

    def test_source_independence_below_threshold(self):
        t = Transfer("tron:mainnet", "trc20:TOKEN", "TRecipient", 1000,
                     "tx-1", 2, True, "E3", "S1")
        self.assertEqual(evaluate_options([self.option], [t],
                                          min_independence="S2").status, "INDETERMINATE")

    def test_unknown_source_independence(self):
        t = Transfer("tron:mainnet", "trc20:TOKEN", "TRecipient", 1000,
                     "tx-1", 2, True, "E3", "UNKNOWN")
        self.assertEqual(evaluate_options([self.option], [t],
                                          min_independence="S2").status, "INDETERMINATE")

    def test_claim_once(self):
        pids, locators = set(), set()
        locator = ("tron:mainnet", "tx-1", 2)
        self.assertTrue(claim_once("ccp1_a", locator, pids, locators))
        self.assertFalse(claim_once("ccp1_a", ("tron:mainnet", "tx-2", 0), pids, locators))
        self.assertFalse(claim_once("ccp1_b", locator, pids, locators))

    def test_claim_key_is_chain_scoped(self):
        pids, locators = set(), set()
        self.assertTrue(claim_once("ccp1_a", ("tron:mainnet", "tx-1", 0), pids, locators))
        self.assertTrue(claim_once("ccp1_b", ("ethereum:mainnet", "tx-1", 0), pids, locators))


if __name__ == '__main__':
    unittest.main()
