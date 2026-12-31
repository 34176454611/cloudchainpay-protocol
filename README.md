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
| Registry host network | Ethereum Mainnet (`eip155:1`), selected target network; no deployment |
| Payment networks | TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet are candidates; profiles are not frozen |
| Payment model | Account-based profiles in v0.1 |
| Binding | Address Binding |
| Merchant Intent signature | Ed25519 |
| Hash function | SHA-256 |
| JSON canonicalization | RFC 8785 JCS with protocol restrictions |
| Registry uniqueness | Scoped to one exact Registry Namespace |
| Verification | Independent Verifier; complete live verifier is not implemented |
| Evidence format | Portable Payment Receipt |

The Registry host chain is independent of the payment chain. The Ethereum-hosted Registry does not verify transfers on TRON, Ethereum, BNB Smart Chain, or any other payment network. Verifiers must evaluate payment-chain evidence independently.

The listed payment networks are not a claim that every network, token, or finality parameter has been frozen, implemented, audited, or deployed. Asset identifiers must be chain-specific; a ticker alone is insufficient. UTXO support is reserved for a future profile and is not v0.1 support.

## 4. Core Architecture

The protocol specifications cover architecture and merchant authority, merchant identity binding, Payment Intent and cryptographic commitments, payment binding and Transfer Locator, Claim Registry state machine, Independent Verifier requirements, Payment Receipt and evidence manifest, Chain and Asset Profiles, evidence source assurance and independence, and security/conformance/test vectors.

A Payment ID identifies a commercial payment obligation, not a blockchain transaction. Alternative payment options are alternatives, not additive installments. A Payment ID may have at most one successful settlement claim within its Registry Namespace.

## 5. Repository Structure

```text
cloudchainpay-protocol/
├── contracts/             Solidity Registry interface and draft implementation
├── docs/                  Specifications, ADRs, guides, and release gates
├── interop/javascript/    Independent JavaScript known-answer implementations
├── interop/go/            Third-language Go cryptographic known-answer tests
├── profiles/candidates/  Unfrozen Chain and Asset Profile candidates
├── reference/             Python reference and offline validation helpers
├── schemas/               JSON Schemas
├── test/                  Foundry EVM contract tests
├── tests/                 Python tests and deterministic vectors
└── foundry.toml            Reproducible Solidity compiler configuration
```

The repository includes deterministic reference implementations, draft schemas, candidate profiles, and contract tests. Their presence does not imply complete protocol conformance or production readiness.

## 6. Development Status

**Status: Protocol specification and reference engineering; not a production release.**

Completed work includes core cryptographic vectors, signed versioned AssetRef and Chain Profile references, Receipt integrity helpers, offline EVM/TRON event decoders, an in-memory Registry state model, a strict offline EVM Registry event decoder, bounded EVM/TRON RPC evidence acquisition adapters, a first-pass immutable Solidity Registry implementation with Foundry tests, and Python/JavaScript/Go interoperability checks.

Material release blockers remain:

- Chain and Asset Profiles are candidates, not frozen production profiles.
- The complete Independent Verifier must integrate live identity, Registry, chain, finality, and source-provenance evidence.
- Merchant ID first-registration squatting remains an unresolved Registry deployment blocker.
- The Registry implementation has not received independent security audit, formal verification, or comprehensive invariant review.
- The repository license has not been selected.
- No testnet or mainnet deployment is authorized or claimed.

See [v0.1 Completion and Release Gates](docs/RELEASE-GATES.md), [Revision Notes](REVISION_NOTES.md), [License Status](LICENSE-STATUS.md), [Security Policy](SECURITY.md), [Static Security Analysis](docs/SECURITY-ANALYSIS.md), and [Build Reproducibility](docs/BUILD-REPRODUCIBILITY.md).

## 7. Security and Non-Goals

The protocol does not establish order legality, tax compliance, customer identity/KYC, dispute adjudication, merchant solvency, or entitlement to a refund. It does not eliminate compromised merchant keys, dishonest declarations, blockchain reorganizations, RPC failures, or evidence-source collusion.

A Registry claim is not proof of an external transfer. RPC responses are observations, not automatically cryptographic proofs. Verification conclusions are bounded by the evidence and trust assumptions recorded in the Receipt.

## 8. Licensing

The project license has not yet been selected. No open-source license is implied until a license file is adopted.

## 9. Project Vision

CloudChainPay aims to define an open standard for proving and independently verifying payments.

**Your payment is more than a transaction. It is verifiable evidence.**

## Project-wide requirements

The canonical cross-repository requirements are maintained in the [CloudChainPay Master Project Specification](https://github.com/34176454611/cloudchainpay/blob/main/docs/MASTER_PROJECT_SPEC.md). This repository owns protocol specifications, schemas, cryptographic commitments, Registry design, interoperability vectors, and independent-verification requirements. Preserve explicit trust boundaries: Registry claims are not proof of external-chain transfers, and protocol design or reference code must not be described as a deployed or production-ready system without release evidence.

Related repositories: [Website](https://github.com/34176454611/cloudchainpay) · [Core API](https://github.com/34176454611/cloudchainpay-api) · [Merchant Portal](https://github.com/34176454611/cloudchainpay-merchant).
