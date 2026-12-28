# CCP-SPEC-011 — Security Considerations and Threat Model

**Project:** CloudChainPay
**Specification ID:** CCP-SPEC-011
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Security Specification
**Date:** December 2026

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification consolidates the cross-cutting security model, threat assumptions, and security review requirements for CloudChainPay v0.1.

It complements the component-specific security requirements in the Architecture, Merchant Authority, Merchant Identity Binding, Payment Intent, Payment Binding, Claim Registry, Independent Verifier, Payment Receipt, Chain Profiles, and Evidence Sources specifications.

Its purpose is to make the protocol's security boundaries explicit and to prevent a security property established in one component from being incorrectly attributed to the system as a whole.

### 1.2 Scope

This specification defines:

- Security objectives and protected assets.
- Trust boundaries and security assumptions.
- Threat actors and representative attack classes.
- Cross-component security requirements.
- Key compromise and recovery considerations.
- Evidence integrity and verification risks.
- Operational security expectations.
- Security review and disclosure requirements.
- Security limitations that remain outside protocol guarantees.

### 1.3 Non-Goals

This specification does not:

- Define a new signature, hash, encryption, or key-agreement algorithm.
- Replace the cryptographic requirements in the Payment Intent or Identity Binding specifications.
- Define chain consensus or transaction finality.
- Guarantee merchant honesty, order fulfillment, asset redemption, or legal enforceability.
- Guarantee that a Registry contract, Verifier implementation, RPC provider, or merchant infrastructure is free from vulnerabilities.
- Certify that any implementation has been audited or is production-ready.
- Establish a universal security score or rank for evidence sources.

### 1.4 Normative Language

MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY express protocol requirements and recommendations.

This document is a Draft. Its requirements do not establish that a corresponding control has been implemented.

## 2. Security Objectives

CloudChainPay security controls are intended to support the following objectives:

1. **Commitment authenticity:** A verifier can determine whether a Payment Intent was signed by the key authorized under the applicable merchant identity and authority history.
2. **Payment binding integrity:** A transfer is associated with a Payment ID only when the applicable binding rules are satisfied.
3. **Claim uniqueness within scope:** A Registry enforces its specified uniqueness constraints within its own Registry Namespace.
4. **Independent evidence assessment:** A verifier does not rely exclusively on a merchant declaration, official API, or single unqualified source.
5. **Evidence integrity:** Changes to retained receipt files and evidence records can be detected under the declared integrity mechanism.
6. **Historical traceability:** Verification reports identify the protocol, policy, profiles, evidence, and context used for their conclusions.
7. **Privacy protection:** Implementations minimize unnecessary disclosure of personal, commercial, and operationally sensitive data.
8. **Non-custodial boundaries:** Routine protocol operation does not require CloudChainPay to obtain or control payer or merchant private keys or payment assets.

These objectives are bounded. Satisfying one objective MUST NOT be represented as satisfying all other objectives.

## 3. Protected Assets

Implementations SHOULD identify and protect at least the following assets:

| Asset | Security significance |
|---|---|
| Merchant Signing Key | Authorizes Payment Intents and other merchant-signed protocol statements where specified |
| Registry Authority Key | Authorizes Registry operations within the applicable Registry rules |
| Payment Intent bytes | Defines the merchant-authorized payment obligation |
| Merchant identity and authority history | Establishes the historical relationship between a Merchant ID, domain, and authorized keys |
| Registry state and event history | Records registration and claim state within a Registry Namespace |
| Blockchain transaction and event evidence | Supports verification of the actual transfer |
| Chain and Asset Profiles | Define the interpretation rules applied to blockchain evidence |
| Evidence Source Records and raw responses | Preserve acquisition provenance and the limits of external observations |
| Payment Receipt and revisions | Preserve evidence, integrity metadata, and revision history |
| Verification reports and attestations | Record a verifier's bounded conclusion and its declared context |
| Credentials and operational secrets | Protect access to infrastructure and external services |

Implementations MUST NOT place private keys, seed phrases, API secrets, access tokens, or authentication credentials in public Payment Receipts, public manifests, or public verification reports.

## 4. Trust Boundaries and Assumptions

### 4.1 Merchant Boundary

