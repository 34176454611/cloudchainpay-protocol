# CCP-SPEC-008: Payment Receipt Specification

**Project:** CloudChainPay
**Document ID:** CCP-SPEC-008
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Date:** December 2026

---

# 1. Purpose and Scope

## 1.1 Purpose

This specification defines the structure, content, integrity model, lifecycle, and verification requirements of a CloudChainPay Payment Receipt.

A Payment Receipt is a portable, machine-readable evidence package that brings together the information required to independently examine a payment.

It connects the following protocol objects:

- Merchant-signed Payment Intent.
- Merchant identity and signing-key references.
- On-chain transaction evidence.
- Deterministic Payment Binding evidence.
- Claim Registry records and proofs.
- Chain finality evidence.
- Optional verifier attestations.
- Evidence integrity metadata.

The objective is to allow merchants, customers, auditors, payment processors, and independent software operators to preserve and examine payment evidence without depending exclusively on the original CloudChainPay service provider.

## 1.2 Scope

This specification defines:

1. Receipt data model and package structure.
2. Required and optional evidence components.
3. Evidence Manifest and content integrity.
4. Receipt revision and historical preservation.
5. Verification report and attestation references.
6. Receipt issuance and lifecycle.
7. Privacy and data minimization.
8. Archival and long-term verification considerations.
9. Interoperability and conformance requirements.

## 1.3 Non-Goals

A Payment Receipt does not:

- Hold, transfer, or control digital assets.
- Replace the underlying blockchain transaction.
- Guarantee that a merchant fulfilled an order.
- Guarantee that a payment is reversible or refundable.
- Guarantee perpetual availability of external evidence.
- Establish a trusted timestamp merely through a local issuance timestamp.
- Automatically prove the latest canonical blockchain state.
- Replace independent verification.
- Make a centralized verifier's conclusion universally authoritative.

A receipt is an evidence container, not a substitute for the facts it references.

# 2. Core Design Principles

## 2.1 Evidence Portability

A receipt SHOULD be exportable, transferable, and preservable independently of the service that generated it.

The receipt format MUST NOT require access to a proprietary database merely to parse its basic structure.

## 2.2 Independent Verification

A conforming verifier MUST be able to examine the receipt using independently obtained or locally preserved evidence.

A verifier MUST NOT accept an official API response as the sole basis for a VERIFIED result.

## 2.3 Evidence and Attestation Separation

The protocol distinguishes:

- Evidence: data that can be independently examined.
- Attestation: a statement made by a verifier about its examination of evidence.

A verifier attestation MUST NOT replace the underlying transaction evidence, Registry proof, merchant signature, or identity history.

## 2.4 Immutability and Revision History

An issued receipt revision MUST NOT be silently overwritten.

Corrections and subsequent verification results MUST be represented through new revisions or separately identifiable records.

Original evidence SHOULD remain available even when a later record identifies an error or invalidation.

## 2.5 Explicit Verification Context

A verification conclusion MUST identify the protocol version, verification policy, chain profile, asset profile, finality profile, and evidence assurance level under which it was produced.

A bare VERIFIED label is insufficient as a complete verification record.

## 2.6 Long-Term Preservation

Long-term verifiability depends on preserving more than the receipt JSON.

Relevant historical evidence may include:

- Blockchain transaction and event data.
- Registry records and proofs.
- Merchant identity documents.
- Historical signing-key authorization and revocation records.
- Chain, asset, and finality profile versions.
- Cryptographic algorithms and validation parameters.
- Verification software and its conformance information.

# 3. Terminology

**Payment Receipt:** A structured evidence package representing a CloudChainPay payment and its associated evidence.

**Receipt Revision:** A specific immutable version of a receipt package.

**Evidence:** An original data object or independently examinable record relevant to payment verification.

**Evidence Manifest:** A structured index describing the files contained in a receipt package and their integrity hashes.

**Attestation:** A verifier's signed or otherwise attributable statement about a verification process or result.

**Verification Report:** A structured report containing a verification outcome, policy context, evidence assurance level, and reasons.

**Receipt Issuer:** The entity or software process that assembles and publishes a receipt revision.

**Verifier:** An implementation that independently evaluates payment evidence according to a defined protocol and policy.

**Evidence Archive:** A storage system preserving receipt components and relevant historical records.

**Evidence Source Record:** A structured record describing the source of an evidence item and the context in which the evidence was acquired, as defined by the Evidence Sources and Reliability Specification.

**Content Hash:** A cryptographic digest calculated over the exact bytes of an evidence object.

**Receipt Package:** The complete collection of receipt metadata and associated evidence files.

# 4. Receipt Data Model

## 4.1 General Requirements

A receipt MUST have a machine-readable representation.

The initial format SHOULD use JSON encoded as UTF-8.

JSON objects MUST be serialized using RFC 8785 JSON Canonicalization Scheme (JCS) when a protocol-defined canonical JSON representation is required.

Implementations MUST NOT use floating-point values for asset amounts.

Amounts MUST be represented as decimal strings containing positive integers in the asset's smallest unit.

A receipt MUST identify the protocol and receipt format versions necessary to interpret its fields.

## 4.2 Top-Level Structure

The following is an illustrative structure, not a finalized JSON Schema:

    {
      "receipt_version": "0.1",
      "protocol_version": "0.1",
      "receipt_id": "example-receipt-id",
      "receipt_revision": 1,
      "previous_revision_hash": null,
      "payment_id": "ccp1_example",
      "merchant_id": "dns:example.com",
      "intent": {},
      "intent_hash": "example-intent-hash",
      "merchant_signature": {},
      "merchant_key_reference": {},
      "settlement": {},
      "binding": {},
      "claim": {},
      "finality": {},
      "evidence_manifest": {},
      "source_records": [],
      "verification": [],
      "issued_at": "2026-12-24T00:00:00Z"
    }

The `source_records` array MAY contain embedded Evidence Source Records or stable references to records retained outside the package. Embedded records MUST have corresponding Evidence Manifest entries. External references MUST be clearly identified as external and MUST NOT be treated as proof of long-term availability.

This example illustrates conceptual organization only.

Exact field names, data types, requiredness, size limits, and canonical encodings MUST be fixed in a normative JSON Schema before implementation is declared conformant.

## 4.3 Required Top-Level Information

A complete receipt revision MUST identify:

