# CCP-SPEC-005 — Payment Binding Specification

**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Applies to:** CloudChainPay Protocol v0.1

## 1. Purpose and Scope

This specification defines how a blockchain transfer is deterministically associated with a specific CloudChainPay Payment ID.

The central problem is that a blockchain transaction proves that a transfer occurred, but does not necessarily prove which commercial payment obligation that transfer fulfills.

Payment Binding connects:

- A merchant-authorized Payment Intent.
- A registered Payment ID.
- A specific blockchain transfer event.
- A Claim Registry record.
- An independently verifiable settlement result.

The v0.1 baseline uses Address Binding with a unique recipient address for each Payment Intent.

This specification does not make the Claim Registry a blockchain transaction oracle. The Registry cannot independently verify an external TRC-20 transfer merely because a merchant submits a settlement claim.

An Independent Verifier must independently inspect the blockchain evidence.

## 2. Core Design Principles

Payment Binding must satisfy the following principles:

1. Deterministic association between a payment obligation and its transfer evidence.
2. Exact asset, recipient, and amount matching.
3. Identification of the specific transfer event.
4. Protection against duplicate settlement claims.
5. Explicit treatment of ambiguous transfers.
6. Independent verification without trusting a merchant API.
7. Preservation of historical evidence.
8. No silent reassignment of registered payment addresses.

A matching amount alone is insufficient.

A matching recipient address alone is insufficient.

A transaction hash alone is insufficient.

A merchant's declaration that a payment has been received is insufficient.

## 3. Payment Binding Modes

### 3.1 Address Binding

Address Binding assigns a unique recipient address to a specific Payment Intent.

The verifier determines whether an observed transfer satisfies the registered Intent by checking:

- Chain reference.
- Asset identifier.
- Recipient address.
- Exact amount.
- Transfer event identity.
- Transaction execution result.
- Block finality.
- Registry registration.
- Claim uniqueness.

Address Binding is the mandatory v0.1 baseline.

### 3.2 Contract Binding

Contract Binding uses an on-chain payment contract that explicitly records a Payment ID or equivalent commitment during payment execution.

This can provide a stronger direct association between the payment and its commercial obligation.

Contract Binding is outside the v0.1 implementation scope.

It requires a separate contract specification, security review, and independent audit.

### 3.3 Transfer Matching Binding

Transfer Matching Binding attempts to associate transfers with payment obligations using shared addresses and transaction attributes.

This mode can become ambiguous when multiple payment obligations have similar or identical parameters.

It is not supported as an automatic settlement method in v0.1.

A verifier must return `AMBIGUOUS` when the evidence cannot identify one unique payment association.

## 4. Address Binding Requirements

### 4.1 Unique Recipient Assignment

Each registered Payment Intent must have one designated recipient address.

Within the same Registry instance, the v0.1 baseline requires uniqueness for the tuple:

`(chain_ref, asset_id, recipient)`

A recipient address registered for one Payment Intent must not be registered for another Payment Intent under the same Registry instance and asset scope.

This restriction applies even after the Payment Intent expires.

### 4.2 No Silent Address Reuse

A registered recipient address must not be silently reassigned to another Payment ID.

Expiration does not automatically release an address.

Invalidation, cancellation, or supersession does not automatically make an address reusable.

The original assignment and its history must remain available.

This rule reduces the risk that a delayed transfer will be attributed to a different payment obligation.

### 4.3 Address Control

The merchant must control the recipient address or have a documented authorization mechanism for receiving transfers at that address.

The merchant must not provide private keys to CloudChainPay.

The exact address derivation or authorization mechanism is implementation-specific and must be documented by the merchant.

A particular HD wallet derivation scheme is not mandatory under this specification.

### 4.4 Address Validation

The verifier must validate the recipient using the canonical address rules of the specified chain profile.

For TRON, the verifier must use the exact network-specific address and contract conventions defined by the TRON chain profile.

A display-formatted address must not be used as a substitute for canonical address validation.

## 5. Transfer Evidence Model

### 5.1 Transfer Event

A transfer is not identified solely by a transaction hash.

