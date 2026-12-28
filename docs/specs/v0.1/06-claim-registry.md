# CCP-SPEC-006 — Claim Registry Specification

**Project:** CloudChainPay
**Specification ID:** CCP-SPEC-006
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Date:** December 2026

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the Claim Registry component of CloudChainPay.

The Claim Registry is a public, independently verifiable record system that coordinates payment registration and settlement claims.

Its primary purpose is to prevent the same registered payment obligation or the same identified blockchain transfer from being formally claimed more than once within a Registry instance.

The Registry does not custody assets, execute payments, or act as a payment processor.

### 1.2 Scope

This specification defines:

- Registry identity and namespace.
- Merchant registration and authority references.
- Payment registration.
- Settlement claim submission.
- Uniqueness constraints.
- State transitions.
- Authorization boundaries.
- Claim invalidation and supersession.
- Event and evidence requirements.
- Independent verification requirements.
- Administrative and governance limitations.

### 1.3 Non-Goals

The Registry does not:

- Hold or transfer merchant funds.
- Verify external TRC-20 transactions directly.
- Replace blockchain nodes or RPC providers.
- Guarantee that a merchant's commercial order is legitimate.
- Guarantee global uniqueness across independent Registries.
- Guarantee that a merchant will fulfill an order.
- Replace Independent Verifiers.
- Provide universal cross-chain atomicity.

### 1.4 Normative Language

The terms MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY express normative requirements.

A requirement marked Draft or Proposed is not evidence of implementation.

---

## 2. Core Design Principles

### 2.1 Non-Custodial Operation

The Registry MUST NOT require users to deposit payment assets.

The Registry MUST NOT control merchant receiving addresses or payment funds.

The Registry MUST NOT require merchant private keys to be disclosed to CloudChainPay.

### 2.2 Public Verifiability

Registry state and state transitions MUST be publicly inspectable.

A verifier MUST be able to independently reconstruct the relevant registration and claim history from the Registry's canonical records.

### 2.3 Append-Only History

A finalized registration or claim MUST NOT be silently deleted or overwritten.

Corrections MUST be represented through explicit state transitions or additional records.

Historical records MUST remain available for audit and independent verification.

### 2.4 Separation of Responsibilities

The Registry establishes that a particular record was registered or claimed under its rules.

The Independent Verifier establishes whether the corresponding blockchain transfer satisfies the Payment Intent.

These are separate responsibilities.

### 2.5 Bounded Uniqueness

Uniqueness guarantees apply only within the same Registry instance and its defined namespace.

Independent Registries do not automatically share state or enforce global uniqueness.

### 2.6 Deterministic State

The same valid transaction history MUST produce the same Registry state.

Implementations MUST NOT depend on off-chain operator discretion for ordinary state transitions.

---

## 3. Registry Identity and Namespace

### 3.1 Registry Identity

Every Registry deployment MUST have a unique, explicitly identifiable reference.

A Registry reference SHOULD contain:

- Protocol identifier.
- Protocol version.
- Chain reference.
- Registry contract address.
- Registry deployment identifier.
- Registry schema version.

### 3.2 Registry Reference

A Payment Intent MUST identify the Registry instance under which its payment is registered.

The Registry reference MUST NOT be inferred solely from a merchant's website or an official CloudChainPay API.

### 3.3 Namespace Isolation

Each Registry instance maintains its own independent state.

A payment registered in Registry A is not automatically registered in Registry B.

A claim recorded in Registry A does not automatically prevent an equivalent claim in Registry B.

### 3.4 Deployment Identity

A verifier MUST establish the actual Registry contract address and deployment identity from trusted deployment information and on-chain evidence.

A contract address alone MUST NOT be treated as proof that a deployment implements the expected protocol version.

### 3.5 Deployment Manifest

A production deployment SHOULD publish a deployment manifest containing:

- Chain reference.
- Contract address.
- Contract bytecode hash.
- Compiler and build information.
- ABI version.
- Protocol specification version.
- Deployment transaction.
- Deployment block reference.
- Administrative configuration.
- Source verification reference.

The manifest is supporting information. Verifiers SHOULD independently compare relevant information against on-chain data.

---

## 4. Registry Data Model

### 4.1 Merchant Record

A Merchant Record identifies a merchant's Registry Authority.

The logical record SHOULD include:

- merchant_id_hash
- authority_address
- authority_epoch
- identity_binding_hash
- registration_status
- registration_block
- record_version

The Registry MUST NOT claim to have independently verified DNS or HTTPS domain ownership merely because a Merchant Record exists.

### 4.2 Payment Registration

A Payment Registration represents a merchant-authorized payment obligation registered before payment instructions are presented to the customer.

The logical record MUST include:

- payment_id
- intent_hash
- merchant_id_hash
- chain_ref
- asset_id
- recipient
- amount
- expires_at
- authority_epoch
- registration_status
- registration_block

The exact on-chain representation MAY use compact identifiers and hashes.

### 4.3 Settlement Record

A Settlement Record identifies a transfer claimed as settlement for a registered Payment ID.

The logical record MUST include:

- payment_id
- intent_hash
- transfer_locator
- settlement_authority
- authority_epoch
- claim_status
- claim_block

The Transfer Locator MUST identify a specific transfer event, not merely a transaction.

### 4.4 Transfer Locator

The logical Transfer Locator is a tagged union. For v0.1 account-model profiles it consists of `chain_ref`, `locator_type=account_event`, `transaction_id`, and `event_index`. The `event_index` is a zero-based ordinal in the transaction-local ordered execution event/log collection defined by the Chain Profile; it MUST NOT be a block-global log index. The profile MUST specify the exact source collection and how non-transfer events are counted. For TRON TRC-20, the profile MUST specify the exact transaction receipt log ordering and index mapping.

The reserved UTXO form uses `locator_type=utxo_output` and `output_index`; it is not supported by the v0.1 network baseline and MUST be rejected by a verifier unless a separately supported Chain Profile explicitly enables it.