- Receipt format version.
- Protocol version.
- Receipt identifier.
- Receipt revision number.
- Payment ID.
- Merchant ID.
- Payment Intent or a resolvable reference to its preserved bytes.
- Payment Intent hash.
- Merchant signature or a resolvable reference to its preserved bytes.
- Merchant signing-key reference.
- Settlement information when a settlement claim is represented.
- Binding information.
- Registry claim information when a claim exists.
- Finality information or an explicit unavailable/pending state.
- Evidence Manifest.
- Evidence Source Records or explicit references to them when externally acquired evidence is relied upon, or an explicit disclosure that the source records are unavailable.
- Issuance timestamp.
- Revision relationship.

A receipt that lacks required evidence MUST identify the missing component explicitly. It MUST NOT imply that the missing component was successfully verified.

## 4.4 Settlement Object

The settlement object SHOULD contain:

- chain_ref
- transaction_id
- event_index
- token_contract
- sender
- recipient
- amount
- block_reference

The object MUST identify the specific transfer event, not merely the transaction.

The event_index MUST follow the corresponding Chain Profile's precisely defined event-indexing semantics.

A transaction identifier alone MUST NOT be treated as sufficient proof of a particular payment transfer.

The settlement object is descriptive metadata. Its contents MUST be checked against the underlying chain evidence by an independent verifier.

## 4.5 Binding Object

The binding object SHOULD identify:

- Binding mode.
- Payment Intent reference.
- Expected recipient.
- Expected asset.
- Expected amount.
- Transfer locator.
- Binding evidence references.
- Binding evaluation result.

For v0.1, the proposed binding mode is Address Binding.

A receipt MUST NOT represent an ambiguous transfer match as an unambiguous successful binding.

## 4.6 Claim Object

The claim object SHOULD identify:

- Registry reference.
- Registry namespace.
- Registry contract or instance identifier.
- Payment Registration identifier.
- Settlement Claim identifier.
- Payment Intent hash recorded by the Registry.
- Transfer locator recorded by the Registry.
- Claim record hash.
- Claim status.
- Relevant Registry event or state proof references.

A claim record is a Registry statement under the Registry's authorization rules.

The presence of a claim in a receipt MUST NOT be interpreted as proof that the Registry independently verified an external token transfer.

The verifier MUST independently inspect the underlying blockchain transaction.

## 4.7 Finality Object

The finality object SHOULD identify:

- Chain reference.
- Finality Profile identifier.
- Finality Profile version.
- Profile configuration hash.
- Referenced block.
- Finality status.
- Evidence references.
- Observation context.

A finality status MUST be interpreted under the referenced profile.

A receipt MUST NOT claim universal finality without specifying the applicable chain rules and evidence.

## 4.8 Issuance Timestamp

The issued_at field records the time claimed by the receipt issuer.

It is not automatically a trusted timestamp.

A local system clock, server timestamp, or client-generated timestamp MUST NOT be presented as independent proof of when the receipt was created.

A future trusted-timestamp or transparency-log mechanism MAY provide additional evidence of existence at a particular time.

# 5. Receipt Package Structure

## 5.1 Logical Package Layout

A receipt package SHOULD use a predictable directory structure.

Illustrative layout:

    receipt/
    ├── receipt.json
    ├── intent/
    │   └── intent.json
    ├── signatures/
    │   └── merchant-signature.json
    ├── identity/
    │   ├── merchant-identity.json
    │   ├── identity-binding.json
    │   └── authority-history.json
    ├── settlement/
    │   ├── transaction.json
    │   └── transfer-event.json
    ├── registry/
    │   ├── payment-registration.json
    │   ├── settlement-claim.json
    │   └── registry-proof.json
    ├── finality/
    │   └── finality-evidence.json
    ├── sources/
    │   └── <source-id>.json
    ├── requests/
    │   └── <request-id>.json
    ├── raw-responses/
    │   └── <response-id>.bin
    ├── verification/
    │   └── verification-report.json
    └── evidence-manifest.json

This layout is logical. Implementations MAY use a different physical packaging format if all references and integrity requirements remain unambiguous.

## 5.2 Core Components

The initial package SHOULD support:

1. receipt.json
2. intent.json
3. merchant-signature.json
4. Merchant identity evidence.
5. Authority history evidence.
6. Blockchain transaction evidence.
7. Transfer event evidence.
8. Registry registration evidence.
9. Registry settlement claim evidence.
10. Registry proof or independently retrievable Registry references.
11. Finality evidence.
12. Evidence Source Records for material external source observations, where available.
13. Retained raw request and response data, where available and appropriate.
14. Evidence Manifest.
15. Optional verification reports and attestations.

## 5.3 Required Versus Optional Components

The package MUST distinguish required evidence from optional evidence.

An optional file MUST NOT be silently treated as present merely because its path appears in the Manifest.

A missing required file MUST cause an integrity or completeness failure for the corresponding verification requirement.

A missing optional file MAY reduce the available evidence assurance level.

## 5.4 External References

A receipt MAY contain references to external evidence locations.

External references MUST NOT be treated as durable evidence by themselves.

If an external resource is unavailable, the verifier MUST report the missing evidence and determine whether the verification result can still be supported.

Where practical, critical evidence SHOULD be embedded in the package or preserved by independent archives.

# 6. Evidence Manifest and Integrity

## 6.1 Purpose

The Evidence Manifest describes the contents of a receipt package and provides a mechanism for checking file integrity.

Every packaged evidence file SHOULD have a corresponding Manifest entry.

## 6.2 Manifest Entry

A Manifest entry SHOULD include:

- Relative path.
- Media type.
- Byte length.
- Hash algorithm.
- Content hash.
- Evidence role.
- Required or optional classification.
- Stable evidence item identifier, where applicable.
- Associated source record identifiers, where applicable.

Illustrative entry:

    {
      "path": "intent/intent.json",
      "media_type": "application/json",
      "byte_length": 1024,
      "hash_algorithm": "SHA-256",
      "content_hash": "example-content-hash",
      "role": "payment_intent",
      "evidence_item_id": "ev-intent-001",
      "required": true
    }

The exact Manifest schema MUST be standardized before conformance testing.

## 6.3 Hash Calculation

For each file, the content hash MUST be calculated over the exact stored file bytes unless a specific protocol rule defines another input representation.

The hash algorithm MUST be identified explicitly.

The initial proposed hash algorithm is SHA-256.

Implementations MUST NOT silently substitute a different hash algorithm.

## 6.4 Canonicalization Boundaries

Canonical JSON hashing and raw file hashing are different operations.

Where an object hash is defined over JCS output, the verifier MUST:

1. Parse the JSON according to the applicable schema.
2. Reject invalid or ambiguous representations.
3. Canonicalize the object using RFC 8785.
4. Calculate the specified hash over the canonical bytes.

Where a Manifest entry describes a file's stored content, the verifier MUST hash the exact stored bytes.

Implementations MUST NOT assume that the two hashes are interchangeable.

## 6.5 Manifest Self-Reference

The Manifest MUST NOT create a circular hash dependency.

The initial design SHOULD exclude evidence-manifest.json from its own file-entry hash list.

If a package-level integrity commitment is required, it MUST be defined separately with explicit domain separation and a deterministic calculation procedure.

## 6.6 Evidence Source Records and Provenance Links

When a receipt relies on externally acquired blockchain data or other external observations, the receipt SHOULD include or reference the corresponding Evidence Source Records defined in Section 11 of the Evidence Sources and Reliability Specification.

An included Evidence Source Record MUST be preserved as a distinct package component and MUST have a corresponding Evidence Manifest entry. A source record MUST NOT be treated as a substitute for the underlying evidence item.

Each source record SHOULD identify the evidence items to which it relates. For receipt-package interoperability, an implementation SHOULD use an `evidence_item_refs` field containing stable evidence item identifiers or Manifest paths. This field is an association mechanism and does not replace the source-record fields defined by the Evidence Sources and Reliability Specification.

Each Evidence Manifest entry for an externally acquired evidence item SHOULD identify its associated source record identifiers. The association MUST be unambiguous when more than one source observation supports the same evidence item.

Verification Report `evidence_references` MUST identify the evidence items relied upon for the reported conclusion and SHOULD identify the corresponding source record identifiers. This allows a reviewer to trace a conclusion from the report to the evidence item and then to its acquisition provenance.

If a source record, original request, or raw response is unavailable, the receipt MUST disclose the relevant limitation. A request fingerprint MUST NOT replace retained request parameters, and a response digest MUST NOT replace the retained raw response.

A source record, source response, or response digest MUST NOT by itself be interpreted as proof that the reported blockchain data is truthful, canonical, successfully executed, final, or sufficient to establish payment validity.

External storage references MAY be used for large or sensitive raw responses. Such references MUST be integrity-checkable where practical and MUST be clearly distinguished from evidence embedded in the receipt package. An external reference alone does not guarantee long-term availability.

## 6.7 Path Validation

Manifest paths MUST be relative paths.

Implementations MUST reject:

- Absolute paths.
- Parent-directory traversal.
- Ambiguous path separators.
- Duplicate normalized paths.
- Unexpected symbolic links.
- Paths that escape the receipt package root.

Package extraction MUST be performed with protections against path traversal and archive expansion attacks.

## 6.8 Integrity Failure

If a required file's byte length or hash does not match the Manifest, the receipt MUST be reported as having an integrity failure.

A verifier MUST NOT silently repair, replace, or normalize a mismatched evidence file and then treat it as the original evidence.

Any reconstructed or corrected artifact MUST be separately identified.

# 7. Receipt Hashing and Signatures

## 7.1 Separation of Signatures

The merchant signature defined by the Payment Intent Specification authenticates the Payment Intent.

It does not automatically authenticate every file in the final receipt package.

A verifier attestation MAY authenticate a verification report.

Neither signature MUST be interpreted as a universal signature over all receipt contents unless a separate receipt-signing mechanism is explicitly defined.

## 7.2 Receipt Integrity Commitment

A future receipt-level integrity commitment MAY be introduced.

Such a mechanism MUST define:

- Exact input fields.
- Canonicalization rules.
- Hash algorithm.
- Domain separation string.
- Signature algorithm, if applicable.
- Signature envelope.
- Revision relationship.
- Excluded fields.
- Test vectors.

The initial v0.1 design does not require a separate merchant signature over the entire receipt package.

## 7.3 Avoiding Circular Dependencies

A receipt-level commitment MUST NOT include its own hash or signature as part of the bytes being hashed.

The protocol MUST define a stable commitment object that excludes the commitment field itself and any fields that depend on the resulting commitment.

## 7.4 Cryptographic Agility

Receipt metadata SHOULD preserve algorithm identifiers and key references.

The format SHOULD be extensible to support future hash and signature algorithms.

Changing an algorithm MUST NOT erase or reinterpret historical evidence.

Cryptographic migration requirements are further addressed by the Cryptographic Agility and Evidence Preservation Specification.

# 8. Verification Reports and Attestations

## 8.1 Purpose

A receipt MAY include one or more verification reports.

A report records a verifier's assessment of the evidence under a specific policy and observation context.

A report is not a replacement for the evidence that was examined.

## 8.2 Verification Report Fields

A verification report SHOULD include:

- Report format version.
- Payment ID.
- Receipt revision reference.
- Verification status.
- Verification timestamp.
- Protocol version.
- Verification policy identifier and version.
- Chain Profile identifier and version.
- Asset Profile identifier and version.
- Finality Profile identifier and version.
- Evidence assurance level.
- Evidence references identifying the specific evidence items relied upon.
- Associated Evidence Source Record identifiers, where applicable.
- Verifier implementation identifier and version.
- Reason codes.
- Warnings and limitations.
- Report content hash.
- Optional verifier signature.

## 8.3 Status Values

The initial status vocabulary is:

- VERIFIED
- PENDING
- INDETERMINATE
- AMBIGUOUS
- CONFLICT
- REJECTED

The status definitions MUST remain consistent with the Independent Verifier Specification.

A receipt MUST NOT redefine these values independently.

## 8.4 Bounded Verification Conclusion

VERIFIED means that the evidence satisfied a specified verification policy under a particular observation context.

It does not mean:

- The payment can never be disputed.
- The merchant fulfilled the commercial order.
- The asset can never be frozen or restricted.
- The underlying blockchain can never experience exceptional failure.
- The evidence will remain available forever.
- All independent verifiers will necessarily reach the same conclusion under different policies or evidence sources.

A report MUST preserve the policy and evidence context needed to interpret its result.

## 8.5 Verifier Attestation

A verifier MAY sign its verification report.

If signed, the attestation MUST identify:

- Verifier identity.
- Signature algorithm.
- Verifier key reference.
- Signed report commitment.
- Signature value.
- Relevant key validity information.

The verifier signature authenticates the verifier's statement.

It does not make an incorrect statement true.

## 8.6 Verification Time

A report's verification timestamp records the time claimed by the verifier.

It is not automatically a trusted timestamp.

A verifier MUST NOT imply that a local timestamp proves the exact historical moment at which an external blockchain state was observed.

