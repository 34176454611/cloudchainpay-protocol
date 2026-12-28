import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INTERFACE = (ROOT / "contracts/ICloudChainPayRegistryV0_1.sol").read_text()
IMPLEMENTATION = (ROOT / "contracts/CloudChainPayRegistryV0_1.sol").read_text()


class RegistryGovernanceInterfaceTests(unittest.TestCase):
    def test_draft_interface_has_no_global_admin_or_pause_surface(self):
        forbidden = (
            "function owner(",
            "function pause(",
            "function unpause(",
            "function upgradeTo(",
            "function setAdmin(",
            "function setGuardian(",
            "function setPauseAuthority(",
            "function releaseRecipientReservation(",
            "function releaseTransferLocator(",
            "function selfdestruct(",
            "delegatecall",
        )
        for source_name, source in (("interface", INTERFACE), ("implementation", IMPLEMENTATION)):
            for token in forbidden:
                with self.subTest(source=source_name, token=token):
                    self.assertNotIn(token, source)

    def test_merchant_authority_actions_are_explicitly_scoped(self):
        self.assertIn("function registerPayment(", INTERFACE)
        self.assertIn("function claimSettlement(", INTERFACE)
        self.assertIn("function cancelPayment(", INTERFACE)
        self.assertIn("function replacePayment(", INTERFACE)
        self.assertIn("function invalidateSettlementClaim(", INTERFACE)
        self.assertIn("constructor()", IMPLEMENTATION)
        self.assertIn("function registerMerchant(", IMPLEMENTATION)
        self.assertIn("function updateMerchantIdentityRecord(", IMPLEMENTATION)
        self.assertIn("function getMerchantIdentityRecord(", IMPLEMENTATION)
        self.assertIn("identityRecordHash", IMPLEMENTATION)
        self.assertIn("identityVersion", IMPLEMENTATION)
        self.assertIn("function replacePayment(", IMPLEMENTATION)
        self.assertIn("function claimSettlement(", IMPLEMENTATION)
        self.assertNotIn("onlyOwner", IMPLEMENTATION)
        self.assertNotIn("delegatecall", IMPLEMENTATION)


if __name__ == "__main__":
    unittest.main()