The protocol identifies a specific asset transfer event using a Transfer Locator.

The v0.1 account-model locator contains:

- `chain_ref`
- `locator_type`, fixed to `account_event` for supported v0.1 account-model profiles
- `transaction_id`, represented as the profile-defined canonical hexadecimal transaction identifier
- `event_index`, a zero-based transaction-local event ordinal

The event index MUST refer to the event's position in the transaction execution's ordered event/log collection, not a block-global log index. The Chain Profile MUST define the source collection and event filtering semantics. A transaction hash alone is insufficient. UTXO output locators use `locator_type=utxo_output` and `output_index`, but UTXO profiles are outside the v0.1 supported-network baseline.

### 5.2 Required Transfer Evidence

The verifier must independently establish:

- The transaction exists on the specified chain.
- The transaction execution succeeded.
- The relevant asset contract is correct.
- The transfer event exists.
- The transfer event represents the expected asset movement.
- The recipient matches the registered recipient.
- The amount matches exactly.
- The event is included in a block satisfying the applicable finality policy.

A transaction receipt or event returned by one RPC endpoint must not automatically be treated as complete independent proof.

### 5.3 Sender Address

The sender address may be recorded as supporting evidence.

However, v0.1 Address Binding does not require the sender to be specified in the Payment Intent.

The verifier must not infer customer identity solely from the sender address.

A sender address is not necessarily a unique person, business, or account identity.

### 5.4 Multiple Transfer Events

A transaction may contain multiple transfer events.

The verifier must inspect the individual events and identify the exact event satisfying the Intent.

If more than one event independently satisfies the same Payment Intent, the verifier must not arbitrarily select one.

The result must be `AMBIGUOUS` unless a formally defined rule establishes an unambiguous outcome.

## 6. Exact Matching Rules

A candidate transfer must satisfy all of the following conditions:

1. `chain_ref` equals the Intent chain reference.
2. The transfer originates from the expected asset contract or native asset mechanism.
3. The transfer event represents a successful asset movement.
4. The recipient equals the registered recipient.
5. The transferred amount equals the Intent amount exactly.
6. The transaction execution succeeded.
7. The transfer satisfies the applicable time and expiration rules.
8. The transfer satisfies the applicable finality policy.
9. The Payment ID has a valid Registry registration.
10. The Transfer Locator has not already been claimed by another Payment ID under the applicable Registry uniqueness scope.
11. The Payment ID has not already received a formal settlement claim.

No fuzzy matching, amount tolerance, address substitution, or symbol-based asset matching is permitted.

## 7. Payment Amount Rules

### 7.1 Exact Amount

The v0.1 baseline requires one transfer event whose amount exactly equals the Payment Intent amount.

The verifier must compare integer values in the asset's smallest unit.

Floating-point comparisons are prohibited.

### 7.2 Partial Payments

Partial payments are not supported in v0.1.

A transfer with an amount lower than the Intent amount must not be marked `VERIFIED`.

It may be recorded as observed evidence, but it does not satisfy the formal settlement requirement.

### 7.3 Overpayments

An amount greater than the Intent amount does not satisfy the v0.1 exact-match rule.

The verifier must not silently accept an overpayment as successful settlement.

### 7.4 Multiple Transfers

Multiple smaller transfers must not be accumulated automatically to satisfy one Payment Intent.

Such functionality requires a separate payment aggregation specification.

### 7.5 Incorrect Assets

A transfer using the wrong token contract or an unsupported asset must not satisfy the Intent, even if its symbol and apparent value match the requested asset.

## 8. Expiration and Chain Time

### 8.1 Intent Expiration

Payment Intent expiration is defined by CCP-SPEC-004.

The verifier must use the chain-specific inclusion-time rules defined by the applicable Finality Profile.

### 8.2 Inclusion Time

The verifier must determine whether the transfer was included within the valid payment period.

The authoritative timestamp source, permitted tolerance, and block interpretation must be defined by the chain profile.

A merchant API timestamp or customer-reported payment time is not sufficient.

### 8.3 Delayed Finality