A merchant controls its own signing and Registry Authority keys according to the Merchant Authority and Merchant Identity Binding specifications.

A valid merchant signature proves authorization by the relevant key over the specified signed bytes. It does not prove that the merchant is honest, solvent, or willing to fulfill an order.

### 4.2 Registry Boundary

A Claim Registry records protocol-defined registration and claim state.

A Registry record does not independently prove that an external token transfer occurred. A verifier MUST independently examine the blockchain transfer evidence under the applicable Chain Profile and Payment Binding rules.

Registry uniqueness is limited to the scope explicitly defined by the Registry Namespace and its implementation. It MUST NOT be described as global uniqueness across unrelated Registries.

### 4.3 Blockchain and Asset Boundary

Blockchain consensus, transaction execution, reorganization behavior, and asset contract behavior are external system properties.

A successful transaction or event observation MUST be interpreted using the applicable Chain Profile and Asset Profile. A valid transfer does not establish that the asset is stable, redeemable, unrestricted, or free from issuer control.

### 4.4 Evidence Source Boundary

RPC providers, indexers, block explorers, and other data services are external sources.

Multiple endpoints MUST NOT be treated as independent merely because their URLs or provider names differ. Source independence and correlation MUST be assessed according to the Evidence Sources and Reliability Specification.

An RPC response, source record, response digest, or corroboration result MUST NOT be represented as cryptographic proof of canonical chain state unless the relevant property has actually been cryptographically verified.

### 4.5 Verifier Boundary

A verifier applies protocol rules to supplied and acquired evidence. A verifier report is an attestation of that evaluation, not a replacement for the underlying evidence.

A verifier's signature authenticates the report under the declared verifier key. It does not make the report universally authoritative or guarantee that the verifier implementation is correct.

### 4.6 User and Client Boundary

A user interface, wallet, browser, merchant dashboard, or notification service may display payment information incorrectly or be compromised.

A displayed success message MUST NOT be treated as independent proof of payment. Systems relying on a payment result SHOULD consume a verifiable report or independently verify the receipt.

## 5. Threat Actors

The protocol threat model includes, but is not limited to:

- A malicious or compromised merchant.
- A malicious payer or payment submitter.
- An attacker who compromises a merchant domain, signing key, or Registry Authority key.
- A compromised Registry operator or vulnerable Registry contract.
- A malicious, compromised, or unreliable RPC provider or indexer.
- An attacker controlling or influencing one or more evidence endpoints.
- An attacker attempting to substitute, replay, truncate, or modify receipt evidence.
- A compromised verifier, verifier signing key, or verifier distribution channel.
- A malicious package or file supplied to a receipt parser.
- An attacker exploiting network outages, resource exhaustion, or timing differences.
- A dishonest or compromised asset issuer, where asset-level controls exist.

The protocol MUST NOT assume that every attack originates outside the merchant, Registry, or verifier trust boundaries.

## 6. Cross-Component Threats and Required Controls

### 6.1 Key Theft, Misuse, and Historical Authorization

A stolen key may be used to create apparently valid signatures or unauthorized Registry operations.

Implementations MUST distinguish:

- Mathematical signature validity.
- Authorization of the signing key for the relevant identity and operation.
- The historical validity interval of that authorization.
- Known revocation, rotation, compromise, and recovery events.

A currently published key document MUST NOT, by itself, establish that the same key was authorized at an earlier historical time.

Where historical authorization evidence is unavailable or ambiguous, the verifier MUST report the limitation and MUST NOT infer historical authorization solely from current key status.

### 6.2 Replay and Substitution

Implementations MUST apply the nonce, identifier, expiration, domain-separation, and uniqueness requirements defined by the relevant Payment Intent, Identity Binding, and Claim Registry specifications.

A signed object MUST be verified against its exact protocol-defined signing input. Implementations MUST NOT silently normalize or rewrite signed bytes before signature verification.

Evidence from one chain, network, Registry Namespace, Payment ID, or receipt revision MUST NOT be substituted for another without satisfying the applicable identity and binding checks.

### 6.3 Incorrect Payment Binding

A matching amount, recipient address, transaction hash, or merchant declaration alone is insufficient to establish a valid payment binding.