The JSON representation is defined by `schemas/transfer-locator.schema.json`. Transaction identifiers are lowercase hexadecimal strings, optionally prefixed with `0x` only where the referenced Chain Profile requires that prefix. The Chain Profile MUST enforce the exact byte length and prefix rule. Hashing uses decoded transaction identifier bytes, not its display string.

### 4.5 Record Immutability

The original Payment Registration and Settlement Record MUST remain historically recoverable.

A later invalidation or correction MUST NOT erase the original record.

---

## 5. Payment Registration

### 5.1 Registration Requirement

For Address Binding in v0.1, a Payment Registration MUST be created before the merchant presents the corresponding payment instructions as a valid CloudChainPay payment request.

### 5.2 Registration Sequence

The proposed sequence is:

1. Merchant allocates a unique receiving address.
2. Merchant constructs a Payment Intent.
3. Merchant signs the Payment Intent.
4. Merchant computes the canonical Intent Hash.
5. Merchant submits a Payment Registration.
6. Registry validates the registration request.
7. Registration reaches the required chain finality.
8. Merchant presents the payment instructions to the customer.

A merchant MUST NOT represent a pending registration as a finalized registration.

### 5.3 Registration Validation

The Registry MUST validate:

- Payment ID is well-formed.
- Payment ID has not already been registered.
- Intent Hash is not empty.
- Merchant is registered and authorized.
- Authority epoch matches the current authorized epoch.
- Chain reference is valid for the Registry.
- Asset identifier is valid under the Registry's configured rules.
- Recipient is valid under the applicable chain address format.
- Amount is a positive integer.
- Expiration parameters satisfy Registry limits.
- Recipient uniqueness constraints are satisfied.

### 5.4 Intent Hash

The Registry stores the Intent Hash rather than relying on a merchant's mutable off-chain order database.

The Independent Verifier MUST independently reconstruct the canonical Payment Intent and verify that its computed hash matches the registered Intent Hash.

The Registry does not prove that the underlying commercial order is truthful.

### 5.5 Registration Finality

A registration MUST be treated as usable only after the applicable Registry Finality Profile considers its inclusion sufficiently final.

The finality policy MUST be specified independently of the merchant's API response.

### 5.6 Registration Rejection

A rejected registration MUST NOT create an active Payment Registration.

Where the chain supports observable transaction failure, the failure evidence SHOULD be preserved.

---

## 6. Uniqueness Constraints

### 6.1 Payment ID Uniqueness

Within a Registry instance, one Payment ID MUST correspond to no more than one original Payment Registration.

A Payment ID MUST NOT be silently reused after expiration, cancellation, invalidation, or settlement.

### 6.2 Recipient Uniqueness

For Address Binding, the Registry MUST enforce uniqueness for the tuple:

`(Registry Namespace, chain_ref, canonical_recipient)`

Asset identity MUST NOT weaken this uniqueness rule. Within a Registry instance, the same chain-scoped canonical recipient MUST NOT be assigned to multiple Payment IDs.

### 6.3 Transfer Locator Uniqueness

Within a Registry instance, a Transfer Locator MUST NOT be accepted as the settlement transfer for multiple Payment IDs.

The uniqueness key MUST include the complete canonical Transfer Locator.

A transaction hash alone is insufficient because one transaction may contain multiple transfer events.

### 6.4 One Settlement Per Payment ID

In v0.1, each Payment ID MAY have at most one active formal Settlement Record.

Multiple settlement records MUST NOT be interpreted as multiple valid payments for the same Payment ID.

### 6.5 Historical Reservation

Recipient and Transfer Locator reservations MUST NOT be released merely because a Payment Registration or Settlement Record expires or becomes invalidated.

Historical reservation prevents silent reuse and preserves auditability.

### 6.6 Scope of Guarantees

The uniqueness constraints in this section apply only to the state of one Registry instance.

The protocol MUST NOT claim that these rules provide global uniqueness across all independent Registries.

---

## 7. Registry State Machines

### 7.1 Merchant State

The proposed Merchant states are:

- UNREGISTERED
- ACTIVE
- AUTHORITY_ROTATED
- REVOKED
- RECOVERY_PENDING

Exact transitions require the Merchant Authority and Identity Binding specifications.

### 7.2 Payment Registration State

The proposed Payment Registration states are:

- NOT_REGISTERED
- REGISTERED
- EXPIRED
- CANCELLED
- SUPERSEDED
- INVALIDATED
- SETTLED

These states are logical protocol states. The exact storage representation is implementation-specific.

### 7.3 Registration Transitions

The following transitions are proposed:

- NOT_REGISTERED → REGISTERED
- REGISTERED → EXPIRED
- REGISTERED → CANCELLED
- REGISTERED → SUPERSEDED
- REGISTERED → INVALIDATED
- REGISTERED → SETTLED

A terminal state MUST NOT silently return to REGISTERED.

A new payment obligation MUST receive a new Payment ID.

### 7.4 Settlement Claim State

The v0.1 Settlement Claim states are:

- NONE
- CLAIMED
- INVALIDATED

### 7.5 Settlement Transitions

The permitted v0.1 transitions are:

- NONE → CLAIMED
- CLAIMED → INVALIDATED

An invalidated or superseded claim MUST remain visible in historical records.

### 7.6 State Transition Restrictions

The Registry MUST reject:

- A second active claim for the same Payment ID.
- A second active claim for the same Transfer Locator.
- A claim against a non-existent Payment Registration.
- A claim with an inconsistent Intent Hash.
- A claim submitted by an unauthorized authority.
- A claim that violates the configured expiration rules.

### 7.7 No Implicit Reversal

A state MUST NOT revert merely because an off-chain API reports a different result.

Changes MUST be represented by verifiable Registry transactions or by chain-level reorganization handling under the applicable Finality Profile.

---

## 8. Merchant Authorization

### 8.1 Authorization Source

A merchant MUST authorize Registry operations through its registered Registry Authority.

The Registry Authority is distinct from the merchant's Ed25519 Payment Intent Signing Key.

### 8.2 Authority Separation

The Registry Authority authorizes on-chain Registry operations.

The Ed25519 Signing Key signs Payment Intents and associated identity statements.

Neither key MUST be assumed to control the other automatically.

### 8.3 Registration Authorization

