# CCP-SPEC-013: Asset Profiles Specification

**Project:** CloudChainPay
**Document ID:** CCP-SPEC-013
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Date:** December 2026

---

# 1. Purpose and Scope

## 1.1 Purpose

This specification defines versioned Asset Profiles. An Asset Profile identifies one exact asset on one exact blockchain network and defines how an Independent Verifier interprets its amount and transfer evidence.

An Asset Profile is separate from a Chain Profile. A Chain Profile describes the network; an Asset Profile describes the asset and its transfer semantics on that network.

## 1.2 Non-Goals

An Asset Profile does not:

- Establish that an issuer is solvent or that a token is redeemable.

- Guarantee a token's market value or economic equivalence to another token.

- Guarantee that a token contract is safe, immutable, or free of privileged controls.

- Authorize a token merely because it uses a familiar ticker or standard.

- Replace independent chain verification, finality assessment, or merchant due diligence.

- Establish cross-chain fungibility or authorize bridging, swapping, or settlement across networks.

## 1.3 Initial Candidate Scope

The repository contains non-production candidate Asset Profiles for:

- Tether USD₮ on Ethereum Mainnet.

- Tether USD₮ on TRON Mainnet.

- Circle native USDC on Ethereum Mainnet.

These candidates are not frozen and do not establish production support. No BNB Smart Chain USD₮ or USDC candidate is included. Tether's current supported-protocol page lists XAU₮, but not USD₮, for BNB Smart Chain; Circle's current CCTP supported-blockchain documentation excludes BNB Smart Chain from its USDC CCTP domains. These issuer sources are evidence for candidate selection only, not proof that no third-party or bridged token with the same ticker exists.

# 2. Core Principles

## 2.1 Exact Asset Identity

A ticker, display name, logo, or decimal count MUST NOT identify an asset.

An AssetRef MUST bind at least:

- Exact Chain Reference.

- Asset Standard.

- Exact Asset Identifier.

For contract assets, Asset Identifier MUST be the canonical contract identifier defined by the relevant Chain Profile. For native assets, the identifier MUST use a Chain Profile-defined reserved native-asset identifier.

The complete AssetRef MUST also bind the Asset Profile version or an immutable profile hash. The protocol MUST NOT silently replace one Asset Profile version with another.

## 2.2 Chain and Asset Separation

A Chain Profile MUST NOT authorize arbitrary contracts on that chain.

An Asset Profile MUST reference exactly one Chain Profile network. The chain_ref in the Asset Profile MUST equal the Chain Reference in the Payment Intent and Transfer Locator.

The same ticker or issuer name on two chains represents two distinct AssetRefs. Cross-chain ticker equality does not establish identical contract identity, custody, redemption, or economic risk.

## 2.3 Profile Lifecycle

An Asset Profile has one of the statuses:

- candidate

- draft

- frozen

- deprecated

Only a frozen Asset Profile that satisfies all protocol promotion gates may be selected by a production policy. A candidate or draft profile MUST NOT be treated as production-supported.

A published profile version is immutable. Corrections or changed contract assumptions require a new version. Historical receipts MUST preserve the exact profile version/hash used.

# 3. Asset Identifier

## 3.1 Contract Assets

For EVM contract assets, the Asset Identifier is the 20-byte contract address represented in the canonical form specified by the EVM Chain Profile. Display checksum casing MUST NOT change the decoded identifier.

For TRON contract assets, the Asset Identifier is the canonical 21-byte address value after Base58Check decoding and validation under the TRON Chain Profile. User-facing Base58Check and hex forms MUST normalize to the same canonical bytes.

The verifier MUST reject:

- A contract address that cannot be decoded or normalized.

- A contract address whose canonical bytes differ from the frozen Asset Identifier.

- A contract address supplied only by a symbol or token-list lookup.

- A bridged or wrapped contract where the Asset Profile identifies an issuer-native asset.

## 3.2 Native Assets

Native assets MUST use a reserved, chain-specific identifier defined by the relevant Chain Profile. A ticker alone MUST NOT serve as the native Asset Identifier.

# 4. Amount Representation

## 4.1 Raw Integer Amount