The verifier MUST apply the complete matching rules, including the applicable chain, asset, recipient, amount, transfer-event identity, execution result, finality, and Registry requirements.

Where multiple candidate transfer events remain possible, the verifier MUST follow the AMBIGUOUS handling rules in the Independent Verifier and Payment Binding specifications. It MUST NOT choose a candidate by guesswork.

### 6.4 Registry Abuse and Contract Vulnerabilities

Registry implementations may contain authorization, state-transition, replay, storage, or uniqueness defects.

Before a Registry is used in a production environment, its deployed code and configuration SHOULD receive independent security review and testing appropriate to the deployment risk.

A protocol specification or successful local test MUST NOT be represented as an audit of deployed bytecode.

Registry administrators MUST NOT be assumed to have powers that are not explicitly represented in the applicable Registry specification and deployed implementation.

### 6.5 Malicious or Inconsistent Blockchain Evidence

A source may omit, delay, fabricate, or misinterpret transaction and event data.

Verifiers MUST validate the emitting contract, event identity, transaction execution status, block reference, and finality requirements using the applicable profiles.

Conflicting evidence MUST be reported and MUST NOT be converted into VERIFIED merely by counting responses. Evidence source levels describe acquisition and operational characteristics; they are not cryptographic security grades.

### 6.6 Reorganization and Finality Changes

A transaction that was previously observed in a block may be affected by a chain reorganization or a changed finality assessment.

Verifiers MUST use the applicable Finality Profile and MUST preserve the context of each prior evaluation. A later reassessment MUST produce a new report and MUST NOT erase the historical report.

### 6.7 Receipt and Archive Substitution

Receipt packages may be modified, truncated, or assembled with unrelated evidence.

Receipt verifiers MUST validate package paths, Manifest entries, byte lengths, hashes, revision relationships, and evidence references according to the Payment Receipt Specification.

A valid file hash establishes correspondence to the hashed bytes; it does not establish the truth of the file's contents or the authority of its source.

### 6.8 Malicious Packages and Resource Exhaustion

Receipt parsers MUST treat package contents, paths, metadata, and external references as untrusted input.

Implementations MUST enforce resource limits appropriate to their environment and MUST protect against path traversal, unexpected symbolic links, archive expansion, excessive nesting, oversized files, malformed encodings, and parser resource exhaustion.

### 6.9 Privacy and Metadata Exposure

Receipts and source records may expose order references, merchant operations, customer information, endpoint identifiers, or commercial relationships.

Implementations SHOULD minimize collected and published data. Secrets MUST be excluded. Selective disclosure MUST NOT be claimed unless a separately specified and tested mechanism is used.

## 7. Security Requirements for Implementations

A conforming implementation:

1. MUST implement the security requirements of every component specification it claims to support.
2. MUST reject unsupported protocol, Chain Profile, Asset Profile, or critical schema versions rather than silently substituting alternatives.
3. MUST validate all externally supplied data before using it in security-sensitive decisions.
4. MUST preserve original signed objects and material evidence without silent rewriting.
5. MUST distinguish missing evidence, invalid evidence, conflicting evidence, and unavailable sources.
6. MUST NOT treat an unavailable source as proof that a transaction or payment does not exist.
7. MUST NOT report VERIFIED when a mandatory verification condition is skipped or unresolved.
8. MUST identify the verification policy and profile versions used for each completed verification report.
9. MUST protect private keys, credentials, and signing operations using controls appropriate to the deployment environment.
10. SHOULD support key rotation and revocation procedures consistent with the relevant identity and authority specifications.
11. SHOULD log security-relevant administrative and configuration changes without unnecessarily recording secrets or personal data.
12. SHOULD provide a way to identify the software version and configuration used for a verification operation.

These requirements do not prescribe a particular hosting provider, hardware security module, key-management product, or deployment topology.

## 8. Security Events and Reassessment

Security-relevant events may require a new evaluation, including:

- Suspected or confirmed merchant signing-key compromise.
- Registry Authority compromise or unauthorized Registry activity.
- Domain or identity infrastructure compromise.
- A Registry contract vulnerability or unexpected state transition.
- A chain reorganization or material change in finality evidence.
- Discovery of manipulated, corrupted, or materially incomplete source data.
- A verifier implementation defect affecting prior results.
- Deprecation or compromise of a cryptographic algorithm.
- Discovery that a Chain Profile, Asset Profile, or verification policy was incorrect.