A Payment Registration MUST be submitted by an authorized Registry Authority or an explicitly defined authorized delegate.

The Registry MUST validate the authority epoch.

### 8.4 Settlement Authorization

A Settlement Claim MUST be submitted by an authorized merchant authority or a protocol-defined delegate.

The claim MUST reference the registered Payment ID and matching Intent Hash.

### 8.5 Delegation

If delegated submission is supported, the protocol MUST define:

- Delegate identity.
- Scope of authority.
- Expiration.
- Revocation.
- Maximum permitted actions.
- Evidence of authorization.

Delegation MUST NOT grant authority to modify unrelated merchant records.

### 8.6 Authority Rotation

After an authorized authority rotation becomes effective, new operations MUST use the new authority epoch.

Historical registrations and claims MUST remain associated with the authority epoch under which they were created.

### 8.7 Revoked Authority

A revoked authority MUST NOT submit new valid operations after revocation becomes effective.

The treatment of operations submitted before revocation but finalized afterward MUST be explicitly defined by the Registry's ordering and finality rules.

---

## 9. Settlement Claim

### 9.1 Purpose

A Settlement Claim records the merchant's declaration that a particular transfer is intended to settle a registered Payment ID.

The claim is not proof that the transfer satisfies the Payment Intent.

### 9.2 Claim Preconditions

A Settlement Claim MUST reference an existing Payment Registration.

The Registry MUST verify:

- Payment ID exists.
- Intent Hash matches the registration.
- Payment Registration is in a claimable state.
- Settlement Authority is authorized.
- Authority epoch is valid.
- Transfer Locator is well-formed.
- Transfer Locator has not previously been claimed.
- Payment ID has no existing active Settlement Record.

### 9.3 External Transaction Limitation

A TRON Registry contract cannot natively inspect arbitrary historical external TRC-20 transaction receipts and independently establish their event semantics.

Therefore, the Registry MUST NOT claim that it has cryptographically verified the external transfer merely because it accepted a Settlement Claim.

### 9.4 Declarative Nature

The Settlement Claim represents a merchant-authorized declaration.

It MUST be treated as an assertion requiring independent verification.

The Independent Verifier MUST retrieve and inspect the actual blockchain evidence.

### 9.5 Claim Timing

The Registry SHOULD accept claims only while the relevant Payment Registration is in an eligible state.

The precise rules for claims submitted near expiration MUST be defined using the applicable chain time and Registry finality rules.

### 9.6 Claim Finality

A Settlement Claim MUST NOT be treated as finalized until its Registry transaction satisfies the Registry Finality Profile.

A pending claim MUST NOT be represented as a finalized settlement record.

---

## 10. Invalidation and Supersession

### 10.1 General Principle

Invalidation and supersession preserve history.

They do not erase original records or release uniqueness reservations.

### 10.2 Invalidation

An authorized invalidation MAY mark a Settlement Claim as invalidated.

An invalidation MUST include a reason code or a reference to a reason record.

The exact reason vocabulary MUST be standardized.

### 10.3 Supersession

Supersession indicates that a record has been replaced by a later record or a formally defined correction.

A superseded record MUST reference the successor record where applicable.

### 10.4 No Silent Replacement

A merchant MUST NOT overwrite an existing Settlement Record with a different Transfer Locator.

Any correction MUST be represented by a separately verifiable state transition.

### 10.5 Reassignment Prohibition

Invalidating a claim MUST NOT make its Transfer Locator available for a new Payment ID within the same Registry.

Invalidating or expiring a Payment Registration MUST NOT automatically make its recipient available for reuse.

### 10.6 Dispute Limitations

The Registry does not determine whether a merchant's invalidation reason is commercially justified.

The Registry's role is to record authorized state transitions.

Independent dispute procedures may be built above the protocol.

---

## 11. Expiration and Time Semantics

### 11.1 Expiration Source

Payment expiration is defined by the Payment Intent and its applicable protocol rules.

The Registry MUST NOT treat a merchant-provided local clock as authoritative blockchain time.

### 11.2 Chain Time

The protocol MUST define how block timestamps or other chain-specific time references are interpreted.

The exact expiration boundary, clock tolerance, and permitted timestamp deviation MUST be specified in the applicable Chain Finality Profile.

### 11.3 Registration Expiration

An expired Payment Registration MUST NOT accept a new settlement claim unless a formally specified exception exists.

### 11.4 Transfer Inclusion Time

Whether a transfer occurred before expiration MUST be determined using the relevant chain inclusion evidence and the applicable time policy.

A claim submission timestamp MUST NOT replace the actual transfer inclusion time.

### 11.5 Late Claim Submission

A transfer included before expiration may be submitted for a claim after expiration only if the protocol explicitly permits a late-submission window.

Such a rule MUST distinguish transfer inclusion time from claim submission time.

### 11.6 Reorganization

If a chain reorganization removes the relevant registration or claim from the canonical chain, the verifier MUST reassess the state according to the Finality Profile.

A previously observed record MUST NOT be treated as permanently final merely because it was once visible through an RPC provider.

---

## 12. Registry Events and Evidence

### 12.1 Event Requirements

The Registry SHOULD emit structured events for all meaningful state transitions.

Events SHOULD include:

- Merchant registration.
- Authority rotation.
- Authority revocation.
- Payment registration.
- Payment cancellation.
- Payment expiration, if explicitly recorded.
- Payment supersession.
- Settlement claim.
- Claim invalidation.
- Claim supersession.

### 12.2 Event Content

Events SHOULD include sufficient identifiers to locate the corresponding state record.

Events MUST NOT expose unnecessary personal information or sensitive merchant data.

### 12.3 Event Index

For external transfer evidence, the Transfer Locator MUST identify the correct transfer event.

The Registry's own event ordering and the external blockchain event ordering MUST NOT be confused.

### 12.4 Storage and Events

A verifier SHOULD be able to reconcile event history with the Registry's current state.

An event log MUST NOT be treated as sufficient evidence if the corresponding transaction failed or was not included in the canonical chain.

### 12.5 Evidence Preservation

A Payment Receipt SHOULD preserve:

