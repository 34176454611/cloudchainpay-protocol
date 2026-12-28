import copy
import unittest

from reference.registry_claim_verification import (
    RegistryClaimVerificationError,
    verify_registry_claim_history,
)
from reference.registry_encoding import keccak256


REGISTRY = "0x" + "12" * 20
BLOCK_HASH = "0x" + "ab" * 32
PAYMENT = "01" * 32
MERCHANT = "02" * 32
LOCATOR = "03" * 32
OPTION = "04" * 32
CLAIMANT = "0x" + "55" * 20


def word(value):
    if isinstance(value, str):
        raw_hex = value[2:] if value.startswith("0x") else value
        if len(raw_hex) in (40, 64) and all(ch in "0123456789abcdefABCDEF" for ch in raw_hex):
            raw = bytes.fromhex(raw_hex)
            if len(raw) == 20:
                return b"\x00" * 12 + raw
            return raw
    return int(value).to_bytes(32, "big")

def record(signature, indexed, data, tx_byte, log_index, block=16):
    tx_hash = "0x" + f"{tx_byte:02x}" * 32
    log = {
        "address": REGISTRY,
        "topics": ["0x" + keccak256(signature.encode("ascii")).hex()]
                  + ["0x" + word(value).hex() for value in indexed],
        "data": "0x" + b"".join(word(value) for value in data).hex(),
        "blockNumber": hex(block),
        "blockHash": BLOCK_HASH,
        "transactionHash": tx_hash,
        "transactionIndex": "0x0",
        "logIndex": hex(log_index),
        "removed": False,
    }
    receipt = {
        "status": "0x1",
        "transactionHash": tx_hash,
        "blockHash": BLOCK_HASH,
        "blockNumber": hex(block),
        "logs": [log],
    }
    return {"log": log, "receipt": receipt}


def baseline():
    return [
        record(
            "PaymentRegistered(bytes32,bytes32,bytes32,bytes32,uint64,uint32)",
            (PAYMENT, MERCHANT),
            ("0x" + "66" * 32, "0x" + "77" * 32, 1900000000, 1),
            0x10, 1,
        ),
        record(
            "SettlementClaimed(bytes32,bytes32,bytes32,address,uint32)",
            (PAYMENT, LOCATOR, CLAIMANT),
            (OPTION, 1),
            0x11, 2,
        ),
    ]


def verify(records, **overrides):
    args = {
        "expected_chain_id": 1,
        "expected_registry_address": REGISTRY,
        "expected_registry_namespace_id": "aa" * 32,
        "expected_payment_id_hash": PAYMENT,
        "expected_merchant_id_hash": MERCHANT,
        "expected_intent_hash": "66" * 32,
        "expected_transfer_locator_hash": LOCATOR,
        "expected_option_id_hash": OPTION,
        "expected_claimant": CLAIMANT,
        "history_complete": True,
        "namespace_identity_verified": True,
        "canonical_finality_verified": True,
    }
    args.update(overrides)
    return verify_registry_claim_history(records, **args)


