import unittest

from reference.evm_transfer import (
    TRANSFER_TOPIC,
    decode_erc20_transfer_candidates,
)


CONTRACT = "0x" + "11" * 20
RECIPIENT = "0x" + "22" * 20
SENDER = "0x" + "33" * 20
TX = "0x" + "aa" * 32


def topic_address(address):
    return "0x" + "00" * 12 + address[2:]


def transfer_log(contract=CONTRACT, recipient=RECIPIENT, amount=1250000):
    return {
        "address": contract,
        "topics": [TRANSFER_TOPIC, topic_address(SENDER), topic_address(recipient)],
        "data": "0x" + amount.to_bytes(32, "big").hex(),
    }


def receipt(logs=None, status="0x1"):
    return {"transactionHash": TX, "status": status,
            "logs": [transfer_log()] if logs is None else logs}


class EvmTransferDecoderTests(unittest.TestCase):
    def decode(self, r=None, recipient=RECIPIENT, amount=1250000):
        return decode_erc20_transfer_candidates(
            receipt() if r is None else r, "eip155:1", CONTRACT, recipient, amount
        )

    def test_exact_transfer_is_decoded(self):
        result = self.decode()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["event_index"], 0)
        self.assertEqual(result[0]["transaction_id"], TX)
        self.assertEqual(result[0]["amount_base_units"], 1250000)

    def test_event_index_is_original_receipt_log_ordinal(self):
        r = receipt(logs=[{"address": CONTRACT, "topics": [], "data": "0x"},
                          transfer_log()])
        self.assertEqual(self.decode(r)[0]["event_index"], 1)

    def test_wrong_asset_recipient_or_amount_does_not_match(self):
        self.assertEqual(self.decode(receipt([transfer_log(contract="0x" + "44" * 20)])), [])
        self.assertEqual(self.decode(recipient="0x" + "55" * 20), [])
        self.assertEqual(self.decode(amount=1250001), [])

    def test_multiple_exact_logs_are_all_returned(self):
        self.assertEqual(len(self.decode(receipt([transfer_log(), transfer_log()]))), 2)

    def test_failed_receipt_is_rejected(self):
        with self.assertRaises(ValueError):
            self.decode(receipt(status="0x0"))

    def test_malformed_indexed_address_padding_is_rejected(self):
        log = transfer_log()
        log["topics"][2] = "0x" + "01" + "00" * 11 + RECIPIENT[2:]
        with self.assertRaises(ValueError):
            self.decode(receipt([log]))

    def test_rejects_non_evm_chain_ref_and_out_of_range_amount(self):
        with self.assertRaises(ValueError):
            decode_erc20_transfer_candidates(
                receipt(), "tron:728126428", CONTRACT, RECIPIENT, 1250000
            )
        with self.assertRaises(ValueError):
            self.decode(amount=2**256)

    def test_wrong_transaction_hash_length_is_rejected(self):
        r = receipt()
        r["transactionHash"] = "0x1234"
        with self.assertRaises(ValueError):
            self.decode(r)


if __name__ == "__main__":
    unittest.main()