- Registry reference.
- Payment Registration identifier.
- Registration transaction.
- Registration block reference.
- Settlement Claim identifier.
- Claim transaction.
- Claim block reference.
- Relevant Registry events.
- Record hashes.
- Finality evidence.

### 12.6 Historical Reconstruction

The verifier SHOULD be able to reconstruct the relevant record history without depending exclusively on the official CloudChainPay API.

---

## 13. Independent Verification

### 13.1 Verification Responsibilities

The Independent Verifier MUST independently verify Registry state and external blockchain transfer evidence.

The Registry's acceptance of a Settlement Claim MUST NOT be treated as proof of successful payment.

### 13.2 Registration Verification

The verifier MUST check:

1. Registry identity.
2. Registry contract and protocol compatibility.
3. Payment Registration existence.
4. Registration transaction success.
5. Registration finality.
6. Merchant authorization.
7. Intent Hash consistency.
8. Recipient and asset consistency.
9. Payment ID uniqueness within the Registry.
10. Recipient uniqueness within the Registry.

### 13.3 Settlement Verification

The verifier MUST check:

1. Settlement Claim existence.
2. Claim transaction success.
3. Claim finality.
4. Settlement Authority authorization.
5. Payment ID consistency.
6. Intent Hash consistency.
7. Transfer Locator consistency.
8. Transfer Locator uniqueness within the Registry.
9. Whether the claim has been invalidated or superseded.

### 13.4 External Transfer Verification

The verifier MUST independently verify:

- Actual transaction existence.
- Successful transaction execution.
- Correct token contract.
- Correct transfer event.
- Correct event index.
- Correct sender and recipient fields.
- Exact raw token amount.
- Relevant block inclusion.
- Applicable chain finality.
- Compliance with the Payment Intent.

### 13.5 Cross-Registry Limitation

A verifier MUST NOT assume that checking one Registry proves that no equivalent claim exists in another Registry.

Cross-Registry coordination is outside the v0.1 uniqueness guarantee.

### 13.6 Verification Result

The final result MUST use the protocol's standardized verification status model.

A Registry record alone MUST NOT produce VERIFIED.

---

## 14. Security and Threat Model

### 14.1 Malicious Merchant

A malicious merchant may submit a false Settlement Claim.

Mitigation: Independent Verifiers MUST inspect external transfer evidence.

### 14.2 Duplicate Claim Attempt

A merchant or attacker may attempt to claim the same transfer for multiple payments.

Mitigation: The Registry MUST enforce Transfer Locator uniqueness within its instance.

### 14.3 Duplicate Payment Registration

A merchant may attempt to register the same Payment ID multiple times.

Mitigation: Payment ID uniqueness MUST be enforced on-chain.

### 14.4 Recipient Reuse

A merchant may attempt to reuse a receiving address after expiration or invalidation.

Mitigation: Recipient reservations MUST be historical and non-reusable within the Registry.

### 14.5 Authority Compromise

An attacker may gain control of a merchant's Registry Authority.

Mitigation: Authority rotation, revocation, recovery, and historical verification MUST follow the Merchant Authority specification.

### 14.6 Registry Administrator Abuse

An administrator may attempt to alter Registry behavior or records.

Mitigation: v0.1 SHOULD use an immutable deployment without privileged record deletion or arbitrary state modification.

### 14.7 Chain Reorganization

A registration or claim may be removed by a chain reorganization.

Mitigation: Independent verification MUST follow the applicable Finality Profile.

### 14.8 RPC Manipulation

A malicious or faulty RPC provider may return incomplete or inconsistent evidence.

Mitigation: Verifiers SHOULD support independent data sources and local-node verification.

### 14.9 Cross-Registry Double Claims

An attacker may use multiple independent Registries to claim the same transfer.

Mitigation: The protocol MUST disclose this limitation. Global uniqueness requires an additional coordination mechanism and is not provided by v0.1.

### 14.10 Contract Vulnerabilities

A Registry implementation may contain logic, access-control, or storage vulnerabilities.

Mitigation: Formal review, adversarial testing, reproducible builds, and independent security audits are required before production deployment.

---

## 15. Governance and Administrative Boundaries

### 15.1 Initial Deployment

The v0.1 design proposes one publicly identifiable Registry deployment for the initial supported chain and asset profile.

This is a deployment choice, not a protocol-level requirement that all merchants use one permanent operator.

### 15.2 Administrative Powers

The Registry SHOULD NOT grant administrators the ability to:

- Modify an existing Payment Registration arbitrarily.
- Replace a Settlement Record without a recorded transition.
- Delete historical records.
- Reassign a reserved recipient.
- Reassign a previously claimed Transfer Locator.
- Impersonate a merchant.
- Transfer merchant funds.

### 15.3 Upgradeability

The v0.1 deployment SHOULD be non-upgradeable.

If upgradeability is introduced, the specification MUST disclose:

- Upgrade authority.
- Upgrade conditions.
- Timelock requirements.
- Public notice period.
- Migration process.
- Historical state compatibility.
- Emergency procedures.

### 15.4 Emergency Controls

Any emergency pause mechanism MUST have narrowly defined scope.

A pause MUST NOT silently erase or rewrite finalized historical records.

The exact effect of a pause on pending registrations and claims MUST be specified before deployment.

### 15.5 Deployment Failure

A faulty or compromised Registry deployment MUST NOT be silently replaced while retaining the same Registry identity.

A replacement deployment MUST receive a distinct Registry reference.

Historical receipts MUST continue to identify the Registry under which their records were created.

### 15.6 Independent Implementations

The protocol SHOULD allow independent Registry implementations that conform to the same interface and state rules.

Independent implementations MUST use distinct Registry identities.

---

## 16. Implementation Requirements and Open Issues

### 16.1 Required Before Implementation

The following items MUST be resolved before a production Registry implementation:

1. Exact Registry storage schema.
2. Canonical Payment ID encoding.
3. Canonical Intent Hash encoding.
4. Exact Registry interface and function signatures.
5. Exact Merchant Authority authorization rules.
6. Authority epoch transition semantics.
7. Exact Payment Registration uniqueness keys.
8. Exact Transfer Locator encoding.
9. Exact transfer event index semantics.
10. Settlement Claim state transition rules.
11. Invalidation and supersession authorization.
12. Expiration boundary and time tolerance.
13. Registry Finality Profile.
14. Chain-specific address and asset identifier formats.
15. Contract deployment and verification procedure.
16. Recovery and dispute procedures.
17. Reentrancy, access-control, and storage security review.
18. Cross-language test vectors.

### 16.2 Required Test Cases

The implementation MUST test:

- Valid merchant registration.
- Unauthorized merchant registration.
- Duplicate Payment ID.
- Duplicate recipient tuple.
- Invalid recipient.
- Zero amount.
- Invalid asset identifier.
- Expired registration.
- Valid settlement claim.
- Duplicate Payment ID claim.
- Duplicate Transfer Locator claim.
- Claim with mismatched Intent Hash.
- Claim from revoked authority.
- Authority rotation.
- Claim invalidation.
- Claim supersession.
- Attempted recipient reuse.
- Attempted Transfer Locator reuse.
- Failed chain transaction.
- Chain reorganization.
- Conflicting RPC responses.
- Malformed Transfer Locator.
- Unauthorized state transition.
- Registry migration to a distinct deployment.

### 16.3 Test Vectors

The specification MUST eventually publish deterministic test vectors for:

- Registry reference encoding.
- Payment Registration encoding.
- Intent Hash.
- Transfer Locator encoding.
- Uniqueness keys.
- Authorization payloads.
- State transition validation.
- Event decoding.
- Receipt reconstruction.

### 16.4 Implementation Status

The Claim Registry described here is a protocol design.

Unless separately demonstrated by source code, deployment records, and tests, the following MUST NOT be represented as implemented:

- A production Registry contract.
- On-chain uniqueness enforcement.
- Merchant authorization enforcement.
- Settlement Claim processing.
- Claim invalidation and supersession.
- Independent Registry verification.
- Production security guarantees.

### 16.5 Open Issues

The following remain open:

- Final Registry interface.
- Final on-chain storage layout.
- Exact gas and storage cost model on TRON.
- Merchant recovery and dispute governance.
- Final authority delegation model.
- Exact finality and reorganization policy.
- Registry discovery and deployment manifest format.
- Cross-Registry coordination.
- Contract audit requirements.
- Migration policy for future protocol versions.

No production security claim is justified until these issues are resolved, implemented, tested, and independently reviewed.

---

## Conclusion

The Claim Registry provides a public coordination layer for payment registrations and settlement claims.

It establishes bounded uniqueness within a specific Registry instance, preserves historical claim records, and provides independently inspectable state transitions.

It does not prove that an external blockchain transfer occurred.

That determination belongs to the Independent Verifier, which must validate the actual transaction, transfer event, recipient, asset, amount, and chain finality.

The separation between Registry declarations and independently verified blockchain evidence is fundamental to CloudChainPay's security model.

---

---

## 17. Normative Reconciliation Addendum — v0.1 Third Revision

**Status:** Draft normative clarification. This section controls over inconsistent earlier proposals in this document for the v0.1 third-revision branch.

### 17.1 Initial Registry Host

The initial Registry Host network is Ethereum Mainnet. This decision identifies the target host network only. It does not identify or imply a deployed contract address, deployer, Registry Authority account, administrator, upgrade authority, pause authority, or recovery mechanism. Those deployment parameters remain unresolved and MUST be published in a versioned deployment manifest before a deployment can be treated as an official protocol instance.

The Registry Host Chain is independent of the Payment Chain. A Payment Intent option MAY reference a supported payment network different from Ethereum Mainnet. The Registry records the payment commitment and merchant claim; the Independent Verifier independently queries the payment network and MUST NOT infer external transfer validity from the Registry transaction.

### 17.2 Initial Payment Network Scope

TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet are candidate initial payment networks. A candidate MUST NOT be treated as supported until its Chain Profile, exact ChainRef anchor, supported asset identifiers, address rules, transfer-event interpretation, and versioned Finality Profile have been reviewed and frozen. This addendum does not freeze token contract addresses, decimals, confirmation thresholds, or RPC requirements.

The v0.1 formal baseline is account-model payment profiles. UTXO payment support is reserved for a future profile and MUST NOT be claimed as supported by the v0.1 baseline.

### 17.3 Registry Namespace and Uniqueness Scope

The initial Registry Namespace is determined by the specific Registry deployment instance and its protocol/schema version on Ethereum Mainnet. Payment ID uniqueness, recipient reservation, and Transfer Locator uniqueness are guaranteed only within that Namespace. No cross-Registry or global uniqueness guarantee is made.

A verifier MUST bind every Registry record to the exact Registry deployment identity and Namespace. A replacement Registry deployment MUST have a distinct Registry reference and Namespace. It MUST NOT silently inherit the prior deployment's uniqueness guarantee.

If the Ethereum Mainnet Registry is unavailable, clients MUST NOT automatically switch to another Registry and represent the new Registry as preserving the same uniqueness scope.

### 17.4 Alternative Payment Options and Atomic Claim

All `payment_options[]` in one Payment Intent are alternative ways to satisfy one Payment ID, not separate obligations and not cumulative installments. The Registry MUST permit at most one successful settlement claim for that Payment ID across all options.

A claim MUST bind the Payment ID, Intent Hash, selected option identifier, and canonical Transfer Locator. The Registry MUST atomically enforce both Payment ID uniqueness and Transfer Locator uniqueness within the Namespace. A Transfer Locator MUST include its ChainRef and the chain-specific event/output locator required by the applicable Chain Profile.

For account-model profiles, a transfer locator MUST identify a specific transfer event, not merely a transaction. For example, an EVM profile uses transaction hash plus log index; a TRON token-transfer profile uses transaction identifier plus the profile-defined event/log index. UTXO output locators are reserved for a future profile.

If two different payment options are both paid, the second transfer MUST NOT be silently merged into the first settlement, treated as an additional installment, or automatically refunded by the protocol. It is a duplicate-payment or conflict case requiring merchant/customer handling outside the Registry's settlement semantics.

