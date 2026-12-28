"""In-memory atomic model of permanent CP-RC-1 recipient reservations.

This is a deterministic reference model, not an on-chain Registry implementation.
"""
import re


COMMITMENT_RE = re.compile(r"^[0-9a-f]{64}$")


def reserve_recipient_commitments(state, payment_id, commitments):
    """Atomically reserve all commitments for one Payment ID.

    Existing reservations by the same Payment ID are idempotent. Any conflict
    with another Payment ID rejects the entire operation without mutation.
    There is intentionally no release operation.
    """
    if not isinstance(state, dict):
        raise TypeError("state must be a mutable dictionary")
    if not isinstance(payment_id, str) or not payment_id:
        raise ValueError("payment_id is required")
    commitments = list(commitments)
    if not commitments:
        raise ValueError("at least one recipient commitment is required")
    if any(not isinstance(value, str) or not COMMITMENT_RE.fullmatch(value)
           for value in commitments):
        raise ValueError("each recipient commitment must be 64 lowercase hexadecimal characters")

    unique_commitments = set(commitments)
    conflicts = {
        commitment: state[commitment]
        for commitment in unique_commitments
        if commitment in state and state[commitment] != payment_id
    }
    if conflicts:
        raise ValueError("recipient commitment already reserved by another Payment ID")

    for commitment in unique_commitments:
        state.setdefault(commitment, payment_id)
    return state
