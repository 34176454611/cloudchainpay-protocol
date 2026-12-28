import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from reference.asset_decimals import (
    assess_decimals_corroboration,
    decode_abi_uint8,
    validate_decimals_read,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/asset-decimals-read.schema.json").read_text())


def make_read(read_id, source_id, block_hash="ab" * 32, code_hash="cd" * 32):
    return {
        "read_id": read_id,
        "chain_ref": "eip155:1",
        "asset_standard": "erc20",
        "asset_identifier": "0x" + "11" * 20,
        "call_method": "eth_call",
        "block_number": 22000000,
        "block_hash": block_hash,
        "contract_code_hash": code_hash,
        "call_data": "0x313ce567",
        "return_data": "0x" + "00" * 31 + "06",
        "decimals": 6,
        "source_record_id": source_id,
        "observed_at": "2026-12-28T00:00:00Z",
    }


def make_source(source_record_id, source_id, operator_id):
    return {
        "source_record_id": source_record_id,
        "source_id": source_id,
        "operator_id": operator_id,
        "operator_identity_verified": True,
        "direct_node_operation": True,
        "backend_group_id": source_id,
        "dependency_ids": [],
    }


class AssetDecimalsTests(unittest.TestCase):
    def test_decode_abi_uint8(self):
        self.assertEqual(decode_abi_uint8("0x" + "00" * 31 + "06"), 6)

    def test_decode_rejects_noncanonical_high_bytes(self):
        with self.assertRaises(ValueError):
            decode_abi_uint8("0x" + "01" + "00" * 30 + "06")

    def test_read_matches_schema_and_profile_identity(self):
        read = make_read("read-1", "source-record-1")
        Draft202012Validator(SCHEMA).validate(read)
        self.assertEqual(
            validate_decimals_read(read, "eip155:1", "erc20", read["asset_identifier"]),
            6,
        )

    def test_two_direct_reads_with_distinct_operators_meet_s2_policy(self):
        reads = [make_read("read-1", "source-record-1"), make_read("read-2", "source-record-2")]
        sources = [
            make_source("source-record-1", "rpc-a", "operator-a"),
            make_source("source-record-2", "rpc-b", "operator-b"),
        ]
        result = assess_decimals_corroboration(
            reads, sources, "eip155:1", "erc20", reads[0]["asset_identifier"], 6
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["source_independence_assessment"]["aggregate_level"], "S2")

    def test_same_operator_does_not_meet_s2_policy(self):
        reads = [make_read("read-1", "source-record-1"), make_read("read-2", "source-record-2")]
        sources = [
            make_source("source-record-1", "rpc-a", "same-operator"),
            make_source("source-record-2", "rpc-b", "same-operator"),
        ]
        result = assess_decimals_corroboration(
            reads, sources, "eip155:1", "erc20", reads[0]["asset_identifier"], 6
        )
        self.assertEqual(result["status"], "INDETERMINATE")
        self.assertEqual(result["source_independence_assessment"]["aggregate_level"], "S1")

    def test_reads_must_share_same_block_and_code_hash(self):
        reads = [make_read("read-1", "source-record-1"), make_read("read-2", "source-record-2", block_hash="ef" * 32)]
        sources = [
            make_source("source-record-1", "rpc-a", "operator-a"),
            make_source("source-record-2", "rpc-b", "operator-b"),
        ]
        with self.assertRaises(ValueError):
            assess_decimals_corroboration(
                reads, sources, "eip155:1", "erc20", reads[0]["asset_identifier"], 6
            )

    def test_chain_family_requires_matching_asset_standard(self):
        read = make_read("read-1", "source-record-1")
        with self.assertRaises(ValueError):
            validate_decimals_read(read, "eip155:1", "trc20", read["asset_identifier"])
        tron_read = copy.deepcopy(read)
        tron_read["chain_ref"] = "tron:728126428"
        tron_read["asset_standard"] = "trc20"
        tron_read["call_method"] = "tron_triggerconstantcontract"
        with self.assertRaises(ValueError):
            validate_decimals_read(tron_read, "tron:728126428", "erc20", read["asset_identifier"])

    def test_duplicate_read_ids_are_rejected(self):
        reads = [make_read("same-read", "source-record-1"), make_read("same-read", "source-record-2")]
        sources = [
            make_source("source-record-1", "rpc-a", "operator-a"),
            make_source("source-record-2", "rpc-b", "operator-b"),
        ]
        with self.assertRaises(ValueError):
            assess_decimals_corroboration(
                reads, sources, "eip155:1", "erc20", reads[0]["asset_identifier"], 6
            )

    def test_duplicate_source_record_ids_are_rejected(self):
        reads = [make_read("read-1", "source-record-1"), make_read("read-2", "source-record-2")]
        sources = [
            make_source("source-record-1", "rpc-a", "operator-a"),
            make_source("source-record-1", "rpc-b", "operator-b"),
            make_source("source-record-2", "rpc-c", "operator-c"),
        ]
        with self.assertRaises(ValueError):
            assess_decimals_corroboration(
                reads, sources, "eip155:1", "erc20", reads[0]["asset_identifier"], 6
            )

    def test_block_number_must_be_safe_integer(self):
        read = make_read("read-1", "source-record-1")
        read["block_number"] = 9007199254740992
        with self.assertRaises(ValueError):
            validate_decimals_read(read, "eip155:1", "erc20", read["asset_identifier"])

    def test_wrong_asset_or_declared_decimals_is_rejected(self):
        read = make_read("read-1", "source-record-1")
        changed = copy.deepcopy(read)
        changed["decimals"] = 18
        with self.assertRaises(ValueError):
            validate_decimals_read(changed, "eip155:1", "erc20", read["asset_identifier"])
        with self.assertRaises(ValueError):
            validate_decimals_read(read, "eip155:56", "erc20", read["asset_identifier"])


if __name__ == "__main__":
    unittest.main()