Payment amounts MUST be represented as unsigned integer quantities in the asset's smallest unit.

Floating-point values MUST NOT be used in Payment Intent, Payment Binding, Registry, or Receipt amount fields.

The human-readable amount is a presentation value only. It MUST be converted to or from raw units using the exact decimals value in the frozen Asset Profile.

## 4.2 Decimals

Decimals MUST be verified against the deployed asset contract or authoritative native-asset specification and independently corroborated before an Asset Profile is frozen.

A verifier MUST NOT infer decimals from:

- Ticker or asset name.

- Another chain's deployment of the same issuer token.

- A third-party token list alone.

- Wallet or explorer display formatting alone.

If decimals are unresolved, the profile MUST remain candidate/draft and MUST NOT be used for production payment amount conversion.

## 4.3 Exact Comparison

The verifier MUST compare raw integer amounts exactly. It MUST NOT use floating-point conversion, display-rounded values, or approximate equality.

# 5. Transfer Interpretation

## 5.1 Required Binding

A token transfer candidate MUST bind all of the following:

1. Exact Chain Reference.

2. Exact Asset Identifier / emitting contract.

3. Expected transfer event signature and ABI layout.

4. Canonical recipient.

5. Exact raw amount.

6. Transaction execution success.

7. Profile-defined event index and Transfer Locator.

8. Required finality and evidence-source policy.

A matching recipient and amount emitted by a different contract MUST NOT satisfy the Payment Binding.

## 5.2 ERC-20 and TRC-20

ERC-20 and TRC-20 are transfer interfaces/standards, not asset identities.

The Asset Profile MUST define event signature, topic or event representation, indexed fields, data layout, address decoding, integer decoding, and event-index relationship to the Chain Profile's canonical event collection.

A verifier MUST validate the raw event evidence. A provider's parsed token-transfer summary is not sufficient by itself.

## 5.3 Event-Based Payment Evidence

For event-based token profiles, the verifier MUST establish that:

- The event was emitted by the exact asset contract.

- The event signature and parameter layout match the profile.

- The recipient decodes to the Payment Binding recipient.

- The amount equals the Payment Intent raw amount.

- The event belongs to the transaction and canonical receipt collection identified by the Transfer Locator.

- The transaction execution succeeded and satisfies the Chain Profile finality policy.

A transaction may contain multiple transfers. If more than one candidate event remains valid and the protocol cannot uniquely identify the intended event, the result MUST be AMBIGUOUS.

## 5.4 Fee-on-Transfer and Net Receipt

A profile MUST explicitly define whether fee-on-transfer behavior is rejected or whether the verifier measures net recipient balance change using a separately specified evidence model.

Unless a profile explicitly defines a deterministic net-received model, fee-on-transfer tokens MUST be rejected. A nominal Transfer event amount MUST NOT be assumed to equal the recipient's net balance increase.

## 5.5 Rebasing and Balance-Dependent Tokens

A profile MUST explicitly address rebasing and other balance-adjustment behavior. Unless a deterministic and independently verifiable payment measurement model is specified, rebasing tokens MUST be rejected.

## 5.6 Mint, Burn, Blacklist, Pause, and Privileged Controls

Mint or burn events, including events involving a zero address, MUST NOT be mistaken for an ordinary merchant payment.

The Asset Profile MUST document known privileged controls, including blacklist, pause, mint, freeze, proxy, implementation upgrade, and administrative roles where applicable. Unknown or changed contract control surfaces require review and may invalidate profile eligibility.

A successful Transfer event does not establish that a token is redeemable, transferable in the future, or free from issuer restrictions.

# 6. Contract and Issuer Change Management

The verifier SHOULD inspect deployed bytecode and relevant contract control state when freezing and periodically reviewing an Asset Profile.

For proxy or upgradeable contracts, the profile MUST define how implementation identity and upgrade events are monitored. A material implementation change MUST trigger a new profile version or an explicit policy-defined suspension of the old version.

An issuer changing its supported network list or publishing a replacement contract MUST NOT silently change the Asset Identifier in an existing profile.

Historical receipts MUST retain the asset contract and profile version actually verified at the time.

# 7. AssetRef Binding

