"""Strict integrity validator for portable RPC Observation records."""
import hashlib
import json
from pathlib import Path
import urllib.parse

from jsonschema import Draft202012Validator, FormatChecker

from reference.intent_crypto import parse_json_document


_SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "rpc-observation.schema.json"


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
        parsed_response = parse_json_document(response_raw)
    except (UnicodeDecodeError, ValueError) as exc:
        raise ValueError("RPC Observation raw response is not strict JSON") from exc
    if parsed_response != observation["response"]:
        raise ValueError("RPC Observation parsed response does not match raw response bytes")

    return True
