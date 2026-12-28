"""Minimal deterministic Payment Binding reference model.

This module performs in-memory structural matching only. It does not verify
signatures, query RPC endpoints, prove source independence, validate chain
finality, inspect Registry contracts, or establish production security.
"""
from dataclasses import dataclass
from typing import Iterable, Optional


@dataclass(frozen=True)
class PaymentOption:
    option_id: str
    chain_ref: str
    asset_identifier: str
    recipient: str
    amount_base_units: int


@dataclass(frozen=True)
class Transfer:
    chain_ref: str
    asset_identifier: str
    recipient: str
    amount_base_units: int
    transaction_id: str
    event_index: int
    finalized: bool
    evidence_level: str
    source_independence: str


@dataclass(frozen=True)
class MatchResult:
    status: str
    option_id: Optional[str] = None
    transfer_locator: Optional[tuple] = None
    reason: str = ""


_EVIDENCE_RANK = {"E1": 1, "E2": 2, "E3": 3}
_INDEPENDENCE_RANK = {"S0": 0, "S1": 1, "S2": 2, "S3": 3}


def evaluate_options(options: Iterable[PaymentOption],
                     transfers: Iterable[Transfer],
                     min_evidence: str = "E1",
                     min_independence: str = "S0") -> MatchResult:
    """Return a deterministic bounded match result for supplied snapshots."""
    if min_evidence not in _EVIDENCE_RANK:
        return MatchResult("UNSUPPORTED", reason="unknown evidence threshold")
    if min_independence not in _INDEPENDENCE_RANK:
        return MatchResult("UNSUPPORTED", reason="unknown independence threshold")

    candidates = []
    insufficient = False
    for option in options:
        for transfer in transfers:
            if (option.chain_ref, option.asset_identifier, option.recipient,
                option.amount_base_units) != (
                transfer.chain_ref, transfer.asset_identifier, transfer.recipient,
                transfer.amount_base_units):
                continue
            if not transfer.finalized:
                insufficient = True
                continue
            if transfer.evidence_level not in _EVIDENCE_RANK:
                insufficient = True
                continue
            if transfer.source_independence not in _INDEPENDENCE_RANK:
                insufficient = True
                continue
            if _EVIDENCE_RANK[transfer.evidence_level] < _EVIDENCE_RANK[min_evidence]:
                insufficient = True
                continue
            if _INDEPENDENCE_RANK[transfer.source_independence] < _INDEPENDENCE_RANK[min_independence]:
                insufficient = True
                continue
            candidates.append((option.option_id, transfer))

    if len(candidates) > 1:
        return MatchResult("AMBIGUOUS", reason="multiple eligible option/transfer matches")
    if insufficient:
        return MatchResult(
            "INDETERMINATE",
            reason="at least one matching candidate lacks required finality or assurance; uniqueness is not established")
    if len(candidates) == 1:
        option_id, transfer = candidates[0]
        return MatchResult(
            "MATCHED", option_id,
            (transfer.chain_ref, transfer.transaction_id, transfer.event_index),
            "one eligible match in the supplied evidence snapshot")
    return MatchResult("NO_MATCH", reason="no transfer matches any payment option")


def claim_once(payment_id: str, locator: tuple, claimed_payment_ids: set,
               claimed_locators: set) -> bool:
    """In-memory atomicity model; callers must serialize access to both sets."""
    if payment_id in claimed_payment_ids or locator in claimed_locators:
        return False
    claimed_payment_ids.add(payment_id)
    claimed_locators.add(locator)
    return True