An implementation SHOULD define an operational process for triage, evidence preservation, affected-record identification, notification, and reassessment.

A security incident MUST NOT silently rewrite prior receipts or reports. Any correction or reassessment MUST preserve the relationship to the affected historical records.

## 9. Security Review Requirements

Before a component is treated as production-ready, the responsible operator SHOULD obtain evidence appropriate to that component, including:

- Reproducible build and deployment information.
- Unit, integration, negative, and adversarial test results.
- Review of key authorization and recovery paths.
- Review of state transitions and uniqueness constraints.
- Review of parser and serialization boundaries.
- Review of chain and asset adapter assumptions.
- Independent security assessment of deployed smart contracts where applicable.
- Documented remediation status for identified findings.

A review of one component MUST NOT be represented as an audit of the entire CloudChainPay protocol.

The scope, version, configuration, date, and limitations of any security assessment MUST be disclosed.

## 10. Security Limitations

CloudChainPay cannot guarantee:

- That merchants are honest or will fulfill commercial obligations.
- That a payer controls a particular sending address.
- That a blockchain will never reorganize or suffer consensus failure.
- That a token issuer will preserve redemption or transferability.
- That external data providers are honest or continuously available.
- That source independence can always be established.
- That historical evidence will remain available indefinitely.
- That all cryptographic or software defects will be detected.
- That a verifier's conclusion is universally authoritative.
- That non-custodial architecture alone makes every component decentralized.
- That a protocol design draft is implemented, audited, or production-ready.

These limitations MUST be considered when describing the protocol's security properties.

## 11. Relationship with Other Specifications

This specification is cross-cutting and does not supersede component-specific requirements.

- CCP-SPEC-001 defines the architecture and high-level trust model.
- CCP-SPEC-002 defines merchant-controlled Registry Authority boundaries.
- CCP-SPEC-003 defines merchant identity binding and authority history.
- CCP-SPEC-004 defines Payment Intent construction and signing.
- CCP-SPEC-005 defines deterministic Payment Binding.
- CCP-SPEC-006 defines Registry authorization, state, and uniqueness boundaries.
- CCP-SPEC-007 defines independent verification and verification outcomes.
- CCP-SPEC-008 defines receipt integrity, provenance, and revision handling.
- CCP-SPEC-009 defines chain-specific interpretation and finality requirements.
- CCP-SPEC-010 defines evidence acquisition, source reliability, and provenance records.
- CCP-SPEC-012 defines conformance organization and test-vector requirements.

If requirements appear to overlap, the more specific component specification governs the component's exact protocol behavior. This document governs cross-component security interpretation and MUST NOT be used to weaken a more specific requirement.

## 12. Implementation Status and Open Issues

This specification is a Draft security framework.

The following remain necessary before a complete protocol security assessment can be claimed:

- Final schemas and canonical encodings for all signed and hashed objects.
- Frozen TRON Chain Profile and Finality Profile.
- Final Registry interface and deployed contract review.
- Complete merchant identity and historical key authorization rules.
- Formal verification report and receipt schemas.
- Published adversarial test vectors.
- Independent review of reference implementations.
- Operational key-compromise and incident-response procedures.
- Documented security assessment scope and remediation status.

No protocol-wide security audit, production deployment, or security certification is claimed by this document.

## 13. Conclusion

CloudChainPay security depends on the composition of merchant authorization, deterministic payment binding, Registry constraints, independently examined blockchain evidence, explicit finality rules, and portable evidence preservation.

No single signature, Registry record, RPC response, receipt hash, or verifier attestation establishes every security property.

Implementations MUST preserve the protocol's trust boundaries and disclose the limits of each conclusion. The security of the system must be assessed component by component and across the complete evidence path.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 15. Normative Reconciliation Addendum — Cross-Component Threat Matrix and Privacy Boundary

**Status:** Draft normative clarification.

### 15.1 Threat Matrix