A transfer may be included before Intent expiration but reach finality afterward.

Such a transfer must be evaluated using its authoritative inclusion time and the applicable finality rules.

Finality time must not be confused with transfer inclusion time.

### 8.4 Late Transfers

A transfer included after the Intent expiration time does not satisfy the normal v0.1 payment requirement.

It must not be automatically accepted as a valid settlement.

The evidence may be retained for manual handling or a separately defined recovery procedure.

### 8.5 Uncertain Time Evidence

If the verifier cannot reliably establish the relevant inclusion time, it must return `INDETERMINATE` rather than guessing.

## 9. Claim Registry Interaction

### 9.1 Pre-Registration

The v0.1 baseline uses Pre-Registered Payment Binding.

Before presenting payment instructions, the merchant must register the Payment Intent commitment and recipient address in the designated Registry.

The registration must satisfy the applicable Registry finality policy.

### 9.2 Registration Data

The proposed registration record contains:

- Payment ID.
- Intent Hash.
- Merchant identity reference.
- Chain reference.
- Asset identifier.
- Recipient address.
- Expiration information.
- Registry-specific registration identifier.

The Registry contract specification defines the exact storage layout and event format.

### 9.3 Settlement Claim

After observing a candidate transfer, the merchant may submit a Settlement Record.

The proposed Settlement Record contains:

- Payment ID.
- Intent Hash.
- Transfer Locator.
- Merchant settlement authority reference.
- Settlement claim identifier.

The Registry records the submitted claim according to its authorization and uniqueness rules.

### 9.4 Registry Limitations

The TRON Registry contract cannot directly inspect an external TRC-20 transaction receipt or independently establish that a specific Transfer event satisfies a Payment Intent.

A Settlement Record is therefore a merchant-submitted declaration.

It is not proof that the Registry contract verified the transfer.

An Independent Verifier must inspect the underlying blockchain transaction and event independently.

### 9.5 One Formal Claim

The v0.1 baseline permits at most one formal settlement claim for a Payment ID.

The Registry must reject additional conflicting claims unless an explicitly defined invalidation or recovery procedure applies.

A rejected claim must not erase historical evidence.

### 9.6 Transfer Locator Uniqueness

Within the applicable Registry uniqueness scope, one Transfer Locator must not be successfully claimed by multiple Payment IDs.

The uniqueness key must include the canonical chain reference and exact event locator.

Different Registry instances do not automatically share a global uniqueness state.

## 10. Verification Procedure

An Independent Verifier should execute the following procedure:

1. Load the Payment Intent.
2. Validate its schema and protocol version.
3. Recompute the Payment ID.
4. Recompute the Intent Hash.
5. Verify the merchant signature.
6. Verify the merchant identity and applicable key history.
7. Retrieve the Payment Registration from the designated Registry.
8. Check that the registered Intent Hash matches.
9. Check that the registered recipient and asset match the Intent.
10. Retrieve the candidate blockchain transaction.
11. Verify transaction execution success.
12. Inspect the exact transfer event.
13. Verify the asset contract.
14. Verify recipient and exact amount.
15. Determine authoritative inclusion time.
16. Verify transaction finality.
17. Retrieve the Settlement Record, if present.
18. Check Transfer Locator uniqueness.
19. Check whether the Payment ID has already been formally settled.
20. Produce a verification result with evidence references.

The verifier must not rely solely on the merchant's Settlement Record or an official CloudChainPay API response.

## 11. Verification Outcomes

The following outcomes apply to Payment Binding.

### 11.1 VERIFIED

A unique transfer satisfies every required matching, authorization, Registry, and finality condition.

The result must identify the protocol version, verification time, evidence level, and applicable Finality Profile.

### 11.2 PENDING

The payment evidence exists or registration is in progress, but one or more required finality or confirmation conditions have not yet been satisfied.

PENDING is not successful settlement.

### 11.3 INDETERMINATE

The verifier cannot obtain enough reliable evidence to establish the result.

Examples include unavailable blockchain data, unresolved chain finality, or unavailable historical Registry evidence.

### 11.4 AMBIGUOUS

