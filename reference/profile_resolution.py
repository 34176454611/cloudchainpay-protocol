"""Exact-version Chain and Asset Profile resolution for offline verification."""
import hashlib
import re

import rfc8785


ASSET_PROFILE_HASH_DOMAIN = b"CCP-ASSET-PROFILE-CONTENT-HASH-V1\x00"
CHAIN_PROFILE_HASH_DOMAIN = b"CCP-CHAIN-PROFILE-CONTENT-HASH-V1\x00"
PROFILE_HASH = re.compile(r"^[0-9a-f]{64}$")


def _profile_hash(profile, domain):
    if not isinstance(profile, dict):
        raise ProfileResolutionError("profile artifact must be an object")
    try:
        canonical = rfc8785.dumps(profile)
    except Exception as exc:
        raise ProfileResolutionError("profile artifact cannot be canonicalized with JCS") from exc
    return hashlib.sha256(domain + canonical).hexdigest()


def compute_asset_profile_hash(profile):
    return _profile_hash(profile, ASSET_PROFILE_HASH_DOMAIN)


def compute_chain_profile_hash(profile):
    return _profile_hash(profile, CHAIN_PROFILE_HASH_DOMAIN)


PROFILE_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{2,95}$")
PROFILE_VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


class ProfileResolutionError(ValueError):
    """Raised when a signed profile reference cannot be safely resolved."""


def resolve_asset_profile(profiles, asset_ref, chain_ref, require_frozen=True):
    """Resolve an exact profile id/version and enforce all signed identity fields.

    profiles is an iterable of parsed immutable profile artifacts. This helper
    does not fetch, authenticate, or establish immutability of those artifacts.
    """
    if not isinstance(asset_ref, dict):
        raise ProfileResolutionError("AssetRef must be an object")
    required = {"profile_id", "profile_version", "profile_hash", "standard", "identifier", "decimals"}
    if set(asset_ref) != required:
        raise ProfileResolutionError("AssetRef has missing or unknown fields")
    if not isinstance(asset_ref["profile_id"], str) or not PROFILE_ID.fullmatch(asset_ref["profile_id"]):
        raise ProfileResolutionError("invalid Asset Profile identifier")
    if not isinstance(asset_ref["profile_version"], str) or not PROFILE_VERSION.fullmatch(asset_ref["profile_version"]):
        raise ProfileResolutionError("invalid Asset Profile version")
    if not isinstance(asset_ref["profile_hash"], str) or not PROFILE_HASH.fullmatch(asset_ref["profile_hash"]):
        raise ProfileResolutionError("Asset Profile hash must be 64 lowercase hexadecimal characters")
    if asset_ref["standard"] not in ("erc20", "trc20", "native"):
        raise ProfileResolutionError("unsupported AssetRef standard")
    if not isinstance(asset_ref["identifier"], str) or not asset_ref["identifier"]:
        raise ProfileResolutionError("AssetRef identifier must be non-empty")
    if (
        isinstance(asset_ref["decimals"], bool)
        or not isinstance(asset_ref["decimals"], int)
        or not 0 <= asset_ref["decimals"] <= 255
    ):
        raise ProfileResolutionError("AssetRef decimals must be an integer from 0 through 255")
    if not isinstance(chain_ref, str) or not chain_ref:
        raise ProfileResolutionError("chain_ref must be explicit")
    matches = [
        profile for profile in profiles
        if isinstance(profile, dict)
        and profile.get("profile_id") == asset_ref["profile_id"]
        and profile.get("profile_version") == asset_ref["profile_version"]
    ]
    if len(matches) != 1:
        raise ProfileResolutionError("exact Asset Profile version is missing or duplicated")
    profile = matches[0]
    if compute_asset_profile_hash(profile) != asset_ref["profile_hash"]:
        raise ProfileResolutionError("Asset Profile content hash does not match signed AssetRef")
    if require_frozen:
        if profile.get("status") != "frozen":
            raise ProfileResolutionError("non-frozen Asset Profile is not eligible for production verification")
        if profile.get("open_items") != []:
            raise ProfileResolutionError("frozen Asset Profile must have no open items")
        if profile.get("asset_standard") not in ("erc20", "trc20"):
            raise ProfileResolutionError("v0.1 frozen Asset Profiles are limited to reviewed ERC-20/TRC-20 tokens")
        transfer_event = profile.get("transfer_event")
        if not isinstance(transfer_event, dict) or not isinstance(transfer_event.get("signature"), str):
            raise ProfileResolutionError("frozen Asset Profile must define an exact transfer event signature")
        semantics = profile.get("transfer_semantics")
        if not isinstance(semantics, dict) or semantics.get("fee_on_transfer") == "unresolved" or semantics.get("rebasing") == "unresolved":
            raise ProfileResolutionError("frozen Asset Profile has unresolved transfer semantics")
    if profile.get("chain_ref") != chain_ref:
        raise ProfileResolutionError("Asset Profile ChainRef does not match signed payment option")
    if profile.get("asset_standard") != asset_ref["standard"]:
        raise ProfileResolutionError("Asset Profile standard does not match signed AssetRef")
    if profile.get("asset_identifier") != asset_ref["identifier"]:
        raise ProfileResolutionError("Asset Profile identifier does not match signed AssetRef")
    decimals = profile.get("decimals")
    if decimals is None or isinstance(decimals, bool) or not isinstance(decimals, int):
        raise ProfileResolutionError("Asset Profile decimals are not frozen and verified")
    if decimals != asset_ref["decimals"]:
        raise ProfileResolutionError("Asset Profile decimals do not match signed AssetRef")
    return profile