A trusted timestamp or transparency-log proof MAY be attached separately.

## 8.7 Multiple Reports

A receipt MAY contain reports from multiple independent verifiers.

Reports MUST remain individually identifiable.

Different results MUST NOT be silently merged into one authoritative status.

Differences may arise from:

- Different evidence sources.
- Different observation times.
- Different finality policies.
- Different protocol or profile versions.
- Different assurance levels.
- Inconsistent or unavailable blockchain data.

A receipt SHOULD preserve such differences for subsequent examination.

# 9. Receipt Lifecycle

## 9.1 Initial Issuance

A receipt MAY be assembled after the merchant has obtained the evidence required by the applicable protocol stage.

The issuer MUST distinguish between:

- A receipt containing a pending settlement.
- A receipt containing a claimed settlement.
- A receipt containing independently verified settlement evidence.

Issuing a receipt MUST NOT automatically imply that the payment is VERIFIED.

## 9.2 Suggested Lifecycle

The conceptual lifecycle is:

1. Payment Intent is created and signed.
2. Payment Registration is submitted to the designated Registry.
3. Registration reaches the required Registry finality condition.
4. Customer submits the payment.
5. Merchant or authorized operator submits a Settlement Claim.
6. The relevant transaction and transfer evidence are collected.
7. A receipt package is assembled.
8. An independent verifier evaluates the evidence.
9. Verification reports may be attached.
10. Additional evidence or reports may produce later receipt revisions.

The exact settlement and receipt issuance rules MUST remain consistent with the Payment Intent, Payment Binding, Claim Registry, and Independent Verifier specifications.

## 9.3 Pending Receipts

A receipt MAY be issued before finality or before all required evidence is available.

Such a receipt MUST explicitly represent its incomplete or pending state.

It MUST NOT use wording or status fields that imply completed verification.

## 9.4 Re-Verification

A receipt MAY be re-evaluated when:

- New blockchain evidence becomes available.
- A finality condition changes.
- A historical identity record is discovered.
- A Registry proof becomes available.
- A verification policy changes.
- A cryptographic algorithm is deprecated.
- An earlier verification result is challenged.

A new report MUST identify the policy and evidence context used for the new evaluation.

Previous reports MUST remain distinguishable from the new report.

## 9.5 Revision Rules

Each receipt revision MUST have a monotonically increasing revision number within its receipt identity.

A revision SHOULD identify the hash of its immediate predecessor.

A revision MUST NOT silently alter previously issued evidence.

If evidence is corrected, invalidated, or superseded, the new revision MUST identify:

- The affected component.
- The previous component or revision.
- The reason for the change.
- The new evidence, if available.
- The relationship between the old and new records.

## 9.6 Historical Preservation

A later revision MUST NOT erase the historical existence of an earlier revision.

A system MAY publish a corrected receipt, but it MUST preserve a verifiable relationship to the original.

Receipt revision is a history mechanism, not a mechanism for rewriting payment facts.

# 10. Privacy and Data Minimization

## 10.1 Personal and Commercial Information

Payment receipts may contain commercially sensitive or personally identifiable information.

Examples include:

- Merchant order references.
- Customer identifiers.
- Internal invoice numbers.
- Wallet addresses.
- Payment metadata.
- Business relationships.
- Transaction history.

Implementations SHOULD minimize unnecessary personal and commercial information.

## 10.2 Order Reference

The raw merchant order reference SHOULD NOT be published to a public Registry unless necessary and explicitly accepted by the merchant.

A hash of a low-entropy order reference may be vulnerable to dictionary attacks.

Hashing alone MUST NOT be described as sufficient anonymization.

## 10.3 Public and Private Evidence

Implementations MAY separate public evidence from private commercial metadata.

Any separation MUST preserve the ability to verify the cryptographic commitments that are intended to remain verifiable.

A private field that is omitted from a disclosed receipt MUST NOT be treated as if it had been independently examined.

## 10.4 Selective Disclosure

Selective disclosure MAY be supported in a future version.

A conforming selective-disclosure mechanism MUST define:

- The committed source object.
- The disclosed fields.
- The proof mechanism.
- The relationship between disclosed and undisclosed fields.
- The verification procedure.
- The privacy limitations.

Simply deleting fields from a signed or hashed object MUST NOT be treated as valid selective disclosure.

## 10.5 Data Retention

Merchants and receipt operators SHOULD define retention policies appropriate to their legal and commercial obligations.

CloudChainPay protocol conformance does not determine the legal retention period for a merchant's records.

# 11. Evidence Archival and Long-Term Verification

## 11.1 Archival Objective

A receipt should remain interpretable and independently examinable after the original issuer or service provider becomes unavailable.

This objective requires preserving both the receipt and the historical context needed to interpret it.

## 11.2 Required Historical Context

Long-term verification may require:

- Original Payment Intent bytes.
- Original merchant signature.
- Merchant identity documents.
- Historical key authorization records.
- Key rotation and revocation history.
- Registry contract identity and historical state.
- Registry event and proof data.
- Blockchain transaction and event data.
- Relevant block headers or references.
- Chain Profile versions.
- Asset Profile versions.
- Finality Profile versions.
- Verification policy versions.
- Cryptographic algorithm identifiers.
- Relevant verifier implementation information.

A receipt that contains only hashes of unavailable external evidence may not be independently verifiable.

## 11.3 Archive Independence

Evidence SHOULD be preserved by multiple independent operators where practical.

The protocol MUST NOT assume that a single official archive will remain available indefinitely.

Archive operators SHOULD publish clear retention, integrity, and availability policies.

## 11.4 Content Addressing

Evidence archives MAY use content-addressed storage.

A content address MUST identify the hash algorithm and exact content bytes used to calculate the address.

Content addressing supports integrity checking but does not itself guarantee availability.

## 11.5 Transparency Logs

A future Payment Evidence Transparency Log MAY provide:

- Append-only inclusion records.
- Merkle inclusion proofs.
- Consistency proofs.
- Independently operated log instances.
- Periodic public root commitments.
- Optional public-chain anchoring.

A Merkle proof demonstrates inclusion relative to a particular log root.

It does not by itself prove that the submitted content was factually correct, that a merchant was legitimate, or that a record was created at an exact trusted time.

## 11.6 Trusted Time

The receipt's issued_at value is not a trusted timestamp.

A future timestamping mechanism MAY provide independent evidence that a commitment existed no later than a particular time.

The mechanism MUST specify its trust assumptions, timestamp authority or witness model, signature format, and verification procedure.