Multiple candidate transfer events satisfy the observable matching conditions, and the protocol cannot determine one unique valid association.

The verifier must not guess.

### 11.5 CONFLICT

The evidence contradicts an existing Registry claim, an established settlement record, or a uniqueness constraint.

### 11.6 REJECTED

The candidate transfer or payment commitment violates a mandatory protocol requirement.

A rejection must include a machine-readable reason.

## 12. Duplicate Payment and Conflict Handling

### 12.1 Duplicate Transfer Submission

Submitting the same Transfer Locator more than once must not create multiple successful settlement records.

### 12.2 Same Transfer, Multiple Payment IDs

The same transfer event must not settle multiple Payment IDs within the applicable Registry uniqueness scope.

### 12.3 Multiple Transfers for One Intent

If multiple candidate transfers independently match one Intent, the verifier must return `AMBIGUOUS` or `CONFLICT`, according to the evidence.

The protocol must not use arrival order as an implicit selection rule.

### 12.4 Conflicting Settlement Claims

Conflicting claims must preserve all original records.

An invalidation or correction must be represented as an explicit historical event.

No record may be silently deleted or overwritten.

## 13. Address Lifecycle and Merchant Operations

The merchant is responsible for managing recipient addresses.

The operational process should include:

- Unique address allocation.
- Payment Intent association.
- Registry registration before payment instructions are presented.
- Monitoring for incoming transfers.
- Verification of transfer events.
- Settlement claim submission.
- Long-term preservation of evidence.

A merchant should not reuse an expired payment address for a different payment obligation.

Address reuse can cause delayed transfers to become indistinguishable from new payment attempts.

The merchant must account for chain-specific address activation, transfer costs, resource requirements, and asset-specific restrictions.

For TRON, new-address activation and USDT transfer behavior must be tested under the relevant network conditions.

## 14. Evidence and Receipt Requirements

A successful Payment Binding result should preserve:

- Payment Intent.
- Merchant signature.
- Payment Registration.
- Blockchain transaction reference.
- Transfer event index.
- Relevant transaction receipt.
- Asset contract reference.
- Recipient and amount.
- Block reference.
- Finality evidence.
- Settlement Record.
- Verification result.
- Verification software and protocol version.
- Evidence source and evidence level.

These materials form part of the Payment Receipt defined by the receipt specification.

A verifier's conclusion is an attestation.

It must not replace the underlying transaction and Registry evidence.

## 15. Security Considerations

Implementations must account for:

- Replayed transaction claims.
- Duplicate transfer events.
- Address reassignment.
- Incorrect token contracts.
- Malicious merchant declarations.
- RPC data inconsistencies.
- Blockchain reorganizations.
- Delayed transaction inclusion.
- Expired payment attempts.
- Registry compromise.
- Merchant key compromise.
- Conflicting claims across Registry instances.

A Registry provides uniqueness only within its explicitly defined scope.

A successful merchant claim does not independently establish that the transfer is valid.

Multiple RPC endpoints do not necessarily provide independent evidence if they share the same upstream data provider.

Conflicting chain evidence must not be converted into VERIFIED.

## 16. Implementation Status and Open Issues

This specification is a protocol design draft.

The following items remain to be specified and tested:

- Exact Transfer Locator format for TRON.
- Exact TRON event-index interpretation.
- TRON transaction success validation.
- TRON finality verification rules.
- USDT contract identification and asset profile.
- Exact Registry registration interface.
- Settlement Record authorization.
- Transfer Locator uniqueness implementation.
- Address assignment and lifecycle rules.
- Expiration and block-time tolerance.
- Duplicate and conflicting claim state transitions.
- Independent verifier test vectors.
- Reorganization and historical evidence handling.

The v0.1 design does not claim that the Registry contract independently verifies external TRC-20 transfers.

No production-ready Payment Binding implementation is claimed.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 16. Normative Reconciliation Addendum — Binding Profiles and Address Lifecycle

**Status:** Draft normative clarification. This section controls over inconsistent earlier proposals.

### 16.1 Payment Option Binding

