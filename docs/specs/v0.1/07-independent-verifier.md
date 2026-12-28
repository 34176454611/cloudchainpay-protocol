# CCP-SPEC-007 — Independent Verifier Specification

**Project:** CloudChainPay
**Specification ID:** CCP-SPEC-007
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Date:** December 2026

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the Independent Verifier component of CloudChainPay.

The Independent Verifier evaluates whether a payment satisfies the requirements of a specific Payment Intent using independently inspectable cryptographic, blockchain, identity, and Registry evidence.

Its primary purpose is to allow merchants, customers, auditors, accounting systems, and third-party services to verify payment evidence without trusting the official CloudChainPay API.

### 1.2 Core Principle

A payment verification result MUST be derived from the applicable protocol rules and verifiable evidence.

A response from an official API, merchant dashboard, payment notification, or third-party service MUST NOT independently establish that a payment is VERIFIED.

### 1.3 Scope

This specification defines:

- Verification inputs and evidence requirements.
- Payment Intent validation.
- Merchant signature verification.
- Merchant identity and authority verification.
- Blockchain transaction verification.
- Transfer event matching.
- Claim Registry verification.
- Chain finality assessment.
- Evidence provenance and assurance levels.
- Verification statuses.
- Conflict and error handling.
- Verification report requirements.
- Independent implementation requirements.

### 1.4 Non-Goals

The Independent Verifier does not:

- Custody or transfer payment assets.
- Guarantee merchant solvency or commercial honesty.
- Guarantee order fulfillment.
- Guarantee that a customer controls the sending wallet.
- Replace blockchain consensus.
- Automatically resolve commercial disputes.
- Establish global uniqueness across uncoordinated Registries.
- Guarantee permanent availability of historical blockchain data.
- Provide legal or accounting certification.

### 1.5 Normative Language

MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY express normative requirements.

This specification is Draft. Requirements are proposed protocol rules until formally reviewed, tested, and frozen.

---

## 2. Verification Model

### 2.1 Verification Object

The primary verification object is a Payment Intent and its associated payment evidence.

A verification operation evaluates a particular payment obligation under a particular protocol version and verification policy.

### 2.2 Evidence Categories

The verifier evaluates four principal evidence categories:

1. **Commitment Evidence:** Payment Intent, merchant identity, and merchant signature.
2. **Transfer Evidence:** Blockchain transaction and the specific asset transfer event.
3. **Registry Evidence:** Payment Registration and Settlement Claim.
4. **Finality Evidence:** Evidence that the relevant blockchain records satisfy the applicable finality policy.

### 2.3 Evidence Versus Attestation

Evidence is material that can be independently inspected or cryptographically checked.

An attestation is a statement made by an entity about evidence or a verification result.

A merchant's declaration, Registry claim, RPC response, or another verifier's signed report MUST NOT automatically replace the underlying evidence.

### 2.4 Verification Predicate

A payment MAY be classified as VERIFIED only if all mandatory verification predicates pass.

Conceptually:

`VERIFIED = IntentValid AND MerchantAuthorized AND TransferValid AND BindingValid AND RegistryValid AND FinalitySatisfied`

All predicates MUST be evaluated according to the same applicable protocol version and verification policy.

### 2.5 No Trust in Official API

The verifier MUST be capable of obtaining and evaluating evidence without relying on the official CloudChainPay API as the exclusive source of truth.

An official API MAY provide convenient evidence discovery, indexing, or retrieval.

Its response MUST NOT override independently verified evidence.

---

## 3. Verification Inputs

### 3.1 Required Inputs

A complete verification request SHOULD contain:

- Payment Intent.
- Merchant signature envelope.
- Merchant identity evidence.
- Merchant key history or applicable key status evidence.
- Registry reference.
- Payment Registration evidence.
- Settlement Claim evidence.
- Transfer Locator.
- Blockchain transaction evidence.
- Applicable Chain Profile.
- Applicable Asset Profile.
- Applicable Finality Profile.
- Protocol version and verification policy.

### 3.2 Optional Inputs

A request MAY also contain:

- Payment Receipt.
- Additional RPC responses.
- Local-node evidence.
- Registry event history.
- Merchant identity transparency evidence.
- Independent verifier attestations.
- Archived historical evidence.

Optional inputs MUST NOT silently override mandatory evidence.

### 3.3 Input Integrity

The verifier MUST preserve the original input bytes or a cryptographically verifiable representation of them.

Any canonicalization MUST follow the relevant protocol specification.

The verifier MUST distinguish original evidence from data reconstructed during verification.

### 3.4 Missing Inputs

A missing mandatory input MUST NOT be interpreted as a successful verification.

The verifier SHOULD return INDETERMINATE when evidence is insufficient to establish either acceptance or rejection.

### 3.5 Untrusted Input

All externally supplied data MUST be treated as untrusted.

The verifier MUST validate:

- Data types.
- Field lengths.
- Encoding.
- Required fields.
- Version compatibility.
- Address formats.
- Numeric ranges.
- Hash lengths.
- Signature lengths.
- Duplicate fields.
- Malformed or ambiguous representations.

Malformed data MUST NOT be accepted through permissive parsing.

---

## 4. Verification Profiles and Determinism

### 4.1 Verification Profile

Every verification operation MUST identify the applicable verification profile.

The profile SHOULD specify:

- Protocol version.
- Payment Intent version.
- Merchant identity rules.
- Signature algorithms.
- Hash algorithms.
- Chain adapter version.
- Asset profile version.
- Registry interface version.
- Finality profile version.
- Verification policy version.

### 4.2 Deterministic Rules

For identical evidence, protocol versions, and verification profiles, conforming implementations SHOULD produce equivalent verification decisions.

Differences in evidence availability or source assurance MUST be explicitly represented.

### 4.3 Policy Identification

A verification report MUST identify the policy used to reach its result.

The policy identifier SHOULD be content-addressed or otherwise unambiguously versioned.

### 4.4 No Implicit Defaults

A verifier MUST NOT silently select a different chain, asset, Registry, signature algorithm, or finality policy when the requested profile is unavailable.

Unsupported or unknown configurations MUST result in an explicit non-success status.

### 4.5 Historical Policy

A historical verification MUST use the relevant historical protocol and policy rules.

A current policy MUST NOT be silently applied to historical evidence if doing so changes the original verification semantics.

