"""Deterministic in-memory Registry state model for draft v0.1.

This model exercises state and atomicity rules. It is not an EVM contract,
does not query a payment chain, and does not provide production persistence.
"""
import re
from copy import deepcopy

from reference.order_reference import derive_order_reference_commitment


HEX32 = re.compile(r"^[0-9a-f]{64}$")


class RegistryStateModel:
    def __init__(self):
        self.registrations = {}
        self.recipient_owners = {}
        self.transfer_owners = {}
        self.claims = {}
        self.replacement_links = []

    @staticmethod
    def _require_hex32(value, field):
        if not isinstance(value, str) or not HEX32.fullmatch(value):
            raise ValueError(field + " must be 64 lowercase hexadecimal characters")

    def register_payment(self, payment_id, intent_hash, merchant_id,
                         order_reference, authority, options, expires_at, now):
        self._require_hex32(intent_hash, "intent_hash")
        if not isinstance(payment_id, str) or not payment_id:
            raise ValueError("payment_id is required")
        if payment_id in self.registrations:
            raise ValueError("Payment ID already registered")
        if not all(isinstance(value, str) and value for value in
                   (merchant_id, order_reference, authority)):
            raise ValueError("merchant_id, order_reference, and authority are required")
        if not isinstance(expires_at, int) or isinstance(expires_at, bool):
            raise ValueError("expires_at must be an integer Registry Host timestamp")
        if not isinstance(now, int) or isinstance(now, bool) or expires_at <= now:
            raise ValueError("expires_at must be later than the current Registry Host timestamp")
        options = list(options)
        if not options:
            raise ValueError("at least one payment option is required")

        option_map = {}
        commitments = set()
        for option in options:
            if not isinstance(option, dict):
                raise ValueError("each option must be an object")
            option_id = option.get("option_id")
            commitment = option.get("recipient_commitment")
            if not isinstance(option_id, str) or not option_id or option_id in option_map:
                raise ValueError("option_id values must be non-empty and unique")
            self._require_hex32(commitment, "recipient_commitment")
            option_map[option_id] = deepcopy(option)
            commitments.add(commitment)

        conflicts = [
            commitment for commitment in commitments
            if commitment in self.recipient_owners
            and self.recipient_owners[commitment] != payment_id
        ]
        if conflicts:
            raise ValueError("recipient commitment already reserved by another Payment ID")

        # All validation and conflict checks complete before any state mutation.
        self.registrations[payment_id] = {
            "payment_id": payment_id,
            "intent_hash": intent_hash,
            "merchant_id": merchant_id,
            "order_reference": order_reference,
            "order_reference_hash": derive_order_reference_commitment(order_reference),
            "authority": authority,
            "options": option_map,
            "expires_at": expires_at,
            "status": "REGISTERED",
        }
        for commitment in commitments:
            self.recipient_owners.setdefault(commitment, payment_id)

    def effective_status(self, payment_id, now):
        record = self.registrations[payment_id]
        if record["status"] == "REGISTERED" and now >= record["expires_at"]:
            return "EXPIRED"
        return record["status"]

    def expire_payment(self, payment_id, now):
        record = self.registrations[payment_id]
        if record["status"] != "REGISTERED" or now < record["expires_at"]:
            raise ValueError("payment is not eligible for expiration")
        record["status"] = "EXPIRED"

    def cancel_payment(self, payment_id, caller, now):
        record = self.registrations[payment_id]
        if caller != record["authority"]:
            raise ValueError("caller is not the current merchant Registry Authority")
        if self.effective_status(payment_id, now) != "REGISTERED":
            raise ValueError("only a claimable registration may be cancelled")
        if payment_id in self.claims:
            raise ValueError("a payment with a claim cannot be cancelled")
        record["status"] = "CANCELLED"

    def invalidate_registration(self, payment_id, caller, reason_code, now):
        record = self.registrations[payment_id]
        if caller != record["authority"]:
            raise ValueError("caller is not the current merchant Registry Authority")
        if self.effective_status(payment_id, now) != "REGISTERED" or payment_id in self.claims:
            raise ValueError("registration is not eligible for invalidation")
        if not isinstance(reason_code, str) or not reason_code:
            raise ValueError("reason_code is required")
        record["status"] = "INVALIDATED"

    def claim_settlement(self, payment_id, intent_hash, option_id,
                         transfer_locator_hash, caller, now):
        record = self.registrations[payment_id]
        if self.effective_status(payment_id, now) != "REGISTERED":
            raise ValueError("payment registration is not claimable")
        if caller != record["authority"]:
            raise ValueError("caller is not the current merchant Registry Authority")
        if intent_hash != record["intent_hash"]:
            raise ValueError("Intent Hash does not match registration")
        if option_id not in record["options"]:
            raise ValueError("option_id is not part of the registered Intent")
        self._require_hex32(transfer_locator_hash, "transfer_locator_hash")
        if payment_id in self.claims:
            raise ValueError("Payment ID already has a claim")
        if transfer_locator_hash in self.transfer_owners:
            raise ValueError("Transfer Locator already claimed")
        # The following writes are one atomic transition in the model.
        claim = {
            "payment_id": payment_id,
            "intent_hash": intent_hash,
            "option_id": option_id,
            "transfer_locator_hash": transfer_locator_hash,
            "authority": caller,
            "status": "CLAIMED",
        }
        self.claims[payment_id] = claim
        self.transfer_owners[transfer_locator_hash] = payment_id
        record["status"] = "SETTLED"
        return deepcopy(claim)

    def invalidate_settlement_claim(self, payment_id, caller, reason_code):
        record = self.registrations[payment_id]
        claim = self.claims[payment_id]
        if caller != record["authority"]:
            raise ValueError("caller is not the current merchant Registry Authority")
        if claim["status"] != "CLAIMED" or record["status"] != "SETTLED":
            raise ValueError("claim is not eligible for invalidation")
        if not isinstance(reason_code, str) or not reason_code:
            raise ValueError("reason_code is required")
        claim["status"] = "INVALIDATED"
        claim["reason_code"] = reason_code
        record["status"] = "INVALIDATED"
        # Payment ID, recipient commitment, and Transfer Locator remain consumed.

    def replace_payment(self, previous_payment_id, replacement_payment_id,
                        replaces_payment_id, intent_hash, merchant_id,
                        order_reference, authority, options, expires_at,
                        reason_code, now):
        previous = self.registrations[previous_payment_id]
        if previous_payment_id == replacement_payment_id:
            raise ValueError("replacement Payment ID must differ")
        if replaces_payment_id != previous_payment_id:
            raise ValueError("replacement Intent must reference the previous Payment ID")
        if authority != previous["authority"]:
            raise ValueError("caller is not the current merchant Registry Authority")
        if merchant_id != previous["merchant_id"]:
            raise ValueError("replacement must belong to the same Merchant ID")
        order_reference_hash = derive_order_reference_commitment(order_reference)
        if order_reference_hash != previous["order_reference_hash"]:
            raise ValueError("replacement must use the same Merchant Order Reference")
        if previous_payment_id in self.claims:
            raise ValueError("a registration with a claim cannot be replaced")
        if not isinstance(reason_code, str) or not reason_code:
            raise ValueError("reason_code is required")

        previous_state = self.effective_status(previous_payment_id, now)
        if previous_state not in ("REGISTERED", "EXPIRED"):
            raise ValueError("previous registration is not eligible for replacement")

        # Registering the new Payment ID performs all option and recipient
        # reservation checks before any mutation to the previous registration.
        self.register_payment(
            replacement_payment_id, intent_hash, merchant_id, order_reference,
            authority, options, expires_at, now
        )

        if previous_state == "REGISTERED":
            previous["status"] = "SUPERSEDED"
        else:
            previous["status"] = "EXPIRED"
        link = {
            "previous_payment_id": previous_payment_id,
            "replacement_payment_id": replacement_payment_id,
            "merchant_id": merchant_id,
            "order_reference_hash": order_reference_hash,
            "replacement_reason_code": reason_code,
            "previous_registration_state": previous_state,
            "link_block_timestamp": now,
        }
        self.replacement_links.append(link)
        return deepcopy(link)