def resolve_chain_profile(profiles, chain_profile_ref, chain_ref, require_frozen=True):
    """Resolve an exact Chain Profile version and enforce production freeze gates."""
    if not isinstance(chain_profile_ref, dict) or set(chain_profile_ref) != {"profile_id", "profile_version", "profile_hash"}:
        raise ProfileResolutionError("Chain Profile reference has missing or unknown fields")
    profile_id = chain_profile_ref["profile_id"]
    version = chain_profile_ref["profile_version"]
    if not isinstance(profile_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,63}", profile_id):
        raise ProfileResolutionError("invalid Chain Profile identifier")
    if not isinstance(version, str) or not PROFILE_VERSION.fullmatch(version):
        raise ProfileResolutionError("invalid Chain Profile version")
    profile_hash = chain_profile_ref["profile_hash"]
    if not isinstance(profile_hash, str) or not PROFILE_HASH.fullmatch(profile_hash):
        raise ProfileResolutionError("Chain Profile hash must be 64 lowercase hexadecimal characters")
    matches = [
        profile for profile in profiles
        if isinstance(profile, dict)
        and profile.get("profile_id") == profile_id
        and profile.get("profile_version") == version
    ]
    if len(matches) != 1:
        raise ProfileResolutionError("exact Chain Profile version is missing or duplicated")
    profile = matches[0]
    if compute_chain_profile_hash(profile) != profile_hash:
        raise ProfileResolutionError("Chain Profile content hash does not match signed reference")
    if profile.get("chain_ref") != chain_ref:
        raise ProfileResolutionError("Chain Profile ChainRef does not match signed payment option")
    if require_frozen:
        if profile.get("status") != "frozen":
            raise ProfileResolutionError("non-frozen Chain Profile is not eligible for production verification")
        identity = profile.get("network_identity")
        if not isinstance(identity, dict) or identity.get("identity_verification") != "verified":
            raise ProfileResolutionError("Chain Profile network identity is not independently verified")
        genesis_hash = identity.get("genesis_hash")
        if not isinstance(genesis_hash, str) or not re.fullmatch(r"(?:0x)?[0-9a-fA-F]{64}", genesis_hash):
            raise ProfileResolutionError("Chain Profile genesis hash is missing or malformed")
        observations = identity.get("genesis_hash_observations")
        if not isinstance(observations, list) or len(observations) < 2:
            raise ProfileResolutionError("Chain Profile requires at least two distinct genesis-hash observation sources")
        source_urls = set()
        normalized_genesis = genesis_hash.removeprefix("0x").lower()
        for observation in observations:
            if not isinstance(observation, dict):
                raise ProfileResolutionError("genesis-hash observation must be an object")
            observed_hash = observation.get("observed_hash")
            if not isinstance(observed_hash, str) or observed_hash.removeprefix("0x").lower() != normalized_genesis:
                raise ProfileResolutionError("genesis-hash observation does not match the pinned hash")
            source_url = observation.get("source_url")
            source_name = observation.get("source")
            if not isinstance(source_url, str) or not source_url or source_url in source_urls:
                raise ProfileResolutionError("genesis-hash observations must use distinct source URLs")
            if not isinstance(source_name, str) or not source_name:
                raise ProfileResolutionError("genesis-hash observation source name is missing")
            source_urls.add(source_url)
        for section, required_fields in (
            ("transaction_format", ("display_encoding", "raw_length_bytes", "prefix", "execution_status_source")),
            ("address_format", ("display_encoding", "canonical_form", "checksum_rule", "raw_length_bytes")),
            ("event_model", ("model", "canonical_collection", "event_index_semantics", "failed_execution_event_handling")),
        ):
            values = profile.get(section)
            if not isinstance(values, dict) or any(values.get(field) is None for field in required_fields):
                raise ProfileResolutionError("Chain Profile " + section + " is incomplete")
        finality = profile.get("finality_profile")
        if not isinstance(finality, dict) or finality.get("status") != "reviewed":
            raise ProfileResolutionError("Chain Profile Finality Profile has not been reviewed")
        if any(not isinstance(finality.get(field), str) or not finality.get(field) for field in ("mechanism", "acceptance_rule", "reorg_handling")):
            raise ProfileResolutionError("Chain Profile finality rules are incomplete")
        evidence = profile.get("evidence_requirements")
        if not isinstance(evidence, dict):
            raise ProfileResolutionError("Chain Profile evidence requirements are missing")
        if evidence.get("minimum_evidence_level") not in ("E1", "E2", "E3"):
            raise ProfileResolutionError("Chain Profile evidence assurance threshold is unresolved")
        if evidence.get("minimum_source_independence_level") not in ("S0", "S1", "S2", "S3"):
            raise ProfileResolutionError("Chain Profile source-independence threshold is unresolved")
        operator_count = evidence.get("minimum_distinct_verified_operator_count")
        if isinstance(operator_count, bool) or not isinstance(operator_count, int) or operator_count < 1:
            raise ProfileResolutionError("Chain Profile verified-operator threshold is unresolved")
        if profile.get("open_items") != []:
            raise ProfileResolutionError("frozen Chain Profile must have no open items")
    return profile