A verifier MAY perform a separate re-evaluation under a newer policy, but MUST identify it as a new evaluation.

---

## AssetRef-aware transfer candidate matching

`reference/transfer_matching.py` adds a strict deterministic matching layer over caller-supplied decoded transfer snapshots. It compares the full signed AssetRef identity (standard, identifier, profile ID, semantic version, content hash, and decimals), ChainRef, canonical recipient, and raw integer amount. A matching but non-finalized or under-assured candidate produces INDETERMINATE; multiple eligible candidates produce AMBIGUOUS. The function does not authenticate RPC evidence, resolve a frozen profile, prove finality, or establish Registry uniqueness. Decoders must attach profile identity only after exact frozen-profile resolution. This is reference decision logic, not a complete Independent Verifier.

## 5. Payment Intent Verification

### 5.1 Structural Validation

The verifier MUST validate the Payment Intent according to the applicable Payment Intent specification.

It MUST check:

- Protocol version.
- Required fields.
- Merchant ID.
- Payment ID.
- Order reference.
- Order nonce.
- Payment nonce.
- Chain reference.
- Asset identifier.
- Recipient.
- Amount.
- Issued time.
- Expiration time.
- Binding mode.
- Registry reference.
- Key identifier.
- Identity version.

### 5.2 Canonicalization

For v0.1, the proposed canonicalization method is RFC 8785 JSON Canonicalization Scheme (JCS).

The verifier MUST reject data that cannot be processed according to the specified canonicalization rules.

The exact treatment of duplicate JSON keys, Unicode, number representation, and invalid encodings MUST be defined by the normative serialization profile.

### 5.3 Payment ID

The verifier MUST independently recompute the Payment ID using the specified CP-ENC-1 encoding.

It MUST compare the computed identifier with the Payment ID in the Intent.

A mismatch MUST NOT be accepted.

### 5.4 Intent Hash

The verifier MUST independently calculate the Intent Hash according to the Payment Intent specification.

For the proposed v0.1 construction:

`IntentHash = SHA256("CCP-INTENT-HASH-V1" || JCS(PaymentIntent))`

The exact byte encoding and domain-separation rules MUST be fixed by published test vectors.

### 5.5 Field Consistency

The verifier MUST compare the Intent fields against:

- Payment Registration.
- Transfer evidence.
- Registry reference.
- Chain and asset profiles.
- Receipt fields, if supplied.

Any material mismatch MUST prevent VERIFIED.

### 5.6 Expiration

The verifier MUST evaluate expiration according to the applicable chain-time and finality rules.

The merchant's local clock and the verifier's local clock MUST NOT replace the specified chain-time policy.

---

## 6. Merchant Signature Verification

### 6.1 Signature Algorithm

The proposed v0.1 merchant Payment Intent signature algorithm is Ed25519.

The verifier MUST use the exact signature algorithm identified by the applicable protocol version.

### 6.2 Signature Envelope

The signature envelope SHOULD identify:

- Signature algorithm.
- Key identifier.
- Signature bytes.
- Signed object hash.
- Signature domain or version.

The envelope MUST be unambiguously associated with the exact Payment Intent being verified.

### 6.3 Signature Verification

The verifier MUST:

1. Reconstruct the canonical Payment Intent.
2. Calculate the specified Intent Hash.
3. Construct the exact signing message.
4. Retrieve the corresponding public key.
5. Verify the Ed25519 signature.
6. Validate the key's applicable identity and historical status.

The verifier MUST NOT accept a signature solely because it is syntactically well-formed.

### 6.4 Domain Separation

The signature message MUST use the domain-separation construction defined by the Payment Intent specification.

A signature created for another protocol object or another protocol domain MUST NOT be accepted as a Payment Intent signature.

### 6.5 Key Status

The verifier MUST evaluate whether the signing key was authorized under the applicable merchant identity and key history.

A currently published key MUST NOT automatically be assumed to have been authorized at all historical times.

### 6.6 Historical Signatures

A signature may remain mathematically valid after its key has been rotated or revoked.

However, mathematical signature validity alone does not establish that the key was authorized at the relevant historical time.

The verifier MUST distinguish:

- Cryptographic signature validity.
- Historical key authorization.
- Evidence of signing time.
- Current key status.

### 6.7 Missing Historical Evidence

If the verifier cannot establish the relevant historical key status, it MUST NOT infer historical authorization from the current `.well-known` document alone.

The result SHOULD be INDETERMINATE unless other valid historical evidence resolves the issue.

---

## 7. Merchant Identity and Authority Verification

### 7.1 Identity Verification

The verifier MUST evaluate the Merchant Identity Binding according to the applicable identity specification.

It SHOULD check:

- Canonical Merchant ID.
- Identity Binding Statement.
- Merchant Signing Key.
- Registry Authority reference.
- Identity version.
- Authority epoch.
- Challenge evidence.
- Registry identity anchor.
- Applicable validity and revocation history.

### 7.2 Domain Control Evidence

HTTPS or DNS challenge evidence establishes domain control at an observed time under the applicable challenge rules.

It MUST NOT be interpreted as permanent proof of domain ownership.

### 7.3 Identity Document

A `.well-known/cloudchainpay.json` document is a discovery mechanism.

It MUST NOT be treated as sufficient historical proof by itself.

The verifier SHOULD validate the document's content against the relevant signed statement and Registry anchor.

### 7.4 Registry Authority

The verifier MUST confirm that the Registry Authority associated with the Payment Registration was authorized for the relevant merchant and authority epoch.

### 7.5 Authority Rotation

The verifier MUST evaluate the historical authority state applicable to the registration and settlement operations.

It MUST NOT assume that the current Authority automatically validates every historical operation.

### 7.6 Revocation

The verifier MUST distinguish:

- Key revocation.
- Authority revocation.
- Identity revocation.
- Historical registration validity.
- Historical signature validity.

Revocation MUST be interpreted according to the applicable effective-time and historical-state rules.

### 7.7 Recovery

If merchant recovery occurred, the verifier MUST inspect the recovery evidence and its effective Registry state.

An unexplained change of authority MUST NOT be treated as valid recovery.

### 7.8 Identity Conflict

If multiple conflicting identity claims or inconsistent authority records exist, the verifier MUST NOT select one arbitrarily.

