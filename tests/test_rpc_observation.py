import copy
import hashlib
import json
import unittest

from reference.rpc_clients import EVMJSONRPCClient
from reference.rpc_observation import validate_rpc_observation


class FakeTransport:
    def __init__(self, response, raw):
        self.response = response
        self.raw = raw

    def post_json(self, url, payload, headers=None):
        return self.raw, self.response


class RPCObservationTests(unittest.TestCase):
    def make_observation(self):
        raw = b'{"jsonrpc":"2.0","id":1,"result":"0x1"}'
        parsed = json.loads(raw)
        client = EVMJSONRPCClient(
            "https://rpc.example/v1",
            "provider-1",
            transport=FakeTransport(parsed, raw),
            clock=lambda: "2026-12-28T12:00:00Z",
        )
        return client.chain_id()

    def test_valid_rpc_observation_passes_schema_and_hash_checks(self):
        observation = self.make_observation()
        self.assertTrue(validate_rpc_observation(observation))

    def test_request_hash_tampering_is_rejected(self):
        observation = self.make_observation()
        observation["request"]["method"] = "eth_getBalance"
        with self.assertRaisesRegex(ValueError, "request SHA-256 mismatch"):
            validate_rpc_observation(observation)

    def test_raw_response_hash_tampering_is_rejected(self):
        observation = self.make_observation()
        observation["raw_response_utf8"] = '{"jsonrpc":"2.0","id":1,"result":"0x2"}'
        with self.assertRaisesRegex(ValueError, "raw response SHA-256 mismatch"):
            validate_rpc_observation(observation)

    def test_parsed_response_must_match_raw_response(self):
        observation = self.make_observation()
        observation["response"] = {"jsonrpc": "2.0", "id": 1, "result": "0x2"}
        with self.assertRaisesRegex(ValueError, "does not match raw response"):
            validate_rpc_observation(observation)

    def test_duplicate_json_keys_in_raw_response_are_rejected(self):
        observation = self.make_observation()
        raw = '{"jsonrpc":"2.0","id":1,"result":"0x1","result":"0x2"}'
        observation["raw_response_utf8"] = raw
        observation["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        with self.assertRaisesRegex(ValueError, "strict JSON"):
            validate_rpc_observation(observation)

    def test_endpoint_origin_must_not_contain_path_or_credentials(self):
        observation = self.make_observation()
        observation["endpoint_origin"] = "https://user:pass@rpc.example/v1"
        with self.assertRaises(ValueError):
            validate_rpc_observation(observation)

    def test_rpc_observation_preserves_large_exact_integer_response(self):
        raw = b'{"jsonrpc":"2.0","id":1,"result":{"balance":9007199254740993}}'
        parsed = json.loads(raw)
        client = EVMJSONRPCClient(
            "https://rpc.example/v1",
            "provider-1",
            transport=FakeTransport(parsed, raw),
            clock=lambda: "2026-12-28T12:00:00Z",
        )
        observation = client.call("eth_getBalance", [])
        self.assertTrue(validate_rpc_observation(observation))

    def test_rpc_observation_uses_type_sensitive_json_equality(self):
        observation = self.make_observation()
        raw = '{"jsonrpc":"2.0","id":1,"result":true}'
        observation["raw_response_utf8"] = raw
        observation["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        observation["response"] = {"jsonrpc": "2.0", "id": 1, "result": 1}
        with self.assertRaisesRegex(ValueError, "does not match raw response"):
            validate_rpc_observation(observation)

    def test_rpc_observation_method_must_match_request(self):
        observation = self.make_observation()
        observation["method"] = "eth_getBalance"
        with self.assertRaisesRegex(ValueError, "request does not match"):
            validate_rpc_observation(observation)

    def test_evidence_assurance_must_remain_e1(self):
        observation = self.make_observation()
        observation["evidence_assurance"] = "E3"
        with self.assertRaises(ValueError):
            validate_rpc_observation(observation)


if __name__ == "__main__":
    unittest.main()