For v0.1, each Payment Intent `payment_options[]` entry MUST reference exactly one versioned Binding Profile. The profile MUST define the chain-specific recipient representation, asset scope, exact amount semantics, transfer-event locator semantics, uniqueness key, and the conditions under which a transfer is eligible for binding.

The protocol-level binding model is separate from wallet implementation. A Binding Profile MUST NOT require a specific wallet vendor or imply that CloudChainPay derives or controls merchant private keys.

### 16.2 Recipient Assignment and Uniqueness

For Address Binding, the Registry MUST reserve the tuple `(Registry Namespace, ChainRef, canonical_recipient)` within its Namespace according to the profile's stated scope. AssetRef is excluded from this uniqueness key. A recipient reservation MUST remain historically visible and MUST NOT be released merely because an Intent expires, is cancelled, invalidated, or superseded.

Where one Payment Intent contains alternative options on different chains, each option has its own chain-scoped recipient reservation. A recipient assigned to one option MUST NOT be silently reassigned to another Payment ID within the same Registry Namespace.

### 16.3 Binding Profile Lifecycle

A Binding Profile MUST define:

- Profile identifier and immutable version.
- Supported ChainRef and AssetRef formats.
- Recipient canonicalization and validation.
- Recipient uniqueness scope: Registry Namespace plus ChainRef and canonical recipient; AssetRef is excluded by CP-RC-1.
- Assignment and activation conditions.
- Expiration behavior and any late-claim boundary.
- Cancellation, supersession, and terminal-state behavior.
- Transfer locator format and event-selection rules.
- Required evidence and finality policy references.

A profile update MUST NOT retroactively change the meaning of an existing Payment Intent. Existing Intents remain bound to the profile version they reference.

### 16.4 Wallet Derivation Is an Implementation Guide

HD derivation path, account index allocation, key custody, address generation, address monitoring, and wallet recovery are wallet implementation concerns, not universal protocol-level requirements. An implementation guide MAY define deterministic derivation conventions, but MUST NOT imply that the protocol has access to seed phrases or private keys.

A merchant implementation SHOULD maintain a durable mapping between Payment ID / option_id and the allocated recipient address, derivation metadata, and lifecycle state. Sensitive derivation paths or account metadata SHOULD be protected where their disclosure would weaken privacy or operational security.

### 16.5 Consolidation and Fees

Funds may later be consolidated from payment addresses to merchant treasury addresses by merchant-controlled wallet operations. Consolidation is not part of Payment Binding and MUST NOT alter the original transfer evidence or Payment ID. Network fees, sweeps, and treasury movements MUST NOT be counted as customer settlement unless they independently satisfy the original Payment Intent, which ordinary consolidation transfers do not.

### 16.6 UTXO Extension Boundary

The v0.1 baseline defines account-model transfer profiles. UTXO output binding is reserved for a future profile. A future UTXO profile will need to define transaction output index, output script/address normalization, spent-output semantics, and reorganization handling. This document does not claim v0.1 UTXO support.

---

## 17. Normative Reconciliation Addendum — CP-RC-1 Recipient Commitment and Non-Reusable Address Allocation

**Status:** Draft normative clarification. This section controls over earlier recipient uniqueness wording in this document.

### 17.1 Canonical Recipient and Commitment

Each Address Binding payment option MUST contain both `recipient` and `recipient_commitment`. The `recipient` value MUST be in the canonical string representation defined by the referenced Chain Profile. The commitment MUST be calculated using CP-RC-1:

```text
Encode(tag, value) = tag || uint32_be(length(value)) || value

M = Encode(0x01, ASCII("CLOUDCHAINPAY-RECIPIENT-COMMITMENT-V1"))
 || Encode(0x02, UTF8(chain_ref))
 || Encode(0x03, UTF8(canonical_recipient))

RecipientCommitment = SHA256(M)
```

The external representation is exactly 64 lowercase hexadecimal characters. The ChainRef and canonical recipient are inputs. AssetRef is deliberately excluded. A verifier MUST validate the recipient's canonical form under the selected Chain Profile and recompute the commitment; a mismatch MUST cause the option to be rejected.