The result SHOULD be CONFLICT or INDETERMINATE according to whether contradictory evidence has been established.

---

## 8. Blockchain Transaction Verification

### 8.1 Chain Identification

The verifier MUST establish the chain identified by the Payment Intent.

It MUST NOT accept a transaction from another chain merely because the transaction hash or address appears similar.

### 8.2 Transaction Existence

The verifier MUST independently retrieve or validate the referenced transaction.

A merchant-provided transaction hash alone is insufficient evidence.

### 8.3 Transaction Execution

The verifier MUST establish that the transaction executed successfully according to the applicable chain adapter.

A transaction that failed execution MUST NOT satisfy the payment requirement.

### 8.4 Transaction Inclusion

The verifier MUST establish the transaction's inclusion in a block or other canonical chain structure.

An unconfirmed transaction MUST NOT be treated as finalized payment evidence.

### 8.5 Transaction Receipt

The verifier SHOULD inspect the transaction receipt or equivalent execution evidence.

For TRON, the exact required fields and their interpretation MUST be specified by the TRON Chain Profile.

### 8.6 Canonical Chain

The verifier MUST evaluate the transaction against the applicable canonical-chain and finality rules.

A transaction observed on a non-canonical branch MUST NOT be treated as a valid settlement.

### 8.7 Data Source

The verifier MUST record the source of blockchain evidence.

It SHOULD distinguish:

- RPC provider.
- Independent RPC provider.
- Self-operated full node.
- Locally stored historical evidence.
- Other independently verifiable sources.

Multiple RPC endpoints MUST NOT automatically be considered independent if they share the same upstream infrastructure.

---

## 9. Transfer Event Verification

### 9.1 Exact Transfer Identification

The verifier MUST identify the exact transfer event specified by the Transfer Locator.

A transaction hash alone MUST NOT be used to identify a unique transfer when multiple transfer events may exist.

### 9.2 Token Contract

The verifier MUST establish that the transfer was emitted by the exact token contract identified in the applicable Asset Profile.

A token name or ticker symbol MUST NOT be treated as sufficient asset identification.

### 9.3 Event Signature

For a TRC-20-compatible transfer, the chain adapter MUST validate the applicable Transfer event signature and decoding rules.

The exact event topic, address encoding, data encoding, and log-index semantics MUST be specified by the TRON Chain Profile.

### 9.4 Recipient

The decoded recipient MUST exactly match the recipient in the Payment Intent.

### 9.5 Amount

The decoded raw token amount MUST exactly match the Payment Intent amount.

The verifier MUST use integer arithmetic.

Floating-point arithmetic MUST NOT be used for token amount matching.

### 9.6 Sender

The verifier SHOULD preserve and report the sender address.

Unless the Payment Intent explicitly defines an authorized sender constraint, the verifier MUST NOT infer customer identity or payment authorization merely from the sender address.

### 9.7 Multiple Transfer Events

If the transaction contains multiple relevant transfer events, the verifier MUST use the exact event index.

It MUST NOT select an event solely because its amount appears to match.

### 9.8 Fee and Token Semantics

The verifier MUST apply the applicable Asset Profile.

If the token's behavior is incompatible with the protocol's exact-transfer assumptions, the verifier MUST NOT silently treat it as an ordinary exact-value transfer.

---

## 10. Payment Binding Verification

### 10.1 Binding Mode

The verifier MUST use the binding mode explicitly specified in the Payment Intent.

It MUST NOT silently change binding modes when the selected mode cannot be verified.

### 10.2 Address Binding

For v0.1, Address Binding is the proposed initial binding mode.

The verifier MUST establish that:

- The recipient matches the Payment Intent.
- The recipient matches the Payment Registration.
- The chain reference matches.
- The asset identifier matches.
- The exact transfer amount matches.
- The transfer satisfies the applicable expiration rule.
- The recipient was not improperly reused within the Registry.

### 10.3 Payment Registration

The verifier MUST confirm that the Payment Registration was finalized before the payment instructions were presented as a valid registered payment request, according to the applicable protocol sequence.

### 10.4 Transfer Locator

The verifier MUST confirm that the Transfer Locator identifies the exact observed transfer event.

### 10.5 One-Transfer Rule

In v0.1, one Payment ID is settled by one exact qualifying transfer.

Partial payments, cumulative payments, and multiple-transfer aggregation are not supported by the initial profile.

### 10.6 Multiple Candidate Transfers

If multiple transfers satisfy the same Payment Intent and the evidence does not deterministically establish the intended settlement, the verifier MUST return AMBIGUOUS.

The merchant MUST NOT arbitrarily select one candidate and represent the ambiguity as resolved.

### 10.7 Wrong Transfer

A transfer to the wrong recipient, wrong token contract, wrong chain, or wrong amount MUST NOT satisfy the Payment Intent.

### 10.8 Binding Conflict

If the Registry declaration and independently observed transfer evidence disagree, the verifier MUST NOT return VERIFIED.

The result SHOULD be CONFLICT when the disagreement is established.

---

## 11. Claim Registry Verification

### 11.1 Registry Identity

The verifier MUST validate the Registry reference against the applicable deployment manifest and chain evidence.

It MUST NOT trust an arbitrary contract address supplied by an unverified API.

### 11.2 Payment Registration

The verifier MUST confirm:

- Registration exists.
- Registration transaction succeeded.
- Registration reached the required finality.
- Payment ID matches.
- Intent Hash matches.
- Merchant authorization was valid.
- Recipient matches.
- Asset and chain references match.
- Registration state permits the claimed settlement.

### 11.3 Settlement Claim

The verifier MUST confirm:

- Claim exists.
- Claim transaction succeeded.
- Claim reached the required finality.
- Payment ID matches.
- Intent Hash matches.
- Transfer Locator matches.
- Claim Authority was authorized.
- Claim has not been invalidated or superseded.

### 11.4 Registry Declaration Limitation

A valid Settlement Claim establishes that the Registry recorded a claim under its rules.

It does not independently prove that the external blockchain transfer occurred or satisfied the Payment Intent.

### 11.5 Duplicate Detection

The verifier MUST check whether the same Transfer Locator has already been claimed within the relevant Registry.

It MUST also check whether the Payment ID has another active Settlement Claim.

### 11.6 Cross-Registry Limitation

