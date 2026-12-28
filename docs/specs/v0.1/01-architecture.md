# CloudChainPay Protocol

# System Architecture Specification

**Document ID:** CCP-SPEC-001
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Architecture
**Date:** December 2026

---

## 1. Purpose and Scope

### 1.1 Purpose

This document defines the system architecture, component responsibilities, trust boundaries, and interaction model of CloudChainPay Protocol v0.1.

It establishes the architectural foundation for subsequent technical specifications and implementations.

### 1.2 Scope

CloudChainPay is an open, non-custodial payment verification protocol.

Its primary objective is to establish a standardized method for independently verifying the relationship between a commercial payment obligation and an actual on-chain asset transfer.

The protocol focuses on payment evidence rather than payment processing.

### 1.3 Non-Goals

CloudChainPay does not aim to:

- Custody or transfer funds on behalf of users.
- Replace wallets, blockchain networks, or payment gateways.
- Issue a native cryptocurrency or protocol token.
- Operate its own blockchain.
- Guarantee the commercial legitimacy of merchant orders.
- Determine tax treatment, customer KYC/AML status, legal identity, or regulatory compliance.
- Arbitrate commercial disputes or decide refund liability.
- Hold, escrow, recover, or custody payer or merchant funds.
- Guarantee the availability of every historical blockchain data source.

---

## 2. Architectural Principles

The architecture follows these principles:

**2.1 Open Protocol**

The protocol specifications must be publicly documented and independently implementable.

**2.2 Non-Custodial Design**

CloudChainPay must not require merchants to surrender control of their private keys or payment funds.

**2.3 Independent Verification**

A verifier must be able to validate payment evidence without trusting the official CloudChainPay service.

**2.4 Deterministic Payment Binding**

The relationship between a Payment ID and an on-chain transfer must be established through explicitly defined rules rather than assumptions based solely on amount or timing.

**2.5 Replaceable Registry Infrastructure**

The protocol must support independently operated Registry implementations.

**2.6 Portable Evidence**

Payment evidence must be exportable and verifiable outside the original service environment.

**2.7 Cryptographic Agility**

Cryptographic algorithms must be versioned and replaceable without redefining the entire protocol.

---

## 3. System Architecture

CloudChainPay consists of six logical layers.

### 3.1 Merchant Identity Layer

Responsibilities:

- Identify merchants.
- Publish merchant identity information.
- Establish signing-key references.
- Define key rotation and revocation mechanisms.
- Associate merchant identity with Registry authorization.

Initial identity mechanism:

- Merchant-controlled domain.
- `/.well-known/cloudchainpay.json`.
- Ed25519 signing key.
- Separately controlled Registry Authority.

Domain ownership alone must not be treated as permanent or universal proof of merchant identity.

### 3.2 Payment Commitment Layer

Responsibilities:

- Define commercial payment obligations.
- Generate Payment IDs.
- Construct Payment Intents.
- Sign payment commitments.
- Specify chain, asset, recipient, amount, and expiration conditions.

A Payment Intent represents a merchant-signed payment request.

It does not prove that a payment has occurred.

### 3.3 Payment Binding Layer

Responsibilities:

- Associate a Payment ID with an eligible on-chain transfer.
- Define supported binding modes.
- Prevent ambiguous payment attribution.
- Identify the exact transfer event.

The initial v0.1 binding mode is Address Binding.

A transaction hash alone is insufficient to identify a specific transfer when a transaction contains multiple transfer events.

### 3.4 Registry Layer

Responsibilities:

- Register payment commitments before payment.
- Maintain Payment ID registration records.
- Enforce uniqueness within a Registry instance.
- Record settlement claims.
- Preserve historical claim records.
- Support independently operated Registry instances.

The selected initial Registry Host is Ethereum Mainnet. The Registry Host is separate from each payment chain; the Solidity Registry implementation remains an unaudited draft.

The Registry does not custody funds and does not directly verify external TRC-20 transfer events.

### 3.5 Independent Verification Layer

Responsibilities:

- Validate merchant identity and signatures.
- Verify the Payment Intent.
- Retrieve and inspect blockchain transaction evidence.
- Verify the actual token transfer event.
- Evaluate Payment Binding rules.
- Inspect Registry records.
- Evaluate blockchain finality.
- Produce a structured verification result.

The verifier must not treat a Registry settlement declaration as proof of the underlying transfer.

### 3.6 Evidence Layer

Responsibilities:

- Generate Payment Receipts.
- Preserve relevant verification evidence.
- Reference the protocol version and verification rules.
- Support independent re-verification.
- Maintain evidence integrity through cryptographic hashes.