class RegistryClaimVerificationTests(unittest.TestCase):
    def test_consistent_claim_never_calls_it_verified(self):
        result = verify(baseline())
        self.assertEqual(result["status"], "CONSISTENT")
        self.assertEqual(result["protocol_outcome"], "NOT_ESTABLISHED")
        self.assertEqual(result["claim_status"], "CLAIMED")

    def test_missing_external_gates_force_indeterminate(self):
        result = verify(baseline(), history_complete=False)
        self.assertEqual(result["status"], "INDETERMINATE")
        self.assertFalse(result["external_gates"]["complete_namespace_history"])

    def test_namespace_or_finality_gate_missing_is_indeterminate(self):
        self.assertEqual(
            verify(baseline(), namespace_identity_verified=False)["status"],
            "INDETERMINATE",
        )
        self.assertEqual(
            verify(baseline(), canonical_finality_verified=False)["status"],
            "INDETERMINATE",
        )

    def test_payment_id_mismatch_rejected(self):
        records = baseline()
        records[1]["log"]["topics"][1] = "0x" + ("99" * 32)
        records[1]["receipt"]["logs"][0]["topics"][1] = records[1]["log"]["topics"][1]
        with self.assertRaises(RegistryClaimVerificationError):
            verify(records)

    def test_merchant_or_intent_hash_mismatch_rejected(self):
        with self.assertRaises(RegistryClaimVerificationError):
            verify(baseline(), expected_merchant_id_hash="99" * 32)
        with self.assertRaises(RegistryClaimVerificationError):
            verify(baseline(), expected_intent_hash="99" * 32)

    def test_locator_mismatch_rejected(self):
        with self.assertRaises(RegistryClaimVerificationError):
            verify(baseline(), expected_transfer_locator_hash="99" * 32)

    def test_option_and_claimant_mismatch_rejected(self):
        with self.assertRaises(RegistryClaimVerificationError):
            verify(baseline(), expected_option_id_hash="99" * 32)
        with self.assertRaises(RegistryClaimVerificationError):
            verify(baseline(), expected_claimant="0x" + "99" * 20)

    def test_failed_receipt_rejected(self):
        records = baseline()
        records[1]["receipt"]["status"] = "0x0"
        with self.assertRaises(RegistryClaimVerificationError):
            verify(records)

    def test_duplicate_payment_claim_rejected(self):
        records = baseline()
        duplicate = copy.deepcopy(records[1])
        duplicate["log"]["logIndex"] = "0x3"
        duplicate["receipt"]["logs"][0]["logIndex"] = "0x3"
        duplicate["log"]["transactionHash"] = "0x" + "12" * 32
        duplicate["receipt"]["transactionHash"] = duplicate["log"]["transactionHash"]
        records.append(duplicate)
        with self.assertRaises(RegistryClaimVerificationError):
            verify(records)

    def test_same_locator_claimed_by_another_payment_rejected(self):
        records = baseline()
        conflict = record(
            "SettlementClaimed(bytes32,bytes32,bytes32,address,uint32)",
            ("0x" + "88" * 32, LOCATOR, CLAIMANT),
            (OPTION, 1),
            0x12, 3,
        )
        records.append(conflict)
        with self.assertRaises(RegistryClaimVerificationError):
            verify(records)

    def test_claim_invalidation_consumes_locator_and_is_reported(self):
        records = baseline()
        records.append(record(
            "SettlementClaimInvalidated(bytes32,bytes32,bytes32)",
            (PAYMENT, LOCATOR),
            ("0x" + "99" * 32,),
            0x12, 3,
        ))
        result = verify(records)
        self.assertEqual(result["claim_status"], "INVALIDATED")

    def test_invalidation_before_claim_rejected(self):
        records = baseline()
        invalidation = record(
            "SettlementClaimInvalidated(bytes32,bytes32,bytes32)",
            (PAYMENT, LOCATOR),
            ("0x" + "99" * 32,),
            0x12, 1,
        )
        records[0]["log"]["logIndex"] = "0x0"
        records[0]["receipt"]["logs"][0]["logIndex"] = "0x0"
        records[1]["log"]["logIndex"] = "0x2"
        records[1]["receipt"]["logs"][0]["logIndex"] = "0x2"
        records.append(invalidation)
        with self.assertRaises(RegistryClaimVerificationError):
            verify(records)

    def test_out_of_order_event_records_rejected(self):
        records = baseline()
        records.reverse()
        with self.assertRaises(RegistryClaimVerificationError):
            verify(records)

    def test_wrong_registry_rejected(self):
        records = baseline()
        records[0]["log"]["address"] = "0x" + "99" * 20
        with self.assertRaises(RegistryClaimVerificationError):
            verify(records)

    def test_non_boolean_gate_rejected(self):
        with self.assertRaises(ValueError):
            verify(baseline(), history_complete="yes")


if __name__ == "__main__":
    unittest.main()
