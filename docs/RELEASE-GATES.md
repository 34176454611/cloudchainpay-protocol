# v0.1 Completion and Release Gates

**Status:** Draft engineering branch. Not a production release.
**Branch:** `protocol/v0.1-third-revision`
**Last reviewed:** 2026-12-28

This register distinguishes completed design/reference artifacts from production gates that require live chain evidence, independent review, a maintainer decision, or an external security assessment. A passing CI run is not evidence that those external gates have passed.

## Completed in this branch

- Core protocol architecture, payment obligation model, multi-option semantics, Registry Namespace scope, and accepted immutable-governance ADR.
- CP-ENC-1 Payment ID derivation, RFC 8785 Intent canonicalization, Intent Hash, Ed25519 signature envelope, strict Python reference helper, and deterministic vectors.
- Independent Node.js reproduction of the CP-ENC-1 and Payment Intent cryptographic vectors.
- CP-RC-1 recipient commitment and permanent reservation model.
- CP-OR-1 order-reference commitment and replacement-link model.
- CP-TL-1 Transfer Locator canonical encoding and vector.
- CP-REG-1 Solidity ABI option/options commitment encoding and Registry Namespace derivation with Python and JavaScript known-answer implementations, plus a Foundry equivalence test.
- Third-language Go known-answer harness for Payment ID, Merchant ID, Recipient Commitment, Order Reference, Intent JCS/Hash/Ed25519, and Receipt Content Hash/Ed25519, with a committed Go module checksum file.
- Registry state-machine in-memory model, claim atomicity model, and replacement semantics.
- Source-independence classifier and policy thresholds, separated from E1/E2/E3 evidence assurance.
- Receipt Content Hash and issuer-attestation reference helpers and vectors.
- Local Receipt Manifest integrity and linear revision-chain reference validation.
- Bounded ZIP Receipt archive reader with path/symlink/duplicate-entry and decompression-limit defenses.
- Offline Receipt preflight with strict UTF-8 JSON parsing (including duplicate-key and BOM rejection), Receipt and Intent JSON Schema validation, Intent and issuer-signature checks, exact profile resolution, manifest integrity checks, and fail-closed status selection.
- Versioned AssetRef fields in Payment Intent, signed by the merchant; exact-version Asset Profile resolver and tests.
- Candidate Chain Profile and Asset Profile artifacts.
- Direct decimals() read-record schema and validation for ABI return decoding, same-block/code-hash consistency, and source-policy corroboration. This helper validates caller-supplied read records; RPC acquisition and raw-response integrity are handled by the separate EVM/TRON adapter layer.
- Offline EVM ERC-20 and TRON TRC-20 Transfer log decoders (caller-supplied receipt snapshots only).
- EVM/TRON RPC Observation binding adapter: EVM chain ID + receipt + containing-block consistency; TRON transaction-body + solidified TransactionInfo identity binding. Outputs remain E1 / UNKNOWN independence and never assert finality.
- Deterministic multi-source RPC evidence comparison over complete transfer-candidate snapshots, with conflict detection and explicit non-promotion of caller-supplied provenance assertions.
- Historical Merchant Signing Key authorization against anchor-signed identity snapshots at the Intent's declared issuance time, including key validity and revocation/supersession boundaries. Domain control, trusted time and canonical Registry event authentication remain external gates.
- Strict EVM Registry event decoder for all v0.1 events, including successful transaction-receipt membership and Registry address binding.
- Conservative Registry Claim history consistency verifier: binds registration/claim events to successful receipts, checks Payment ID and Transfer Locator uniqueness within supplied history, validates event order and invalidation semantics, and fails closed when external completeness/Namespace/finality gates are missing.
- Bounded EVM JSON-RPC and TRON HTTP acquisition adapters with portable E1 RPC Observation schema/hash validation and EVM Chain ID matching.
- CP-MID-1 Merchant ID commitment, Merchant Identity Record schema, signed identity-history reference validator, and on-chain Registry identity-hash/version history anchoring.
- Verification Report schema and deterministic outcome-precedence helper.
- Strict AssetRef-aware transfer candidate matching over complete chain, asset profile, recipient, and raw-amount identity, with fail-closed ambiguity/finality/assurance handling; supplied snapshots only, not live verification.
- First-pass immutable Solidity Registry implementation; CI compiles it with the interface and runs a 20-test Foundry suite plus three 512-run fuzz properties.
- Slither 0.11.6 high-severity static-analysis gate in CI; the latest run reported 12 non-high results, documented in [Static Security Analysis](SECURITY-ANALYSIS.md).
- Draft vulnerability disclosure policy in `SECURITY.md`; repository private-reporting settings and response contacts still require maintainer configuration.

