# CCP-SPEC-012 — Protocol Conformance and Test Vectors

**Project:** CloudChainPay
**Specification ID:** CCP-SPEC-012
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Conformance Specification
**Date:** December 2026

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines a common framework for evaluating whether CloudChainPay implementations conform to the protocol requirements they claim to support.

It establishes conformance terminology, test organization, test-vector expectations, reporting requirements, and specification-freeze criteria.

It complements test and interoperability requirements already defined in the Payment Intent, Payment Binding, Claim Registry, Independent Verifier, Payment Receipt, Chain Profiles, and Evidence Sources specifications.

### 1.2 Scope

This specification defines:

- Conformance terminology and claims.
- Component and end-to-end conformance boundaries.
- Test categories and required test properties.
- Test-vector organization and metadata.
- Deterministic expected-result requirements.
- Negative, adversarial, and regression testing.
- Cross-implementation interoperability testing.
- Conformance report contents.
- Test-suite versioning and reproducibility.
- Conditions for declaring a specification or implementation conformant.

### 1.3 Non-Goals

This specification does not:

- Claim that test vectors already exist.
- Define final JSON Schemas for objects whose schemas remain open.
- Invent expected cryptographic outputs where canonical inputs and algorithms are not frozen.
- Replace independent security audits, code review, or operational assessments.
- Guarantee that passing tests proves the absence of vulnerabilities.
- Require every implementation to support future or out-of-scope binding modes.
- Define a production certification authority or centralized approval service.

### 1.4 Normative Language

MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY express protocol requirements and recommendations.

A test requirement in a Draft specification is a proposed requirement until the relevant input formats, expected outputs, and test fixtures are sufficiently defined for reproducible execution.

## 2. Conformance Model

### 2.1 Conformance Is Scoped

An implementation MUST identify the exact protocol version and components for which it claims conformance.

A claim of conformance to one component MUST NOT be represented as conformance to the complete CloudChainPay protocol.

A claim MUST identify material unsupported features, profile limitations, and known deviations.

### 2.2 Component Conformance

Component conformance evaluates a defined component against its applicable specification.

Examples include:

- Payment Intent parsing, canonicalization, hashing, and signature validation.
- Merchant identity and authority-history validation.
- Payment Binding and Transfer Locator interpretation.
- Claim Registry authorization and state-transition verification.
- Independent Verifier decision and report generation.
- Payment Receipt parsing, Manifest integrity, and revision validation.
- Chain Profile transaction, event, address, and finality interpretation.
- Evidence Source Record creation and source-reliability reporting.

An implementation MUST NOT claim a component capability merely because it can parse or display the corresponding data.

### 2.3 End-to-End Conformance

End-to-end conformance evaluates the complete evidence path from a merchant-authorized Payment Intent through blockchain transfer evidence, Payment Binding, Registry evidence, finality assessment, and a verification result.

An end-to-end conformance claim requires the relevant component specifications and profiles to be sufficiently stable and testable.

A partial implementation MAY report component-level results without claiming end-to-end conformance.

### 2.4 Conformance Is Not Security Certification

Passing a conformance suite demonstrates that the tested implementation produced the expected results for the specified test cases.

It does not establish:

- Absence of implementation vulnerabilities.
- Correctness of untested code paths.
- Honesty or availability of external data sources.
- Correctness of an unspecified Chain Profile.
- Production operational security.
- Merchant honesty or commercial fulfillment.
- Permanent correctness of a prior verification result.

Security assessment and conformance testing MUST be reported separately.

## 3. Normative Source of Expected Behavior

### 3.1 Specification Precedence

Each test case MUST identify the normative specification section or sections that define the expected behavior.

A test suite MUST NOT introduce a new protocol rule solely through a test fixture.

If a test case appears to conflict with a normative specification, the conflict MUST be resolved in the specification or through an explicitly versioned erratum before the test is treated as normative.

### 3.2 Profile and Policy Pinning

A test involving chain, asset, finality, or verification behavior MUST identify the exact profile and policy versions used.

A test MUST NOT rely on an unspecified default network, asset, Registry Namespace, finality rule, or verification policy.

Historical test results MUST preserve the versions originally used.