A Payment Receipt is an evidence package, not merely a payment status notification.

---

## 4. High-Level Architecture

```text
                  MERCHANT
                     |
                     v
              Merchant Identity
                     |
                     v
              Payment Intent
              + Merchant Signature
                     |
                     v
              Claim Registry
              (Pre-registration)
                     |
                     v
                CUSTOMER
                     |
                     v
              On-chain Payment
                     |
                     v
          Selected Payment Chain
                     |
                     v
             Blockchain Evidence
                     |
                     v
             Independent Verifier
                /          \
               v            v
         Registry Data   Chain Evidence
               \            /
                \          /
                     v
              Verification Result
                     |
                     v
               Payment Receipt
                     |
                     v
          Merchant / Customer / Third Party
```

This diagram describes the logical interaction model. It does not imply that every component is operated by the same organization.

---

## 5. Payment Lifecycle

The initial payment lifecycle consists of the following steps.

### Step 1: Merchant Registration

The merchant establishes its identity and registers the required authorization information.

### Step 2: Payment Intent Creation

The merchant creates a Payment Intent containing:

- Merchant identity
- Payment ID
- Blockchain reference
- Asset identifier
- Recipient address
- Exact payment amount
- Expiration conditions
- Unique nonce
- Registry reference

The merchant signs the Payment Intent.

### Step 3: Payment Registration

The merchant submits the signed commitment or its protocol-defined hash to the designated Registry.

The Registry records the payment registration.

The registration must reach the required blockchain finality threshold before the payment instructions are treated as active.

### Step 4: Customer Payment

The customer transfers the specified asset to the registered recipient address.

CloudChainPay does not receive or custody the funds.

### Step 5: Settlement Claim

The authorized merchant submits a settlement claim referencing the exact on-chain transfer locator.

The Registry records the claim according to its state-transition rules.

This claim is a merchant-authorized declaration, not independent proof of the transfer.

### Step 6: Independent Verification

A verifier independently checks:

- Merchant identity and signature.
- Payment Intent integrity.
- Blockchain transaction success.
- Token contract identity.
- Transfer event.
- Recipient and amount.
- Payment Binding.
- Registry claim status.
- Blockchain finality.

### Step 7: Receipt Generation

The verifier produces or validates a Payment Receipt containing the relevant evidence references and verification result.

---

## 6. Registry Architecture

### 6.1 Initial Deployment

The initial Registry Host target is Ethereum Mainnet. The Registry deployment remains subject to identity-bootstrap, contract review, and release gates.

Each Payment Intent must explicitly identify its Registry instance.

### 6.2 Registry Independence

The protocol must not assume that the official Registry is the only valid Registry.

Independent operators may implement and deploy compatible Registry instances.

### 6.3 Registry Namespace

Each Registry instance maintains its own registration and claim state.

The protocol must not claim automatic global uniqueness across independent Registry instances.

### 6.4 Uniqueness Constraints

Within a Registry instance, the initial design requires:

- One Payment ID maps to one registered recipient and asset combination.
- A registered recipient and asset combination cannot be silently reassigned to another Payment ID.
- A Payment ID can have at most one valid settlement claim in v0.1.
- Historical claim records must remain auditable.

The exact uniqueness keys and state-transition rules will be defined in the Registry specification.

### 6.5 Registry Limitations

A Registry record does not independently establish the truth of an external blockchain transfer.

The Independent Verifier must inspect the underlying blockchain evidence.

---

## 7. Trust Model

CloudChainPay separates trust into several domains.

| Component | Trust Assumption |
|---|---|
| Merchant Identity | Domain control and documented key history |
| Merchant Signature | Cryptographic signature validity and key authorization |
| Blockchain | Network consensus and finality assumptions |
| Registry | Contract correctness and blockchain execution |
| RPC Provider | Accuracy and availability of returned data |
| Independent Verifier | Correct implementation of protocol rules |
| Payment Receipt | Integrity and availability of included evidence |

No single component should be treated as universally trustworthy.

### 7.1 Official Service Independence

The official CloudChainPay service may provide:

- Hosted verification APIs.
- Monitoring.
- Indexing.
- Dashboards.
- Commercial support.
- Service-level agreements.

However, these services must not become mandatory for independent protocol verification.

---

## 8. Verification Results

The protocol defines the following standard verification states:

| Status | Meaning |
|---|---|
| VERIFIED | All required verification conditions are satisfied |
| PENDING | Verification is awaiting required evidence or finality |
| INDETERMINATE | Available evidence is insufficient for a reliable conclusion |
| AMBIGUOUS | Multiple candidate transfers or bindings exist |
| CONFLICT | Evidence sources or records contradict each other |
| REJECTED | A defined verification requirement has failed |