## 11.7 Long-Term Cryptographic Preservation

Historical evidence may become difficult to verify as algorithms and implementations evolve.

A future migration mechanism SHOULD allow:

- Preservation of original signatures and hashes.
- New cryptographic commitments over historical evidence.
- Algorithm and key identifiers.
- Migration records.
- Cross-version verification.
- Independent confirmation of migration history.

A new signature MUST NOT be represented as if it were the original historical signature.

# 12. Interoperability and Serialization

## 12.1 Initial Format

The proposed initial receipt format is UTF-8 JSON.

The format SHOULD use:

- RFC 8785 JCS for canonical JSON operations.
- SHA-256 for initial content hashes.
- Explicit version identifiers.
- Explicit algorithm identifiers.
- Decimal strings for asset amounts.
- Clearly defined chain and asset references.

These are proposed defaults and remain subject to formal test vectors and implementation review.

## 12.2 Unknown Fields

Implementations MUST define how unknown fields are handled.

A parser SHOULD preserve unknown non-critical fields where safe.

Unknown fields MUST NOT change the meaning of required fields silently.

Unknown critical extensions MUST cause the relevant verification operation to fail or return an explicit unsupported result.

The formal schema MUST distinguish critical from non-critical extensions.

## 12.3 Version Compatibility

A verifier MUST identify the receipt version it supports.

A verifier MUST NOT interpret a receipt using a different version's semantics without an explicit compatibility rule.

Unsupported versions SHOULD produce an explicit unsupported-format or indeterminate result rather than a guessed interpretation.

## 12.4 Package Transport

A receipt MAY be transferred as:

- A directory.
- A ZIP archive.
- A content-addressed package.
- A network API response.
- An independently hosted evidence bundle.

Transport format MUST NOT alter the bytes used for evidence integrity calculations unless the format explicitly defines a transformation.

## 12.5 Size Limits

The final implementation specification MUST define:

- Maximum receipt JSON size.
- Maximum individual evidence file size.
- Maximum total package size.
- Maximum Manifest entry count.
- Maximum nesting depth.
- Maximum metadata field lengths.
- Compression and decompression limits.

Implementations MUST defend against resource-exhaustion and archive-expansion attacks.

Exact numerical limits remain open for implementation and interoperability testing.

# 13. Security Requirements

## 13.1 Evidence Substitution

A verifier MUST validate the Manifest and all required evidence hashes before relying on packaged evidence.

A substituted file MUST NOT be treated as the originally committed evidence.

## 13.2 Malformed Packages

Receipt parsers MUST safely handle:

- Malformed JSON.
- Duplicate or ambiguous fields.
- Invalid encodings.
- Unexpected file types.
- Oversized packages.
- Path traversal.
- Malicious compression ratios.
- Invalid hash identifiers.
- Unsupported algorithms.
- Conflicting evidence references.

## 13.3 False Verification Claims

A receipt issuer MUST NOT label a payment VERIFIED solely because a merchant submitted a Settlement Claim.

A verifier MUST independently validate the underlying transfer and relevant Registry state.

## 13.4 Compromised Merchant Keys

A valid historical signature does not automatically prove that the key was authorized at the relevant time.

Verification MUST consider the applicable merchant identity and key history.

If historical authorization cannot be established, the verifier MUST report the uncertainty.

## 13.5 Compromised Verifier Keys

A compromised verifier key may undermine the authenticity of its attestations.

A verifier signature MUST be evaluated with its key history and relevant revocation information.

A verifier attestation MUST NOT override contradictory primary evidence.

## 13.6 Conflicting Evidence

If packaged evidence conflicts with independently obtained chain or Registry data, the verifier MUST report the conflict.

It MUST NOT silently prefer the receipt issuer's copy.

## 13.7 Availability Attacks

A receipt may contain references to unavailable external resources.

A verifier MUST distinguish unavailable evidence from evidence that has been proven invalid.

Unavailable evidence may result in INDETERMINATE rather than REJECTED, depending on the verification policy.

## 13.8 Privacy Leakage

Publicly distributed receipts may reveal sensitive commercial information.

Implementations SHOULD avoid embedding unnecessary customer identifiers and private order data.

# 14. Conformance Requirements

## 14.1 Receipt Producer

A conforming receipt producer MUST:

1. Generate a structurally valid receipt.
2. Identify the protocol and receipt versions.
3. Include the required payment references.
4. Preserve the original Payment Intent and merchant signature or provide durable evidence references.
5. Identify the specific settlement transfer event.
6. Identify the relevant Registry claim when applicable.
7. Represent finality status explicitly.
8. Generate an Evidence Manifest for packaged evidence.
9. Calculate content hashes according to the specified rules.
10. Avoid presenting an unverified payment as VERIFIED.
11. Preserve revision history.
12. Distinguish evidence from verifier attestations.
13. Preserve or reference available Evidence Source Records for material external observations, and disclose material provenance gaps.

## 14.2 Receipt Verifier

A conforming receipt verifier MUST:

1. Parse and validate the receipt structure.
2. Validate package paths and file sizes.
3. Verify Manifest entries and content hashes.
4. Validate the Payment Intent.
5. Validate the merchant signature.
6. Examine merchant identity and key authorization evidence.
7. Independently verify the underlying blockchain transaction.
8. Verify the specific transfer event.
9. Evaluate Payment Binding.
10. Examine the Registry record and proof.
11. Evaluate finality under the applicable profile.
12. Interpret verification reports without treating them as primary evidence.
13. Validate provenance links between evidence items, Manifest entries, and Evidence Source Records when present.
14. Report missing or unavailable source records and raw responses as evidence limitations rather than silently treating them as present.
15. Produce a deterministic result under the same specified inputs and policy.
16. Report missing, unavailable, conflicting, or unsupported evidence explicitly.

## 14.3 Deterministic Verification

For identical evidence, protocol rules, policy versions, and relevant external state snapshots, conforming implementations SHOULD produce equivalent verification outcomes.

Any implementation-dependent behavior that may affect a result MUST be documented.

## 14.4 Conformance Test Categories

Implementations SHOULD be tested against:

- Valid complete receipt.
- Valid receipt with optional evidence omitted.
- Missing required evidence.
- Manifest hash mismatch.
- Incorrect byte length.
- Invalid Payment Intent hash.
- Invalid merchant signature.
- Invalid merchant key authorization.
- Incorrect transfer locator.
- Incorrect transfer event index.
- Wrong asset contract.
- Wrong recipient.
- Incorrect amount.
- Missing Registry proof.
- Invalid Registry claim.
- Inconsistent finality evidence.
- Conflicting chain evidence.
- Ambiguous transfer match.
- Unsupported receipt version.
- Unknown critical extension.
- Invalid revision chain.
- Malicious archive paths.
- Oversized evidence package.
- Invalid verifier attestation.

