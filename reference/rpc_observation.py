"""Strict integrity validator for portable RPC Observation records."""
import hashlib
import json
from pathlib import Path
import urllib.parse
import re

from jsonschema import Draft202012Validator, FormatChecker

from reference.rpc_clients import _parse_rpc_json


_SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "rpc-observation.schema.json"


def _same_json_value(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return (
            set(left) == set(right)
            and all(_same_json_value(left[key], right[key]) for key in left)
        )
    if isinstance(left, list):
        return len(left) == len(right) and all(
            _same_json_value(a, b) for a, b in zip(left, right)
        )
    return left == right


def validate_rpc_observation(observation):
    if not isinstance(observation, dict):
        raise ValueError("RPC Observation must be an object")
    schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(observation),
        key=lambda error: (tuple(str(part) for part in error.absolute_path), error.message),
    )
    if errors:
        error = errors[0]
        path = ".".join(str(part) for part in error.absolute_path) or "$"
        raise ValueError("RPC Observation schema violation at " + path + ": " + error.message)

    endpoint = urllib.parse.urlsplit(observation["endpoint_origin"])
    if endpoint.username is not None or endpoint.password is not None:
        raise ValueError("RPC Observation endpoint origin must not contain credentials")
    if endpoint.path not in ("", "/") or endpoint.query or endpoint.fragment:
        raise ValueError("RPC Observation endpoint_origin must be an origin only")
    if endpoint.scheme != "https" and not (
        endpoint.scheme == "http"
        and endpoint.hostname
        and endpoint.hostname.lower() in {"localhost", "127.0.0.1", "::1"}
    ):
        raise ValueError("RPC Observation endpoint origin must use HTTPS outside localhost")

    method = observation["method"]
    request = observation["request"]
    if method.startswith(("eth_", "net_", "web3_")):
        if (
            request.get("jsonrpc") != "2.0"
            or request.get("method") != method
            or isinstance(request.get("id"), bool)
            or not isinstance(request.get("id"), int)
            or not isinstance(request.get("params"), list)
        ):
            raise ValueError("EVM RPC Observation request does not match its method")
    elif method in {
        "/wallet/gettransactionbyid",
        "/wallet/gettransactioninfobyid",
        "/walletsolidity/gettransactioninfobyid",
    }:
        if not isinstance(request.get("value"), str) or not re.fullmatch(
            r"[0-9a-f]{64}", request["value"]
        ):
            raise ValueError("TRON transaction RPC Observation request is malformed")
    elif method in {"/wallet/getnowblock", "/walletsolidity/getnowblock"}:
        if request:
            raise ValueError("TRON current-block RPC Observation request must be empty")
    else:
        raise ValueError("RPC Observation method is not supported by the v0.1 adapters")

    try:
        request_raw = json.dumps(
            observation["request"],
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        response_raw = observation["raw_response_utf8"].encode("utf-8")
    except (TypeError, ValueError, UnicodeEncodeError) as exc:
        raise ValueError("RPC Observation request/response is not strict UTF-8 JSON") from exc

    if hashlib.sha256(request_raw).hexdigest() != observation["request_sha256"]:
        raise ValueError("RPC Observation request SHA-256 mismatch")
    if hashlib.sha256(response_raw).hexdigest() != observation["response_sha256"]:
        raise ValueError("RPC Observation raw response SHA-256 mismatch")

    try:
        parsed_response = _parse_rpc_json(response_raw)
    except (UnicodeDecodeError, ValueError) as exc:
        raise ValueError("RPC Observation raw response is not strict JSON") from exc
    if method.startswith(("eth_", "net_", "web3_")):
        if (
            not isinstance(parsed_response, dict)
            or parsed_response.get("jsonrpc") != "2.0"
            or not _same_json_value(parsed_response.get("id"), request["id"])
            or parsed_response.get("error") is not None
            or "result" not in parsed_response
        ):
            raise ValueError("EVM RPC raw response envelope does not match its request")
        parsed_result = parsed_response["result"]
    else:
        parsed_result = parsed_response
    if not _same_json_value(parsed_result, observation["response"]):
        raise ValueError("RPC Observation parsed response does not match raw response bytes")

    return True
