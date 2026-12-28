"""Conservative verification of Ethereum Registry registration and settlement-claim history.

This module checks event/receipt consistency and namespace-scoped claim conflicts.
It does not authenticate RPC observations, prove complete log retrieval, identify
deployed bytecode, establish canonicality/finality, or return VERIFIED.
"""
from reference.registry_events import verify_registry_log_in_receipt


class RegistryClaimVerificationError(ValueError):
    """Registry event history is internally contradictory or malformed."""


def _hex32(value, field):
    if not isinstance(value, str) or len(value) != 64:
        raise ValueError(field + " must be 64 lowercase hexadecimal characters")
    try:
        bytes.fromhex(value)
    except ValueError as exc:
        raise ValueError(field + " must be hexadecimal") from exc
    if value != value.lower():
        raise ValueError(field + " must be lowercase hexadecimal")
    return value


def _position(event):
    return (
        event["block_number"],
        event["transaction_index"],
        event["log_index"],
    )


def verify_registry_claim_history(
    event_records,
    *,
    expected_chain_id,
    expected_registry_address,
    expected_registry_namespace_id,
    expected_payment_id_hash,
    expected_merchant_id_hash,
    expected_intent_hash,
    expected_transfer_locator_hash,
    expected_option_id_hash,
    expected_claimant,
    history_complete,
    namespace_identity_verified,
    canonical_finality_verified,
):
    """Validate a namespace-scoped Registry claim history.

    Each event record is {"log": <eth_getLogs-shaped log>,
    "receipt": <transaction receipt>}. The caller must provide the complete
    relevant Namespace history, including every SettlementClaimed event needed
    to test Transfer Locator uniqueness.

    The three external-gate booleans are verifier conclusions, not facts this
    helper can establish. False gates force INDETERMINATE. Even when all gates
    are true, this helper returns CONSISTENT, never the protocol outcome VERIFIED.
    """
    for name, value in (
        ("history_complete", history_complete),
        ("namespace_identity_verified", namespace_identity_verified),
        ("canonical_finality_verified", canonical_finality_verified),
    ):
        if not isinstance(value, bool):
            raise ValueError(name + " must be boolean")

    payment_hash = _hex32(expected_payment_id_hash, "expected_payment_id_hash")
    expected_merchant_hash = _hex32(expected_merchant_id_hash, "expected_merchant_id_hash")
    expected_intent = _hex32(expected_intent_hash, "expected_intent_hash")
    locator_hash = _hex32(expected_transfer_locator_hash, "expected_transfer_locator_hash")
    option_hash = _hex32(expected_option_id_hash, "expected_option_id_hash")
    namespace_id = _hex32(expected_registry_namespace_id, "expected_registry_namespace_id")
    if not isinstance(expected_claimant, str) or len(expected_claimant) != 42 or not expected_claimant.startswith("0x"):
        raise ValueError("expected_claimant must be a 20-byte EVM address")
    if any(ch not in "0123456789abcdefABCDEF" for ch in expected_claimant[2:]):
        raise ValueError("expected_claimant must be hexadecimal")
    expected_claimant = expected_claimant.lower()

    if not isinstance(event_records, list) or not event_records:
        raise ValueError("event_records must be a non-empty list")

    decoded_events = []
    for index, record in enumerate(event_records):
        if not isinstance(record, dict) or set(record) != {"log", "receipt"}:
            raise ValueError("event_records[" + str(index) + "] must contain exactly log and receipt")
        try:
            event = verify_registry_log_in_receipt(
                record["log"], record["receipt"],
                expected_registry_address, expected_chain_id,
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise RegistryClaimVerificationError(
                "event_records[" + str(index) + "] failed Registry receipt binding: " + str(exc)
            ) from exc
        if event["chain_id"] != expected_chain_id:
            raise RegistryClaimVerificationError("Registry event chain ID mismatch")
        decoded_events.append(event)

    registry_addresses = {event["registry_address"] for event in decoded_events}
    if len(registry_addresses) != 1:
        raise RegistryClaimVerificationError("events span multiple Registry contracts")

    # The decoded event stream must have a deterministic, strictly increasing
    # EVM log position. Duplicate positions are never silently deduplicated.
    positions = [_position(event) for event in decoded_events]
    if len(set(positions)) != len(positions):
        raise RegistryClaimVerificationError("duplicate Registry event position")
    if positions != sorted(positions):
        raise RegistryClaimVerificationError("Registry events are not in canonical log order")

    registrations = [
        event for event in decoded_events
        if event["event_type"] == "PaymentRegistered"
        and event["payment_id_hash"] == payment_hash
    ]
    if len(registrations) != 1:
        raise RegistryClaimVerificationError(
            "target Payment ID must have exactly one PaymentRegistered event in supplied history"
        )
    registration = registrations[0]
    merchant_hash = registration["merchant_id_hash"]
    if merchant_hash != expected_merchant_hash:
        raise RegistryClaimVerificationError("PaymentRegistered Merchant ID does not match expected Merchant ID")
    if registration["intent_hash"] != expected_intent:
        raise RegistryClaimVerificationError("PaymentRegistered Intent Hash does not match expected Intent")

    target_claims = [
        event for event in decoded_events
        if event["event_type"] == "SettlementClaimed"
        and event["payment_id_hash"] == payment_hash
    ]
    if len(target_claims) != 1:
        raise RegistryClaimVerificationError(
            "target Payment ID must have exactly one SettlementClaimed event"
        )
    claim = target_claims[0]
    if _position(registration) >= _position(claim):
        raise RegistryClaimVerificationError("SettlementClaimed does not follow PaymentRegistered")
    if claim["transfer_locator_hash"] != locator_hash:
        raise RegistryClaimVerificationError("SettlementClaimed Transfer Locator does not match expected value")
    if claim["option_id_hash"] != option_hash:
        raise RegistryClaimVerificationError("SettlementClaimed option does not match expected value")
    if claim["claimant"].lower() != expected_claimant:
        raise RegistryClaimVerificationError("SettlementClaimed claimant does not match expected Registry Authority")

    # A Transfer Locator remains consumed even if its original claim is later
    # invalidated. Any other Payment ID using the same locator is a conflict.
    locator_claims = [
        event for event in decoded_events
        if event["event_type"] == "SettlementClaimed"
        and event["transfer_locator_hash"] == locator_hash
    ]
    if len(locator_claims) != 1:
        raise RegistryClaimVerificationError(
            "Transfer Locator is claimed more than once in supplied Namespace history"
        )

    target_events = [
        event for event in decoded_events
        if event.get("payment_id_hash") == payment_hash
    ]
    claim_invalidations = [
        event for event in target_events
        if event["event_type"] == "SettlementClaimInvalidated"
        and event["transfer_locator_hash"] == locator_hash
    ]
    if len(claim_invalidations) > 1:
        raise RegistryClaimVerificationError("target settlement claim is invalidated more than once")
    if claim_invalidations and _position(claim_invalidations[0]) <= _position(claim):
        raise RegistryClaimVerificationError("claim invalidation does not follow SettlementClaimed")

    payment_invalidations = [
        event for event in target_events
        if event["event_type"] == "PaymentInvalidated"
    ]
    if len(payment_invalidations) > 1:
        raise RegistryClaimVerificationError("target registration is invalidated more than once")
    if payment_invalidations and _position(payment_invalidations[0]) <= _position(registration):
        raise RegistryClaimVerificationError("PaymentInvalidated does not follow PaymentRegistered")

    # A target payment cannot be expired/cancelled/superseded before its claim.
    terminal_before_claim = [
        event for event in target_events
        if event["event_type"] in {"PaymentExpired", "PaymentCancelled", "PaymentSuperseded"}
        and _position(event) < _position(claim)
    ]
    if terminal_before_claim:
        raise RegistryClaimVerificationError("target Payment ID became non-claimable before its settlement claim")

    gates = {
        "complete_namespace_history": history_complete,
        "registry_namespace_identity": namespace_identity_verified,
        "canonicality_and_finality": canonical_finality_verified,
    }
    status = "CONSISTENT" if all(gates.values()) else "INDETERMINATE"
    return {
        "status": status,
        "protocol_outcome": "NOT_ESTABLISHED",
        "registry_namespace_id": namespace_id,
        "registry_chain_id": expected_chain_id,
        "registry_address": next(iter(registry_addresses)),
        "payment_id_hash": payment_hash,
        "merchant_id_hash": merchant_hash,
        "intent_hash": expected_intent,
        "transfer_locator_hash": locator_hash,
        "option_id_hash": option_hash,
        "claimant": expected_claimant,
        "claim_status": "INVALIDATED" if claim_invalidations else "CLAIMED",
        "registration_block_number": registration["block_number"],
        "claim_block_number": claim["block_number"],
        "claim_transaction_hash": claim["transaction_hash"],
        "external_gates": gates,
        "limitations": [
            "Receipt membership is RPC-object consistency, not cryptographic block inclusion proof.",
            "History completeness and external gate booleans are caller-supplied conclusions.",
            "Namespace uniqueness is not established unless the supplied history is complete and authenticated.",
            "Registry Claim acceptance does not establish that the payment-chain transfer is valid or final.",
            "This helper never returns VERIFIED.",
        ],
    }
