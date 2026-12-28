import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
import urllib.error
import unittest
from datetime import datetime, timezone

from reference.rpc_clients import (
    EVMJSONRPCClient,
    HTTPJSONTransport,
    RPCProtocolError,
    RPCTransportError,
    TRONHTTPClient,
    _NoRedirectHandler,
)


NOW = datetime(2026, 12, 28, 12, 0, 0, tzinfo=timezone.utc)
ROOT = Path(__file__).resolve().parents[1]
RPC_OBSERVATION_SCHEMA = json.loads(
    (ROOT / "schemas/rpc-observation.schema.json").read_text()
)


class FakeTransport:
    def __init__(self, response=None, raw=None):
        self.response = response if response is not None else {"jsonrpc": "2.0", "id": 1, "result": "0x1"}
        self.raw = raw if raw is not None else json.dumps(self.response, separators=(",", ":")).encode()
        self.calls = []

    def validate_url(self, url):
        return None

    def post_json(self, url, payload, headers=None):
        self.calls.append((url, payload, headers or {}))
        return self.raw, self.response


class FakeResponse:
    def __init__(self, raw, status=200):
        self.raw = raw
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit=-1):
        return self.raw if limit < 0 else self.raw[:limit]


class FakeOpener:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.request = None
        self.timeout = None

    def open(self, request, timeout):
        self.request = request
        self.timeout = timeout
        if self.error:
            raise self.error
        return self.response