The Payment Intent MUST bind an AssetRef that includes:

- chain_ref

- asset_standard

- asset_identifier

- asset_profile_id

- asset_profile_version or immutable asset_profile_hash

The AssetRef MUST be covered by the merchant's Intent Hash and signature.

The Chain Reference in AssetRef MUST equal the Chain Reference in its associated payment option and Transfer Locator.

A verifier MUST reject profile substitution, ticker-only matching, chain mismatch, or asset identifier mismatch.

# 8. Profile Promotion Gates

A candidate Asset Profile MUST NOT be promoted to frozen until all applicable gates are satisfied:

1. Issuer or authoritative network source confirms the exact asset identifier.

2. Chain Profile identity and address normalization are frozen.

3. On-chain decimals are read and independently corroborated.

4. Event signature, parameter layout, and canonical event index mapping have known-answer vectors.

5. Contract bytecode, proxy/implementation status, and privileged controls are reviewed.

6. Fee-on-transfer, rebasing, mint/burn, blacklist, pause, and other material semantics are explicitly classified.

7. Independent verifier implementations reproduce the same transfer interpretation.

8. Finality and evidence requirements are defined by the referenced Chain Profile.

9. Profile source references, checked date, version, and hash are published.

Passing JSON Schema validation or unit tests alone MUST NOT satisfy these gates.

# 9. Initial Candidate Research Notes

## 9.1 Tether USD₮ — Ethereum

Tether's official supported-protocol page identifies the Ethereum USD₮ contract as `0xdac17f958d2ee523a2206206994597c13d831ec7`. Tether also notes that this contract's transfer function does not return a Boolean value. A verifier MUST NOT assume a Boolean return value is available; payment interpretation remains based on validated execution and event evidence.

## 9.2 Tether USD₮ — TRON

Tether's official supported-protocol page identifies the TRON USD₮ contract using Base58Check address `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`. The candidate Asset Identifier preserves that issuer-published address. The TRON Chain Profile remains a candidate, and canonical log ordering, event mapping, direct on-chain decimals verification, and contract-control review remain open. TRONSCAN explorer/API documentation reports six decimals, but this is metadata evidence only.

## 9.3 Circle Native USDC — Ethereum

Circle identifies native USDC on Ethereum at `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` and distinguishes native USDC from bridged forms. The candidate Asset Identifier is the normalized 20-byte contract address. Etherscan reports six decimals, but direct on-chain verification and contract-control review remain open.

## 9.4 BNB Smart Chain

No BNB Smart Chain USD₮ or USDC candidate is included in this revision. Tether's current supported-protocol page lists XAU₮ for BNB Smart Chain but does not list USD₮ there. Circle's CCTP supported-blockchain documentation excludes BNB Smart Chain from USDC CCTP domains. These facts do not authorize a third-party token with a matching ticker; any future candidate requires exact issuer/contract evidence and independent contract review.

# 10. Security Considerations

A token contract can emit syntactically valid events while exercising privileged controls that materially change asset behavior. Event verification proves only that the observed chain execution produced the specified event under the accepted evidence and finality assumptions.

Asset identity MUST be exact and chain-scoped. A symbol, logo, issuer name, or market-data listing is not a security boundary.

An Asset Profile MUST be treated as a versioned verification policy input, not a guarantee of solvency, redemption, market value, or future transferability.

# 11. Normative References and Research Sources

- Tether, Supported Protocols and Integration Guidelines: <https://tether.to/en/supported-protocols/>

- Circle, USDC on Ethereum: <https://www.circle.com/multi-chain-usdc/ethereum>

- Circle, Supported blockchains and domains: <https://developers.circle.com/crosschain-transfers/supported-blockchains>

- Ethereum ERC-20 standard: <https://eips.ethereum.org/EIPS/eip-20>

- TRON TRC-20 documentation: <https://developers.tron.network/docs/trc20>

These sources support candidate identification and general standard references. They do not replace direct on-chain verification, contract review, or frozen profile test vectors.

## 12. Payment Intent Reference Binding

