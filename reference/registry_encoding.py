"""CP-REG-1 EVM Registry commitment reference encoding.

This helper reproduces the Solidity contract's Keccak-256 and ABI encoding.
It validates supplied Payment Intent option fields but does not submit
transactions or authenticate a deployed Registry.
"""
import re

import rfc8785


_MASK64 = (1 << 64) - 1
_RATE = 136
_HEX32 = re.compile(r"^[0-9a-f]{64}$")
_OPTION_DOMAIN = b"CLOUDCHAINPAY-REGISTRY-OPTION-V1"
_OPTIONS_DOMAIN = b"CLOUDCHAINPAY-REGISTRY-OPTIONS-V1"

_ROUND_CONSTANTS = (
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A,
    0x8000000080008000, 0x000000000000808B, 0x0000000080000001,
    0x8000000080008081, 0x8000000000008009, 0x000000000000008A,
    0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
    0x8000000000008003, 0x8000000000008002, 0x8000000000000080,
    0x000000000000800A, 0x800000008000000A, 0x8000000080008081,
    0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
)
_ROTATIONS = (
    (0, 36, 3, 41, 18),
    (1, 44, 10, 45, 2),
    (62, 6, 43, 15, 61),
    (28, 55, 25, 21, 56),
    (27, 20, 39, 8, 14),
)


def _rotate_left(value, shift):
    if shift == 0:
        return value
    return ((value << shift) | (value >> (64 - shift))) & _MASK64


def _keccak_f1600(state):
    for round_constant in _ROUND_CONSTANTS:
        columns = [
            state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20]
            for x in range(5)
        ]
        deltas = [
            columns[(x - 1) % 5] ^ _rotate_left(columns[(x + 1) % 5], 1)
            for x in range(5)
        ]
        for y in range(5):
            for x in range(5):
                state[x + 5 * y] ^= deltas[x]

        moved = [0] * 25
        for y in range(5):
            for x in range(5):
                moved[y + 5 * ((2 * x + 3 * y) % 5)] = _rotate_left(
                    state[x + 5 * y], _ROTATIONS[x][y]
                )

        for y in range(5):
            for x in range(5):
                state[x + 5 * y] = (
                    moved[x + 5 * y]
                    ^ ((~moved[(x + 1) % 5 + 5 * y]) & moved[(x + 2) % 5 + 5 * y])
                ) & _MASK64
        state[0] ^= round_constant


