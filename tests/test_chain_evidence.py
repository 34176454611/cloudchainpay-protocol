import hashlib
import json
import unittest

from reference.chain_evidence import (
    ChainEvidenceError,
    assemble_evm_transfer_candidates,
    assemble_tron_transfer_candidates,
)
from reference.evm_transfer import TRANSFER_TOPIC as EVM_TRANSFER_TOPIC
from reference.tron_transfer import TRANSFER_TOPIC as TRON_TRANSFER_TOPIC


def observation(method, request, response, source="node-a", origin="https://rpc.example"):
    if method.startswith("eth_"):
        envelope = {"jsonrpc": "2.0", "id": request["id"], "result": response}
    else:
        envelope = response
    raw = json.dumps(envelope, separators=(",", ":"), ensure_ascii=False)
    request_raw = json.dumps(request, separators=(",", ":"), ensure_ascii=False).encode()
    return {
        "source_id": source,
        "endpoint_origin": origin,
        "method": method,
        "request": request,
        "request_sha256": hashlib.sha256(request_raw).hexdigest(),
        "response_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "raw_response_utf8": raw,
        "response": response,
        "observed_at": "2026-12-28T12:00:00Z",
        "evidence_assurance": "E1",
    }


def evm_topic_address(address):
    return "0x" + "00" * 12 + address[2:]


def tron_topic_address(address):
    return "0x" + "00" * 12 + address[2:]