| Threat actor or failure | Protected property | Required control | Residual limitation |
|---|---|---|---|
| Malicious merchant | Intent authenticity and binding | Merchant signature, Registry claim authorization, independent transfer verification | A valid merchant can still lie about commercial fulfillment |
| Compromised Merchant Signing Key | Intent authenticity | Key status history, revocation, historical authorization checks | Pre-compromise signatures may be difficult to classify without reliable time evidence |
| Compromised Registry Authority | Registry state integrity | Authority epochs, narrowly scoped contract permissions, historical events | Contract governance and recovery depend on the deployed implementation |
| Compromised Receipt Issuer | Receipt provenance | Receipt content hash, issuer signature, underlying evidence preservation | Issuer signature does not make evidence true |
| Malicious RPC provider | Evidence integrity | Corroboration, source-independence recording, local-node option, raw response preservation | Multiple providers may share upstream infrastructure |
| Chain reorganization | Settlement finality | Versioned Chain Finality Profile and re-verification | No fixed confirmation count is a permanent guarantee |
| Duplicate or ambiguous transfers | Payment attribution | Exact Transfer Locator, atomic claim, AMBIGUOUS/CONFLICT result | Cross-Registry duplicate claims are outside the uniqueness guarantee |
| Registry outage or governance failure | Claim availability and namespace continuity | Explicit Registry identity and failure disclosure | No automatic migration preserving uniqueness is implied |
| Domain expiration or transfer | Merchant identity continuity | Time-bounded domain evidence, stable identity anchor, historical records | Domain control does not prove legal identity |
| Receipt substitution or archive loss | Evidence integrity and availability | Manifest hashes, issuer signature, independent archival | Hashes do not guarantee data availability |
| Privacy inference by observers | Commercial confidentiality | Data minimization and opaque order references | v0.1 does not provide transaction-graph privacy |

### 15.2 Privacy Threat Actors

The privacy analysis MUST distinguish:

- Public blockchain observers, who can inspect public addresses, transactions, and timing.
- Registry readers, who can inspect public registration and claim metadata.
- Receipt holders, who may receive a more complete evidence package.
- Merchant infrastructure operators, who may observe customer/order associations.
- RPC and indexing providers, who may infer queried addresses, transaction identifiers, and merchant activity.

### 15.3 v0.1 Privacy Boundary

v0.1 does not provide transaction confidentiality, address unlinkability, anonymous merchant identity, private Registry state, or cryptographic selective disclosure. Implementations SHOULD minimize personal and commercial data, avoid publishing raw order references, and disclose the privacy consequences of public recipient-address assignment.

A hash of a predictable order reference MUST NOT be described as anonymization. Future privacy extensions require a separate threat model, protocol profile, and interoperable proof mechanism.

---

## 16. Accepted Registry Governance Threat Model — ADR-0004

**Status:** Accepted and normative for the v0.1 initial Registry profile.

The initial Registry governance profile is a security boundary, not an implementation detail. The threat model MUST distinguish:

- A malicious or compromised Deployment Authority attempting to deploy unexpected bytecode or constructor configuration.
- A hidden or compromised Administrative Authority attempting to pause, upgrade, rewrite, or release Registry state.
- A malicious Protocol Authority attempting to present off-chain specification changes as if they changed deployed contract behavior.
- A compromised Merchant Registry Authority attempting unauthorized claims or invalidations within its own Merchant ID.
- A Registry vulnerability that cannot be patched because the deployment is immutable.
- A Registry outage or chain-level failure that tempts clients to switch Namespace without preserving uniqueness.

Under the accepted ADR-0004 profile, the global admin/upgrade/pause threat is reduced by removing those roles, but deploy-time integrity and immutable-code vulnerability risks remain. The deployment process SHOULD publish verified source, compiler settings, constructor arguments, runtime bytecode hash, deployment transaction, and Namespace descriptor.

If a critical defect is discovered, incident responders SHOULD publish a clear stop-use advisory and affected Namespace descriptor. Clients MUST NOT silently redirect active Payment Intents or Receipts to another Registry. A replacement deployment has a new uniqueness scope and requires new Payment Intents or an explicitly reviewed migration protocol.

No claim of decentralization, immutability, or security certification is justified solely by the absence of an administrator.
