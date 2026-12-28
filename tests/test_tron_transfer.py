import unittest

from reference.tron_transfer import (
    TRANSFER_TOPIC,
    decode_trc20_transfer_candidates,
)


CONTRACT = "41" + "11" * 20
RECIPIENT = "41" + "22" * 20
SENDER = "33" * 20
TXID = "aa" * 32


def topic_address(address20):
    return "0x" + "00" * 12 + address20


def transfer_log(contract=CONTRACT, recipient=RECIPIENT, amount=1250000):
    return {
        "address": contract,
        "topics": [
            TRANSFER_TOPIC,
            topic_address(SENDER),
            topic_address(recipient[2:]),
        ],
        "data": "0x" + amount.to_bytes(32, "big").hex(),
    }


def info(logs=None, result="SUCCESS", tx_result="SUCCESS"):
    return {
        "id": TXID,
        "result": tx_result,
        "receipt": {"result": result},
        "log": [transfer_log()] if logs is None else logs,
    }


class TronTransferDecoderTests(unittest.TestCase):
    def decode(self, transaction=None, recipient=RECIPIENT, amount=1250000):
        return decode_trc20_transfer_candidates(
            info() if transaction is None else transaction,
            "tron:728126428",
            CONTRACT,
            recipient,
            amount,
        )

    def test_exact_transfer_is_decoded(self):
        result = self.decode()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["event_index"], 0)
        self.assertEqual(result[0]["transaction_id"], TXID)
        self.assertEqual(result[0]["amount_base_units"], 1250000)

    def test_event_index_is_original_transaction_info_log_ordinal(self):
        result = self.decode(info(logs=[{"topics": [], "address": CONTRACT, "data": "0x"},
                                        transfer_log()]))
        self.assertEqual(result[0]["event_index"], 1)

    def test_wrong_contract_recipient_or_amount_does_not_match(self):
        self.assertEqual(self.decode(info(logs=[transfer_log(contract="41" + "44" * 20)])), [])
        self.assertEqual(self.decode(recipient="41" + "55" * 20), [])
        self.assertEqual(self.decode(amount=1250001), [])

    def test_multiple_exact_logs_are_all_returned(self):
        self.assertEqual(len(self.decode(info(logs=[transfer_log(), transfer_log()]))), 2)

    def test_failed_execution_is_rejected(self):
        with self.assertRaises(ValueError):
            self.decode(info(result="FAILED"))
        with self.assertRaises(ValueError):
            self.decode(info(tx_result="FAILED"))

    def test_malformed_topic_padding_is_rejected(self):
        log = transfer_log()
        log["topics"][2] = "0x" + "01" + "00" * 11 + RECIPIENT[2:]
        with self.assertRaises(ValueError):
            self.decode(info(logs=[log]))

    def test_official_tron_usdt_address_base58check_decodes(self):
        result = self.decode(
            info(),
            recipient=RECIPIENT,
        )
        self.assertEqual(len(result), 1)
        # The decoder's address parser accepts the canonical issuer address form.
        from reference.tron_transfer import _tron_address_bytes
        self.assertEqual(
            _tron_address_bytes("TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t", "asset"),
            bytes.fromhex("41a614f803b6fd780986a42c78ec9c7f77e6ded13c"),
        )

    def test_rejects_non_tron_chain_ref_and_out_of_range_amount(self):
        with self.assertRaises(ValueError):
            decode_trc20_transfer_candidates(
                info(), "eip155:1", CONTRACT, RECIPIENT, 1250000
            )
        with self.assertRaises(ValueError):
            self.decode(amount=2**256)

    def test_invalid_base58check_checksum_is_rejected(self):
        from reference.tron_transfer import _tron_address_bytes
        with self.assertRaises(ValueError):
            _tron_address_bytes("TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6u", "asset")


if __name__ == "__main__":
    unittest.main()