class RPCClientTests(unittest.TestCase):
    def test_rpc_observation_schema_accepts_evm_and_tron_snapshots(self):
        evm_transport = FakeTransport()
        evm = EVMJSONRPCClient(
            "https://rpc.example", "operator-a",
            transport=evm_transport, clock=lambda: NOW
        ).chain_id()
        Draft202012Validator(
            RPC_OBSERVATION_SCHEMA, format_checker=FormatChecker()
        ).validate(evm)

        tron_transport = FakeTransport({"blockNumber": 10}, b'{"blockNumber":10}')
        tron = TRONHTTPClient(
            "https://api.tron.example", "tron-operator-a",
            transport=tron_transport, clock=lambda: NOW
        ).get_now_block(solidified=True)
        Draft202012Validator(
            RPC_OBSERVATION_SCHEMA, format_checker=FormatChecker()
        ).validate(tron)

    def test_evm_json_rpc_request_and_observation(self):
        transport = FakeTransport()
        client = EVMJSONRPCClient(
            "https://rpc.example",
            "operator-a",
            transport=transport,
            clock=lambda: NOW,
        )
        result = client.chain_id()
        url, request, headers = transport.calls[0]
        self.assertEqual(url, "https://rpc.example")
        self.assertEqual(request, {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "eth_chainId",
            "params": [],
        })
        self.assertEqual(result["response"], "0x1")
        self.assertEqual(result["source_id"], "operator-a")
        self.assertEqual(result["evidence_assurance"], "E1")
        self.assertEqual(result["observed_at"], "2026-12-28T12:00:00Z")
        self.assertEqual(result["raw_response_utf8"], transport.raw.decode())
        self.assertEqual(len(result["response_sha256"]), 64)

    def test_evm_json_rpc_response_id_mismatch_is_rejected(self):
        transport = FakeTransport({"jsonrpc": "2.0", "id": 9, "result": "0x1"})
        client = EVMJSONRPCClient("https://rpc.example", "source-a", transport=transport)
        with self.assertRaises(RPCProtocolError):
            client.chain_id()

    def test_evm_rpc_rejects_methods_outside_supported_namespaces(self):
        client = EVMJSONRPCClient("https://rpc.example", "source-a", transport=FakeTransport())
        with self.assertRaises(ValueError):
            client.call("debug_traceTransaction", [])

    def test_evm_json_rpc_error_is_rejected_without_leaking_message(self):
        transport = FakeTransport({
            "jsonrpc": "2.0",
            "id": 1,
            "error": {"code": -32000, "message": "private provider detail"},
        })
        client = EVMJSONRPCClient("https://rpc.example", "source-a", transport=transport)
        with self.assertRaises(RPCProtocolError) as caught:
            client.chain_id()
        self.assertNotIn("private provider detail", str(caught.exception))

    def test_evm_receipt_and_block_methods_validate_parameters(self):
        transport = FakeTransport()
        client = EVMJSONRPCClient("https://rpc.example", "source-a", transport=transport)
        tx_hash = "0x" + "11" * 32
        client.get_transaction_receipt(tx_hash)
        self.assertEqual(transport.calls[-1][1]["method"], "eth_getTransactionReceipt")
        with self.assertRaises(ValueError):
            client.get_transaction_receipt("0x1234")
        with self.assertRaises(ValueError):
            client.get_block_by_number("0x00")
        with self.assertRaises(ValueError):
            client.get_code("0x" + "00" * 20, "not-a-block-tag")

    def test_transport_requires_https_except_explicit_localhost(self):
        transport = HTTPJSONTransport()
        transport.validate_url("https://rpc.example/v1/key")
        with self.assertRaises(ValueError):
            transport.validate_url("http://rpc.example")
        with self.assertRaises(ValueError):
            transport.validate_url("https://user:pass@rpc.example")
        with self.assertRaises(ValueError):
            transport.validate_url("https://rpc.example/#fragment")
        local = HTTPJSONTransport(allow_insecure_localhost=True)
        local.validate_url("http://localhost:8545")

    def test_transport_posts_bounded_json_and_parses_response(self):
        raw = b'{"ok":true}'
        opener = FakeOpener(FakeResponse(raw))
        transport = HTTPJSONTransport(opener=opener)
        request_raw, parsed = transport.post_json("https://rpc.example", {"a": 1})
        self.assertEqual(request_raw, raw)
        self.assertEqual(parsed, {"ok": True})
        self.assertEqual(opener.request.method, "POST")
        self.assertEqual(json.loads(opener.request.data), {"a": 1})
        self.assertEqual(opener.timeout, 10)

    def test_transport_rejects_oversized_and_invalid_json_responses(self):
        opener = FakeOpener(FakeResponse(b'{"long":"abcdef"}'))
        transport = HTTPJSONTransport(max_response_bytes=5, opener=opener)
        with self.assertRaises(RPCTransportError):
            transport.post_json("https://rpc.example", {})
        opener = FakeOpener(FakeResponse(b'{"x":1,"x":2}'))
        transport = HTTPJSONTransport(opener=opener)
        with self.assertRaises(RPCProtocolError):
            transport.post_json("https://rpc.example", {})

    def test_rpc_transport_preserves_large_exact_integer_fields(self):
        raw = b'{"balance":9007199254740993}'
        opener = FakeOpener(FakeResponse(raw))
        transport = HTTPJSONTransport(opener=opener)
        _, parsed = transport.post_json("https://rpc.example", {})
        self.assertEqual(parsed["balance"], 9007199254740993)

    def test_rpc_transport_rejects_duplicate_keys_floats_and_bom(self):
        for raw in (
            b'{"x":1,"x":2}',
            b'{"x":1.5}',
            b"\xef\xbb\xbf{}",
        ):
            opener = FakeOpener(FakeResponse(raw))
            transport = HTTPJSONTransport(opener=opener)
            with self.subTest(raw=raw):
                with self.assertRaises(RPCProtocolError):
                    transport.post_json("https://rpc.example", {})

    def test_transport_rejects_redirects(self):
        opener = FakeOpener(error=urllib.error.HTTPError(
            "https://rpc.example", 302, "redirect", {}, None
        ))
        transport = HTTPJSONTransport(opener=opener)
        with self.assertRaises(RPCTransportError):
            transport.post_json("https://rpc.example", {})
        self.assertIsNone(_NoRedirectHandler().redirect_request(
            None, None, 302, "redirect", {}, "https://other.example"
        ))

    def test_tron_solidified_and_ordinary_endpoints_are_distinct(self):
        transport = FakeTransport({"ok": True}, b'{"ok":true}')
        client = TRONHTTPClient(
            "https://api.tron.example",
            "tron-provider-a",
            transport=transport,
            clock=lambda: NOW,
        )
        txid = "AB" * 32
        client.get_transaction_info_by_id(txid, solidified=False)
        self.assertEqual(transport.calls[-1][0], "https://api.tron.example/wallet/gettransactioninfobyid")
        self.assertEqual(transport.calls[-1][1], {"value": txid.lower()})
        client.get_transaction_info_by_id(txid, solidified=True)
        self.assertEqual(transport.calls[-1][0], "https://api.tron.example/walletsolidity/gettransactioninfobyid")
        client.get_now_block(solidified=True)
        self.assertEqual(transport.calls[-1][0], "https://api.tron.example/walletsolidity/getnowblock")

    def test_tron_transaction_id_and_base_url_are_strict(self):
        transport = FakeTransport({"ok": True}, b'{"ok":true}')
        client = TRONHTTPClient("https://api.tron.example", "source-a", transport=transport)
        with self.assertRaises(ValueError):
            client.get_transaction_by_id("0x1234")
        with self.assertRaises(ValueError):
            TRONHTTPClient("https://api.tron.example?token=secret", "source-a", transport=transport)

    def test_tron_observation_does_not_claim_finality(self):
        transport = FakeTransport({"blockNumber": 10}, b'{"blockNumber":10}')
        client = TRONHTTPClient(
            "https://api.tron.example", "source-a",
            transport=transport, clock=lambda: NOW
        )
        observation = client.get_now_block(solidified=True)
        self.assertEqual(observation["evidence_assurance"], "E1")
        self.assertEqual(observation["response"]["blockNumber"], 10)


    def test_require_chain_id_accepts_selected_chain_profile(self):
        response = {"jsonrpc": "2.0", "id": 1, "result": "0x1"}
        transport = FakeTransport(response)
        client = EVMJSONRPCClient(
            "https://rpc.example", "operator-a",
            transport=transport, clock=lambda: NOW
        )
        observation = client.require_chain_id(1)
        self.assertEqual(observation["response"], "0x1")

    def test_require_chain_id_rejects_wrong_network(self):
        response = {"jsonrpc": "2.0", "id": 1, "result": "0x38"}
        client = EVMJSONRPCClient(
            "https://rpc.example", "operator-a",
            transport=FakeTransport(response), clock=lambda: NOW
        )
        with self.assertRaisesRegex(RPCProtocolError, "does not match"):
            client.require_chain_id(1)

    def test_require_chain_id_rejects_malformed_rpc_quantity(self):
        response = {"jsonrpc": "2.0", "id": 1, "result": "1"}
        client = EVMJSONRPCClient(
            "https://rpc.example", "operator-a",
            transport=FakeTransport(response), clock=lambda: NOW
        )
        with self.assertRaisesRegex(RPCProtocolError, "canonical RPC quantity"):
            client.require_chain_id(1)

    def test_require_chain_id_rejects_boolean_expected_value(self):
        client = EVMJSONRPCClient(
            "https://rpc.example", "operator-a",
            transport=FakeTransport(), clock=lambda: NOW
        )
        with self.assertRaises(ValueError):
            client.require_chain_id(True)


if __name__ == "__main__":
    unittest.main()