The Payment Intent's per-option `asset_ref` MUST bind the exact Asset Profile version using `profile_id`, `profile_version`, and `profile_hash`, alongside `standard`, `identifier`, and `decimals`. `profile_hash` is the domain-separated SHA-256 hash of the complete profile artifact after RFC 8785 JCS canonicalization. The option's signed `chain_ref` MUST equal the profile's `chain_ref`. The standard, identifier, and decimals MUST equal the corresponding profile values.

A verifier MUST recompute and compare the signed profile content hash, resolve the exact version, and MUST NOT replace it with a newer profile. Frozen profile artifacts are immutable; any material change requires a new profile version. The Intent Hash and merchant signature cover the complete AssetRef. Candidate profiles remain ineligible for production verification until all Section 8 freeze gates pass.

The JSON Schema, semantic reference helper, and cryptographic known-answer vector are maintained together. The helper validates AssetRef shape and canonical field encodings but does not fetch or certify profile artifacts; that is a separate verifier responsibility.

## 13. Exact-Version Resolver Behavior

A verifier MUST resolve the exact `profile_id` and `profile_version` carried by the signed Payment Intent. Resolution MUST return exactly one artifact. Zero matches or duplicate artifacts are an error. The resolved artifact's status MUST be `frozen` for production verification. Its ChainRef, standard, identifier, and verified decimals MUST exactly equal the signed payment option and AssetRef. Null or otherwise unresolved decimals MUST prevent production resolution.

The reference helper `reference/profile_resolution.py` implements these exact-version and field-equality gates over caller-supplied profile documents. It does not authenticate the source repository, prove artifact immutability, or fetch chain data. Implementations MUST pin and integrity-protect the actual profile artifact, not merely trust a profile identifier string.

## 14. Asset Profile Promotion Is Enforced by Schema and Resolver

The Asset Profile schema now allows an empty `open_items` array only for a frozen profile and requires candidate/draft profiles to retain open items. Frozen status requires non-null verified decimals, a defined transfer event, and resolved fee-on-transfer and rebasing treatment. The exact-version resolver also requires frozen status and equality of chain, standard, identifier, and decimals with the signed AssetRef. Existing candidates remain ineligible because direct on-chain decimals verification, event decoding vectors, and contract-review gates remain unresolved.

The exact Asset Profile content hash is:

```text
AssetProfileHash = SHA256(
    ASCII("CCP-ASSET-PROFILE-CONTENT-HASH-V1") || 0x00
 || JCS(complete_asset_profile_document)
)
```

The profile document does not contain its own hash field. The hash covers every profile field, including exact asset identity, decimals, transfer decoding, semantics, risk controls, issuer reference, and verification requirements.

## 15. Decimal Observation Record — Candidate Only

The three current candidate artifacts now record an observed decimals value of `6` and a `decimals_observations[]` entry. These entries are explicitly classified as `explorer_metadata`, not direct contract reads or cryptographic proofs:

- Ethereum USD₮: Etherscan token page reports 6 decimals for the issuer-listed contract.
- TRON USD₮: TRONSCAN contract-detail/API documentation reports `tokenDecimal = 6` for the issuer-listed contract.
- Ethereum native USDC: Etherscan token page reports 6 decimals; Circle's official Ethereum page confirms the native USDC contract address.

Sources:

- [Tether Supported Protocols](https://tether.to/en/supported-protocols/)
- [Etherscan Ethereum USD₮](https://etherscan.io/token/0xdac17f958d2ee523a2206206994597c13d831ec7)
- [TRONSCAN Contract Detail API](https://docs.tronscan.org/en/api/contract/contract-detail)
- [TRONSCAN TRC-20 Token Details API](https://docs.tronscan.org/en/api/tokens/token-trc20)
- [Etherscan Ethereum USDC](https://etherscan.io/token/0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48)
- [Circle USDC on Ethereum](https://www.circle.com/multi-chain-usdc/ethereum)

The observations are not sufficient to freeze any Asset Profile. Before promotion, the verifier team MUST perform direct `decimals()` reads against the exact deployed contract at an identified block, corroborate the result through an independently operated node/provider, preserve raw call results and block identity, and review proxy/implementation and privileged-control state. The `decimals_observations` field is informational and MUST NOT satisfy the production freeze gate by itself.
