"""Strict asset-profile-aware transfer candidate matching.

This module evaluates caller-supplied, already-decoded evidence snapshots. It
does not authenticate RPC responses, establish block inclusion/finality, or
verify Registry uniqueness. Those predicates remain external requirements.
"""
from dataclasses import dataclass
import re
from typing import Iterable, Optional


_EVIDENCE_RANK = {"E1": 1, "E2": 2, "E3": 3}
_INDEPENDENCE_RANK = {"S0": 0, "S1": 1, "S2": 2, "S3": 3}
_ASSET_FIELDS = {
    "standard", "identifier", "profile_id", "profile_version",
    "profile_hash", "decimals",
}


@dataclass(frozen=True)
class CandidateDecision:
    status: str
    option_id: Optional[str] = None
    transfer_locator: Optional[tuple] = None
    reason: str = ""


def _asset_identity(asset_ref):
    if not isinstance(asset_ref, dict) or set(asset_ref) != _ASSET_FIELDS:
        raise ValueError("AssetRef must contain the exact v0.1 signed fields")
    standard = asset_ref["standard"]
    identifier = asset_ref["identifier"]
    profile_id = asset_ref["profile_id"]
    version = asset_ref["profile_version"]
    profile_hash = asset_ref["profile_hash"]
    decimals = asset_ref["decimals"]
    if not isinstance(standard, str) or standard not in ("erc20", "trc20", "native"):
        raise ValueError("unsupported AssetRef standard")
    if not isinstance(identifier, str) or not 1 <= len(identifier) <= 512:
        raise ValueError("AssetRef identifier must contain 1 through 512 characters")
    if not isinstance(profile_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,95}", profile_id):
        raise ValueError("AssetRef profile_id is not canonical")
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("AssetRef profile_version must be semantic version MAJOR.MINOR.PATCH")
    if not isinstance(profile_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", profile_hash):
        raise ValueError("AssetRef profile_hash must be 32-byte lowercase hex")
    if isinstance(decimals, bool) or not isinstance(decimals, int) or not 0 <= decimals <= 255:
        raise ValueError("AssetRef decimals must be an integer from 0 through 255")
    return (standard, identifier, profile_id, version, profile_hash, decimals)


def _validate_options(options):
    if not isinstance(options, list) or not 1 <= len(options) <= 16:
        raise ValueError("payment_options must contain 1 through 16 options")
    normalized = []
    seen = set()
    semantic_bindings = set()
    for option in options:
        if not isinstance(option, dict):
            raise ValueError("payment option must be an object")
        option_id = option.get("option_id")
        chain_ref = option.get("chain_ref")
        amount = option.get("amount_base_units")
        recipient = option.get("recipient")
        binding_profile = option.get("binding_profile")
        finality_profile = option.get("finality_profile")
        if not isinstance(option_id, str) or not option_id or option_id in seen:
            raise ValueError("payment option IDs must be non-empty and unique")
        seen.add(option_id)
        if not isinstance(chain_ref, str) or not re.fullmatch(r"[a-z0-9][a-z0-9:._-]{0,127}", chain_ref):
            raise ValueError("payment option chain_ref must be canonical")
        if not isinstance(recipient, str) or not 1 <= len(recipient) <= 512:
            raise ValueError("payment option recipient is required")
        for field, value in (("binding_profile", binding_profile), ("finality_profile", finality_profile)):
            if not isinstance(value, str) or not 1 <= len(value) <= 256:
                raise ValueError(field + " must contain 1 through 256 characters")
        if (not isinstance(amount, str) or not amount.isascii()
                or not amount.isdigit() or amount.startswith("0")):
            raise ValueError("amount_base_units must be a positive canonical integer string")
        amount_value = int(amount)
        if amount_value >= 2**256:
            raise ValueError("amount_base_units exceeds the v0.1 account-event uint256 bound")
        binding = (chain_ref, _asset_identity(option.get("asset_ref")), recipient, amount_value,
                   binding_profile, finality_profile)
        if binding in semantic_bindings:
            raise ValueError("duplicate semantic payment option binding")
        semantic_bindings.add(binding)
        normalized.append((option_id, chain_ref, binding[1], recipient, amount_value))
    return normalized


def evaluate_payment_option_candidates(payment_options: list,
                                        transfers: Iterable[dict],
                                        min_evidence: str = "E1",
                                        min_independence: str = "S0") -> CandidateDecision:
    """Match complete chain+AssetRef+recipient+amount tuples fail-closed.

    Each transfer must include chain_ref, asset_standard, asset_identifier,
    asset_profile_id, asset_profile_version, asset_profile_hash, decimals,
    recipient, amount_base_units, transaction_id, event_index, finalized,
    evidence_level, and source_independence. A decoder must populate the
    profile fields only after resolving the exact frozen Asset Profile.
    """
    if min_evidence not in _EVIDENCE_RANK:
        return CandidateDecision("UNSUPPORTED", reason="unknown evidence threshold")
    if min_independence not in _INDEPENDENCE_RANK:
        return CandidateDecision("UNSUPPORTED", reason="unknown source-independence threshold")
    options = _validate_options(payment_options)
    candidates = []
    unresolved = False
    for transfer in transfers:
        if not isinstance(transfer, dict):
            raise ValueError("transfer candidate must be an object")
        required = {
            "chain_ref", "asset_standard", "asset_identifier", "asset_profile_id",
            "asset_profile_version", "asset_profile_hash", "decimals", "recipient",
            "amount_base_units", "transaction_id", "event_index", "finalized",
            "evidence_level", "source_independence",
        }
        if set(transfer) != required:
            raise ValueError("transfer candidate fields do not match the strict model")
        identity = (
            transfer["asset_standard"], transfer["asset_identifier"],
            transfer["asset_profile_id"], transfer["asset_profile_version"],
            transfer["asset_profile_hash"], transfer["decimals"],
        )
        if isinstance(transfer["amount_base_units"], bool) or not isinstance(transfer["amount_base_units"], int) or not 1 <= transfer["amount_base_units"] < 2**256:
            raise ValueError("transfer amount must be a positive integer")
        if isinstance(transfer["event_index"], bool) or not isinstance(transfer["event_index"], int) or not 0 <= transfer["event_index"] < 2**32:
            raise ValueError("event_index must be a uint32")
        if not isinstance(transfer["transaction_id"], str) or not re.fullmatch(
            r"(?:0x)?[0-9a-f]{64}", transfer["transaction_id"]
        ):
            raise ValueError("transaction_id must be canonical lowercase 32-byte hex")
        if not isinstance(transfer["finalized"], bool):
            raise ValueError("finalized must be a boolean")
        if not isinstance(transfer["chain_ref"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9:._-]{0,127}", transfer["chain_ref"]):
            raise ValueError("transfer chain_ref must be canonical")
        if not isinstance(transfer["recipient"], str) or not 1 <= len(transfer["recipient"]) <= 512:
            raise ValueError("transfer recipient must contain 1 through 512 characters")
        _asset_identity({
            "standard": transfer["asset_standard"],
            "identifier": transfer["asset_identifier"],
            "profile_id": transfer["asset_profile_id"],
            "profile_version": transfer["asset_profile_version"],
            "profile_hash": transfer["asset_profile_hash"],
            "decimals": transfer["decimals"],
        })
        if not isinstance(transfer["evidence_level"], str) or transfer["evidence_level"] not in _EVIDENCE_RANK:
            raise ValueError("transfer evidence_level is unsupported")
        if not isinstance(transfer["source_independence"], str) or transfer["source_independence"] not in _INDEPENDENCE_RANK:
            raise ValueError("transfer source_independence is unsupported")
        for option_id, chain_ref, asset, recipient, amount in options:
            if (chain_ref, asset, recipient, amount) != (
                transfer["chain_ref"], identity, transfer["recipient"],
                transfer["amount_base_units"],
            ):
                continue
            evidence = transfer["evidence_level"]
            independence = transfer["source_independence"]
            if (not transfer["finalized"] or evidence not in _EVIDENCE_RANK
                    or independence not in _INDEPENDENCE_RANK
                    or _EVIDENCE_RANK.get(evidence, 0) < _EVIDENCE_RANK[min_evidence]
                    or _INDEPENDENCE_RANK.get(independence, -1) < _INDEPENDENCE_RANK[min_independence]):
                unresolved = True
                continue
            candidates.append((option_id, transfer))
    if len(candidates) > 1:
        return CandidateDecision("AMBIGUOUS", reason="multiple eligible option/transfer matches")
    if unresolved:
        return CandidateDecision(
            "INDETERMINATE",
            reason="a matching transfer candidate does not satisfy finality or evidence policy",
        )
    if not candidates:
        return CandidateDecision("NO_MATCH", reason="no exact AssetRef-bound transfer candidate")
    option_id, transfer = candidates[0]
    return CandidateDecision(
        "MATCHED", option_id,
        (transfer["chain_ref"], transfer["transaction_id"], transfer["event_index"]),
        "one exact AssetRef-bound candidate in the supplied evidence snapshot",
    )