class ChainEvidenceAssemblyTests(unittest.TestCase):
    def setUp(self):
        self.contract = "0x" + "11" * 20
        self.recipient = "0x" + "22" * 20
        self.tx = "0x" + "aa" * 32
        self.block_hash = "0x" + "bb" * 32
        self.amount = 1250000
        self.evm_receipt = {
            "transactionHash": self.tx,
            "blockHash": self.block_hash,
            "blockNumber": "0x64",
            "status": "0x1",
            "logs": [{
                "address": self.contract,
                "topics": [
                    EVM_TRANSFER_TOPIC,
                    evm_topic_address("0x" + "33" * 20),
                    evm_topic_address(self.recipient),
                ],
                "data": "0x" + self.amount.to_bytes(32, "big").hex(),
            }],
        }

    def evm_observations(self):
        chain = observation("eth_chainId", {
            "jsonrpc": "2.0", "id": 1, "method": "eth_chainId", "params": []
        }, "0x1")
        receipt = observation("eth_getTransactionReceipt", {
            "jsonrpc": "2.0", "id": 2, "method": "eth_getTransactionReceipt",
            "params": [self.tx]
        }, self.evm_receipt)
        block = observation("eth_getBlockByHash", {
            "jsonrpc": "2.0", "id": 3, "method": "eth_getBlockByHash",
            "params": [self.block_hash, False]
        }, {
            "hash": self.block_hash, "number": "0x64",
            "transactions": [self.tx],
        })
        return chain, receipt, block

    def test_evm_observations_bind_receipt_to_containing_block(self):
        result = assemble_evm_transfer_candidates(
            *self.evm_observations(), 1, "eip155:1", self.contract,
            self.recipient, self.amount,
        )
        self.assertEqual(len(result["candidates"]), 1)
        self.assertEqual(result["candidates"][0]["event_index"], 0)
        self.assertEqual(result["evidence_level"], "E1")
        self.assertEqual(result["source_independence"], "UNKNOWN")
        self.assertFalse(result["finality_satisfied"])
        self.assertEqual(result["finality_assessment"], "UNRESOLVED")

    def test_evm_finalized_tag_is_recorded_but_never_asserted_as_finality(self):
        chain, receipt, block = self.evm_observations()
        finalized = observation("eth_getBlockByNumber", {
            "jsonrpc": "2.0", "id": 4, "method": "eth_getBlockByNumber",
            "params": ["finalized", False]
        }, {"hash": "0x" + "cc" * 32, "number": "0x65", "transactions": []})
        canonical = observation("eth_getBlockByNumber", {
            "jsonrpc": "2.0", "id": 5, "method": "eth_getBlockByNumber",
            "params": ["0x64", False]
        }, {"hash": self.block_hash, "number": "0x64", "transactions": []})
        result = assemble_evm_transfer_candidates(
            chain, receipt, block, 1, "eip155:1", self.contract,
            self.recipient, self.amount, finalized, canonical,
        )
        self.assertEqual(result["finality_assessment"], "ETHEREUM_FINALIZED_TAG_SIGNAL_ONLY")
        self.assertFalse(result["finality_satisfied"])

    def test_evm_receipt_above_finalized_height_is_not_finalized(self):
        chain, receipt, block = self.evm_observations()
        finalized = observation("eth_getBlockByNumber", {
            "jsonrpc": "2.0", "id": 4, "method": "eth_getBlockByNumber",
            "params": ["finalized", False]
        }, {"hash": "0x" + "cc" * 32, "number": "0x63", "transactions": []})
        canonical = observation("eth_getBlockByNumber", {
            "jsonrpc": "2.0", "id": 5, "method": "eth_getBlockByNumber",
            "params": ["0x64", False]
        }, {"hash": self.block_hash, "number": "0x64", "transactions": []})
        result = assemble_evm_transfer_candidates(
            chain, receipt, block, 1, "eip155:1", self.contract,
            self.recipient, self.amount, finalized, canonical,
        )
        self.assertEqual(result["finality_assessment"], "NOT_YET_FINALIZED")
        self.assertFalse(result["finality_satisfied"])

    def test_evm_finality_observations_must_be_supplied_as_pair(self):
        chain, receipt, block = self.evm_observations()
        finalized = observation("eth_getBlockByNumber", {
            "jsonrpc": "2.0", "id": 4, "method": "eth_getBlockByNumber",
            "params": ["finalized", False]
        }, {"hash": "0x" + "cc" * 32, "number": "0x65", "transactions": []})
        with self.assertRaises(ChainEvidenceError):
            assemble_evm_transfer_candidates(
                chain, receipt, block, 1, "eip155:1", self.contract,
                self.recipient, self.amount, finalized,
            )

    def test_evm_rejects_block_hash_mismatch(self):
        chain, receipt, block = self.evm_observations()
        block["response"]["hash"] = "0x" + "cc" * 32
        block["raw_response_utf8"] = json.dumps({
            "jsonrpc": "2.0", "id": 3, "result": block["response"]
        }, separators=(",", ":"))
        block["response_sha256"] = hashlib.sha256(block["raw_response_utf8"].encode()).hexdigest()
        with self.assertRaises(ChainEvidenceError):
            assemble_evm_transfer_candidates(
                chain, receipt, block, 1, "eip155:1", self.contract,
                self.recipient, self.amount,
            )

    def test_evm_rejects_different_observation_sources(self):
        chain, receipt, block = self.evm_observations()
        block["source_id"] = "another-node"
        with self.assertRaises(ChainEvidenceError):
            assemble_evm_transfer_candidates(
                chain, receipt, block, 1, "eip155:1", self.contract,
                self.recipient, self.amount,
            )

    def test_evm_rejects_non_string_receipt_transaction_hash(self):
        chain, receipt, block = self.evm_observations()
        receipt["response"]["transactionHash"] = None
        receipt["raw_response_utf8"] = json.dumps({
            "jsonrpc": "2.0", "id": 2, "result": receipt["response"]
        }, separators=(",", ":"))
        receipt["response_sha256"] = hashlib.sha256(receipt["raw_response_utf8"].encode()).hexdigest()
        with self.assertRaises(ChainEvidenceError):
            assemble_evm_transfer_candidates(
                chain, receipt, block, 1, "eip155:1", self.contract,
                self.recipient, self.amount,
            )

    def test_evm_rejects_non_string_block_request_hash(self):
        chain, receipt, block = self.evm_observations()
        block["request"]["params"][0] = None
        block["raw_response_utf8"] = json.dumps({
            "jsonrpc": "2.0", "id": 3, "result": block["response"]
        }, separators=(",", ":"))
        block["request_sha256"] = hashlib.sha256(
            json.dumps(block["request"], separators=(",", ":")).encode()
        ).hexdigest()
        with self.assertRaises(ChainEvidenceError):
            assemble_evm_transfer_candidates(
                chain, receipt, block, 1, "eip155:1", self.contract,
                self.recipient, self.amount,
            )

    def test_evm_rejects_chain_id_mismatch(self):
        chain, receipt, block = self.evm_observations()
        with self.assertRaises(ChainEvidenceError):
            assemble_evm_transfer_candidates(
                chain, receipt, block, 56, "eip155:56", self.contract,
                self.recipient, self.amount,
            )

    def test_tron_binds_transaction_body_to_solidified_info(self):
        txid = "aa" * 32
        contract = "41" + "11" * 20
        recipient = "41" + "22" * 20
        transaction = observation("/wallet/gettransactionbyid", {
            "value": txid, "visible": False
        }, {"txID": txid, "raw_data": {"contract": []}})
        info = observation("/walletsolidity/gettransactioninfobyid", {
            "value": txid
        }, {
            "id": txid, "blockNumber": 12345, "result": "SUCCESS",
            "receipt": {"result": "SUCCESS"},
            "log": [{
                "address": contract,
                "topics": [
                    TRON_TRANSFER_TOPIC,
                    tron_topic_address("41" + "33" * 20),
                    tron_topic_address(recipient),
                ],
                "data": "0x" + self.amount.to_bytes(32, "big").hex(),
            }],
        })
        result = assemble_tron_transfer_candidates(
            transaction, info, "tron:728126428", contract, recipient, self.amount
        )
        self.assertEqual(len(result["candidates"]), 1)
        self.assertEqual(result["block_number"], 12345)
        self.assertEqual(result["finality_assessment"], "SOLIDIFIED_ENDPOINT_SIGNAL_ONLY")
        self.assertFalse(result["finality_satisfied"])

    def test_tron_rejects_mismatched_transaction_ids(self):
        txid = "aa" * 32
        transaction = observation("/wallet/gettransactionbyid", {
            "value": txid, "visible": False
        }, {"txID": txid, "raw_data": {"contract": []}})
        info = observation("/walletsolidity/gettransactioninfobyid", {
            "value": "bb" * 32
        }, {"id": "bb" * 32, "blockNumber": 1, "receipt": {"result": "SUCCESS"}, "log": []})
        with self.assertRaises(ChainEvidenceError):
            assemble_tron_transfer_candidates(
                transaction, info, "tron:728126428", "41" + "11" * 20,
                "41" + "22" * 20, 1,
            )


if __name__ == "__main__":
    unittest.main()