A VERIFIED result is contextual.

It must reference the protocol version, verification rules, finality profile, and evidence level used at the time of verification.

A previous verification result must not be silently rewritten when later evidence changes.

---

## 9. Security Boundaries

The architecture must address at least the following threats:

- Merchant signing-key compromise.
- Registry Authority compromise.
- Duplicate payment claims.
- Payment replay.
- Incorrect recipient or asset.
- Malicious or misleading merchant declarations.
- RPC manipulation or unavailability.
- Blockchain reorganizations.
- Registry contract vulnerabilities.
- Historical evidence loss.
- Cryptographic algorithm deprecation.

Detailed threat models and mitigation requirements will be specified in the Security Specification.

---

## 10. Initial Technology Baseline

The proposed v0.1 baseline is:

| Category | Proposed Technology |
|---|---|
| Payment networks | TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet candidates |
| Assets | Chain-specific Asset Profile candidates; none frozen for production |
| Registry Contract | Solidity on Ethereum Mainnet (draft implementation) |
| Merchant Signature | Ed25519 |
| Hash | SHA-256 |
| JSON Canonicalization | RFC 8785 JCS |
| Payment Binding | Address Binding |
| Registry Model | Pre-Registered Claim Registry |
| Verification | Independent Verifier |
| Evidence | Portable Payment Receipt |

The compatibility of these components, especially cryptographic verification within the Registry environment, must be validated during implementation.

---

## 11. Version Evolution

The protocol is designed for incremental development.

**v0.1 — Initial Protocol**

- Ethereum Mainnet Registry Host, separate from payment networks.
- TRON, Ethereum, and BNB Smart Chain account-model payment profiles as candidates pending freeze gates.
- Exact chain-scoped Asset Profiles; no ticker-only identity.
- Address Binding.
- Immutable, non-proxy Claim Registry draft under the accepted ADR-0004 governance profile.
- Independent Verification and portable Payment Receipt; full production verifier remains incomplete.

**v0.2 — Interoperability**

- Standard Registry Interface.
- Independent Registry implementations.
- Expanded merchant identity mechanisms.
- Improved verification evidence formats.

**v0.3 — Multi-Registry and Multi-Chain**

- Multiple Registry instances.
- Additional blockchain adapters.
- Expanded binding mechanisms.
- Cross-Registry coordination research.

**Future Development**

- Payment Evidence Transparency Log.
- Advanced cryptographic agility.
- Post-quantum signature migration.
- Decentralized governance mechanisms.

These milestones are proposed development targets, not committed delivery dates.

---

## 11.1 Specification Set

The v0.1 protocol specification set consists of the following documents:

| Specification ID | Document |
|---|---|
| CCP-SPEC-001 | System Architecture |
| CCP-SPEC-002 | Merchant-Controlled Registry Authority |
| CCP-SPEC-003 | Merchant Identity Binding |
| CCP-SPEC-004 | Payment Intent |
| CCP-SPEC-005 | Payment Binding |
| CCP-SPEC-006 | Claim Registry |
| CCP-SPEC-007 | Independent Verifier |
| CCP-SPEC-008 | Payment Receipt |
| CCP-SPEC-009 | Chain Profiles |
| CCP-SPEC-010 | Evidence Sources and Reliability |
| CCP-SPEC-011 | Security Considerations and Threat Model |
| CCP-SPEC-012 | Protocol Conformance and Test Vectors |
| CCP-SPEC-013 | Versioned Asset Profiles |

The specification set is a coordinated Draft. The presence of all documents does not mean that every schema, profile, test vector, implementation, or security assessment is complete.

Where a document defines a component-specific rule, that document governs the exact behavior of the component. The Security Considerations specification provides cross-component security interpretation. The Protocol Conformance specification organizes testing and does not create new component behavior.

## 12. Implementation Status

This document defines a proposed architecture.

It does not certify that any component has been implemented, deployed, tested, or audited.

Each component must receive its own implementation and security status.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 15. Normative Reconciliation Addendum — Multi-Chain Architecture and Registry Host

**Status:** Draft normative clarification. This section supersedes earlier TRON-only Registry-host language where inconsistent.

### 15.1 Registry Host and Payment Chains

Ethereum Mainnet is the selected target network for the initial Claim Registry deployment. This is a target-network decision only; it does not imply that a Registry contract has been deployed or establish its address, deployer, administrator, upgrade authority, pause authority, or recovery mechanism.

