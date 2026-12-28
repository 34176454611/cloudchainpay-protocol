"""Bounded JSON-RPC and TRON HTTP evidence acquisition adapters.

These adapters collect provider observations. They do not establish source independence,
canonical-chain membership, cryptographic proof, or finality.
"""
import hashlib
import itertools
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone



def _reject_duplicate_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _reject_json_constant(value):
    raise ValueError("non-JSON numeric constant is not permitted: " + value)


def _reject_json_float(value):
    raise ValueError("floating-point values are not permitted in RPC evidence snapshots")


def _parse_rpc_json(raw):
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError("RPC response is not valid UTF-8") from exc
    if text.startswith("\ufeff"):
        raise ValueError("RPC response MUST NOT contain a UTF-8 BOM")
    return json.loads(
        text,
        object_pairs_hook=_reject_duplicate_pairs,
        parse_constant=_reject_json_constant,
        parse_float=_reject_json_float,
    )


class RPCTransportError(RuntimeError):
    pass


class RPCProtocolError(RuntimeError):
    pass


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class HTTPJSONTransport:
    def __init__(
        self,
        timeout_seconds=10,
        max_request_bytes=1_000_000,
        max_response_bytes=4_000_000,
        allow_insecure_localhost=False,
        opener=None,
    ):
        if not isinstance(timeout_seconds, (int, float)) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        if isinstance(max_request_bytes, bool) or not isinstance(max_request_bytes, int) or max_request_bytes < 1:
            raise ValueError("max_request_bytes must be positive")
        if isinstance(max_response_bytes, bool) or not isinstance(max_response_bytes, int) or max_response_bytes < 1:
            raise ValueError("max_response_bytes must be positive")
        self.timeout_seconds = timeout_seconds
        self.max_request_bytes = max_request_bytes
        self.max_response_bytes = max_response_bytes
        self.allow_insecure_localhost = allow_insecure_localhost
        self.opener = opener or urllib.request.build_opener(_NoRedirectHandler())

    def validate_url(self, url):
        if not isinstance(url, str) or not url:
            raise ValueError("endpoint URL must be non-empty")
        parsed = urllib.parse.urlsplit(url)
        if parsed.username is not None or parsed.password is not None or parsed.fragment:
            raise ValueError("endpoint URL must not contain credentials or a fragment")
        if not parsed.hostname:
            raise ValueError("endpoint URL must contain a host")
        if parsed.scheme == "https":
            return
        local_hosts = {"localhost", "127.0.0.1", "::1"}
        if (
            parsed.scheme == "http"
            and self.allow_insecure_localhost
            and parsed.hostname.lower() in local_hosts
        ):
            return
        raise ValueError("endpoint URL must use HTTPS (HTTP is allowed only for explicit localhost tests)")

    def post_json(self, url, payload, headers=None):
        self.validate_url(url)
        try:
            request_body = json.dumps(
                payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            ).encode("utf-8")
        except (TypeError, ValueError, UnicodeEncodeError) as exc:
            raise ValueError("request payload is not strict UTF-8 JSON") from exc
        if len(request_body) > self.max_request_bytes:
            raise ValueError("request body exceeds configured byte limit")
        request_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if headers:
            for name, value in headers.items():
                if not isinstance(name, str) or not isinstance(value, str):
                    raise ValueError("HTTP header names and values must be strings")
                if "\r" in name or "\n" in name or "\r" in value or "\n" in value:
                    raise ValueError("HTTP headers must not contain line breaks")
                request_headers[name] = value
        request = urllib.request.Request(
            url, data=request_body, headers=request_headers, method="POST"
        )
        try:
            response = self.opener.open(request, timeout=self.timeout_seconds)
            with response:
                status = getattr(response, "status", None)
                if status != 200:
                    raise RPCTransportError("HTTP endpoint returned a non-200 status")
                raw = response.read(self.max_response_bytes + 1)
        except urllib.error.HTTPError as exc:
            raise RPCTransportError("HTTP endpoint rejected the request (status %s)" % exc.code) from exc
        except urllib.error.URLError as exc:
            raise RPCTransportError("HTTPS endpoint connection failed") from exc
        except TimeoutError as exc:
            raise RPCTransportError("HTTPS endpoint timed out") from exc
        if len(raw) > self.max_response_bytes:
            raise RPCTransportError("HTTP response exceeds configured byte limit")
        try:
            parsed = _parse_rpc_json(raw)
        except (UnicodeDecodeError, ValueError) as exc:
            raise RPCProtocolError("HTTP endpoint returned invalid strict JSON") from exc
        return raw, parsed