### 3.3 Unresolved Specifications

Where a required schema, canonicalization rule, algorithm parameter, profile, or expected-result rule remains open, the related test vector MUST be marked as provisional or blocked.

A provisional vector MUST NOT be used as evidence that the relevant protocol behavior has been frozen.

## 4. Test Categories

A conforming test program SHOULD organize tests into the following categories.

### 4.1 Parsing and Schema Validation

Tests SHOULD cover:

- Valid minimum objects.
- Valid objects containing supported optional fields.
- Missing required fields.
- Incorrect field types.
- Invalid encodings.
- Duplicate or conflicting fields where the serialization permits them.
- Unsupported versions.
- Unknown critical extensions.
- Malformed and truncated input.

### 4.2 Canonicalization and Cryptographic Operations

Tests SHOULD cover:

- Canonical serialization.
- Exact signing input construction.
- Domain separation.
- Hash calculation.
- Signature verification.
- Invalid signatures.
- Modified signed bytes.
- Unsupported algorithms.
- Invalid key encodings.
- Boundary and length conditions.

Expected byte sequences and cryptographic outputs MUST be published only after the relevant canonicalization and algorithm parameters are frozen.

### 4.3 Identity and Authority History

Tests SHOULD cover:

- Valid merchant identity binding.
- Invalid domain-control evidence.
- Key rotation.
- Key revocation.
- Historical authorization.
- Missing historical evidence.
- Conflicting identity records.
- Replay of expired or previously consumed challenges.
- Unauthorized Registry operations.

### 4.4 Payment Intent and Payment Binding

Tests SHOULD cover:

- Valid Payment Intent construction and signature.
- Invalid or expired Payment Intent.
- Payment ID and Intent Hash calculation.
- Exact chain and asset matching.
- Exact recipient and amount matching.
- Transfer Locator resolution.
- Wrong token contract.
- Wrong recipient.
- Incorrect amount.
- Failed transaction execution.
- Duplicate transfer locator.
- Multiple candidate transfer events.
- Unsupported partial-payment or overpayment cases.

Tests MUST respect the v0.1 scope. A test MUST NOT imply that an unsupported binding mode or partial-payment behavior is supported.

### 4.5 Claim Registry

Tests SHOULD cover:

- Valid registration.
- Unauthorized registration.
- Duplicate Payment ID within the applicable Registry Namespace.
- Valid settlement claim.
- Duplicate Transfer Locator claim.
- Invalid state transition.
- Invalidation and supersession.
- Expiration behavior.
- Registry event and proof interpretation.
- Reorganization or historical-state limitations.

Tests MUST distinguish Registry-record validity from independent proof of an external blockchain transfer.

### 4.6 Chain and Asset Interpretation

Tests SHOULD cover:

- Chain Reference validation.
- Network mismatch.
- Transaction identifier parsing.
- Block reference parsing.
- Transaction execution status.
- Transfer event identification and decoding.
- Event index interpretation.
- Token contract validation.
- Address normalization.
- Invalid address encodings.
- Finality assessment.
- Reorganization handling.
- Conflicting source responses.

Chain-specific expected results MUST be derived from the applicable frozen Chain Profile, Asset Profile, and Finality Profile.

### 4.7 Evidence Source and Provenance

Tests SHOULD cover:

- Source record creation.
- Required and optional source fields.
- Request and response references.
- Raw-response digest validation.
- Missing raw response.
- Missing source metadata.
- Correlated endpoints.
- Unknown source independence.
- Conflicting responses.
- Source timeout and partial response.
- Incorrect source timestamps.
- Distinction between observed data and cryptographically verified properties.

Tests MUST NOT treat a higher response count as proof of source independence or canonical chain state.

### 4.8 Receipt and Verification Report

Tests SHOULD cover:

- Valid receipt package parsing.
- Manifest path validation.
- File length and hash verification.
- Missing required evidence.
- Missing optional evidence.
- Evidence-to-source-record association.
- Invalid revision chain.
- Report-to-receipt-revision association.
- Invalid verifier attestation.
- Unknown critical fields.
- External evidence unavailability.
- Historical verification and current-state reassessment.

### 4.9 Verification Outcomes