### 17.2 Reservation Scope and Asset Independence

Within one Registry Namespace, the permanent Address Binding reservation key is the CP-RC-1 RecipientCommitment. Because ChainRef is part of the commitment, the same address string on different chains has different reservation keys. Because AssetRef is excluded, the same canonical recipient on the same chain MUST NOT be assigned to different Payment IDs merely by changing the token or asset.

Multiple alternative options belonging to the same Payment ID MAY contain the same RecipientCommitment, including options for different assets on the same chain. The Registry MUST treat these as one reservation owned by that Payment ID. A different Payment ID MUST NOT acquire the same RecipientCommitment in the same Namespace.

### 17.3 Registry Reservation Enforcement

During registration, the Registry MUST atomically process every option's RecipientCommitment. If a commitment has no owner, the Registry MUST reserve it for the registering Payment ID. If it is already reserved by the same Payment ID, the Registry MAY accept the additional option. If it is reserved by another Payment ID, the entire registration MUST revert or be rejected without partial reservation.

The Registry reservation is a uniqueness commitment, not proof that the supplied recipient string is canonical. The Independent Verifier MUST recompute CP-RC-1 from the signed Intent and Chain Profile before accepting the payment option. A merchant MUST NOT be able to obtain VERIFIED status using a commitment that does not match the signed canonical recipient.

### 17.4 Permanent Reservation and Terminal States

A RecipientCommitment reservation MUST NOT be released, reassigned, or deleted because a Payment Intent expires, is cancelled, superseded, invalidated, or settled. A replacement Payment Intent with a new Payment ID MUST use a new recipient commitment on the same chain. A retry of the same Intent MUST reuse the original recipient, commitment, Payment ID, and signature.

Reservation retention and payment eligibility are separate. Expiration or cancellation MAY end the period during which a transfer can satisfy the Intent under the relevant Finality Profile, but MUST NOT free the address for a different Payment ID. Late-claim rules remain governed by the applicable Registry and Finality Profiles.

### 17.5 Wallet Allocation Boundary

The protocol defines the canonical recipient commitment and Registry uniqueness rule. It does not define a universal HD derivation path, wallet account index, key hierarchy, seed format, or wallet recovery procedure. Those are wallet implementation concerns and MUST be documented in a chain-specific wallet implementation guide. The protocol MUST NOT receive or control seed phrases or private keys.

A merchant wallet SHOULD allocate a recipient once, persist its mapping to Payment ID and option_id, and never recycle a derived address index. Once a signed Intent or payment instruction has been disclosed, the wallet MUST NOT reassign that recipient even if Registry registration fails or the Intent later becomes terminal.

### 17.6 Consolidation, Fees, and UTXO Boundary

Merchant-controlled consolidation or treasury sweeps occur after receipt of customer funds and MUST NOT change the original RecipientCommitment, Payment ID, Transfer Locator, or settlement evidence. Network fees MUST be treated according to the chain and asset profile; the verified transfer amount is the amount actually delivered under the specified transfer semantics, not an inferred amount after unrelated treasury movements.

The v0.1 baseline is account-model only. UTXO output reservation, output-index allocation, change-output handling, and spent-output lifecycle are reserved for a future UTXO Binding Profile.

## 18. Independent JavaScript CP-TL-1 Reproduction

The repository includes `interop/javascript/transfer-locator.mjs` and a known-answer runner at `interop/javascript/verify-transfer-locator-vector.mjs`. The runner reproduces the published EVM account-event preimage and SHA-256 Transfer Locator hash. CI executes this vector alongside the Python implementation. This confirms the published account-event vector across two languages; the UTXO locator type remains reserved and is not enabled in the v0.1 supported-network baseline.

## 19. Independent JavaScript CP-RC-1 Reproduction

The repository includes `interop/javascript/recipient-commitment.mjs` and a known-answer runner at `interop/javascript/verify-recipient-commitment-vector.mjs`. The runner reproduces the published chain-scoped recipient commitment preimage and SHA-256 digest, including a cross-chain separation check. CI executes it alongside the Python vector.
