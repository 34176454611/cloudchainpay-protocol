import copy
import unittest

from reference.registry_encoding import keccak256
from reference.registry_events import bind_registry_identity_event, decode_registry_log, verify_registry_log_in_receipt, verify_registry_log_in_receipt


REGISTRY = "0x" + "12" * 20
BLOCK_HASH = "0x" + "ab" * 32
TX_HASH = "0x" + "cd" * 32


def word(value):
    if isinstance(value, str) and value.startswith("0x"):
        raw = bytes.fromhex(value[2:])
        if len(raw) == 20:
            return b"\x00" * 12 + raw
        return raw
    return int(value).to_bytes(32, "big")


def make_log(signature, indexed=(), data=(), address=REGISTRY, removed=False):
    topics = ["0x" + keccak256(signature.encode("ascii")).hex()]
    topics.extend("0x" + word(value).hex() for value in indexed)
    return {
        "address": address,
        "topics": topics,
        "data": "0x" + b"".join(word(value) for value in data).hex(),
        "blockNumber": "0x10",
        "blockHash": BLOCK_HASH,
        "transactionHash": TX_HASH,
        "transactionIndex": "0x2",
        "logIndex": "0x3",
        "removed": removed,
    }


class RegistryEventDecoderTests(unittest.TestCase):
    def decode(self, log):
        return decode_registry_log(log, REGISTRY, 1)

    def test_payment_registered_decodes_exact_fields(self):
        log = make_log(
            "PaymentRegistered(bytes32,bytes32,bytes32,bytes32,uint64,uint32)",
            indexed=("0x" + "01" * 32, "0x" + "02" * 32),
            data=("0x" + "03" * 32, "0x" + "04" * 32, 1700000000, 7),
        )
        result = self.decode(log)
        self.assertEqual(result["event_type"], "PaymentRegistered")
        self.assertEqual(result["payment_id_hash"], "01" * 32)
        self.assertEqual(result["merchant_id_hash"], "02" * 32)
        self.assertEqual(result["intent_hash"], "03" * 32)
        self.assertEqual(result["options_commitment"], "04" * 32)
        self.assertEqual(result["expires_at"], 1700000000)
        self.assertEqual(result["authority_epoch"], 7)
        self.assertEqual(result["block_number"], 16)

    def test_settlement_claimed_decodes_indexed_claimant(self):
        log = make_log(
            "SettlementClaimed(bytes32,bytes32,bytes32,address,uint32)",
            indexed=("0x" + "11" * 32, "0x" + "22" * 32, "0x" + "33" * 20),
            data=("0x" + "44" * 32, 2),
        )
        result = self.decode(log)
        self.assertEqual(result["event_type"], "SettlementClaimed")
        self.assertEqual(result["transfer_locator_hash"], "22" * 32)
        self.assertEqual(result["claimant"], "0x" + "33" * 20)
        self.assertEqual(result["option_id_hash"], "44" * 32)
        self.assertEqual(result["authority_epoch"], 2)

    def test_replacement_link_decodes_enum_and_block_number(self):
        log = make_log(
            "PaymentIntentReplacementLinked(bytes32,bytes32,bytes32,bytes32,bytes32,uint8,uint64)",
            indexed=("0x" + "01" * 32, "0x" + "02" * 32, "0x" + "03" * 32),
            data=("0x" + "04" * 32, "0x" + "05" * 32, 1, 16),
        )
        result = self.decode(log)
        self.assertEqual(result["previous_registration_state"], {"value": 1, "name": "REGISTERED"})
        self.assertEqual(result["link_block_number"], 16)

    def test_replacement_link_rejects_non_replaceable_previous_states(self):
        for status in (0, 3, 4, 5, 6):
            log = make_log(
                "PaymentIntentReplacementLinked(bytes32,bytes32,bytes32,bytes32,bytes32,uint8,uint64)",
                indexed=("0x" + "01" * 32, "0x" + "02" * 32, "0x" + "03" * 32),
                data=("0x" + "04" * 32, "0x" + "05" * 32, status, 16),
            )
            with self.subTest(status=status):
                with self.assertRaises(ValueError):
                    self.decode(log)

    def test_merchant_authority_registered_decodes_address_padding(self):
        log = make_log(
            "MerchantAuthorityRegistered(bytes32,address,uint32,uint64,bytes32)",
            indexed=("0x" + "aa" * 32, "0x" + "bb" * 20),
            data=(3, 4, "0x" + "cc" * 32),
        )
        result = self.decode(log)
        self.assertEqual(result["authority_address"], "0x" + "bb" * 20)
        self.assertEqual(result["identity_version"], 4)

    def test_rejects_zero_registry_address_and_invalid_chain_id(self):
        log = make_log(
            "PaymentExpired(bytes32)",
            indexed=("0x" + "11" * 32,),
            address="0x" + "00" * 20,
        )
        with self.assertRaises(ValueError):
            decode_registry_log(log, "0x" + "00" * 20, 1)
        with self.assertRaises(ValueError):
            decode_registry_log(log, REGISTRY, 0)
        with self.assertRaises(ValueError):
            decode_registry_log(log, REGISTRY, 2**256)

    def test_registry_log_must_be_present_in_successful_receipt(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x1",
            "transactionHash": log["transactionHash"],
            "blockHash": log["blockHash"],
            "blockNumber": log["blockNumber"],
            "logs": [log],
        }
        decoded = verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)
        self.assertEqual(decoded["event_type"], "PaymentExpired")

    def test_registry_log_receipt_binding_rejects_failed_receipt(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x0",
            "transactionHash": log["transactionHash"],
            "blockHash": log["blockHash"],
            "blockNumber": log["blockNumber"],
            "logs": [log],
        }
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)

    def test_registry_log_receipt_binding_rejects_wrong_transaction_or_block(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x1",
            "transactionHash": "0x" + "aa" * 32,
            "blockHash": log["blockHash"],
            "blockNumber": log["blockNumber"],
            "logs": [log],
        }
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)
        receipt["transactionHash"] = log["transactionHash"]
        receipt["blockHash"] = "0x" + "bb" * 32
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)

    def test_registry_log_receipt_binding_rejects_missing_or_duplicate_log(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x1",
            "transactionHash": log["transactionHash"],
            "blockHash": log["blockHash"],
            "blockNumber": log["blockNumber"],
            "logs": [],
        }
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)
        receipt["logs"] = [log, copy.deepcopy(log)]
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)

    def test_all_remaining_registry_event_layouts_decode(self):
        cases = [
            (
                "MerchantIdentityRecordUpdated(bytes32,bytes32,bytes32,uint64,uint32)",
                ("0x" + "01" * 32,),
                ("0x" + "02" * 32, "0x" + "03" * 32, 4, 2),
            ),
            (
                "PaymentRecipientReserved(bytes32,bytes32)",
                ("0x" + "01" * 32, "0x" + "02" * 32),
                (),
            ),
            (
                "PaymentCancelled(bytes32,bytes32)",
                ("0x" + "01" * 32,),
                ("0x" + "02" * 32,),
            ),
            (
                "PaymentSuperseded(bytes32,bytes32)",
                ("0x" + "01" * 32, "0x" + "02" * 32),
                (),
            ),
            (
                "PaymentInvalidated(bytes32,bytes32)",
                ("0x" + "01" * 32,),
                ("0x" + "02" * 32,),
            ),
            (
                "SettlementClaimInvalidated(bytes32,bytes32,bytes32)",
                ("0x" + "01" * 32, "0x" + "02" * 32),
                ("0x" + "03" * 32,),
            ),
        ]
        for signature, indexed, data in cases:
            with self.subTest(event=signature):
                decoded = self.decode(make_log(signature, indexed=indexed, data=data))
                self.assertEqual(decoded["event_type"], signature.split("(")[0])

    def test_zero_block_and_transaction_hashes_are_rejected(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        log["blockHash"] = "0x" + "00" * 32
        with self.assertRaises(ValueError):
            self.decode(log)
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        log["transactionHash"] = "0x" + "00" * 32
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_wrong_registry_address_is_rejected(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        with self.assertRaises(ValueError):
            decode_registry_log(log, "0x" + "99" * 20, 1)

    def test_removed_log_is_rejected(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,), removed=True)
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_unknown_event_signature_is_rejected(self):
        log = make_log("NotARegistryEvent(bytes32)", indexed=("0x" + "11" * 32,))
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_nonzero_address_padding_is_rejected(self):
        log = make_log("MerchantAuthorityRegistered(bytes32,address,uint32,uint64,bytes32)",
                       indexed=("0x" + "aa" * 32, "0x" + "bb" * 20))
        topics = list(log["topics"])
        topics[2] = "0x" + "01" + "00" * 11 + "bb" * 20
        log["topics"] = topics
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_uint_width_overflow_is_rejected(self):
        log = make_log("PaymentRegistered(bytes32,bytes32,bytes32,bytes32,uint64,uint32)",
                       indexed=("0x" + "01" * 32, "0x" + "02" * 32),
                       data=("0x" + "03" * 32, "0x" + "04" * 32, 1, 1 << 32))
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_data_word_count_is_exact(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        log["data"] = "0x" + "00" * 32
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_identity_event_binding_normalizes_authority_rotation(self):
        log = make_log(
            "MerchantAuthorityRotated(bytes32,address,address,uint32,uint64,bytes32)",
            indexed=("0x" + "aa" * 32, "0x" + "bb" * 20, "0x" + "cc" * 20),
            data=(4, 5, "0x" + "dd" * 32),
        )
        decoded = self.decode(log)
        bound = bind_registry_identity_event(decoded, "ee" * 32)
        self.assertEqual(bound["authority_address"], "0x" + "cc" * 20)
        self.assertEqual(bound["authority_status"], "ACTIVE")
        self.assertEqual(bound["registry_namespace_id"], "ee" * 32)

    def test_identity_event_binding_normalizes_revocation(self):
        log = make_log(
            "MerchantAuthorityRevoked(bytes32,address,uint32,uint64,bytes32,bytes32)",
            indexed=("0x" + "aa" * 32, "0x" + "bb" * 20),
            data=(4, 5, "0x" + "dd" * 32, "0x" + "ff" * 32),
        )
        bound = bind_registry_identity_event(self.decode(log), "ee" * 32)
        self.assertEqual(bound["authority_address"], "0x" + "bb" * 20)
        self.assertEqual(bound["authority_status"], "REVOKED")

    def test_identity_event_binding_rejects_zero_namespace(self):
        log = make_log(
            "MerchantAuthorityRegistered(bytes32,address,uint32,uint64,bytes32)",
            indexed=("0x" + "aa" * 32, "0x" + "bb" * 20),
            data=(1, 1, "0x" + "dd" * 32),
        )
        with self.assertRaises(ValueError):
            bind_registry_identity_event(self.decode(log), "0" * 64)

    def test_replacement_link_block_number_must_match_log_block(self):
        log = make_log(
            "PaymentIntentReplacementLinked(bytes32,bytes32,bytes32,bytes32,bytes32,uint8,uint64)",
            indexed=("0x" + "01" * 32, "0x" + "02" * 32, "0x" + "03" * 32),
            data=("0x" + "04" * 32, "0x" + "05" * 32, 1, 17),
        )
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_removed_flag_must_be_boolean_false_when_present(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        log["removed"] = "false"
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_invalid_rpc_quantities_are_rejected(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        log["logIndex"] = "3"
        with self.assertRaises(ValueError):
            self.decode(log)


    def test_rpc_quantity_above_uint256_is_rejected(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        log["blockNumber"] = hex(1 << 256)
        with self.assertRaises(ValueError):
            self.decode(log)

    def test_previous_registration_state_enum_out_of_range_is_rejected(self):
        log = make_log(
            "PaymentIntentReplacementLinked(bytes32,bytes32,bytes32,bytes32,bytes32,uint8,uint64)",
            indexed=("0x" + "01" * 32, "0x" + "02" * 32, "0x" + "03" * 32),
            data=("0x" + "04" * 32, "0x" + "05" * 32, 7, 12345),
        )
        with self.assertRaises(ValueError):
            self.decode(log)


    def test_registry_log_must_match_successful_transaction_receipt(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x1",
            "transactionHash": TX_HASH,
            "blockHash": BLOCK_HASH,
            "blockNumber": "0x10",
            "logs": [log],
        }
        decoded = verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)
        self.assertEqual(decoded["event_type"], "PaymentExpired")

    def test_registry_log_rejects_failed_transaction_receipt(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x0",
            "transactionHash": TX_HASH,
            "blockHash": BLOCK_HASH,
            "blockNumber": "0x10",
            "logs": [log],
        }
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)

    def test_registry_log_must_appear_exactly_once_in_receipt(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x1",
            "transactionHash": TX_HASH,
            "blockHash": BLOCK_HASH,
            "blockNumber": "0x10",
            "logs": [],
        }
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)

    def test_registry_log_and_receipt_transaction_hash_must_match(self):
        log = make_log("PaymentExpired(bytes32)", indexed=("0x" + "11" * 32,))
        receipt = {
            "status": "0x1",
            "transactionHash": "0x" + "ee" * 32,
            "blockHash": BLOCK_HASH,
            "blockNumber": "0x10",
            "logs": [log],
        }
        with self.assertRaises(ValueError):
            verify_registry_log_in_receipt(log, receipt, REGISTRY, 1)


if __name__ == "__main__":
    unittest.main()
