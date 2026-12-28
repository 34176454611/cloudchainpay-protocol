# ADR-0002: Multi-Chain Payment Architecture

- **Status:** Accepted
- **Decision date:** 2026-12-28
- **Scope:** CloudChainPay Protocol v0.1
- **Related specifications:** 01, 04, 05, 06, 07, 09, 10, 12

## Context

CloudChainPay must support payments observed on more than one blockchain from its initial architecture, without implying that it operates a bridge, exchange, custodian, or universal chain indexer.

## Decision

1. The protocol uses a chain-neutral payment evidence model with explicit, versioned Chain Profiles.
2. The Registry host chain is independent of the payment chain. A payment may be observed on a supported payment chain while its claim is recorded in the designated Registry Namespace.
3. The Registry records claims and enforces Namespace-scoped uniqueness. It does not validate external-chain transactions or finality.
4. An Independent Verifier MUST obtain and evaluate payment-chain evidence according to the applicable Chain Profile and Finality Profile.
5. The initial payment-network candidates are TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet. This is a candidate set, not a declaration that all corresponding profiles or assets are frozen, implemented, or production-supported.
6. Each supported asset MUST be identified by a structured AssetRef that includes the chain identity, asset standard, and chain-specific asset identifier. A ticker such as USDT or USDC is not a sufficient asset identifier. Decimals and validation rules are profile-defined.
7. v0.1 formally specifies account-based transfer profiles. UTXO support is reserved for a future profile and MUST NOT be represented as implemented v0.1 support.
8. Multiple entries in payment_options are alternatives for satisfying one commercial payment obligation. They are not additive. A Payment ID may have at most one successful settlement claim across all its alternatives.
9. If transfers are made through more than one alternative, the protocol MUST NOT silently combine them into one successful settlement or imply an automatic refund. The additional transfer is handled as a duplicate-payment or exception case outside the ordinary single-claim success path.
10. Multi-chain aggregation does not imply cross-chain bridging, asset conversion, custody, or automatic settlement between chains.

## Consequences

- Payment ID identifies the commercial payment obligation, not a blockchain transaction.
- Transfer Locator identifies a chain-specific transfer event/output and MUST be interpreted under its Chain Profile.
- Chain identifiers, asset identifiers, recipient formats, event locators, and finality rules are profile-specific.
- Exact network anchors, token identifiers, decimals, and finality parameters MUST be verified and frozen before a profile is marked normative.
