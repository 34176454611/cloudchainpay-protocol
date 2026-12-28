"""Exact-version Chain and Asset Profile resolution for offline verification."""
import re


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
    required = {"profile_id", "profile_version", "standard", "identifier", "decimals"}
    if set(asset_ref) != required:
        raise ProfileResolutionError("AssetRef has missing or unknown fields")
    if not isinstance(asset_ref["profile_id"], str) or not PROFILE_ID.fullmatch(asset_ref["profile_id"]):
        raise ProfileResolutionError("invalid Asset Profile identifier")
    if not isinstance(asset_ref["profile_version"], str) or not PROFILE_VERSION.fullmatch(asset_ref["profile_version"]):
        raise ProfileResolutionError("invalid Asset Profile version")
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
    if require_frozen and profile.get("status") != "frozen":
        raise ProfileResolutionError("non-frozen Asset Profile is not eligible for production verification")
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