def _observation_time(clock):
    value = clock()
    if isinstance(value, datetime):
        if value.tzinfo is None:
            raise ValueError("observation clock must return timezone-aware datetime")
        return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if isinstance(value, str) and value:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("observation clock string must be ISO 8601") from exc
        if parsed.tzinfo is None:
            raise ValueError("observation clock string must include a timezone")
        return parsed.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    raise ValueError("observation clock must return a timestamp string or aware datetime")


def _validate_block_tag(block_tag):
    if not isinstance(block_tag, str) or not re.fullmatch(
        r"(?:latest|safe|finalized|earliest|pending|0x(?:0|[1-9a-fA-F][0-9a-fA-F]*))",
        block_tag,
    ):
        raise ValueError("block_tag must be a canonical quantity or supported tag")


def _observation(source_id, method, request, raw, response, observed_at, endpoint_url):
    parsed = urllib.parse.urlsplit(endpoint_url)
    return {
        "source_id": source_id,
        "endpoint_origin": parsed.scheme + "://" + parsed.netloc,
        "method": method,
        "request": request,
        "request_sha256": hashlib.sha256(
            json.dumps(request, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "response_sha256": hashlib.sha256(raw).hexdigest(),
        "raw_response_utf8": raw.decode("utf-8", errors="strict"),
        "response": response,
        "observed_at": observed_at,
        "evidence_assurance": "E1",
    }


class EVMJSONRPCClient:
    def __init__(self, endpoint_url, source_id, headers=None, transport=None, clock=None):
        if not isinstance(source_id, str) or not source_id:
            raise ValueError("source_id must be non-empty")
        self.endpoint_url = endpoint_url
        self.source_id = source_id
        self.headers = dict(headers or {})
        self.transport = transport or HTTPJSONTransport()
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self._request_ids = itertools.count(1)

    def call(self, method, params):
        if (
            not isinstance(method, str)
            or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", method)
            or not method.startswith(("eth_", "net_", "web3_"))
        ):
            raise ValueError("JSON-RPC method name is outside the supported EVM namespaces")
        if not isinstance(params, list):
            raise ValueError("JSON-RPC params must be an array")
        request_id = next(self._request_ids)
        request = {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params}
        raw, parsed = self.transport.post_json(self.endpoint_url, request, self.headers)
        if not isinstance(parsed, dict):
            raise RPCProtocolError("JSON-RPC response root must be an object")
        if parsed.get("jsonrpc") != "2.0" or parsed.get("id") != request_id:
            raise RPCProtocolError("JSON-RPC response version or request ID mismatch")
        if parsed.get("error") is not None:
            error = parsed["error"]
            if not isinstance(error, dict):
                raise RPCProtocolError("JSON-RPC error object is malformed")
            raise RPCProtocolError(
                "JSON-RPC method failed (code %s)" % error.get("code", "unknown")
            )
        if "result" not in parsed:
            raise RPCProtocolError("JSON-RPC response is missing result")
        return _observation(
            self.source_id, method, request, raw, parsed["result"],
            _observation_time(self.clock), self.endpoint_url
        )

    def chain_id(self):
        return self.call("eth_chainId", [])

    def require_chain_id(self, expected_chain_id):
        if (
            not isinstance(expected_chain_id, int)
            or isinstance(expected_chain_id, bool)
            or expected_chain_id < 1
            or expected_chain_id >= 1 << 256
        ):
            raise ValueError("expected_chain_id must be a positive uint256")
        observation = self.chain_id()
        actual = observation["response"]
        if not isinstance(actual, str) or not re.fullmatch(
            r"0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)", actual
        ):
            raise RPCProtocolError("eth_chainId result is not a canonical RPC quantity")
        if int(actual, 16) != expected_chain_id:
            raise RPCProtocolError("EVM RPC endpoint chain ID does not match the selected Chain Profile")
        return observation

    def get_transaction_receipt(self, transaction_hash):
        if not isinstance(transaction_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", transaction_hash):
            raise ValueError("transaction_hash must be a 32-byte EVM hash")
        return self.call("eth_getTransactionReceipt", [transaction_hash])

    def get_block_by_hash(self, block_hash, full_transactions=False):
        if not isinstance(block_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", block_hash):
            raise ValueError("block_hash must be a 32-byte EVM hash")
        if not isinstance(full_transactions, bool):
            raise ValueError("full_transactions must be boolean")
        return self.call("eth_getBlockByHash", [block_hash, full_transactions])

    def get_block_by_number(self, block_tag, full_transactions=False):
        _validate_block_tag(block_tag)
        if not isinstance(full_transactions, bool):
            raise ValueError("full_transactions must be boolean")
        return self.call("eth_getBlockByNumber", [block_tag, full_transactions])

    def get_code(self, address, block_tag="latest"):
        if not isinstance(address, str) or not re.fullmatch(r"0x[0-9a-fA-F]{40}", address):
            raise ValueError("address must be a 20-byte EVM address")
        _validate_block_tag(block_tag)
        return self.call("eth_getCode", [address, block_tag])

    def call_contract(self, transaction, block_tag="latest"):
        if not isinstance(transaction, dict):
            raise ValueError("eth_call transaction must be an object")
        _validate_block_tag(block_tag)
        return self.call("eth_call", [transaction, block_tag])

    def get_logs(self, filter_object):
        if not isinstance(filter_object, dict):
            raise ValueError("eth_getLogs filter must be an object")
        return self.call("eth_getLogs", [filter_object])


class TRONHTTPClient:
    def __init__(self, base_url, source_id, headers=None, transport=None, clock=None):
        if not isinstance(source_id, str) or not source_id:
            raise ValueError("source_id must be non-empty")
        if not isinstance(base_url, str) or not base_url:
            raise ValueError("base_url must be non-empty")
        parsed_base = urllib.parse.urlsplit(base_url)
        if parsed_base.path not in ("", "/") or parsed_base.query or parsed_base.fragment:
            raise ValueError("TRON base_url must be an origin without path, query, or fragment")
        self.base_url = base_url.rstrip("/")
        self.source_id = source_id
        self.headers = dict(headers or {})
        self.transport = transport or HTTPJSONTransport()
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.transport.validate_url(self.base_url)

    def _post(self, path, payload):
        url = self.base_url + path
        raw, parsed = self.transport.post_json(url, payload, self.headers)
        return _observation(
            self.source_id, path, payload, raw, parsed,
            _observation_time(self.clock), url
        )

    @staticmethod
    def _validate_transaction_id(transaction_id):
        if not isinstance(transaction_id, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", transaction_id):
            raise ValueError("TRON transaction ID must be exactly 32 bytes of hexadecimal")

    def get_transaction_by_id(self, transaction_id):
        self._validate_transaction_id(transaction_id)
        return self._post("/wallet/gettransactionbyid", {"value": transaction_id.lower(), "visible": False})

    def get_transaction_info_by_id(self, transaction_id, solidified=False):
        self._validate_transaction_id(transaction_id)
        if not isinstance(solidified, bool):
            raise ValueError("solidified must be boolean")
        path = (
            "/walletsolidity/gettransactioninfobyid"
            if solidified else "/wallet/gettransactioninfobyid"
        )
        return self._post(path, {"value": transaction_id.lower()})

    def get_now_block(self, solidified=False):
        if not isinstance(solidified, bool):
            raise ValueError("solidified must be boolean")
        path = "/walletsolidity/getnowblock" if solidified else "/wallet/getnowblock"
        return self._post(path, {})