The Registry Host Chain is independent of the Payment Chain. A Payment Intent MUST identify its payment network and exact asset in each `payment_options[]` entry. A supported payment option MAY use TRON Mainnet, Ethereum Mainnet, or BNB Smart Chain Mainnet once its versioned Chain, Asset, Binding, and Finality Profiles have been reviewed and frozen.

### 15.2 Single Initial Namespace

The initial deployment model targets one Registry Namespace, identified by the specific Registry deployment instance and protocol/schema version on Ethereum Mainnet. Uniqueness guarantees apply only within that Namespace. The protocol makes no cross-Registry global uniqueness claim.

If the initial Registry becomes unavailable, a client MUST NOT silently switch to another Registry and claim that the original Namespace's uniqueness guarantees continue.

### 15.3 Payment Options

A Payment Intent MAY contain multiple alternative payment options under one Payment ID. Options are alternatives, not additive installments. The Registry MUST permit at most one successful claim for the Payment ID across all options. If more than one option is paid, the second payment is a duplicate-payment/conflict case; the protocol does not merge, net, or automatically refund it.

### 15.4 Component Boundaries

The Registry records merchant-authorized registration and claim declarations. It does not validate arbitrary external-chain transfers. The Independent Verifier independently obtains and evaluates the external transaction, specific transfer event, exact asset, recipient, amount, and chain finality.

### 15.5 Initial Profile Boundary

The initial payment-network candidates are TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet. Candidate status is not production support. v0.1 defines account-model profiles only; UTXO support is reserved for a future profile. Exact network anchors, asset contract addresses, decimals, and finality parameters remain open until independently verified and frozen.

---

## 16. Accepted Governance Profile — ADR-0004

**Status:** Accepted and normative for the v0.1 initial Registry profile. ADR-0004 specifies an immutable, non-proxy initial Ethereum Mainnet Registry with no global admin, no upgrade authority, no pause authority, and no recovery administrator. The Deployment Authority is deploy-only; Protocol Authority remains off-chain; Merchant Registry Authority is scoped per Merchant ID.

A critical Registry defect requires clients to stop using the affected Namespace and, if necessary, deploy a new Registry under a new Namespace. No uniqueness guarantees transfer automatically. This profile MUST NOT be described as decentralized solely because the contract is immutable.

The accepted profile has no upgrade, pause, or recovery authority. The Registry contract MUST NOT be deployed with an assumed default administrator arrangement. Deployment-specific bytecode and Namespace verification remain mandatory before production use.


## 17. Normative Precedence and Reconciled v0.1 Baseline

This section is a normative editorial reconciliation. It resolves stale introductory and illustrative statements in earlier sections of this document. It does not silently change the accepted governance decision or claim that external release gates have passed.

1. **Registry Host:** Ethereum Mainnet is the selected Registry Host. Any earlier statement that the initial Registry is hosted on TRON, including Sections 3.4, 6.1, 6.5, 10, or the original v0.1 milestone summary, is superseded. Payment chains and the Registry Host are separate roles.
2. **Payment networks:** TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet are candidate payment networks. A candidate is not a frozen or production-supported profile. A payment option is eligible for production only when its exact Chain, Asset, Binding, and Finality Profiles pass the release gates.
3. **Assets:** Asset identity is chain-scoped and exact. A ticker or display symbol is never sufficient. The current Asset Profile artifacts are candidates; no candidate is promoted to production support by this architecture document.
4. **Registry governance:** ADR-0004 is accepted. The initial Registry profile is immutable and non-proxy, has no global administrator, upgrade, pause, or recovery authority, and uses merchant-scoped authority. A new Registry deployment creates a new Namespace and does not inherit uniqueness from the old Namespace.
5. **Registry semantics:** The Registry records merchant-authorized declarations and enforces uniqueness only within its Namespace. It does not verify external payment-chain transfers, token events, or finality. A Registry SETTLED state is not an Independent Verifier VERIFIED result.
6. **Verification status:** The repository contains reference helpers, offline decoders, and an offline preflight. These do not constitute a complete live Independent Verifier. No implementation may claim end-to-end VERIFIED capability until every mandatory predicate is independently evaluated.
7. **Conformance and implementation status:** Deterministic CI tests establish only the behavior exercised by those tests. They do not prove live RPC correctness, finality, source independence, identity bootstrap security, deployed-contract behavior, or production security.

Where this section conflicts with earlier text, this section controls for the third-revision branch. Component-specific specifications and accepted ADRs control their respective detailed rules.

---

**Document governance addendum:** Section 17 is normative for the third-revision branch. Earlier TRON-only Registry-host and single-chain v0.1 descriptions are historical text and MUST NOT be used as the current deployment or support statement.