Tests MUST cover the applicable verification outcomes defined by the Independent Verifier Specification:

- VERIFIED.
- PENDING.
- INDETERMINATE.
- AMBIGUOUS.
- CONFLICT.
- REJECTED.

Test cases MUST distinguish a proven invalid condition from missing, unavailable, incomplete, or conflicting evidence.

A test suite MUST include cases in which the correct result is not VERIFIED.

## 5. Test Vector Format

### 5.1 General Requirements

Test vectors SHOULD be machine-readable and SHOULD be distributed in a version-controlled format.

Each vector MUST have a stable identifier within its test-suite version.

Each vector MUST identify the input data, relevant specification references, applicable protocol and profile versions, and expected result.

### 5.2 Recommended Test Vector Fields

A test vector SHOULD contain the following fields:

| Field | Description |
|---|---|
| vector_id | Stable identifier within the suite |
| suite_version | Version of the test suite |
| category | Test category |
| title | Short descriptive name |
| purpose | Behavior or requirement being tested |
| specification_refs | Normative specification sections |
| protocol_version | CloudChainPay protocol version |
| profile_versions | Applicable Chain, Asset, and Finality Profile versions |
| policy_version | Verification policy version, where applicable |
| input_files | Input fixtures and their relative paths |
| input_hashes | Integrity hashes for distributed fixtures |
| expected_result | Expected parse, validation, status, or error result |
| expected_properties | Required properties of the result |
| negative_case | Whether the vector is intentionally invalid or adversarial |
| limitations | Known constraints or unresolved dependencies |

The exact serialization schema for test vectors remains subject to formalization.

### 5.3 Expected Results

Expected results MUST be deterministic for the exact inputs and pinned protocol context.

Where behavior intentionally depends on external state, the vector MUST provide a fixed evidence fixture or clearly identify the external dependency and its limitations.

A test MUST NOT use a live mutable endpoint as the sole basis for a reproducible expected result.

### 5.4 Cryptographic Test Vectors

Cryptographic vectors MUST specify:

- Exact input bytes or an unambiguous source representation.
- Canonicalization procedure, if any.
- Algorithm and parameter identifiers.
- Domain separation value, if applicable.
- Key and signature encodings.
- Expected digest or verification outcome.

A human-readable JSON example is not sufficient where the expected operation is defined over exact bytes.

## 6. Negative and Adversarial Testing

A test suite MUST include negative cases for security-sensitive operations.

At minimum, the suite SHOULD test:

- Tampered Payment Intent bytes.
- Invalid or unauthorized merchant signatures.
- Historical key authorization ambiguity.
- Wrong chain or asset identity.
- Wrong token contract.
- Wrong recipient or amount.
- Failed transaction execution.
- Unfinalized or reorganized transaction evidence.
- Duplicate claims.
- Ambiguous transfer matching.
- Conflicting evidence sources.
- Correlated sources incorrectly presented as independent.
- Missing or substituted receipt files.
- Path traversal and malicious archive entries.
- Invalid revision relationships.
- Unsupported critical schema versions.
- False or mismatched verifier attestations.
- Source unavailability and malformed responses.

Negative tests MUST verify that an implementation does not silently convert uncertainty or conflict into VERIFIED.

## 7. Cross-Implementation Interoperability

Independent implementations SHOULD execute the same published test vectors.

Where two implementations process the same deterministic input under the same pinned protocol context, their normative outputs MUST agree.

Differences in internal data structures, programming languages, storage systems, or user interfaces are permitted if they do not change normative results.

Implementations SHOULD publish machine-readable test results sufficient for another party to reproduce the test run.

A passing result from one implementation MUST NOT be treated as proof that another implementation conforms.

## 8. Conformance Report

A conformance report SHOULD include:

- Implementation name and version.
- Source-code revision or build identifier, where available.
- Protocol version.
- Component specifications claimed.
- Chain, Asset, and Finality Profile versions.
- Verification policy version, where applicable.
- Test-suite version and digest.
- Test execution environment.
- Tests passed, failed, skipped, and blocked.
- Known deviations and unsupported features.
- Date of execution as recorded by the reporting system.
- Reproduction instructions or a reference to them.

A report MUST distinguish failed tests from skipped or blocked tests.