def keccak256(data):
    """Return Ethereum Keccak-256 (legacy Keccak padding, not FIPS SHA3-256)."""
    if not isinstance(data, bytes):
        raise TypeError("Keccak-256 input must be bytes")
    padded = bytearray(data)
    padded.append(0x01)
    while len(padded) % _RATE != _RATE - 1:
        padded.append(0)
    padded.append(0x80)

    state = [0] * 25
    for offset in range(0, len(padded), _RATE):
        block = padded[offset:offset + _RATE]
        for lane in range(_RATE // 8):
            start = lane * 8
            state[lane] ^= int.from_bytes(block[start:start + 8], "little")
        _keccak_f1600(state)

    return b"".join(lane.to_bytes(8, "little") for lane in state)[:32]


def _word(value, field):
    if not isinstance(value, bytes) or len(value) != 32:
        raise ValueError(field + " must be exactly 32 bytes")
    return value


def _ascii(value, field):
    if not isinstance(value, str) or not value:
        raise ValueError(field + " must be a non-empty string")
    try:
        return value.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError(field + " must be ASCII") from exc


def _jcs_hash(value, field):
    if not isinstance(value, dict):
        raise ValueError(field + " must be an object")
    try:
        return keccak256(rfc8785.dumps(value))
    except Exception as exc:
        raise ValueError(field + " cannot be canonicalized with RFC 8785 JCS") from exc


def option_commitment_preimage(option):
    """Return the exact eight-word abi.encode preimage for one Intent option."""
    if not isinstance(option, dict):
        raise ValueError("payment option must be an object")
    required = (
        "option_id", "chain_ref", "chain_profile_ref", "asset_ref",
        "recipient_commitment", "binding_profile", "finality_profile",
    )
    if any(field not in option for field in required):
        raise ValueError("payment option is missing CP-REG-1 fields")

    option_id_hash = keccak256(option["option_id"].encode("utf-8")) if isinstance(
        option["option_id"], str
    ) and option["option_id"] else None
    if option_id_hash is None:
        raise ValueError("option_id must be a non-empty string")

    chain_ref_hash = keccak256(_ascii(option["chain_ref"], "chain_ref"))
    chain_profile_hash = _jcs_hash(option["chain_profile_ref"], "chain_profile_ref")
    asset_ref_hash = _jcs_hash(option["asset_ref"], "asset_ref")

    recipient_hex = option["recipient_commitment"]
    if not isinstance(recipient_hex, str) or not _HEX32.fullmatch(recipient_hex):
        raise ValueError("recipient_commitment must be 64 lowercase hexadecimal characters")
    recipient_hash = bytes.fromhex(recipient_hex)

    binding_hash = keccak256(_ascii(option["binding_profile"], "binding_profile"))
    finality_hash = keccak256(_ascii(option["finality_profile"], "finality_profile"))

    domain_hash = keccak256(_OPTION_DOMAIN)
    return b"".join((
        _word(domain_hash, "option domain"),
        _word(option_id_hash, "option_id_hash"),
        _word(chain_ref_hash, "chain_ref_hash"),
        _word(chain_profile_hash, "chain_profile_hash"),
        _word(asset_ref_hash, "asset_ref_hash"),
        _word(recipient_hash, "recipient_commitment"),
        _word(binding_hash, "binding_profile_hash"),
        _word(finality_hash, "finality_profile_hash"),
    ))


def derive_option_commitment(option):
    """Return the CP-REG-1 option commitment as 32 raw bytes."""
    return keccak256(option_commitment_preimage(option))


def options_commitment_preimage(options):
    """Return the exact abi.encode(domain, bytes32[]) preimage."""
    if not isinstance(options, list) or not 1 <= len(options) <= 16:
        raise ValueError("payment_options must contain between 1 and 16 options")
    option_ids = [option.get("option_id") if isinstance(option, dict) else None
                  for option in options]
    if any(not isinstance(value, str) or not value for value in option_ids):
        raise ValueError("every option must have a non-empty option_id")
    if len(set(option_ids)) != len(option_ids):
        raise ValueError("payment option identifiers must be unique")

    hashes = [derive_option_commitment(option) for option in options]
    domain_hash = keccak256(_OPTIONS_DOMAIN)
    # abi.encode(bytes32, bytes32[]) = domain word + offset word + dynamic tail.
    offset_word = (64).to_bytes(32, "big")
    length_word = len(hashes).to_bytes(32, "big")
    return domain_hash + offset_word + length_word + b"".join(hashes)


def derive_options_commitment(options):
    """Return the ordered CP-REG-1 options commitment as 32 raw bytes."""
    return keccak256(options_commitment_preimage(options))


_NAMESPACE_DOMAIN = b"CLOUDCHAINPAY-REGISTRY-NAMESPACE-V1"


def registry_namespace_preimage(chain_id, registry_address, schema_version=1, protocol_version="0.1"):
    """Return the exact ABI-encoded Registry Namespace derivation preimage."""
    if isinstance(chain_id, bool) or not isinstance(chain_id, int) or not 1 <= chain_id < 2**256:
        raise ValueError("chain_id must be a positive uint256")
    if isinstance(registry_address, str):
        if not re.fullmatch(r"0x[0-9a-f]{40}", registry_address):
            raise ValueError("registry_address must be a lowercase 20-byte EVM address")
        address_raw = bytes.fromhex(registry_address[2:])
    elif isinstance(registry_address, bytes) and len(registry_address) == 20:
        address_raw = registry_address
    else:
        raise ValueError("registry_address must be 20 raw bytes or canonical lowercase hex")
    if (
        isinstance(schema_version, bool)
        or not isinstance(schema_version, int)
        or not 1 <= schema_version <= 0xFFFFFFFF
    ):
        raise ValueError("schema_version must be a positive uint32")
    if not isinstance(protocol_version, str) or not protocol_version:
        raise ValueError("protocol_version must be a non-empty ASCII string")
    try:
        protocol_bytes = protocol_version.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("protocol_version must be ASCII") from exc

    namespace_domain_hash = keccak256(_NAMESPACE_DOMAIN)
    return b"".join((
        namespace_domain_hash,
        chain_id.to_bytes(32, "big"),
        b"\x00" * 12 + address_raw,
        schema_version.to_bytes(32, "big"),
        keccak256(protocol_bytes),
    ))


def derive_registry_namespace_id(chain_id, registry_address, schema_version=1, protocol_version="0.1"):
    """Return the deployment- and chain-scoped Registry Namespace identifier."""
    return keccak256(
        registry_namespace_preimage(chain_id, registry_address, schema_version, protocol_version)
    )