## Open protocol and profile gates

### Chain Profiles — NOT FROZEN

- Independently verify canonical network anchors, including genesis/block-zero identity, ChainRef namespace status, address encodings, transaction-ID encodings, and event-index mapping.
- Freeze Ethereum and BNB Smart Chain execution receipt semantics and chain-specific finality acceptance policies.
- Resolve TRON ChainRef status, solidified-receipt trust assumptions, exact TransactionInfo log ordering/provider-field mapping, and independent corroboration rules.
- Define profile versioning, deprecation, historical applicability, and content-integrity pinning.
- Publish chain-specific known-answer fixtures from independently obtained canonical evidence.

### Asset Profiles — NOT FROZEN

- Read and independently corroborate decimals directly from each deployed contract.
- Freeze exact event topic hash, indexed parameter layout, data length, event ordering, and transfer decoding vectors.
- Review deployed code, proxy/implementation status, mint/burn, pause, blacklist, privileged roles, and upgrade controls.
- Establish issuer references and historical profile applicability.
- Resolve each candidate's exact canonical address representation and ensure the signed AssetRef exactly matches the frozen profile.
- Current candidates record explorer metadata observations of six decimals, but no profile is eligible for production use until direct on-chain decimals() reads, independent-node corroboration, event vectors, and contract-control review are completed.

### Registry identity bootstrap — BLOCKER

See proposed [ADR-0005](adr/ADR-0005-merchant-identity-bootstrap.md) for the options and required decision. The first-pass contract uses first-come-first-served Merchant ID authority registration. The contract stores an opaque identity-record hash but cannot prove DNS/domain control. A malicious first registration can squat a Merchant ID and deny the legitimate merchant use of that Registry Namespace. Because the accepted governance model has no global administrator or recovery authority, this is not repairable after deployment. A reviewed, non-custodial identity-bootstrap mechanism and adversarial analysis are required before deployment.

## Implementation gates

### Independent Verifier — INCOMPLETE

- Complete external Evidence Manifest retrieval/availability semantics and evidence acquisition; the local ZIP archive reader and manifest byte verifier are implemented.
- Integrate Intent parsing, Payment ID, Intent Hash, merchant signature, and historical merchant-key authorization.
- Integrate Merchant Identity Anchor, domain challenge evidence acquisition, Registry event authentication, and authority-history verification. The current identity helper validates signed records but does not independently validate HTTPS/TLS or DNS evidence.
- Integrate the Registry Claim history consistency helper with authenticated, complete Ethereum Mainnet Namespace history, including registration, replacement, claim, invalidation, and uniqueness queries. The helper validates supplied event/receipt snapshots only; live history completeness, block inclusion, deployed-bytecode identity, canonicality, and finality remain open.
- Integrate the bounded EVM JSON-RPC and TRON HTTP acquisition adapters with frozen Chain/Asset Profiles, authenticated evidence-source records, and the offline decoders. The first-pass `reference/chain_evidence.py` now binds RPC observations to decoded EVM/TRON candidates. It can record an Ethereum finalized-tag signal and TRON solidified-endpoint signal, but both remain single-provider assertions and deliberately leave finality unsatisfied.
- Implement and independently validate chain-specific block/header inclusion and finality evaluation; the current RPC adapters provide E1 observations only.
- Integrate authenticated source provenance, independence thresholds, evidence assurance, report generation, and historical reassessment into one reproducible verifier. The new cross-source comparison helper detects matching/conflicting snapshots but intentionally remains E1 because source records are not authenticated.
- Do not return VERIFIED when any mandatory predicate is unavailable, unsupported, ambiguous, or unverified.

### Registry Contract — DRAFT IMPLEMENTATION ONLY