The verifier MUST identify the Registry scope of its uniqueness conclusion.

It MUST NOT claim global uniqueness unless a separately specified and verifiable coordination mechanism provides that guarantee.

### 11.7 Registry Unavailability

If Registry state cannot be retrieved or verified, the verifier MUST NOT assume that no conflicting claim exists.

The result SHOULD be INDETERMINATE.

---

## 12. Chain Finality and Evidence Assurance

### 12.1 Finality Profile

Every verification MUST identify the applicable Chain Finality Profile.

The profile SHOULD specify:

- Chain identifier.
- Finality mechanism.
- Required finality evidence.
- Confirmation policy, if applicable.
- Reorganization handling.
- Timestamp interpretation.
- Policy version.
- Effective block or time.
- Configuration hash.

### 12.2 TRON Finality

The TRON-specific verifier MUST follow the finalized TRON Chain Profile.

It MUST NOT assume that a successful transaction receipt or a fixed number of confirmations alone establishes the protocol's required finality.

The precise use of solidified blocks, solidity-related node interfaces, and independent corroboration MUST be defined and tested against authoritative TRON documentation before this profile is frozen.

### 12.3 Pending Transactions

A transaction that has not satisfied the required finality policy MUST NOT produce VERIFIED.

The result SHOULD be PENDING when the transaction is observed and appears valid but has not yet satisfied the required finality condition.

### 12.4 Reorganization

If a relevant block or transaction is removed from the canonical chain, the verifier MUST reassess the payment.

A previously issued verification report MUST remain historically preserved.

Its current assessment MAY change.

### 12.5 Evidence Assurance Levels

The verifier MUST report the applicable evidence level using the following classifications:

**E1_RPC — RPC Evidence**

Evidence obtained from one or more RPC or external data interfaces without established independent cryptographic verification.

**E2_CORROBORATED — Corroborated Evidence**

Evidence corroborated by additional sources, with the source relationship and independence status explicitly recorded.

E2_CORROBORATED MUST NOT automatically imply independent infrastructure.

**E3_LOCAL_NODE — Locally Operated Infrastructure**

Evidence obtained through infrastructure operated by the Verifier, with relevant synchronization and operational status recorded.

E3_LOCAL_NODE MUST NOT automatically imply correctness or cryptographic verification.

These levels describe evidence acquisition and operational characteristics. They are not cryptographic security grades.

Source independence MUST be assessed and recorded separately.

A cryptographically verified property SHOULD be recorded separately from these source levels.

### 12.6 Assurance Disclosure

The verification report MUST disclose the evidence level achieved and the relevant source independence status.

An evidence level MUST NOT be presented as a universal security guarantee.

The verifier MUST NOT claim a higher evidence level than the available evidence supports.

### 12.7 Offline Verification

A verifier MAY operate without network access if it has sufficient archived evidence.

However, it MUST distinguish cryptographic verification of supplied evidence from the ability to establish the latest canonical chain state.

Offline evidence MUST NOT automatically be described as proof of current finality.

---

## 13. Verification Status Model

### 13.1 Standard Statuses

The verifier MUST use the following standard statuses:

- VERIFIED
- PENDING
- INDETERMINATE
- AMBIGUOUS
- CONFLICT
- REJECTED

### 13.2 VERIFIED

VERIFIED means that all mandatory verification predicates passed under the identified protocol version, verification policy, evidence assurance level, and finality profile.

VERIFIED is a contextual verification conclusion.

It MUST NOT be interpreted as an unconditional guarantee that the payment can never be disputed or that the underlying commercial obligation was fulfilled.

### 13.3 PENDING

PENDING means that the evidence is provisionally consistent, but a required process has not yet completed.

Examples include:

- Transaction awaiting finality.
- Registry registration awaiting finality.
- Settlement Claim awaiting finality.
- A defined verification dependency still in progress.

PENDING MUST NOT be treated as successful settlement.

### 13.4 INDETERMINATE

INDETERMINATE means that the available evidence is insufficient to establish a valid or invalid payment.

Examples include:

- Missing transaction receipt.
- Unavailable Registry.
- Missing historical key evidence.
- Insufficient finality evidence.
- Conflicting or incomplete data sources without a resolved contradiction.
- Unsupported verification profile.

INDETERMINATE MUST NOT be interpreted as payment failure.

### 13.5 AMBIGUOUS

AMBIGUOUS means that multiple plausible payment bindings or transfer candidates exist and the protocol evidence does not determine a unique valid candidate.

The verifier MUST NOT arbitrarily choose one candidate.

### 13.6 CONFLICT

CONFLICT means that relevant evidence contains established contradictions.

Examples include:

- Registry claim identifies a different transfer.
- Payment Registration contains a different Intent Hash.
- Conflicting canonical-chain observations.
- Duplicate claims that violate the Registry's uniqueness rules.
- Inconsistent finalized identity or authority records.

CONFLICT MUST NOT be converted into VERIFIED merely because one source is preferred by an operator.

### 13.7 REJECTED

REJECTED means that sufficient evidence establishes that a mandatory verification requirement failed.

Examples include:

- Invalid merchant signature.
- Incorrect token contract.
- Wrong recipient.
- Incorrect amount.
- Failed transaction execution.
- Invalid Payment ID.
- Unauthorized claim.
- A finalized invalidation that disqualifies the claim.

The report MUST include one or more standardized rejection reason codes.

### 13.8 Status Precedence

A verifier MUST NOT collapse different failure conditions into a generic success or failure.

When several conditions are present, the report MUST preserve all material findings.

A final status SHOULD follow these principles:

1. Established protocol-invalid evidence results in REJECTED.
2. Established contradictory evidence results in CONFLICT.
3. Multiple unresolved valid candidates result in AMBIGUOUS.
4. Provisionally valid evidence awaiting finality results in PENDING.
5. Insufficient evidence results in INDETERMINATE.
6. VERIFIED is allowed only when every mandatory predicate passes.

The exact precedence for combinations of multiple conditions MUST be standardized through test vectors.

---

## 14. Verification Procedure

### 14.1 Processing Order

A conforming verifier SHOULD process evidence in the following order:

1. Parse and validate input.
2. Resolve protocol and verification profiles.
3. Validate Payment Intent structure.
4. Recompute Payment ID.
5. Recompute Intent Hash.
6. Verify merchant signature.
7. Verify merchant identity and historical key authorization.
8. Verify Registry identity.
9. Verify Payment Registration.
10. Verify blockchain transaction.
11. Decode and validate the transfer event.
12. Evaluate Payment Binding.
13. Verify Settlement Claim.
14. Check uniqueness and claim history.
15. Evaluate expiration.
16. Evaluate chain finality.
17. Determine evidence assurance level.
18. Produce the verification report.

An implementation MAY change the internal processing order for efficiency, provided the final result follows all normative requirements.

### 14.2 Fail-Fast Behavior

A verifier MAY stop processing after an established rejection condition if further processing is unnecessary.

However, it SHOULD preserve enough diagnostic information to explain the rejection.

### 14.3 Incomplete Verification

A verifier MUST NOT return VERIFIED if any mandatory verification step was skipped.

### 14.4 Repeat Verification

A verifier SHOULD support repeat verification using the same evidence package and policy.

The report MUST identify whether the result is a historical evaluation or a current-state reassessment.

### 14.5 Reassessment

A verifier MAY reassess an earlier payment when:

- New blockchain evidence becomes available.
- A reorganization is observed.
- Registry state changes.
- Historical identity evidence is updated.
- A security incident affects a relevant key or Registry.
- A verification policy is superseded.

A reassessment MUST create a new report revision.

The original report MUST remain preserved.

---

## 15. Verification Report

### 15.1 General Requirements

Every completed verification operation SHOULD produce a structured machine-readable report.

The report MUST identify the evidence and policy used to reach its conclusion.

### 15.2 Required Fields

The proposed report structure includes:

- report_version
- verification_id
- payment_id
- merchant_id
- intent_hash
- protocol_version
- verification_profile
- verification_policy
- registry_ref
- transfer_locator
- final_status
- reason_codes
- verification_time
- chain_reference
- asset_identifier
- evidence_assurance_level
- evidence_manifest_hash
- verifier_software_version
- verifier_implementation_id

### 15.3 Predicate Results

The report SHOULD include individual results for:

- Intent structure.
- Payment ID.
- Intent Hash.
- Merchant signature.
- Merchant identity.
- Authority authorization.
- Payment Registration.
- Transaction execution.
- Transfer event.
- Recipient matching.
- Amount matching.
- Payment Binding.
- Settlement Claim.
- Uniqueness.
- Expiration.
- Chain finality.

### 15.4 Evidence References

The report SHOULD reference the evidence used for each predicate.

Evidence references SHOULD identify content hashes, source identifiers, block references, and relevant record identifiers where applicable.

### 15.5 Reason Codes

Reason codes MUST be standardized.

A report MUST NOT rely solely on free-form text to explain a rejection or conflict.

### 15.6 Report Signature

A verifier MAY sign its report using its own signing key.

A signed report is an attestation by that verifier.

It MUST NOT replace the underlying Payment Intent signature, blockchain evidence, or Registry records.

### 15.7 Verification Time

The report MUST identify when the verifier performed the evaluation.

A local verification timestamp is not automatically a trusted timestamp.

### 15.8 Report Revisions

A new verification result MUST NOT silently overwrite a previous report.

A revised report SHOULD reference the previous report identifier and explain the reassessment reason.

---

## 16. Privacy and Data Minimization

### 16.1 Minimal Disclosure

The verifier SHOULD process only the data necessary to establish the requested payment properties.

### 16.2 Order References

Order references may contain personal or commercially sensitive information.

A verifier SHOULD support privacy-preserving representations where defined by the Payment Intent specification.

### 16.3 Public Evidence

Public blockchain data does not eliminate privacy risks.

The verifier SHOULD avoid unnecessarily publishing relationships between merchant customers, wallet addresses, and commercial order references.

### 16.4 Local Verification

A verifier SHOULD support local execution so that sensitive order information need not be transmitted to an official CloudChainPay server.

### 16.5 Logging

Verification logs SHOULD minimize personal and commercially sensitive data.

Logs MUST NOT expose private keys, secret nonces, or other confidential credentials.

---

## 17. Security Requirements

### 17.1 Parser Security

The verifier MUST defend against malformed JSON, duplicate fields, integer overflow, invalid Unicode, oversized inputs, and ambiguous encodings.

### 17.2 Cryptographic Security

The verifier MUST use approved implementations of the specified cryptographic algorithms.

It MUST reject invalid signature encodings and invalid public keys.

### 17.3 RPC Security

The verifier SHOULD support multiple data sources and local-node operation.

It SHOULD record source provenance and detect inconsistent responses.

### 17.4 Replay and Substitution

The verifier MUST validate protocol domains, Payment IDs, Intent Hashes, chain references, asset identifiers, and Registry references to prevent evidence substitution across payments or networks.

### 17.5 Denial of Service

Implementations SHOULD impose reasonable limits on:

- Input size.
- JSON nesting.
- Number of events.
- RPC requests.
- Historical lookups.
- Receipt archive size.
- Verification execution time.

### 17.6 Software Integrity

Production verifier releases SHOULD provide reproducible builds, versioned source code, dependency information, and published security advisories.

### 17.7 Compromised Verifier

A compromised verifier may produce false attestations.

Users SHOULD be able to run independent implementations and inspect the underlying evidence.

The protocol MUST NOT require trust in one official verifier binary.

### 17.8 No Universal Guarantee

A VERIFIED result is bounded by the correctness of the implementation, evidence, protocol rules, cryptographic assumptions, and chain security.

The verifier MUST disclose material limitations.

---

## 18. Implementation and Conformance

### 18.1 Independent Implementations

The protocol SHOULD support independent verifier implementations.

An implementation MUST NOT require access to a proprietary CloudChainPay backend to perform mandatory verification.

### 18.2 Required Interfaces

A verifier implementation SHOULD expose:

- Intent validation.
- Signature verification.
- Identity verification.
- Registry verification.
- Transaction retrieval.
- Transfer event decoding.
- Binding verification.
- Finality assessment.
- Verification report generation.

### 18.3 Chain Adapter

Chain-specific logic MUST be isolated in a versioned Chain Adapter.

A chain adapter MUST define:

- Chain identity.
- Transaction retrieval.
- Receipt interpretation.
- Event decoding.
- Address normalization.
- Block reference format.
- Finality evidence.
- Reorganization handling.