## 14.5 Test Vectors

The project MUST publish machine-readable test vectors before declaring the receipt format stable.

Test vectors SHOULD include:

- Canonical receipt JSON.
- Expected JCS byte representation.
- Expected Manifest hash calculations.
- Expected package integrity results.
- Valid and invalid revision relationships.
- Verification report examples.
- Expected status and reason codes.

# 15. Implementation Status and Open Issues

## 15.1 Current Status

This document defines a proposed Payment Receipt architecture.

The receipt format has not yet been finalized.

The following items are not claimed to be implemented, deployed, audited, or production-ready:

- Formal JSON Schema.
- Final receipt identifier derivation.
- Final receipt revision commitment.
- Manifest canonicalization and test vectors.
- Standardized package media type.
- Final package size limits.
- Verifier attestation signature format.
- Trusted timestamp integration.
- Transparency Log integration.
- Selective disclosure.
- Long-term archive interoperability.
- Cross-language conformance suite.

## 15.2 Open Technical Issues

The following issues require resolution:

1. Exact receipt identifier derivation.
2. Normative top-level JSON Schema.
3. Required and optional field definitions.
4. Exact relationship between receipt identity and Payment ID.
5. Receipt revision hash and predecessor commitment.
6. Manifest schema and canonical encoding.
7. Package-level integrity commitment.
8. Media type registration and package transport.
9. Maximum package and file sizes.
10. Verifier attestation format and key history.
11. Trusted timestamp and transparency-log integration.
12. Historical identity and Registry proof archival.
13. Selective disclosure design.
14. Receipt retention and archive interoperability.
15. Cryptographic migration and algorithm deprecation.
16. Conformance test vectors and reference implementations.

## 15.3 Cross-Specification Dependencies

This specification depends on:

- CCP-SPEC-001: Architecture.
- CCP-SPEC-002: Merchant Authority.
- CCP-SPEC-003: Merchant Identity Binding.
- CCP-SPEC-004: Payment Intent.
- CCP-SPEC-005: Payment Binding.
- CCP-SPEC-006: Claim Registry.
- CCP-SPEC-007: Independent Verifier.
- CCP-SPEC-009: Chain Profiles.
- CCP-SPEC-010: Evidence Sources and Reliability.
- CCP-SPEC-011: Security Considerations and Threat Model.
- CCP-SPEC-012: Protocol Conformance and Test Vectors.

The final Receipt schema MUST be consistent with the normative data structures and semantics of these specifications.

Changes to any dependent specification may require a corresponding receipt-format revision.

# 16. Conclusion

A CloudChainPay Payment Receipt is intended to preserve the evidence needed to examine a payment independently of the service that originally processed or recorded it.

Its value does not come from a PAID label or a centralized database entry.

Its value comes from the ability to inspect the merchant's signed commitment, the underlying blockchain transfer, the deterministic binding, the Registry record, and the applicable finality evidence.

The receipt must preserve the distinction between original evidence and verification conclusions.

It must also preserve historical context, integrity metadata, and revision relationships.

A portable receipt cannot guarantee permanent truth or permanent data availability. Long-term verification requires independent evidence preservation, historical protocol context, and cryptographic migration.

CloudChainPay therefore treats the Payment Receipt as a portable evidence package, not as an authoritative declaration that replaces independent verification.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 17. Normative Reconciliation Addendum — Receipt Trust and Provenance

**Status:** Draft normative clarification. This section controls over inconsistent illustrative examples elsewhere in this document.

### 17.1 Three Distinct Trust Layers

A Receipt MUST distinguish three independent layers:

1. **Underlying Evidence:** Original or independently retrievable Payment Intent bytes, merchant signature, chain transaction/event data, Registry records/proofs, identity history, and finality evidence.
2. **Receipt Integrity Commitment:** A deterministic Receipt Content Hash over the canonical receipt content, excluding the content-hash field itself and excluding the detached issuer-signature envelope. The exact canonicalization and field-exclusion rules MUST be fixed by the receipt serialization profile and test vectors.
3. **Receipt Issuer Attestation:** A signature by a separately identified Receipt Issuer Key over a domain-separated commitment to the Receipt Content Hash and receipt format version.

A valid issuer signature proves only that the corresponding issuer key signed the committed receipt content. It does not prove the factual correctness, completeness, or finality of underlying evidence.

The Receipt Issuer Key MUST be distinct in role from the Merchant Signing Key and Registry Authority Key. Key material MAY be operationally managed by one organization, but the protocol MUST NOT treat the roles as interchangeable.

### 17.2 Required Integrity Fields

A signed receipt revision MUST identify:

- Receipt format version and protocol version.
- Receipt ID and monotonically increasing revision number.
- Receipt Content Hash algorithm and digest.
- Receipt Issuer identity and key identifier.
- Issuer signature algorithm and signature value.
- The issuer key authorization/status evidence applicable at issuance, or an explicit unavailable marker.
- The Evidence Manifest and its algorithm identifiers.

The issuer signature MUST be detached from the content being hashed to avoid recursive commitment. Exact byte-level construction remains subject to the normative receipt cryptographic profile and test vectors; illustrative constructions MUST NOT be treated as frozen interoperability rules.

### 17.3 Evidence Manifest and Provenance

Every packaged evidence item relied upon by a verification report MUST be represented in the Evidence Manifest by a stable item identifier, media/type description, exact byte length, hash algorithm, content hash, and package-relative path or explicit external-reference designation.

For externally acquired evidence, the receipt SHOULD include the corresponding Evidence Source Record. If the source record is absent, the receipt MUST say so; it MUST NOT imply that source provenance was established.

The receipt MUST distinguish:

- Chain-originated data or proofs.
- Registry-originated records and proofs.
- Source-provider responses or snapshots.
- Merchant-supplied declarations.
- Receipt-issuer-generated metadata.
- Verifier-generated conclusions and attestations.

A provider response is not transformed into chain-originated cryptographic proof merely by being included in a receipt.

### 17.4 Historical Status and Re-Verification

A receipt MUST preserve the key and identity status evidence applicable at the time of issuance where available. It MUST separately represent later revocation, supersession, compromise reports, evidence unavailability, and subsequent re-verification results.

