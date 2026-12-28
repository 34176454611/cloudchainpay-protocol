# CloudChainPay Protocol

**Open Payment Verification Protocol**

An open, non-custodial protocol design for portable and independently verifiable on-chain payment evidence.

## 1. Overview

CloudChainPay specifies an evidence chain connecting:

1. A merchant-authorized Payment Intent;
2. A payment transfer on a supported blockchain;
3. A deterministic Payment Binding;
4. A Registry claim;
5. A portable Payment Receipt; and
6. Independent verification against the applicable protocol and chain profiles.

The Registry records merchant-authorized claims. It does not prove that an external-chain transfer occurred. An Independent Verifier must independently inspect the relevant payment-chain evidence.

CloudChainPay does not custody funds, request private keys, issue a native token, operate a blockchain, provide a bridge or exchange, or replace payment gateways.

## 2. Design Principles

- **Independent verification:** verification should not depend exclusively on one proprietary service.
- **Non-custodial operation:** the protocol does not take custody or control of payment funds.
- **Evidence portability:** evidence should be exportable and independently examinable.
- **Explicit trust boundaries:** merchant declarations, Registry records, evidence-source observations, and verifier conclusions remain distinct.
- **Scoped uniqueness:** uniqueness is guaranteed only within a specifically identified Registry Namespace.
- **Bounded conclusions:** a verification result is tied to its protocol version, evidence, source quality, and applicable Finality Profile.

Non-custodial architecture does not, by itself, imply complete decentralization or eliminate infrastructure trust assumptions.

## 3. Initial Architecture — v0.1

| Component | Initial design |
|---|---|
| Registry host network | Ethereum Mainnet (selected target network) |
| Payment networks | TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet are initial candidates; exact profiles remain subject to validation |
| Payment model | Account-based profiles in v0.1 |
| Binding | Address Binding |
| Merchant Intent signature | Ed25519 (profile details must be frozen) |
| Hash function | SHA-256 |
| JSON canonicalization | RFC 8785 JCS (profile restrictions must be frozen) |
| Registry uniqueness | One initial Registry Namespace; no cross-Registry global uniqueness |
| Verification | Independent Verifier |
| Evidence format | Portable Payment Receipt |

The Registry host chain is independent of the payment chain. The Ethereum-hosted Registry does not verify transfers on TRON, Ethereum, BNB Smart Chain, or any other payment network. Verifiers must evaluate payment-chain evidence independently.

The listed payment networks are not a claim that every network, token, or finality parameter has been frozen, implemented, audited, or deployed. Asset identifiers must be chain-specific; a ticker alone is insufficient. UTXO support is reserved for a future profile and is not v0.1 support.

## 4. Core Architecture

The protocol specifications cover:

- Architecture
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
- Conformance and Test Vectors

A Payment ID identifies a commercial payment obligation, not a blockchain transaction. Alternative payment options are alternatives, not additive installments. A Payment ID may have at most one successful settlement claim within its Registry Namespace.

## 5. Repository Structure

```text
cloudchainpay-protocol/
├── README.md
├── docs/
│   ├── adr/
│   └── specs/v0.1/
├── schemas/
├── reference/
└── tests/
```

The repository may contain draft schemas, reference code, and tests. Their presence does not imply production readiness or complete protocol conformance.

## 6. Development Status

**Status: Protocol Design / Specification Draft**

The project is not production-ready. No statement in this repository should be interpreted as proof of a production deployment, independent security audit, or complete implementation.

Implementation readiness requires, at minimum:

- Frozen byte-exact encoding, canonicalization, hashing, and signature profiles;
- Normative Chain Profiles and versioned Finality Profiles;
- A specified Registry contract interface and deployment/governance parameters;
- Validated schemas and cross-language test vectors;
- A complete conformance suite; and
- Independent security review.

See [Revision Notes](REVISION_NOTES.md) for the current reconstruction and open decisions, and [License Status](LICENSE-STATUS.md) for licensing status.

## 7. Security and Non-Goals

The protocol does not establish order legality, tax compliance, customer identity/KYC, dispute adjudication, merchant solvency, or entitlement to a refund. It does not eliminate compromised merchant keys, dishonest declarations, blockchain reorganizations, RPC failures, or evidence-source collusion.

A Registry claim is not proof of an external transfer. RPC responses are observations, not automatically cryptographic proofs. Verification conclusions are bounded by the evidence and trust assumptions recorded in the Receipt.

## 8. Licensing

The project license has not yet been selected. No open-source license is implied until a license file is adopted.

## 9. Project Vision

CloudChainPay aims to define an open standard for proving and independently verifying payments.

**Your payment is more than a transaction. It is verifiable evidence.**

## Current engineering status

This repository is a protocol-design and reference-engineering project, not a production payment service. Candidate Chain and Asset Profiles remain unfrozen; the Independent Verifier and Registry contract are not production-ready or audited. See [v0.1 Completion and Release Gates](docs/RELEASE-GATES.md) for the current blockers and release criteria.