### 18.4 Asset Adapter

Asset-specific rules MUST be isolated in a versioned Asset Profile or adapter.

An asset adapter MUST define:

- Asset identity.
- Contract address.
- Decimal semantics.
- Raw amount interpretation.
- Transfer event rules.
- Known token behavior limitations.
- Upgrade or administrative risks.

### 18.5 Test Vectors

The protocol MUST publish test vectors for:

- Payment Intent parsing.
- JCS canonicalization.
- Payment ID generation.
- Intent Hash calculation.
- Ed25519 signature verification.
- Merchant identity verification.
- Authority history.
- Registry record decoding.
- TRON transaction decoding.
- TRC-20 Transfer event decoding.
- Transfer Locator resolution.
- Amount matching.
- Expiration.
- Finality.
- Duplicate claim detection.
- Verification status determination.
- Verification report serialization.

### 18.6 Conformance Tests

Independent implementations SHOULD pass the same normative test suite.

The test suite MUST include both valid and adversarial evidence.

The organization, versioning, and reporting of protocol-wide test vectors SHOULD follow CCP-SPEC-012. This reference does not replace the verifier-specific test categories and expected behavior defined in this specification.

### 18.7 Implementation Status

This specification describes the proposed Independent Verifier design.

Unless demonstrated by source code, test results, and reproducible implementation evidence, the following MUST NOT be represented as implemented:

- A production Independent Verifier.
- Complete TRON transaction verification.
- Complete historical merchant identity verification.
- Production Registry verification.
- Production finality assessment.
- Cross-implementation conformance.
- Security audit completion.

### 18.8 Open Issues

The following remain open:

- Exact Verification Report JSON Schema.
- Standard reason-code registry.
- Final status precedence test vectors.
- Historical key authorization evidence.
- TRON Finality Profile.
- RPC independence criteria.
- Evidence archive format.
- Chain adapter interface.
- Asset adapter interface.
- Offline verification requirements.
- Formal conformance test suite.
- Verifier software signing and distribution policy.

These issues MUST be resolved before the specification is frozen.

---

## Conclusion

The Independent Verifier is the component that turns CloudChainPay's payment evidence into an independently assessable conclusion.

It validates the merchant's signed payment commitment, the actual blockchain transfer, the corresponding Registry records, and the applicable finality requirements.

It does not rely on a merchant's declaration or an official API response as the sole source of truth.

A VERIFIED result is a bounded conclusion under an explicitly identified protocol version, verification policy, evidence assurance level, and finality profile.

Independent implementations and portable evidence are essential to the protocol's long-term credibility.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 17. Normative Reconciliation Addendum — Verification Boundaries and Ambiguity

**Status:** Draft normative clarification. This section controls over any inconsistent earlier proposal.

### 17.1 Multi-Option Evaluation

A Payment Intent MAY contain multiple alternative `payment_options[]`. The verifier MUST evaluate each candidate transfer against a specific option, including that option's ChainRef, exact AssetRef, recipient, base-unit amount, Binding Profile, and Finality Profile. Options are alternatives and MUST NOT be added together.

The verifier MUST bind its result to the selected `option_id`. A successful claim for the Payment ID consumes the one settlement opportunity across all options in the Registry Namespace.

### 17.2 Multiple Candidate Transfers

If more than one candidate transfer satisfies the matching predicates, and the protocol rules do not deterministically establish a unique eligible transfer, the verifier MUST return AMBIGUOUS or CONFLICT as appropriate. It MUST NOT choose the first result returned by an RPC endpoint, the earliest indexed result, or a merchant-preferred result.

If two alternative payment options were both paid, the verifier MUST report the duplicate-payment condition. It MUST NOT merge the transfers into one settlement or infer an automatic refund.

### 17.3 Bounded VERIFIED Predicate

A verifier MAY return VERIFIED only when all mandatory predicates pass for one uniquely identified payment option and one specific Transfer Locator:

- Payment Intent structure, Payment ID derivation, canonical commitment, and merchant signature are valid under the frozen applicable profile.
- Merchant identity and signing-key authorization are established under the relevant historical identity rules.
- The selected option's exact chain, asset, recipient, and amount match the underlying transfer event.
- The transaction succeeded and the event is valid under the chain-specific execution semantics.
- The Registry registration and claim are valid and final under the Registry's applicable profile.
- Payment ID and Transfer Locator uniqueness are established within the exact Registry Namespace.
- The applicable Finality Profile is satisfied.
- Evidence assurance and source-independence thresholds are met.
- No unresolved ambiguity, material conflict, or required evidence gap remains.

The report MUST state the protocol, policy, Chain Profile, Asset Profile, Finality Profile, Registry Namespace, evidence assurance level, source-independence assessment, and observation context. VERIFIED is not a permanent truth claim.

### 17.4 Evidence Levels and Source Independence

E1/E2/E3 describe evidence assurance. S0/S1/S2/S3/UNKNOWN describe source independence. They are independent dimensions. A verifier MUST NOT infer one from the other. If a required source-independence threshold is UNKNOWN or unmet, VERIFIED MUST NOT be returned.

### 17.5 Indeterminate Versus Rejected

The verifier SHOULD distinguish:

- **REJECTED:** A required predicate is demonstrably false, such as a wrong amount, wrong recipient, invalid signature, or failed transaction.
- **INDETERMINATE:** Required evidence is unavailable, source independence is unknown where required, or the verifier cannot establish the relevant chain/Registry state.
- **AMBIGUOUS:** More than one candidate remains eligible and no deterministic rule uniquely resolves it.
- **CONFLICT:** Material evidence or Registry observations are mutually inconsistent.
- **UNSUPPORTED:** The chain, asset, profile, or protocol feature is not supported by the implementation.

An unavailable RPC endpoint alone MUST NOT be interpreted as proof that a transaction does not exist.

---

## 16. Verifier Roles and Responsibility Boundaries

A **Receipt Issuer** assembles a portable evidence package and may sign its content commitment. The issuer is responsible for package integrity, provenance labeling, and truthful representation of what it included. Issuance does not itself establish that a payment is valid.

An **Independent Verifier** evaluates the Payment Intent, merchant identity, transfer evidence, Binding Profile, Registry state, finality, source independence, and receipt integrity under a declared policy. The verifier is responsible for its own implementation and report.