A later key revocation MUST NOT silently rewrite the historical fact that a signature was observed. A verifier MUST determine whether the key was authorized at the relevant signing/issuance time under the applicable historical identity rules, and MUST report uncertainty where that cannot be established.

A receipt's previous VERIFIED report MUST remain historically visible but MUST NOT be represented as a guarantee of current validity. Re-verification MUST create a separately identifiable report or revision with its own observation time, evidence snapshot, policy version, profile versions, source-independence assessment, and result.

### 17.5 Bounded Verification Conclusion

VERIFIED is a bounded conclusion under a specified protocol version, verification policy, Chain Profile, Asset Profile, Finality Profile, evidence assurance level, and evidence-source independence assessment at a stated observation context. It is not a permanent or universal truth claim.

The receipt MUST identify the exact context of each verification report. A report that lacks sufficient evidence or provenance MUST explicitly record that limitation and MUST NOT claim an assurance level it did not establish.

### 17.6 Issuance and Revision

A Receipt Issuer MUST NOT sign a receipt that labels a payment VERIFIED solely because a merchant submitted a claim or because an RPC provider returned a success-shaped response. A receipt may contain a pending or unverified state, provided that state is explicit.

A new revision MUST preserve a verifiable link to its predecessor and MUST NOT silently modify previously issued bytes. Issuer-key rotation, revocation, or loss of authorization MUST be represented in the relevant historical key-status evidence and MUST NOT be conflated with merchant signing-key status.

## 18. Receipt Issuer Key Lifecycle

Receipt Issuer Keys MUST have a lifecycle separate from Merchant Signing Keys and Registry Authority Accounts. A receipt issuer's identity policy MUST define key activation, rotation, supersession, revocation, compromise reporting, and historical verification.

A receipt MUST preserve the issuer key identifier and the authorization/status evidence applicable to issuance, or explicitly mark that evidence unavailable. Later revocation MUST be represented as a subsequent status fact and MUST NOT silently rewrite the historical receipt bytes or the fact that a signature was observed.

A verifier MUST distinguish:

- Whether the issuer signature is cryptographically valid over the receipt commitment.
- Whether the issuer key was authorized under the issuer's policy at the relevant time.
- Whether the underlying evidence is valid and sufficient.
- Whether later revocation or compromise information changes the current trust assessment.

An issuer signature MUST NOT override an invalid merchant signature, invalid Registry proof, mismatched transfer, insufficient finality, or unresolved evidence conflict.

---

## 19. Normative Reconciliation Addendum — Receipt Source-Independence Snapshot

A Receipt that contains or relies upon external evidence MUST preserve the Evidence Source Records used for the associated verification report, or identify each record by a stable content-addressed external reference and explicitly state that the record is not embedded.

For every verification report that uses source corroboration, the Receipt MUST preserve a source-independence assessment containing:

- `assessment_version`;
- `evidence_item_id` and `verification_policy_id`;
- `source_record_ids[]`;
- `aggregate_level` (S0, S1, S2, S3, or UNKNOWN);
- `pairwise_assessments[]`, each identifying both source records, the pairwise level, and the basis;
- `distinct_verified_operator_count`;
- `minimum_source_independence_level`;
- `minimum_distinct_verified_operator_count`;
- `thresholds_satisfied`;
- `assessed_at`;
- verifier implementation/version and known limitations.

The aggregate and pairwise assessments MUST be reproducible from the retained source records to the extent that the recorded provenance permits. If the verifier cannot reproduce the assessment, it MUST preserve the original issuer/verifier assertion as an assertion and MUST NOT describe it as independently re-established.

The Receipt MUST distinguish source-provider responses from chain-originated evidence and cryptographic proofs. A source-independence snapshot MUST NOT be presented as proof that the sources returned truthful data. If source records or independence evidence are unavailable, the Receipt MUST mark the corresponding provenance or assessment as unavailable/UNKNOWN; it MUST NOT silently infer S2 or S3.

---

## 20. Normative Reconciliation Addendum — Frozen Draft v0.1 Receipt Cryptographic Profile

**Status:** Draft normative clarification. This section freezes the Receipt Content Hash and detached Receipt Issuer signature byte profile for the third-revision branch. It supersedes illustrative or unresolved cryptographic constructions elsewhere in this specification.

### 20.1 Receipt Content Boundary

The Receipt Content object is the complete top-level Receipt JSON object with exactly two top-level members excluded: `content_hash` and `issuer_signature`. Every other present member MUST be included in the content commitment, including receipt identifiers and revision number, Payment Intent reference, Evidence Manifest, source records, source-independence assessments, verification reports, issuer-key status evidence, and `issued_at`.

The `content_hash` member MUST contain `algorithm: "SHA-256"` and a 64-character lowercase hexadecimal digest. The `issuer_signature` member MUST be detached from the content commitment and MUST contain `issuer_id`, `key_id`, `algorithm: "Ed25519"`, and the signature value. The issuer and key identifiers are bound by the signature message in Section 20.4.

### 20.2 Canonicalization and Strict Input

The Receipt MUST be valid UTF-8 JSON without a byte-order mark or duplicate object member names. Invalid UTF-8, unpaired surrogate code points, non-finite constants, floating-point values, and integers outside the I-JSON safe integer range MUST be rejected. The Receipt Content object MUST be serialized using RFC 8785 JCS. The canonicalizer MUST operate on the object after excluding only `content_hash` and `issuer_signature`; it MUST NOT omit optional fields merely because a local implementation does not understand their business meaning.

The `issued_at` value MUST use the v0.1 UTC whole-second form `YYYY-MM-DDTHH:MM:SSZ`. It is an issuer-declared timestamp, not a trusted timestamp.

### 20.3 Receipt Content Hash

The exact digest preimage is:

    ASCII("CCP-RECEIPT-CONTENT-HASH-V1") || 0x00 || JCS_RECEIPT_CONTENT_BYTES

The Receipt Content Hash is SHA-256 over this preimage. Its binary form is exactly 32 bytes and its JSON representation is exactly 64 lowercase hexadecimal characters. The NUL separator is mandatory.

### 20.4 Receipt Issuer Signature Input

The v0.1 Receipt Issuer signature uses pure Ed25519 as defined by RFC 8032. Ed25519ph and Ed25519ctx MUST NOT be substituted. The exact message supplied to Ed25519 is:

    ASCII("CCP-RECEIPT-ISSUER-SIGN-V1")
    || 0x00
    || RECEIPT_CONTENT_HASH_RAW_32
    || uint16_be(length(ISSUER_ID_ASCII))
    || ISSUER_ID_ASCII
    || uint16_be(length(KEY_ID_ASCII))
    || KEY_ID_ASCII