### 17.5 Atomicity and Concurrency

The Registry implementation MUST make the successful-claim transition atomic with respect to both uniqueness keys. Concurrent submissions that attempt to claim the same Payment ID or the same Transfer Locator MUST result in at most one successful state transition. A failed competing transaction MUST NOT leave a partial reservation or partially updated claim state.

The Registry MUST reject a claim if the Payment ID is not in a claimable state, the Intent Hash or option reference does not match the registered commitment, the authority is not authorized, or either uniqueness key is already consumed. Reverted or rejected transactions MUST NOT be represented as successful claims.

### 17.6 Claim Is a Declaration, Not Chain Verification

Acceptance of a Settlement Claim proves only that an authorized Registry operation recorded a claim under the Registry's rules. It does not prove that the external transaction exists, succeeded, is final, matches the selected option, or is controlled by the merchant. Independent verification of the external transfer remains mandatory.

### 17.7 Governance Disclosure

Deployment Authority, Administrative Authority, Protocol Authority, and Merchant Registry Authority MUST be treated as distinct roles. A role MUST NOT be inferred from another role's existence. The deployment manifest MUST enumerate every privileged capability, its controlling account or mechanism, upgrade/pause/recovery powers, and any timelock or veto constraints. An immutable contract can constrain upgrade powers but does not by itself establish decentralization or eliminate deployment, key, governance, or protocol-authority trust assumptions.

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Dependencies: CCP-SPEC-001 through CCP-SPEC-012 as applicable. Implementation Status: Specification draft; not production-ready.

---

## 18. Normative Reconciliation Addendum — Permanent Recipient Commitment Reservation

For every Address Binding option, the Registry MUST reserve the supplied CP-RC-1 `recipient_commitment` within the Registry Namespace. The reservation owner is the Payment ID. The commitment is chain-scoped and asset-independent: it MUST include ChainRef through CP-RC-1 and MUST NOT include AssetRef.

Registration MUST process all option commitments atomically. A commitment already owned by the same Payment ID MAY be referenced by another alternative option in that Intent. A commitment owned by another Payment ID MUST cause the complete registration to fail without partial state changes. The reservation mapping MUST be append-only/permanent for the lifetime of the Namespace and MUST NOT be cleared on expiration, cancellation, supersession, invalidation, or settlement.

The Registry records the merchant-supplied commitment but does not prove that it corresponds to the recipient string. The Independent Verifier MUST validate the canonical recipient using the selected Chain Profile and recompute CP-RC-1 from the signed Intent. A commitment mismatch MUST prevent successful verification. This limitation MUST be explicit in Registry and verifier documentation.

A replacement Payment ID MUST NOT reuse a previously reserved commitment on the same chain. Cross-Registry uniqueness is not provided. A new Registry Namespace has a separate reservation scope and MUST NOT be represented as inheriting the prior Namespace's reservation guarantees.

---

## 19. Normative Reconciliation Addendum — Registry State Machine and Atomic Claim Semantics

**Status:** Draft normative clarification. This section supersedes earlier proposed state transitions where inconsistent.

### 19.1 Payment Registration States

The v0.1 Payment Registration states are:

- `REGISTERED`: registration accepted and claimable until the exclusive claim cutoff.
- `EXPIRED`: the claim cutoff has been reached; no new claim is permitted.
- `CANCELLED`: merchant-authorized cancellation before the claim cutoff.
- `SUPERSEDED`: an active registration atomically replaced by a new Payment ID.
- `INVALIDATED`: registration or recorded claim invalidated by an authorized merchant operation.
- `SETTLED`: a Settlement Claim has been recorded by the Registry; this is a merchant declaration, not independent payment verification.

An absent Payment ID has no registration and is represented as `NONE` by a view. The Registry MUST NOT expose a `VERIFIED` state; verification is an Independent Verifier conclusion.

The permitted transitions are:

- `NONE -> REGISTERED`
- `REGISTERED -> EXPIRED`
- `REGISTERED -> CANCELLED`
- `REGISTERED -> SUPERSEDED`
- `REGISTERED -> INVALIDATED`
- `REGISTERED -> SETTLED`
- `SETTLED -> INVALIDATED`

All other transitions MUST be rejected. `EXPIRED`, `CANCELLED`, `SUPERSEDED`, and `INVALIDATED` are terminal registration states. A `SETTLED` registration can only move to `INVALIDATED` through claim invalidation; it MUST NOT return to `REGISTERED`.

### 19.2 Claim Cutoff and Expiration

For v0.1, `expires_at` is the exclusive Registry claim cutoff unless a later versioned profile explicitly defines another signed deadline. The Registry MUST accept a new claim only while `block.timestamp < expires_at`. At `block.timestamp == expires_at`, the registration is no longer claimable.

v0.1 MUST NOT assume an implicit grace period or late-claim window. A permissionless `expirePayment` operation MAY persist the `EXPIRED` state after the cutoff. A view MUST report the effective state as `EXPIRED` when a stored `REGISTERED` record has reached its cutoff, even if no expiry transaction has yet been submitted. Expiration MUST NOT release RecipientCommitment reservations.

### 19.3 Registration Atomicity

An initial `registerPayment` call MUST set `replaces_payment_id` to absent and the Registry input's `replacesPaymentIdHash` to zero. A registration MUST validate the Payment ID uniqueness key, Merchant ID and Registry Authority, Intent Hash, CP-OR-1 Order Reference commitment, expiry, non-empty options, unique option identifiers, and every RecipientCommitment before writing state.

The Registry MUST reserve all option RecipientCommitments and create the Payment Registration in one atomic transaction. If any commitment is already owned by another Payment ID, or any validation fails, the entire transaction MUST revert and MUST leave no new Payment Registration or partial recipient reservation.

A repeated registration for an already registered Payment ID MUST NOT create a second record. Clients MUST query the existing registration after an uncertain transaction outcome; they MUST NOT generate a new Payment ID merely because the response was lost.

### 19.4 Atomic Settlement Claim

A Settlement Claim MUST be accepted only if all of the following are true:

- The Payment Registration exists and its effective state is `REGISTERED`.
- The Registry Host timestamp is strictly earlier than `expires_at`.
- The supplied Intent Hash equals the registered Intent Hash.
- The option identifier belongs to the registered Payment Intent.
- The Transfer Locator commitment is well-formed and has never been claimed in this Namespace.
- The Payment ID has no prior Settlement Claim, including an invalidated claim.
- The caller is the currently authorized Merchant Registry Authority.

The Registry MUST atomically write the Settlement Claim, reserve the Transfer Locator to the Payment ID, and transition the Payment Registration to `SETTLED`. Any failed precondition MUST revert the entire operation. Concurrent submissions for the same Payment ID or Transfer Locator MUST result in at most one successful claim.

The Registry MUST NOT query or validate the external payment chain during this operation. Acceptance records only the merchant's claim.

### 19.5 Claim State and Invalidation

The v0.1 Settlement Claim states are `NONE`, `CLAIMED`, and `INVALIDATED`. `SUPERSEDED` is not a Settlement Claim state in v0.1.

Only the currently authorized Merchant Registry Authority MAY invalidate its Payment Registration or Settlement Claim, and each invalidation MUST include a reason-code commitment. A `CLAIMED` record MAY transition to `INVALIDATED`; the Payment Registration then becomes `INVALIDATED`.

Invalidation MUST NOT release the Payment ID, RecipientCommitment, or Transfer Locator. An invalidated claim MUST remain historically visible and MUST NOT be replaced by a second claim for the same Payment ID. A correction requiring a new payment obligation MUST use a new Payment ID and a new recipient commitment.

### 19.6 Atomic Replacement Link

A replacement operation MUST atomically create the new Payment Registration and append a Replacement Link Record. The old and new registrations MUST belong to the same Merchant ID and the same Merchant Order Reference commitment. The new Payment ID MUST differ from the previous Payment ID, MUST not already be registered, MUST contain `replaces_payment_id` referencing the previous Payment ID, and the Registry input's `replacesPaymentIdHash` MUST equal the previous Payment ID hash. The replacement MUST use new recipient commitments on any chain where the previous Payment ID already reserved an address.

The previous registration MUST have no Settlement Claim. If its effective state is `REGISTERED`, the Registry MUST transition it to `SUPERSEDED`. If its effective state is `EXPIRED`, it MUST remain `EXPIRED`; the Registry MUST append the link without rewriting the prior state. `CANCELLED`, `SUPERSEDED`, `INVALIDATED`, or `SETTLED` registrations MUST NOT be replaced through this operation.

The Replacement Link Record MUST preserve `previous_payment_id`, `replacement_payment_id`, `merchant_id_hash`, `order_reference_hash`, `replacement_reason_code`, `previous_registration_state`, and the Registry block reference. The operation MUST revert entirely if the new registration, any recipient reservation, or the replacement conditions fail.

### 19.7 Historical Uniqueness and Observable Events

Payment ID, RecipientCommitment, and Transfer Locator reservations MUST remain queryable for the lifetime of the Registry Namespace. Expiration, cancellation, supersession, invalidation, and claim invalidation MUST NOT delete or release them.

The Registry MUST emit versioned events for registration, recipient reservation, expiration, cancellation, invalidation, replacement linking, claim acceptance, and claim invalidation. Events and state reads MUST be sufficient to reconstruct the registration and claim history. The Registry's state MUST never be interpreted as external-chain verification or as a Receipt Issuer signature.

---

## 20. Accepted Registry Administrative-Control Boundary — ADR-0004

**Status:** Accepted and normative for the v0.1 initial Registry profile.

The accepted v0.1 initial deployment has no global Administrative Authority, no upgrade function, no proxy, no global pause, and no recovery administrator. Deployment Authority is deploy-only. Protocol Authority has no on-chain privileges. Merchant Registry Authority remains scoped to its own Merchant ID and the explicit state transitions in Section 19.

If accepted, a contract implementation MUST NOT include hidden owner/guardian roles, mutable implementation slots, arbitrary storage mutation, privileged reservation release, or admin override of claim uniqueness. Any later upgradeable or pausable Registry model requires a new ADR and a versioned deployment profile with explicit authority identities and security consequences.

A new deployment is a new Registry Namespace. It MUST NOT claim inherited uniqueness from the prior Namespace. The no-pause/no-upgrade proposal creates a material residual risk: a critical defect cannot be patched in place and users must cease interaction and migrate through a separately identified Namespace.

## 21. Normative Reconciliation Addendum — CP-REG-1 EVM Commitment Encoding

This section defines the draft EVM Registry commitment encoding used by `CloudChainPayRegistryV0_1.sol`. It controls over earlier unresolved statements about option-hash preimages. All identifiers below are exact byte strings; callers MUST apply the relevant Payment Intent, Chain Profile, Asset Profile, and Binding Profile canonicalization rules before hashing.

For each payment option:

- `optionIdHash = keccak256(UTF8(option_id))`.
- `chainRefHash = keccak256(ASCII(chain_ref))`.
- `chainProfileHash = keccak256(JCS(chain_profile_ref))`, where `chain_profile_ref` contains the exact signed Chain Profile `profile_id` and `profile_version`.
- `assetRefHash = keccak256(JCS(asset_ref))`, where `asset_ref` is the exact signed AssetRef object and contains no fields outside its schema.
- `recipientCommitment` is the 32-byte CP-RC-1 SHA-256 digest.
- `bindingProfileHash = keccak256(ASCII(binding_profile))`.
- `finalityProfileHash = keccak256(ASCII(finality_profile))`.

The option commitment is:

```text
OPTION_DOMAIN = keccak256(ASCII("CLOUDCHAINPAY-REGISTRY-OPTION-V1"))

optionCommitmentHash = keccak256(abi.encode(
    OPTION_DOMAIN,
    optionIdHash,
    chainRefHash,
    chainProfileHash,
    assetRefHash,
    recipientCommitment,
    bindingProfileHash,
    finalityProfileHash
))
```

The array commitment preserves the exact order of `payment_options[]` in the signed Intent:

```text
OPTIONS_DOMAIN = keccak256(ASCII("CLOUDCHAINPAY-REGISTRY-OPTIONS-V1"))
optionsCommitment = keccak256(abi.encode(OPTIONS_DOMAIN, bytes32[] optionCommitmentHashes))
```

The Registry recomputes each option commitment and the ordered array commitment. It rejects a mismatch, duplicate option identifier hash, empty required commitment, or more than 16 options. The 16-option cap is a normative v0.1 Payment Intent bound enforced by the Payment Intent schema, semantic reference validator, and Registry contract; it is not merely an implementation-specific gas limit.

The Registry Namespace identifier is:

```text
NAMESPACE_DOMAIN = keccak256(ASCII("CLOUDCHAINPAY-REGISTRY-NAMESPACE-V1"))
registryNamespaceId = keccak256(abi.encode(
    NAMESPACE_DOMAIN,
    block.chainid,
    address(this),
    uint32(1),
    keccak256(UTF8("0.1"))
))
```

Payment ID Hash, Intent Hash, Order Reference Hash, Recipient Commitment, and Transfer Locator Hash are passed as their respective 32-byte protocol digests. The Registry does not reinterpret their external preimages. Transfer Locator Hash uniqueness is enforced only inside this deployment's Namespace.

## 22. Registry Implementation Boundary and Merchant Bootstrap Risk

`contracts/CloudChainPayRegistryV0_1.sol` is a first draft implementation of the interface. It is immutable and has no owner, global administrator, pause, upgrade, or recovery function. The constructor grants no continuing deployer privilege. Merchant authority registration, rotation, and revocation are scoped to one Merchant ID. Revocation is terminal in this draft; there is no recovery authority.

The first successful `registerMerchant(merchantIdHash, identityRecordHash)` call claims the on-chain Merchant ID authority slot. The contract treats `identityRecordHash` as an opaque evidence reference and does not prove that the caller controls the corresponding DNS/domain identity. A verifier MUST independently validate the merchant identity evidence and its binding to the authority address before trusting the registration event. First-registration squatting can cause denial of service and remains a production blocker; the immutable contract cannot provide an administrator override.

The contract stores merchant-declared registration and claim commitments. It does not verify Payment Intent signatures, external-chain transfers, token event semantics, finality, or source independence. A claim means only that the merchant authority submitted a claim and the Registry accepted it under local uniqueness/state rules. The independent verifier remains mandatory.

This implementation is draft code, not audited or deployed. CP-REG-1 and its contract behavior require independent Solidity tests, fuzzing, invariant testing, gas review, reproducible compilation, and security audit before any deployment decision.

## 23. Independent JavaScript CP-OR-1 Reproduction

The repository includes `interop/javascript/order-reference.mjs` and a known-answer runner at `interop/javascript/verify-order-reference-vector.mjs`. It reproduces the CP-OR-1 tagged preimage and SHA-256 commitment and rejects non-NFC input. CI executes it alongside the Python implementation.

## 24. Executable Registry Contract Test Baseline

A Foundry test suite now executes the draft Registry implementation and covers merchant identity-history anchoring, authority rotation and terminal revocation, permanent recipient/locator reservations, claim invalidation, exclusive expiration, replacement state transitions, and rollback atomicity on a failed replacement. CI compiles the interface and implementation and runs the EVM tests. The suite also fuzzes recipient, Transfer Locator, and Payment ID uniqueness and Registry Namespace separation (512 runs per fuzz test in CI). It does not replace exhaustive invariant testing, static analysis, formal verification, gas review, or an independent audit.

## 25. CP-REG-1 Executable Reference Vector

The repository includes `reference/registry_encoding.py` and `tests/vectors/registry-encoding-v0.1.json`. The Python helper implements Ethereum Keccak-256 (not FIPS SHA3-256), the fixed-word `abi.encode` option commitment, the dynamic `bytes32[]` options commitment, and the deployment/chain-scoped Registry Namespace ID. The independent JavaScript implementation is in `interop/javascript/registry-encoding.mjs`; CI executes both known-answer runners against the shared vector. The vector covers exact ABI preimages, intermediate field hashes, option commitment, ordered options commitment, and Registry Namespace derivation. The Foundry suite independently asserts the Namespace formula and verifies that the published CP-REG-1 option/options commitments are accepted by the Solidity implementation. These checks establish deterministic encoding agreement, not deployment authenticity or transaction finality.


## 26. EVM Registry Event Decoder Boundary

`reference/registry_events.py` provides a strict decoder for every v0.1 Registry event declared in the Solidity interface. It checks the exact event signature topic, indexed topic count, ABI data-word count and widths, address padding, expected Registry contract address, RPC block/transaction metadata, and removed-log status. The normalized event output can be compared with signed Merchant Identity history and Registry state snapshots.

The decoder does not authenticate the RPC response, prove block inclusion, establish canonicality, or determine finality. A caller MUST independently establish the Registry deployment identity and the relevant block's accepted finality before treating a decoded event as authoritative Registry evidence.


## 26. EVM Registry Event Decoder Boundary

The reference package includes reference/registry_events.py, a strict decoder for the event ABI declared by ICloudChainPayRegistryV0_1.sol. It checks the expected Registry contract address, exact event signature topic, indexed-topic count, data-word count, address ABI padding, uint-width bounds, canonical RPC quantity syntax, malformed/removed flags, and the replacement-link event's embedded block number against the containing log block.

For Merchant Identity events, bind_registry_identity_event attaches the Registry Namespace ID obtained independently from the deployed contract and normalizes the authority address/status for the identity-history validator. MerchantIdentityRecordUpdated does not repeat the authority address in its event; the verifier must use the previously authenticated authority history and the event's authority epoch.

The companion verify_registry_log_in_receipt helper checks that a decoded log appears exactly once in a successful transaction receipt and that transaction hash, block hash, block number, log index, address, topics, and data agree. This is an internal consistency check over RPC objects; it does not authenticate an RPC response, receipt inclusion against a block header, canonical chain membership, Registry runtime bytecode, or finality. The expected chain ID, Registry address, and Namespace ID are caller-supplied context and MUST be independently authenticated. A decoded event is parsed evidence only; it is not proof that the event is canonical or final.