A **Merchant** is responsible for the accuracy of its payment commitment, identity statements, and claims submitted under its Registry Authority.

A **Registry Operator or Deployment Authority** is responsible only for the functions and privileges actually encoded in or operationally attached to the identified Registry deployment. The existence of a project or protocol authority MUST NOT imply control over merchant funds or merchant signing keys.

A **Chain Data Provider** supplies observations and is not automatically a verifier or an independent source.

The protocol does not prescribe a mandatory verifier reward, staking, slashing, insurance, or reputation economy in v0.1. Implementations MAY establish commercial incentives outside the protocol, but MUST disclose them and MUST NOT represent an incentive mechanism as a correctness proof. A verifier's signed report authenticates attribution, not truth.

---

## 18. Normative Reconciliation Addendum — Source Independence Policy Evaluation

A Verification Policy MUST declare `minimum_source_independence_level` and `minimum_distinct_verified_operator_count` for every evidence predicate whose acceptance depends on corroboration. The verifier MUST evaluate the aggregate pairwise source-independence classification defined by CCP-SPEC-010 Section 18; it MUST NOT infer the class from the number of RPC URLs, provider brands, or matching responses.

For a single-source observation, the aggregate level is S0. If the policy requires S2 or S3, a single source cannot satisfy the policy. If operator identity or required dependency provenance is UNKNOWN, the verifier MUST NOT count that source as a distinct verified operator. The operator-count threshold and independence-level threshold MUST both pass.

The Verification Report MUST include the aggregate independence level, distinct verified operator count, pairwise assessment references or results, policy thresholds, and any unknown/shared dependencies. If a required threshold is unmet or UNKNOWN, the dependent predicate MUST be INDETERMINATE and the overall result MUST NOT be VERIFIED. The E1/E2/E3 evidence-assurance level remains a separate dimension and MUST be reported independently.

---

## 19. Normative Reconciliation Addendum — Registry State and Replacement Verification

An Independent Verifier MUST query the exact Registry Namespace identified by the Receipt or Payment Registration reference. It MUST validate the Payment Registration state, Intent Hash, option commitment, RecipientCommitment owner, and Transfer Locator owner against the Registry's historical state.

A Registry state of `SETTLED` means only that an authorized Settlement Claim was recorded. It MUST NOT be interpreted as VERIFIED. The verifier MUST independently validate the external transfer and its finality under the selected Chain and Finality Profiles. A Registry state of `INVALIDATED` MUST prevent a successful verification conclusion based on that claim.

For a replacement, the verifier MUST establish that:

- The replacement Intent contains `replaces_payment_id` equal to the previous Payment ID.
- The Replacement Link Record is present in the same Registry Namespace and binds the previous and replacement Payment IDs.
- Merchant ID matches across both registrations.
- CP-OR-1 recomputed from each signed Intent's `order_reference` matches the Registry's `order_reference_hash` and matches across both Intents.
- The replacement Payment ID and Intent Hash are distinct and the replacement is registered.
- The previous registration state is consistent with the recorded link: REGISTERED may become SUPERSEDED; EXPIRED remains EXPIRED.
- Neither registration has a Settlement Claim that would make replacement invalid.
- The replacement's RecipientCommitment is new for the same chain and is not a reservation already owned by the previous Payment ID.

A valid Replacement Link Record establishes only the Registry's replacement declaration. It does not prove that the new payment was made, that the old address received no transfer, or that the replacement is VERIFIED. The verifier MUST independently inspect any transfer evidence associated with both Intents.

## 20. Normative Reconciliation Addendum — Unresolved Candidate Uniqueness

A verifier MUST NOT return a unique successful match merely because one candidate currently satisfies the configured evidence and finality thresholds when another matching candidate remains unresolved and could still become eligible. In that case, the result MUST remain INDETERMINATE until the unresolved candidate is excluded or resolved under the applicable Chain and Finality Profiles. If multiple candidates are already eligible, the result MUST be AMBIGUOUS or CONFLICT as applicable.

The in-memory helper in `reference/verifier.py` now applies this conservative rule: an unresolved matching candidate prevents a MATCHED result even if another matching candidate is eligible. MATCHED is a local matching-model result only; it is not the protocol-level VERIFIED conclusion and does not imply signature, identity, Registry, Receipt, or live chain verification.

## 21. Normative Reconciliation Addendum — Verification Report Schema and Status Precedence

The machine-readable Verification Report structure is defined by `schemas/verification-report.schema.json`. A report MUST identify its Payment ID, protocol version, verification policy, exact Registry Namespace, final status, predicate results, reason codes, observation time, verifier implementation, and known limitations. Where applicable it SHOULD also identify the exact Chain, Asset, and Finality Profile versions, Transfer Locator, evidence assurance level, source-independence assessment, and verified operator count.

The mandatory predicate set for the v0.1 bounded conclusion is: Intent structure, Payment ID, Intent Hash, merchant signature, merchant identity, Registry registration, transfer execution, transfer event, exact Chain Profile, exact Asset Profile, Payment Binding, Settlement Claim, uniqueness, finality, evidence assurance, source independence, Receipt content/signature integrity, Receipt Issuer Key authorization, Evidence Manifest integrity, and Receipt revision-chain integrity. Missing mandatory predicate results MUST prevent VERIFIED.

The deterministic status precedence is:

1. Any established mandatory predicate failure: REJECTED.
2. Otherwise, any material contradictory evidence: CONFLICT.
3. Otherwise, multiple unresolved eligible candidates: AMBIGUOUS.
4. Otherwise, a required unsupported feature or profile: UNSUPPORTED.
5. Otherwise, a valid candidate awaiting required finality: PENDING.
6. Otherwise, missing, unavailable, or insufficient evidence: INDETERMINATE.
7. VERIFIED only when every mandatory predicate is PASS.

This ordering does not permit an unsupported or incomplete check to be treated as PASS. The reference helper `reference/verification_report.py` implements the status precedence and deterministic predicate snapshot normalization; it does not perform the predicates themselves.

## 22. Offline Receipt Package Preflight Reference

The repository includes `reference/offline_preflight.py`. It verifies the locally supplied Payment Intent structure, Payment ID and Intent Hash consistency, merchant Ed25519 signature, exact Chain and Asset Profile content hashes and frozen-profile gates, Receipt Content Hash and issuer attestation, Evidence Manifest byte lengths/digests, and supplied linear Receipt revision history.