A skipped or blocked mandatory test MUST NOT be counted as passed.

A conformance report MUST NOT be described as a security audit, certification, or proof of production readiness.

## 9. Test Suite Versioning and Maintenance

Test suites MUST be versioned independently from implementation releases.

A change to a normative rule that affects expected behavior MUST result in an updated test suite or an explicit compatibility statement.

Previously published vectors MUST NOT be silently changed while retaining the same vector identity and suite version.

Corrections MUST be documented through a versioned change record.

Implementations SHOULD retain the exact test-suite version and fixture hashes used to produce each conformance report.

## 10. Specification Freeze Criteria

A component specification SHOULD NOT be declared frozen until:

- Normative data structures are sufficiently defined.
- Canonicalization and cryptographic inputs are unambiguous where applicable.
- Required profile references are fixed.
- Positive and negative test vectors cover material normative behavior.
- Expected results are deterministic.
- Independent implementations can execute the relevant vectors.
- Known deviations and unresolved issues are documented.

The complete v0.1 protocol MUST NOT be declared end-to-end conformant solely because individual documents are present or Markdown checks pass.

End-to-end conformance requires executable tests across the complete supported evidence path.

## 11. Relationship with Other Specifications

This specification organizes conformance testing; it does not replace the detailed behavior defined elsewhere.

- CCP-SPEC-001 defines the architecture and protocol boundaries.
- CCP-SPEC-002 defines Merchant Authority behavior.
- CCP-SPEC-003 defines merchant identity binding and authority history.
- CCP-SPEC-004 defines Payment Intent structure and signing.
- CCP-SPEC-005 defines Payment Binding and transfer matching.
- CCP-SPEC-006 defines Claim Registry behavior and uniqueness scope.
- CCP-SPEC-007 defines verifier processing, outcomes, and verifier test requirements.
- CCP-SPEC-008 defines receipt package, integrity, revision, and receipt test requirements.
- CCP-SPEC-009 defines chain-specific interoperability and test requirements.
- CCP-SPEC-010 defines evidence source acquisition and provenance requirements.
- CCP-SPEC-011 defines cross-component security considerations and threat assumptions.

If a test fixture conflicts with a normative component specification, the conflict MUST be resolved before the fixture is treated as authoritative.

## 12. Current Status and Open Issues

This specification is a Draft framework.

The following work remains open and MUST be completed before a complete v0.1 conformance suite can be claimed:

- Final JSON Schemas for the relevant protocol objects.
- Frozen canonicalization and hash input definitions.
- Final Payment Intent and identity-binding test vectors.
- Final TRON transaction and TRC-20 event fixtures.
- Frozen TRON Chain and Finality Profiles.
- Final Registry interface and state-transition fixtures.
- Standard verification reason codes and status-precedence vectors.
- Final Payment Receipt and Evidence Manifest schemas.
- Standard Evidence Source Record serialization.
- Cross-language reference fixtures.
- Independent implementation results.
- A reproducible test-suite publication process.

No complete conformance suite, reference implementation, protocol certification, or production readiness is claimed by this Draft.

## 13. Conclusion

Conformance requires more than parsing protocol objects or producing a successful payment notification.

It requires deterministic interpretation of the merchant's signed commitment, transfer evidence, Registry records, chain and asset rules, source provenance, receipt integrity, and verification outcomes.

Published test vectors and independent implementations are necessary to establish interoperability. Until the relevant schemas, profiles, expected results, and test fixtures are frozen, CloudChainPay v0.1 remains a protocol Draft rather than a completed conformance standard.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 15. Normative Reconciliation Addendum — Conformance Levels and Freeze Gates

**Status:** Draft normative clarification. This section defines conformance claims for the v0.1 work branch; it does not assert that any implementation has passed them.

### 15.1 Conformance Levels

The following levels are defined:

- **L0 — Format Parsing:** Parses supported versioned structures and rejects malformed or unsupported input. This level does not establish cryptographic or chain verification.
- **L1 — Commitment Verification:** Validates Payment ID derivation, canonicalization, Intent Hash, merchant signature, and historical identity/key authorization using frozen normative profiles and vectors.
- **L2 — Evidence and Binding Verification:** Performs L1 and independently validates the specific chain transaction, transfer event, asset, recipient, amount, evidence provenance, and applicable finality requirements.
- **L3 — Registry and Receipt Verification:** Performs L2 and verifies Registry Namespace identity, registration and claim state, atomic uniqueness semantics, Receipt Manifest integrity, issuer signature, and revision history.
- **L4 — Interoperable End-to-End Conformance:** Passes the complete versioned cross-language test suite for all claimed Chain/Asset/Binding/Finality Profiles and produces equivalent bounded verification outcomes.

An implementation MUST state the exact level, profile versions, unsupported cases, and test-suite version. Passing L0 MUST NOT be represented as payment verification.

### 15.2 Required Negative and Adversarial Cases

The conformance suite MUST include at least:

- Wrong Payment ID derivation input and nonce length.
- Invalid or altered canonical Intent bytes.
- Invalid merchant signature and unauthorized historical key.
- Wrong chain, asset, token contract, recipient, or amount.
- Duplicate Payment ID registration.
- Duplicate Transfer Locator claim.
- Concurrent competing claims for one Payment ID.
- Claim using an option not committed by the Intent.
- Insufficient finality or a simulated reorganization.
- Correlated RPC endpoints incorrectly presented as independent.
- UNKNOWN source independence where the policy requires a minimum threshold.
- Multiple candidate transfer events and AMBIGUOUS result.
- Expired Intent with transfer included before and after the defined cutoff.
- Receipt Content Hash mismatch and invalid Receipt Issuer signature.
- Missing Evidence Source Record and unavailable raw evidence.
- Invalid receipt revision predecessor link.
- Unsupported Chain/Asset/Finality Profile version.

### 15.3 Implementation Freeze Gates

The protocol MUST NOT be declared implementation-ready until:

1. CP-ENC-1 has byte-exact normative encoding and cross-language vectors.
2. JCS restrictions, Intent Hash preimage, signature domain separation, and signature encoding are frozen.
3. Registry interface, state machine, authorization, and atomic-claim behavior are specified and tested.
4. Receipt Content Hash, issuer-signature profile, Manifest schema, and revision rules are frozen.
5. Chain/Asset/Binding/Finality Profiles are verified and versioned for every claimed supported network.
6. JSON Schemas and semantic validation rules pass automated tests.
7. Required negative, concurrency, and interoperability vectors are published.
8. A reference verifier and reproducible conformance suite are available.
9. Security review and license decisions are documented.

### 15.4 Test Result Reporting

Every test report MUST identify source revision, runtime, test-suite version, profile versions, executed test count, passed/failed/skipped counts, and known limitations. A unit test of an in-memory matching function MUST NOT be represented as testing cryptographic signatures, live RPC behavior, chain finality, smart-contract correctness, or production security.

---

## 16. Normative Reconciliation Addendum — Version Compatibility

### 16.1 Version-Pinned Interpretation

Every Payment Intent, Registry record, Receipt, Evidence Manifest, and Verification Report MUST identify the protocol and object-format versions required to interpret it. A verifier MUST NOT silently apply the current version's semantics to an object created under an older version.

### 16.2 Historical Receipt Verification

A verifier SHOULD support historical receipt versions for which the relevant specification and cryptographic profiles are available. If the verifier cannot establish the historical semantics, required algorithms, or key authorization context, it MUST return an explicit UNSUPPORTED or INDETERMINATE result rather than guessing.

### 16.3 Compatibility Declaration

An implementation claiming support for multiple protocol versions MUST publish a compatibility declaration identifying:

- Supported protocol and object versions.
- Supported Chain, Asset, Binding, and Finality Profile versions.
- Supported signature and hash algorithms.
- Historical identity and key-status evidence requirements.
- Known migration limitations.
- Whether it can verify, parse-only, or archive each version.

Parsing an old receipt is not equivalent to verifying it.

### 16.4 No Silent Semantic Migration

A migration MUST preserve the original bytes, original hashes, original signatures, and original verification reports. Any re-encoding, new signature, or re-verification MUST be represented as a new versioned artifact linked to the original. A migrated artifact MUST NOT be represented as the original historical object.

---

