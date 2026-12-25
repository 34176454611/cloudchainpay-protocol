# CloudChainPay Protocol

**Open Payment Verification Protocol**

An open standard for verifiable, portable, and long-term payment evidence.

## 1. Overview

CloudChainPay is an open, non-custodial payment verification protocol designed to enable independent verification of on-chain payments without relying on a single payment service provider.

The protocol defines a standardized evidence chain connecting:

- Merchant-signed Payment Intents
- On-chain asset transfers
- Deterministic Payment Binding
- Claim Registry records
- Portable Payment Receipts
- Independent Payment Verification

CloudChainPay does not custody payment funds, require merchants to disclose private keys, issue a native token, operate its own blockchain, or replace existing payment gateways.

## 2. Design Principles

1. **Open Verification** — Payment evidence should be independently verifiable.
2. **Non-Custodial Architecture** — The protocol does not take custody or control of payment funds.
3. **No Mandatory Centralized Verification** — Independent verification must not depend exclusively on a proprietary service.
4. **Evidence Portability** — Payment evidence should be exportable and independently examinable.
5. **Registry Transparency** — Registry claims and their historical changes should remain verifiable.
6. **Cryptographic Agility** — The protocol should support future cryptographic algorithm migration.
7. **Explicit Trust Boundaries** — Merchant declarations, Registry records, and blockchain evidence must remain distinguishable.

Non-custodial architecture does not, by itself, imply complete decentralization or eliminate all infrastructure trust assumptions.

## 3. Initial Technical Scope — v0.1

The proposed v0.1 specification focuses on the following configuration:

| Component | Proposed Configuration |
|---|---|
| Blockchain Network | TRON Mainnet |
| Payment Asset | USDT (TRC-20) |
| Payment Binding | Address Binding |
| Claim Registry | One public Registry deployment |
| Merchant Signature | Ed25519 |
| Hash Function | SHA-256 |
| JSON Canonicalization | RFC 8785 (JCS) |
| Verification | Independent Verifier |
| Evidence Format | Portable Payment Receipt |

These items describe the proposed protocol scope. They do not imply that the corresponding components have been implemented, deployed, or audited.

Multi-Registry and multi-chain support are potential future extensions and are not guaranteed by the v0.1 specification.

## 4. Core Architecture

The protocol specification defines the following components:

- Merchant Authority
- Merchant Identity Binding
- Payment Intent
- Payment Binding
- Claim Registry
- Independent Verifier
- Payment Receipt
- Chain Profiles
- Evidence Sources
- Security Considerations
- Conformance Requirements and Test Vectors

The evidence model separates merchant-authorized payment commitments, blockchain transfer evidence, Registry claims, and independent verification results.

A Registry claim is a record of a merchant declaration. It is not, by itself, proof that an external blockchain transfer occurred.

The Independent Verifier is responsible for evaluating the supplied evidence against the applicable protocol rules and verification policy.

## 5. Repository Structure

Current repository contents:

```text
cloudchainpay-protocol/
├── README.md
├── .gitignore
├── .markdownlint-cli2.jsonc
└── docs/
    └── specs/
        └── v0.1/
            ├── 01-architecture.md
            ├── 02-merchant-authority.md
            ├── 03-merchant-identity-binding.md
            ├── 04-payment-intent.md
            ├── 05-payment-binding.md
            ├── 06-claim-registry.md
            ├── 07-independent-verifier.md
            ├── 08-payment-receipt.md
            ├── 09-chain-profiles.md
            ├── 10-evidence-sources.md
            ├── 11-security-considerations.md
            └── 12-conformance-and-test-vectors.md
```

Potential future implementation structure:

```text
cloudchainpay-protocol/
├── contracts/
├── packages/
│   ├── protocol/
│   ├── verifier/
│   └── sdk/
└── tests/
```

The future implementation directories are planned and are not part of the current specification-only repository state.

## 6. Development Status

**Current Status: Protocol Design / Specification Draft**

The repository currently contains the v0.1 protocol specification documents.

The protocol has not yet been fully implemented, deployed, independently security-audited, or released for production use.

Project capabilities must be distinguished by their actual status:

- Proposed
- Specified
- Implemented
- Tested
- Audited
- Production Ready

A specification requirement must not be interpreted as evidence of an implemented or operational capability.

## 7. Security Principles

The protocol design follows these principles:

- Never require merchants to disclose private keys.
- Never custody or control payment funds.
- Never treat a merchant settlement declaration as proof of an on-chain transfer.
- Never rely on a single centralized API as the sole source of payment truth.
- Never silently overwrite or erase historical claim records.
- Never infer global uniqueness across independent Registries without a defined coordination mechanism.
- Preserve sufficient evidence to support independent historical verification.
- Explicitly document verification limitations, evidence provenance, and trust assumptions.

The protocol does not eliminate blockchain infrastructure risks, compromised merchant authorities, dishonest declarations, or limitations in external evidence sources.

## 8. Open Source and Licensing

The project license has not yet been finalized.

A license will be selected before the first public software release.

The protocol specifications are intended to be openly documented so that independent developers can review and implement the protocol.

## 9. Project Vision

CloudChainPay does not aim to create another payment collection service.

It aims to establish an open standard for proving and independently verifying payments.

**Your payment is more than a transaction. It is verifiable evidence.**