This component is explicitly a preflight, not the complete Independent Verifier. It does not validate merchant identity or historical key authorization, query or authenticate live chain data, verify external-chain transfer execution, inspect live Registry state, establish claim/locator uniqueness, assess chain finality, or prove source independence. Those predicates remain INDETERMINATE. The preflight MUST NOT return VERIFIED; it returns INDETERMINATE when local checks pass but mandatory external predicates remain unevaluated.

---

## 23. RPC Observation Binding for EVM and TRON Transfer Candidates

The reference adapter `reference/chain_evidence.py` assembles decoded transfer candidates only after validating the portable RPC Observation records and binding their request/response identities.

For EVM, the adapter requires:

- an `eth_chainId` observation matching the selected EVM ChainRef;
- an `eth_getTransactionReceipt` observation for the requested transaction hash;
- an `eth_getBlockByHash` observation explicitly requested for the receipt's block hash;
- exact equality between the receipt block hash and returned block hash;
- equal receipt/block heights; and
- exactly one occurrence of the transaction hash in the returned block transaction list.

Only then are the receipt logs passed to the ERC-20 decoder. The event index remains the zero-based ordinal in the original receipt `logs` array. The adapter can additionally consume `eth_getBlockByNumber("finalized", false)` and a canonical block-at-receipt-height observation; it checks that the receipt block is canonical at its height and not above the returned finalized height. This yields only `ETHEREUM_FINALIZED_TAG_SIGNAL_ONLY` (or `NOT_YET_FINALIZED`), never `finality_satisfied=true`, because the current Chain Profile and source-authentication/finality policy are not frozen.

For TRON, the adapter requires a `/wallet/gettransactionbyid` observation and a `/walletsolidity/gettransactioninfobyid` observation for the same transaction ID, from the same recorded source and endpoint origin. The transaction body must expose the requested `txID` and `raw_data`; the solidified TransactionInfo must expose the same `id`, a non-negative block number, successful execution status, and the receipt log collection. Only then are the original log ordinals passed to the TRC-20 decoder.

These adapters intentionally do not combine observations from multiple endpoints into an independence claim. Their output is E1 with source independence UNKNOWN. An EVM receipt/block relationship returned by one RPC provider is not a cryptographic inclusion proof. A TRON solidified-endpoint response is a provider assertion, not an independently authenticated consensus proof. The adapter therefore always sets `finality_satisfied=false`; EVM finality remains UNRESOLVED and TRON is labeled SOLIDIFIED_ENDPOINT_SIGNAL_ONLY.

The adapters are evidence-normalization components, not production finality verifiers. Candidate Chain Profiles remain ineligible under production policy until network identity, event semantics, finality acceptance, and source-independence requirements have been reviewed and frozen. A downstream verifier MUST NOT upgrade these outputs to VERIFIED solely because a transfer candidate was decoded.

## 24. Multi-source RPC evidence comparison (non-promoting)

The helper `reference/rpc_corroboration.py` compares caller-assembled evidence snapshots from at least two distinct source identifiers and endpoint origins. Each snapshot commits to the exact ChainRef, transaction ID, block reference, and ordered decoded candidate set. Canonical JSON plus a domain-separated SHA-256 commitment makes comparison deterministic; any payload difference yields CONFLICT. The helper never chooses a majority result or discards a conflicting provider.

Source independence is assessed separately using the existing S0/S1/S2/S3 rules and the supplied Evidence Source Records. Different URLs alone do not establish different operators. Missing or unverified operator identity remains UNKNOWN; a common verified operator remains S1; distinct verified direct-node operators without documented infrastructure separation are at most S2. S3 still requires independently documented infrastructure and completed dependency review.

This is deliberately a comparison primitive, not an evidence-assurance promotion mechanism. Even when payloads match and caller-supplied records classify as S2 or S3, output assurance remains E1, `evidence_assurance_upgrade=false`, `promotion_eligible=false`, and `finality_satisfied=false`. The source records are provenance assertions, not authenticated operator attestations. Production E2 requires a separately reviewed provenance-authentication mechanism and a frozen policy; a matching response hash alone is insufficient.

## 25. Merchant Intent signing-key history binding

`reference/merchant_identity.py::authorize_intent_signature` now joins the Payment Intent signature check to the complete anchor-signed Merchant Identity Record history. It chooses the latest identity record issued no later than the Intent's declared `issued_at`, checks key validity and any supersession/revocation effective boundary, then verifies the Ed25519 signature against that historical key.

This closes the gap where a caller could supply an arbitrary public key to the offline preflight and obtain a cryptographically valid Intent signature without demonstrating that the key appeared in the Merchant's signed identity history. The helper is a separate primitive; it does not independently establish domain control, trusted issuance time, identity-anchor initial enrollment, or canonical Registry event inclusion/finality. A successful result therefore cannot by itself set the complete `merchant_identity` predicate to PASS.

## 26. Registry Claim History Verification

The reference helper `reference/registry_claim_verification.py` validates the
internal consistency of a supplied Ethereum Registry event history. Each event
must be bound to a successful transaction receipt using the strict Registry
event decoder. The verifier checks the target PaymentRegistered and
SettlementClaimed pair, merchant association, option commitment, expected
Registry Authority claimant, event ordering, and uniqueness of the Transfer
Locator across all supplied SettlementClaimed events in the Registry Namespace.

A claim invalidation must follow the claim and does not release the Payment ID
or Transfer Locator. The helper rejects duplicate Payment ID claims, duplicate
Transfer Locator claims, missing or duplicate target registration/claim events,
failed receipts, mismatched event fields, and out-of-order evidence.

The caller must supply complete Namespace history relevant to both the target
Payment ID and target Transfer Locator. The helper cannot establish that
history completeness, Registry deployment identity, block inclusion,
canonicality, or finality. Those are separate external verifier predicates.
Missing any of the explicit completeness, Namespace-identity, or
canonicality/finality gates yields `INDETERMINATE`. Even with all gates marked
satisfied by an upstream verifier, this helper returns only `CONSISTENT` and
never declares the payment `VERIFIED`. Registry Claim acceptance is not proof
that the payment-chain transfer itself is valid or final.