## 17. Normative Reconciliation Addendum — Payment Intent Cryptographic Vector

The third-revision branch freezes the draft v0.1 Payment Intent cryptographic byte profile in CCP-SPEC-004 Section 18. The machine-readable vector is `tests/vectors/payment-intent-crypto-v0.1.json` (`CP-INTENT-CRYPTO-001`). It contains the inner intent object, expected RFC 8785 canonical UTF-8 representation, Intent Hash, Ed25519 message bytes, test public key, and signature.

The reference tests MUST verify the canonical bytes, hash, signature message, signature generation, and signature verification against this vector. Negative tests MUST reject duplicate JSON keys, floating-point values, non-NFC Order Reference values, Payment ID mismatch, altered signed fields, malformed signatures, and non-canonical encodings.

The deterministic private seed included in the vector is intentionally public test material. It MUST NOT be used for any merchant identity or real payment. The vector is a Python reference target; at least one independent implementation in another language MUST reproduce the same canonical bytes, hash, and Ed25519 verification result before cross-language interoperability can be claimed.

---

## 18. Normative Reconciliation Addendum — Source-Independence Conformance Cases

The conformance suite MUST include deterministic tests for the operational source-independence rules in CCP-SPEC-010 Section 18 and the policy behavior in CCP-SPEC-007 Section 18. At minimum, the suite MUST cover:

- One source record produces aggregate S0; no source records produce UNKNOWN.
- Repeated endpoint/source identity produces S0.
- Different provider brands with a known shared upstream dependency produce S0.
- Different endpoints under one verified operator produce S1.
- Distinct verified operators with direct node operation but without documented infrastructure separation produce S2.
- Distinct verified operators with documented independent infrastructure and no known shared upstream dependency produce S3.
- Missing or unverified operator identity produces UNKNOWN.
- Multi-source aggregate classification uses the weakest pairwise relationship; an UNKNOWN required pair makes the aggregate UNKNOWN.
- A policy requiring S2 or two distinct verified operators MUST reject a single source and MUST reject two endpoints belonging to the same operator.
- E1/E2/E3 evidence assurance and S0/S1/S2/S3/UNKNOWN source independence MUST be tested as separate dimensions.

The machine-readable Evidence Source Record schema is `schemas/evidence-source-record.schema.json`. The Python reference classifier and deterministic tests are supporting draft artifacts; they do not establish live provider topology or guarantee source honesty.

---

## 19. Normative Reconciliation Addendum — Receipt Cryptographic Conformance Vector

The conformance suite MUST execute `CP-RECEIPT-CRYPTO-001` from `tests/vectors/receipt-crypto-v0.1.json`. It MUST reproduce the Receipt Content JCS bytes, SHA-256 content hash, Ed25519 signature message, and issuer signature. The suite MUST also reject duplicate JSON keys, floating-point values, altered manifest content, mismatched content hashes, non-canonical signature encodings, and issuer/key identifier substitution.

The vector's private seed is intentionally public test material and MUST NOT be used outside tests. The Python reference implementation is not a production Receipt Issuer or verifier. At least one independent implementation in another language MUST reproduce the vector before cross-language Receipt interoperability can be claimed.

---

## 20. Normative Reconciliation Addendum — Registry State-Machine Conformance Cases

The conformance suite MUST test the v0.1 Registration and Settlement Claim transitions in CCP-SPEC-006 Section 19. At minimum, tests MUST cover:

- Duplicate Payment ID rejection and atomic recipient reservations during registration.
- Registration rejection with no partial reservation when any option commitment conflicts.
- Effective expiration at the exclusive `expires_at` cutoff and permissionless persistence of EXPIRED state.
- Cancellation and invalidation authorization checks.
- Claim acceptance only for a registered, unexpired Payment ID with matching Intent Hash, registered option, authorized Registry Authority, and unused Transfer Locator.
- Atomic rejection of duplicate Payment ID claims and duplicate Transfer Locator claims.
- Claim invalidation retaining Payment ID, RecipientCommitment, and Transfer Locator uniqueness reservations.
- Atomic replacement registration and link creation, same Merchant ID and CP-OR-1 Order Reference Commitment, new Payment ID, and new recipient commitment.
- Active old registration becoming SUPERSEDED; expired old registration remaining EXPIRED after replacement linking.
- No Registry state or event being interpreted as external-chain verification or VERIFIED status.