Both `issuer_id` and `key_id` MUST match `[A-Za-z0-9._:-]{1,128}` and MUST be encoded as ASCII. Each two-byte length is unsigned big-endian and MUST equal the number of corresponding identifier bytes. The signature MUST be exactly 64 raw Ed25519 bytes represented as canonical RFC 4648 standard Base64 with required padding (88 characters). Non-canonical Base64 MUST be rejected.

A valid signature proves only that the resolved issuer key signed the specified Receipt Content Hash and identifiers. The verifier MUST separately establish the issuer key's authorization and historical status under the applicable Receipt Issuer policy. A valid signature does not prove that the underlying chain evidence is true or complete.

### 20.5 Verification Order and Revisions

A verifier MUST:

1. Strictly parse the Receipt and reject duplicate keys and disallowed numeric values.
2. Validate the Receipt schema and supported versions.
3. Remove only the top-level `content_hash` and `issuer_signature` members from the object used for hashing.
4. Canonicalize the remaining object using RFC 8785 JCS.
5. Recompute and compare the SHA-256 Receipt Content Hash.
6. Reconstruct the exact Ed25519 message using the content hash, issuer_id, and key_id.
7. Verify the Ed25519 signature.
8. Evaluate the issuer key's authorization and status at the relevant issuance context.
9. Independently evaluate the underlying Payment Intent, evidence, Registry, source records, and finality as required.

The Receipt Content Hash MUST cover the revision number and predecessor commitment when present. A new revision MUST produce a new content hash and issuer signature. A new revision MUST NOT overwrite or alter the bytes of an earlier revision.

### 20.6 Known-Answer Vector and Limits

The machine-readable draft vector is `CP-RECEIPT-CRYPTO-001` in `tests/vectors/receipt-crypto-v0.1.json`. It fixes the Receipt Content JCS bytes, content hash, issuer-signature message, test public key, and signature. Its private seed is public test material and MUST NOT be used for a real Receipt Issuer.

The Python reference helper and vector establish a reproducible draft test target. They do not establish cross-language interoperability, issuer key governance, evidence truth, long-term data availability, or production security.

---

## 21. Normative Reconciliation Addendum — Receipt Registry State Snapshot

A Receipt that relies on a Registry registration or Settlement Claim MUST preserve the exact Registry Namespace reference, Payment Registration state, Intent Hash, option identifier, RecipientCommitment reservation reference, Transfer Locator reservation reference, and the relevant Registry event/block references.

Where a Payment Intent was replaced, the Receipt MUST preserve the Replacement Link Record, including previous and replacement Payment IDs, Merchant ID commitment, CP-OR-1 Order Reference commitment, replacement reason-code commitment, previous registration state, and Registry block reference. The Receipt MUST distinguish the Registry's declaration state from the Independent Verifier's external-chain result.

A Receipt MUST NOT label Registry `SETTLED` as `VERIFIED`. If the registration or claim is `INVALIDATED`, the Receipt MUST preserve the invalidation reason-code commitment and historical event reference. The snapshot MUST remain bound by the Receipt Content Hash defined in Section 20.

## 22. Normative Reconciliation Addendum — Local Manifest and Revision Integrity

A verifier or receipt consumer MUST validate the Evidence Manifest before treating embedded evidence as intact. For every embedded entry, it MUST verify the exact relative POSIX path, byte length, SHA-256 digest, unique item identifier, and unique path. Absolute paths, path traversal segments, non-canonical separators, duplicate paths, duplicate item identifiers, unsupported hash algorithms, and malformed digests MUST be rejected.

An entry marked `external_reference: true` identifies evidence not embedded in the package. Its availability MUST be reported separately; it MUST NOT be treated as locally verified merely because a URL or external identifier is present. An absent embedded file is MISSING. A byte-length or digest mismatch is INTEGRITY_MISMATCH. Successful digest and length checks establish package integrity only, not the truth of the evidence content.

Receipt revisions MUST be validated as an ordered contiguous sequence beginning at revision 1. The Receipt ID and Payment ID MUST remain stable across revisions. Revision 1 MUST NOT link to a prior revision. Each subsequent `previous_revision_hash` MUST equal the immediately preceding revision's SHA-256 Receipt Content Hash. A broken, missing, reordered, or forked link MUST be reported as an invalid revision chain.

The Python reference helper `reference/receipt_validation.py` implements local manifest checks and linear revision-link checks. It does not validate issuer authorization, chain facts, Registry state, finality, or the truth of external references. These checks are independent of the detached Receipt Content Hash and Issuer Signature defined in Section 20.

## 23. Independent JavaScript Receipt Cryptography

The repository includes `interop/javascript/receipt-crypto.mjs` and a known-answer runner at `interop/javascript/verify-receipt-crypto-vector.mjs`. The Node.js implementation independently reproduces the RFC 8785 Receipt content bytes, Receipt Content Hash, issuer-signature message, and Ed25519 issuer signature verification. CI executes it alongside the Python Receipt crypto implementation.

## 24. Optional ZIP Receipt Archive Convention

A portable Receipt package MAY be distributed as a ZIP archive using this repository's reference packaging convention. The archive MUST contain exactly one root-level `receipt.json`. Embedded Evidence Manifest paths are canonical POSIX relative paths rooted at the archive directory; path traversal, absolute paths, Windows separators, drive prefixes, duplicate paths, symbolic links, and special files MUST be rejected. Evidence entries marked as external references MUST NOT be represented as embedded files. The `receipt.json` file itself is not an Evidence Manifest item. Every other non-directory file in the archive MUST be referenced by exactly one non-external Evidence Manifest entry; unreferenced archive files MUST be rejected. A manifest entry marked external MUST NOT have a corresponding embedded archive file.

The reference reader accepts stored and deflated entries and applies configurable local limits for archive bytes, entry count, per-file bytes, total uncompressed bytes, and compression ratio. These resource limits are implementation policy, not protocol-wide numeric constants. An implementation MUST fail closed when an archive violates its configured limits or contains unsupported/encrypted entries. Extracted bytes are then passed to strict Receipt JSON parsing, schema validation, cryptographic preflight, and manifest hash/length checks.

ZIP packaging is a transport convention only. It does not change Receipt Content Hash semantics, prove evidence truth, authenticate external references, or replace live Registry/chain/finality verification.