- Expand EVM tests to remaining edge cases; the current 20-test suite covers core state transitions, replacement rollback, permanent reservations, authority lifecycle, claim uniqueness, commitment mismatch rollback, and Namespace derivation.
- Expand fuzzing and add stateful invariant testing, malicious-input analysis, gas-bound review, and broader static-analysis coverage. The initial Slither high-severity gate is active; its 12 remaining non-high results require ongoing review.
- Review storage and event semantics against the in-memory model and normative Registry Encoding Profile.
- Resolve Merchant ID bootstrap squatting before deployment.
- Independently review compiler settings, reproducible build artifacts, deployment bytecode, and Namespace calculation.
- Obtain an independent smart-contract security audit.

### Receipt and interoperability

- Complete external Evidence Manifest retrieval and availability semantics; the local ZIP archive convention, bounded extraction, manifest byte checks, and unmanifested-file rejection are implemented.
- Publish deterministic fixtures for Receipt Content Hash, issuer signatures, source-independence snapshots, Registry events, chain receipts, and finality.
- Expand Go/Python/JavaScript cross-language vectors to the complete Registry and Transfer Verification data model.
- Run end-to-end conformance tests against immutable local chain fixtures and an Ethereum Registry test deployment after the contract passes review.

## Release gates

A v0.1 production release MUST NOT be declared until all of the following are satisfied:

1. Normative specifications are editorially consolidated and mutually consistent.
2. Chain and Asset Profiles used by the release are frozen with independently checked evidence and vectors.
3. Registry identity bootstrap is resolved and reviewed.
4. Independent Verifier mandatory predicates are implemented and tested.
5. Registry contract passes executable, fuzz, invariant, and adversarial tests.
6. Independent smart-contract and verifier security reviews are completed and findings are resolved.
7. Cross-language and end-to-end conformance reports are published.
8. Repository license is selected by the maintainer and applied consistently; see proposed [ADR-0006](adr/ADR-0006-repository-licensing.md).
9. Reproducible build, software provenance, an operational private vulnerability-reporting channel, response ownership, and deployment/incident procedures are published.
10. The maintainer separately authorizes any testnet/mainnet deployment. No deployment is implied by this register.

## Current validation boundary

GitHub Actions validates pinned Python/Node/Go/Foundry toolchains, Python unit/schema tests, JSON syntax, eight JavaScript known-answer runners, the Go interoperability suite, Solidity 0.8.24 compilation, 20 Foundry tests, three 512-run fuzz properties, Markdown lint, and uploads commit-addressed Registry ABI/bytecode artifacts with SHA-256 checksums and tool-version records. See [Build Reproducibility](BUILD-REPRODUCIBILITY.md). These checks validate the repository artifacts and deterministic reference behavior only. They do not query live networks, authenticate RPC responses, prove finality, validate DNS identity, establish source-provider independence, exercise a deployed Registry against live chain data, or replace independent security review.

## Registry Contract Test Status

The Foundry suite currently contains 20 EVM tests, including unauthorized mutation/claim rejection, duplicate option-ID rejection, the 16-option bound, and an executable test documenting first-registrar Merchant ID squatting. It also includes three fuzz properties at 512 runs each (1,536 fuzz cases). These are targeted regression/adversarial checks, not exhaustive invariant testing. Broader invariant expansion, malicious-call/reentrancy analysis, gas review, formal verification, static analysis, and independent security audit remain release gates.

## Latest Branch Validation

The latest completed run [52326394091](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52326394091), for commit `9fdcba79f4ad0a66a8e46260969301cb42039ce2`, passed the Python/schema suite, all JavaScript known-answer runners, pinned Go module checksum verification and Go interoperability tests, JSON syntax checks, Solidity 0.8.24 compilation, all 20 Foundry EVM tests, three fuzz properties at 512 runs each (1,536 fuzz cases), Slither 0.11.6 high-severity analysis, reproducible Registry artifact build/upload, and Markdown lint (zero issues). Slither reported 12 non-high findings: strict enum sentinel equality, timestamp comparisons, and versioned contract naming; these remain documented and visible. This validates repository artifacts and deterministic reference behavior only. It does not close live chain verification, Merchant ID bootstrap, profile freeze, independent audit, or deployment gates.