The conformance suite MUST execute CP-OR-1 vector `CP-ORDER-REFERENCE-COMMITMENT-001` from `tests/vectors/order-reference-commitment-v0.1.json` and verify that replacement links compare the same derived Order Reference commitment. The deterministic Python Registry model is an in-memory state-transition test target only. It does not implement EVM storage, transaction execution, gas behavior, reentrancy protection, or production concurrency guarantees.

## 20. Receipt Integrity Reference Tests

The v0.1 reference test suite includes deterministic checks for Evidence Manifest SHA-256 integrity, exact byte lengths, missing and tampered files, external-reference disclosure, path traversal rejection, duplicate paths, and linear Receipt revision links. These tests establish only the behavior of the local reference helper. They do not establish evidence truth, issuer authority, live Registry state, chain finality, or cross-language interoperability.

## 21. Verification Report Schema and Decision Vectors

The repository now includes `schemas/verification-report.schema.json` and `reference/verification_report.py`. The test suite validates the Draft 2020-12 schema and deterministic status precedence across REJECTED, CONFLICT, AMBIGUOUS, UNSUPPORTED, PENDING, INDETERMINATE, and VERIFIED. Missing mandatory predicates result in INDETERMINATE. These tests validate report structure and decision ordering only; they do not establish that the underlying predicates were correctly evaluated.

## 22. Cross-Language Intent Cryptography

The published Payment Intent known-answer vector is now checked by both the Python reference implementation and an independent Node.js implementation. CI requires both to reproduce the canonical Intent bytes, Intent Hash, signature-message bytes, and Ed25519 verification result. This is a two-language cryptographic interoperability check for the current vector, not proof of broad implementation interoperability or full protocol conformance.

## 23. Cross-Language Payment ID Vector

The CP-ENC-1 known-answer vector is now checked by both the Python and JavaScript reference implementations. CI compares the exact encoded preimage and derived Payment ID. This is a deterministic interoperability check for the published vector only.

## 24. Cross-Language Transfer Locator Vector

The CP-TL-1 EVM account-event known-answer vector is checked by both Python and JavaScript implementations. CI compares the exact tagged preimage and SHA-256 digest. This is a deterministic interoperability check for the published vector only.

## 25. Cross-Language Recipient Commitment Vector

The CP-RC-1 known-answer vector is checked by Python and JavaScript implementations. CI compares the exact tagged preimage and SHA-256 commitment and checks that changing ChainRef changes the commitment.

## 26. Cross-Language Order Reference Commitment Vector

The CP-OR-1 known-answer vector is checked by Python and JavaScript implementations. CI compares the exact tagged preimage and SHA-256 commitment and checks rejection of non-NFC order references.

## 27. Cross-Language Receipt Cryptography

The Receipt Content Hash and detached Ed25519 issuer-attestation vector is now checked by both Python and JavaScript implementations. CI compares canonical Receipt content, domain-separated SHA-256 digest, issuer-signature input bytes, and signature verification result.

## 28. Merchant Identity Record and CP-MID-1

The repository now includes the CP-MID-1 Merchant ID known-answer vector, the Merchant Identity Record JSON Schema, and a Python reference validator for Identity Anchor signatures, identity-version predecessor links, signing-key lifecycle, Registry Authority epochs, and Registry event binding. These tests do not validate live HTTPS/TLS or DNS challenge evidence, Registry event authenticity/finality, or legal identity.


## 29. CP-REG-1 EVM Registry Encoding

The conformance suite executes `CP-REGISTRY-ENCODING-001` from `tests/vectors/registry-encoding-v0.1.json`. It MUST reproduce the Ethereum Keccak-256 empty-input known answer, exact eight-word option ABI preimage and hash, and dynamic ordered-options ABI preimage and hash. Implementations MUST distinguish Ethereum Keccak-256 from FIPS SHA3-256 and MUST preserve the signed `payment_options[]` order. Python and JavaScript helpers independently reproduce the vector. Contract-level equivalence is also exercised by the Foundry suite; a third implementation and live deployment verification remain open.
