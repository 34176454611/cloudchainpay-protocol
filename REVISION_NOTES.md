# Revision Notes — v0.1 Third-Revision Work Branch

**Status:** In progress; Draft specifications only  
**Branch:** `protocol/v0.1-third-revision`  
**Base:** `main` at `4c7c6745f10418223c61e16ddce4d3f0a1671eb8`  
**Last Updated:** 2026-12-28

## Scope and provenance

This branch is a controlled revision of the protocol-design repository. It is not a production release, deployment, security audit, or implementation-ready protocol. The twelve original specification files were inherited from the repository baseline and revised in place with explicit reconciliation addenda. This is not a byte-for-byte recovery of a previously generated ZIP archive.

## Architecture decisions recorded

- Ethereum Mainnet is the selected target Registry Host network; no deployed contract address, deployer, administrator, upgrade authority, pause authority, or recovery configuration is asserted.
- Payment Chain and Registry Host Chain are independent.
- Initial payment-network candidates are TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet. Candidate status is not a production-support claim.
- One initial Registry Namespace is scoped to the specific Registry deployment instance and protocol/schema version. No cross-Registry global uniqueness is claimed.
- A Payment ID identifies one commercial payment obligation. Multiple `payment_options[]` entries are alternatives, not additive installments; at most one successful claim is permitted for that Payment ID within the Namespace.
- The Registry records merchant-authorized declarations and enforces Registry-local uniqueness; the Independent Verifier independently evaluates external-chain transfer evidence.
- v0.1 account-model profiles are the initial scope. UTXO support is reserved for a future profile.
- Merchant Signing Key, Merchant Identity Anchor, Registry Authority Account, and Receipt Issuer Key are distinct roles.
- Receipt content integrity, issuer attestation, and underlying evidence are separate trust layers.
- Evidence assurance E1/E2/E3 and source independence S0/S1/S2/S3/UNKNOWN are separate dimensions.

## Specification reconciliation performed

The following specification files received third-revision reconciliation addenda:

- 01 Architecture
- 02 Merchant Authority
- 03 Merchant Identity Binding
- 04 Payment Intent
- 05 Payment Binding
- 06 Claim Registry
- 07 Independent Verifier
- 08 Payment Receipt
- 09 Chain Profiles
- 10 Evidence Sources
- 11 Security Considerations
- 12 Conformance and Test Vectors

The addenda clarify multi-chain options, Ethereum Registry hosting, Namespace-scoped uniqueness, atomic claim semantics, key-role separation, stable Merchant ID, time-bounded domain evidence, receipt integrity layers, source-independence classes, ambiguity handling, threat boundaries, and conformance freeze gates. Earlier contradictory text may remain in historical sections; where an addendum explicitly states precedence, it controls for this branch. A full editorial consolidation pass remains outstanding.

## Supporting artifacts added

- `schemas/payment-intent.schema.json`: Draft 2020-12 structural schema for a Payment Intent envelope.
- `schemas/payment-receipt.schema.json`: Draft 2020-12 structural schema for a Receipt draft, including source-independence snapshots.
- `schemas/evidence-source-record.schema.json`: Draft 2020-12 schema for source provenance and independence metadata.
- `docs/guides/wallet-address-allocation-v0.1.md`: Wallet-side allocation, derivation metadata, non-reuse, fees, and consolidation guidance.
- `reference/verifier.py`: Minimal in-memory deterministic matching and uniqueness model.
- `reference/payment_id.py`: Byte-level CP-ENC-1 Payment ID derivation reference implementation.
- `reference/intent_crypto.py`: Draft v0.1 strict JSON/JCS, Intent Hash, and Ed25519 commitment reference helpers (not a production verifier).
- `reference/source_independence.py`: Pairwise and aggregate S0/S1/S2/S3/UNKNOWN classification, policy-threshold evaluation, and portable assessment snapshot generation from supplied source records.
- `reference/receipt_crypto.py`: Draft Receipt Content Hash and detached Ed25519 issuer-attestation helpers (not a production Receipt Issuer or verifier).
- `reference/recipient_commitment.py`: CP-RC-1 chain-scoped, asset-independent recipient commitment derivation.
- `reference/recipient_reservations.py`: In-memory atomic model of permanent RecipientCommitment reservations (not an on-chain Registry implementation).
- `reference/order_reference.py`: CP-OR-1 Order Reference commitment used for replacement-link equality checks.
- `reference/registry_state.py`: In-memory Registry registration, expiration, cancellation, invalidation, claim, and atomic replacement state model (not an EVM implementation).
- `contracts/ICloudChainPayRegistryV0_1.sol` and `contracts/README.md`: Draft Registry interface proposal and explicit unresolved design boundary.
- `tests/test_payment_id.py` and `tests/vectors/payment-id-cp-enc-1.json`: Deterministic Payment ID vector and normalization/nonce tests.
- `tests/test_intent_crypto.py` and `tests/vectors/payment-intent-crypto-v0.1.json`: JCS, Intent Hash, signature-message, and Ed25519 known-answer tests. The vector's private seed is public test-only material.
- `tests/test_receipt_crypto.py` and `tests/vectors/receipt-crypto-v0.1.json`: Receipt Content Hash, canonical content, issuer-signature message, and Ed25519 known-answer tests. The vector's private seed is public test-only material.
- `tests/test_reference_verifier.py`: Unit tests for the reference model.
- `tests/test_source_independence.py`: Deterministic source-pair/set classification, S3 dependency-review gate, policy-threshold, and portable assessment tests.
- `tests/test_recipient_commitment.py`, `tests/test_recipient_reservations.py`, and `tests/vectors/recipient-commitment-v0.1.json`: CP-RC-1 known-answer vector and atomic, permanent reservation behavior tests.
- `tests/test_order_reference.py` and `tests/vectors/order-reference-commitment-v0.1.json`: CP-OR-1 known-answer vector.
- `tests/test_registry_state.py`: Deterministic state-machine, atomic claim, expiry, invalidation, and replacement tests.
- `tests/test_registry_governance.py`: Static guard that the Registry interface draft exposes no global admin, pause, upgrade, or reservation-release methods.
- `tests/README.md`: Test scope and invocation.
- `tests/test_schemas.py`: Draft 2020-12 schema meta-validation and sample structural tests.
- `.github/workflows/protocol-validation.yml`: CI workflow for unit/schema tests, JSON syntax, and Markdown lint.

The schemas do not enforce all cross-field or chain-specific semantic rules. Examples include Payment ID recomputation, JCS canonicalization, nonce randomness, unique `option_id` values, signature verification, chain-specific recipient validation, Receipt Content Hash calculation, and historical key authorization. These require semantic validators and frozen profiles.

The Python payment-matching reference model does not perform live RPC queries, discover actual provider topology, verify chain finality, call Registry contracts, or provide concurrency-safe on-chain atomicity. The separate source-independence helper classifies only the provenance fields supplied to it; it cannot independently prove that an operator or infrastructure claim is true. It is not a production verifier. The schema tests validate schema structure and sample payload shape only; they do not implement the omitted semantic checks.

## Open implementation blockers

1. Run the CP-ENC-1 and Payment Intent cryptographic vectors in at least one independent implementation in another language; the Python vectors alone do not establish interoperability.
2. Freeze Receipt Content Hash, issuer-signature profile, Manifest canonicalization, and revision commitment rules.
3. Freeze Receipt Content Hash, issuer-signature profile, Manifest canonicalization, and revision commitment rules.
4. Define and review Registry interface, ABI, storage, authority transitions, and atomic claim behavior.
5. Verify exact ChainRef anchors, token identifiers, contract addresses, decimals, and versioned finality parameters for each supported profile.
6. Define production Binding Profile parameters and wallet/address lifecycle guidance.
7. Define historical identity-anchor recovery and revocation semantics.
8. Expand semantic JSON Schema validation and machine-readable protocol test vectors.
9. Run cross-language interoperability, concurrency, and adversarial tests.
10. Select a repository license and complete independent security review.

## Validation boundary

The earlier baseline GitHub Actions run [52254256161](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52254256161) completed successfully on branch commit `985f28575732a0ee014aadef05e3a148a198df05`:

- 17 Python unit/schema/CP-ENC-1 tests passed.
- Both JSON Schema files passed Draft 2020-12 meta-schema checks and representative structural validation.
- Both JSON files passed JSON syntax validation.
- The draft Solidity Registry interface compiled successfully with solc 0.8.24.
- Markdown lint passed for the configured 19 Markdown files.

The baseline run validates the earlier CP-ENC-1 reference implementation/vector, in-memory matching model, schema structures and sample payloads, draft interface syntax, and document formatting. The later cryptographic-profile run below additionally validates the included RFC 8785 JCS, Intent Hash, Ed25519 signing-message, and signature known-answer tests. Neither run validates live RPC data, chain finality, deployed contract behavior, production concurrency safety, historical key authorization against a live Registry, or production security. No deployment or independent audit is claimed.

## Payment Intent cryptographic profile update

CCP-SPEC-004 Section 18 now defines the draft v0.1 byte-level JCS, Intent Hash, Ed25519 signing-message, key-id binding, signature encoding, nonce, and timestamp rules. SPEC-012 Section 17 records the known-answer vector. The Payment Intent JSON Schema, Python reference helper, negative tests, and CI dependency list were updated accordingly. GitHub Actions run [52255836088](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52255836088) completed successfully on commit `f7024baa2167bb245605ecf2a077f899201aeb7f`: 25 Python tests passed, JSON syntax validation passed, the draft Solidity interface compiled with solc 0.8.24, and Markdown lint reported zero issues. This validates the reference test target only; cross-language interoperability and production verification remain open.

## Source-independence operationalization update

CCP-SPEC-010 Section 18 now defines pairwise S0/S1/S2/S3/UNKNOWN rules, weakest-pair aggregation, dependency-review requirements for S3, and explicit policy thresholds for both minimum independence level and distinct verified operator count. CCP-SPEC-007 and CCP-SPEC-008 specify verifier-policy evaluation and Receipt preservation of the assessment snapshot. A dedicated Evidence Source Record schema and Python classifier/assessment helper were added. GitHub Actions run [52256621329](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52256621329) completed successfully on commit `4b605bfcdfdd2a1348a2a0648a9c51ecf43ad8d5`: 38 Python tests passed, JSON syntax checks passed, the draft Solidity interface compiled, and Markdown lint reported zero issues. Tests use deterministic synthetic source records; they do not verify real RPC provider ownership, backend topology, or upstream dependencies. Live provenance collection and independent operator evidence remain open.

## Receipt trust-anchor update

CCP-SPEC-008 Section 20 now defines the exact Receipt Content Hash boundary (the top-level `content_hash` and `issuer_signature` fields are excluded), RFC 8785 canonicalization, SHA-256 domain separator, and detached Ed25519 issuer-signature message binding both `issuer_id` and `key_id`. The Receipt schema now constrains issuer identity, algorithm, Base64 signature length, and UTC issuance time. SPEC-012 Section 19 records `CP-RECEIPT-CRYPTO-001`. GitHub Actions run [52257137730](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52257137730) completed successfully on commit `6945c070b94c4a65a0f38c44ac9e1434418ec489`: 45 Python tests passed, JSON syntax checks passed, the draft Solidity interface compiled, and Markdown lint reported zero issues. The test vector proves only deterministic reference behavior; issuer key authorization, live evidence truth, independent cross-language reproduction, and production security remain open.

## Address Binding and recipient lifecycle update

CCP-SPEC-005 Section 17 now defines CP-RC-1, with a chain-scoped commitment over ChainRef and the Chain Profile's canonical recipient string; AssetRef is excluded to prevent cross-asset address reuse by different Payment IDs. CCP-SPEC-006 Section 18 specifies atomic, permanent Registry reservation semantics. CCP-SPEC-009 Section 17 requires each Chain Profile to define canonical recipient formatting. The Payment Intent schema and cryptographic vector now require and sign `recipient_commitment`; the draft Solidity interface exposes `recipientCommitment`. A wallet implementation guide separates HD derivation/index management, private-key custody, fees, and consolidation from protocol-level rules. GitHub Actions run [52257970583](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52257970583) completed successfully on commit `0d189b3ab8af6501cec6a44830b1cb245709b703`: 56 Python tests passed, JSON syntax checks passed, the draft Solidity interface compiled, and Markdown lint reported zero issues. Chain-specific canonical recipient rules and production Registry enforcement remain draft gates; UTXO support remains out of scope.

## Registry state-machine and claim atomicity update

CCP-SPEC-006 Section 19 now defines the v0.1 Payment Registration and Settlement Claim state machines, the exclusive `expires_at` cutoff, permissionless expiration, authorized cancellation/invalidation, one-claim-per-Payment-ID and one-claim-per-Transfer-Locator rules, and permanent historical reservations. Replacement is a single atomic Registry operation: it registers the new Payment ID and appends the Replacement Link Record; an active old registration becomes SUPERSEDED, while an expired old registration remains EXPIRED. CP-OR-1 provides a deterministic Order Reference commitment for same-order replacement checks. The draft Solidity interface now exposes these transitions and historical lookup methods; it remains an interface only, not an implementation or deployment. GitHub Actions run [52259219234](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52259219234) completed successfully on commit `5a875046d7bb5b8ea7064b372893d7e68a70477a`: 77 Python tests passed, JSON syntax checks passed, the Solidity 0.8.24 interface compile passed, and Markdown lint reported zero issues. The in-memory model does not prove EVM atomicity, reentrancy safety, gas behavior, or production concurrency; those remain implementation and audit gates. Transfer Locator canonical preimage encoding also remains open.

## Registry governance decision accepted

The project maintainer explicitly approved ADR-0004 on 2026-12-28. The v0.1 initial Ethereum Mainnet Registry governance profile is now accepted: immutable non-proxy deployment; no global Administrative Authority, upgrade, pause, or recovery authority; deployer is deploy-only; Protocol Authority is off-chain only; Merchant Registry Authority is scoped per Merchant ID; and a replacement deployment creates a new Namespace without inheriting old uniqueness guarantees. The accepted trade-off is that a critical contract defect cannot be patched or paused in place; clients must stop using the affected Namespace and any replacement Registry has an independent uniqueness scope. This decision closes the governance-design approval gate (P0-1). It does not authorize deployment or establish that a future contract bytecode conforms. Deployment-specific address, runtime code hash, deployment transaction, and governance-property verification remain mandatory before production use. The previous governance-draft validation run [52259607193](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52259607193) passed 79 Python tests, JSON syntax checks, Solidity 0.8.24 interface compilation, and Markdown lint; that run predates this acceptance update and is not validation of the current branch head.

## P1 — Canonical Transfer Locator encoding (CP-TL-1)

The protocol now defines a canonical, domain-separated Transfer Locator commitment. The preimage uses tagged length-prefixed fields for the protocol domain, canonical ASCII Chain Reference, locator type, decoded transaction-ID bytes, and a uint32 big-endian event/output index. Account-event and UTXO-output index fields use distinct tags. For account-model v0.1 profiles, event_index is a zero-based transaction-local ordinal in the profile-defined ordered execution event/log collection; it is not a block-global log index. The Chain Profile remains responsible for validating transaction-ID text, prefix, exact byte length, and the precise source collection/index mapping. Added the JSON Schema, Python reference helper, deterministic test vector, unit tests, and CI syntax validation. The UTXO locator representation is reserved for future profiles and is not enabled by the v0.1 supported-network baseline. This encoding standardizes identity only; it does not prove transfer existence, validity, or finality.

## P1 — Machine-readable Chain Profile candidates

Added `schemas/chain-profile.schema.json` and three explicitly non-production candidate artifacts under `profiles/candidates/` for Ethereum Mainnet, BNB Smart Chain Mainnet, and TRON Mainnet. EVM candidates record ChainRefs `eip155:1` and `eip155:56`, plus genesis-hash observations from official client source constants. TRON records candidate ChainRef `tron:728126428` and the genesis block ID published by the draft CAIP-2 namespace proposal. These values remain partially verified pending independent live-node block-zero corroboration; checksum policy, finality rules, source-independence thresholds, TRON log mapping, and asset parameters remain open. CCP-SPEC-009 Section 18 defines the artifact contract, version pinning, promotion gates, and the boundary between structural CI validation and actual chain verification. Added structural candidate-profile tests. These artifacts are candidates only and do not establish production support.

## P1 — Chain Profile research snapshot

CI investigation for commit `a417ff5` found all 89 unit/schema tests, JSON syntax checks, and draft Solidity compilation passing; Markdown lint alone failed on duplicate blank lines in `09-chain-profiles.md` and `REVISION_NOTES.md`. Those formatting defects are corrected. Researched candidate network facts were added to CCP-SPEC-009 Section 19 and the TRON candidate artifact: TRON Mainnet candidate ChainRef `tron:728126428` (based on a Draft CAIP-2 namespace proposal), the published genesis block ID, 32-byte transaction IDs, 21-byte canonical address values with `0x41` prefix, Base58Check/hex display forms, and the distinction between execution and solidified receipts. Exact log-index mapping, independent live genesis corroboration, finality policy, and token profiles remain unresolved. No candidate is promoted to frozen or production-supported.

## P1 — Network-specific finality research

Added CCP-SPEC-009 Section 20 and updated candidate Finality Profile descriptions for Ethereum Mainnet (Gasper/Casper-FFG), BNB Smart Chain Mainnet (Parlia PoSA + BEP-126 fast/economic finality with probabilistic fallback), and TRON Mainnet (solidified execution receipts). No finality thresholds or RPC trust rules are frozen. The verifier must not treat the three chains as sharing one confirmation-count policy. Sources are linked in the specification; all candidate acceptance rules remain research-required.

## P1 — Versioned Asset Profiles

Added CCP-SPEC-013, the Draft 2020-12 Asset Profile schema, three non-production candidate profiles (Tether USD₮ on Ethereum and TRON; Circle native USDC on Ethereum), and structural candidate tests. Asset identity is chain-scoped and requires the exact standard and contract identifier; ticker matching is explicitly insufficient. Raw integer amounts, verified decimals, exact emitting-contract/event/recipient/amount binding, fee-on-transfer and rebasing policy, privileged contract controls, issuer changes, and profile versioning are specified. The candidate artifacts now record explorer metadata observations of six decimals for all three listed contracts (Etherscan for Ethereum tokens; TRONSCAN metadata documentation for TRON USD₮). These are explicitly non-authoritative observations, not direct on-chain reads or independent-node corroboration. All profiles remain candidates pending direct contract calls, independent corroboration, event vectors, and contract-control reviews. No BNB Smart Chain USD₮ or USDC candidate is asserted: current issuer documentation does not establish those as native issuer assets for the selected baseline. Asset Profile reference binding still requires reconciliation into the Payment Intent schema and cryptographic vector before any profile can be frozen or selected for production. These files are design artifacts, not production support.

## P1 — Signed versioned AssetRef integration

The Payment Intent schema now requires each alternative payment option to carry an exact Asset Profile reference: `profile_id`, `profile_version`, `standard`, `identifier`, and `decimals`. The containing option's signed `chain_ref` is required to match the referenced profile's chain. The Python Intent reference helper validates the AssetRef field set and canonical profile/version/standard/decimals encodings. The Intent Hash and Ed25519 known-answer vector were regenerated with the versioned AssetRef fields, and schema/semantic negative tests were updated. CCP-SPEC-004 and CCP-SPEC-013 define exact-version resolution and prohibit silent profile substitution. Candidate profiles remain non-production and cannot pass production policy until frozen. The reference helper does not itself fetch profile artifacts or certify live chain values.

## P1 — Receipt package integrity reference validation

Added `reference/receipt_validation.py` and deterministic tests for manifest path safety, unique item identifiers and paths, SHA-256 and byte-length verification, explicit missing/external states, and contiguous linear revision-chain links. CCP-SPEC-008 and CCP-SPEC-012 document the integrity boundary. These checks validate local package consistency only; they do not establish evidence truth, issuer authority, live Registry state, or chain finality.

## P1 — Conservative unresolved-candidate matching

The in-memory payment-matching reference now returns INDETERMINATE when any matching transfer candidate remains unresolved under the configured finality or evidence thresholds, even if another candidate is eligible. This prevents an incomplete evidence snapshot from being misreported as a unique match. Added an adversarial regression test and a normative clarification to CCP-SPEC-007. MATCHED remains a local matching result, not a protocol-level VERIFIED conclusion.

## P1 — Offline EVM ERC-20 transfer decoding

Added `reference/evm_transfer.py` and adversarial tests for EVM receipt-log Transfer decoding. The helper binds the exact emitting contract, event signature, indexed address encoding, recipient, raw integer amount, successful execution status, and transaction-local receipt log ordinal. It returns all matching events rather than choosing one. It is an offline decoder only: live RPC acquisition, receipt/header authentication, finality, source independence, and contract-risk review remain outside its scope.

## P1 — Exact-version Asset Profile resolver

Added `reference/profile_resolution.py` and tests requiring exactly one matching Asset Profile ID/version, frozen status for production policy, and exact ChainRef, standard, identifier, and decimals equality with the signed Payment Intent. Candidate profiles are rejected for production resolution; explorer-only decimals observations do not satisfy direct on-chain verification or independent corroboration. Artifact authenticity and immutability remain caller/verifier responsibilities.

## P1 — First-pass immutable Registry contract implementation

Added `contracts/CloudChainPayRegistryV0_1.sol`, implementing the draft interface with deployment-scoped Namespace ID, merchant-scoped authority registration/rotation/terminal revocation, CP-REG-1 option commitment recomputation, permanent chain-scoped recipient reservations, Payment ID and Transfer Locator claim uniqueness, exclusive expiration, cancellation/invalidation, and atomic replacement. CI now compiles both interface and implementation and static governance checks inspect both files.

Critical boundaries remain: the contract does not verify merchant Ed25519 signatures, DNS identity, external payment-chain transfers, token events, finality, or evidence-source independence. First-come-first-served Merchant ID bootstrap is vulnerable to authority-slot squatting/denial of service because the contract cannot validate the off-chain identity record; this is a production blocker requiring a reviewed identity bootstrap design. The implementation has not received EVM unit/fuzz/invariant tests, formal verification, independent security audit, deployment bytecode review, or deployment authorization.

## P1 — Verification Report schema and deterministic outcome selection

Added `schemas/verification-report.schema.json`, Draft 2020-12 meta-validation, and `reference/verification_report.py` with a mandatory predicate set and deterministic final-status precedence. Added tests for missing predicates, rejection/conflict/ambiguity/unsupported/pending/indeterminate precedence, and predicate snapshot normalization. This is report/decision infrastructure only; the complete underlying live verifier predicates remain separate implementation work.

## P1 — Independent JavaScript Intent cryptography

Added a dependency-free Node.js implementation of the restricted v0.1 JCS/Intent Hash/Ed25519 profile and a runner that independently reproduces the published canonical bytes, digest, signing-message bytes, and signature verification. CI now runs the JavaScript vector alongside the Python reference tests. This establishes cross-language reproduction for the published vector only; duplicate-key JSON parsing and full semantic validation remain requirements of a production parser.

## P1 — Independent JavaScript CP-ENC-1 implementation

Added `interop/javascript/payment-id.mjs` and a Node.js known-answer runner for CP-ENC-1. CI now checks the exact tagged preimage and Payment ID in both Python and JavaScript, extending the cross-language checks beyond Intent hashing and signatures.

## P1 — Completion and release gate register

Added `docs/RELEASE-GATES.md` to distinguish completed deterministic reference artifacts from profile, verifier, Registry bootstrap, audit, interoperability, licensing, and deployment gates. It explicitly records that current CI does not validate live chain truth, finality, provider independence, EVM state transitions, or production security.

The Intent cryptographic known-answer vector now uses an explicitly synthetic `asset.test.ethereum` profile identifier rather than reusing the real USDC candidate profile ID with a placeholder contract address. This avoids implying that the candidate Asset Profile has been frozen or that the test vector's placeholder contract is issuer-authorized.

## P1 — Signed Chain Profile references and enforceable profile freeze gates

Payment Intent options now include a signed exact-version `chain_profile_ref` in addition to ChainRef and AssetRef. The crypto helper, JSON Schema, test fixture, and known-answer vector cover it. Added exact-version frozen Chain Profile resolution and tightened Chain/Asset Profile schemas so frozen profiles must have no open items and satisfy required identity, finality, evidence, and asset-decoding gates. All current network and asset artifacts remain candidates and are rejected by production resolution until their evidence gates are completed.

## P1 — Cryptographic content pinning for Chain and Asset Profiles

The signed `chain_profile_ref` and `asset_ref` now include a 32-byte lowercase-hex `profile_hash`. The hash is domain-separated by profile type and computed as SHA-256 over RFC 8785 JCS of the complete profile artifact. Intent semantic validation, JSON Schema, known-answer vector, and exact-version resolvers require and verify these hashes. This prevents an artifact with the same ID/version but changed contents from being silently substituted. The test vector uses synthetic profile hashes only; production hashes must be computed from the exact frozen artifacts.

## P1 — Offline Receipt package preflight

Added `reference/offline_preflight.py` to compose local Intent parsing and cryptographic checks, merchant signature verification, exact signed Chain/Asset Profile content-hash resolution, Receipt issuer attestation, Evidence Manifest byte integrity, and supplied Receipt revision history. It deliberately leaves identity, live chain, Registry, uniqueness, finality, evidence assurance, and source-independence predicates INDETERMINATE and MUST NOT return VERIFIED. Synthetic integration tests cover local success, tampering, missing evidence, and the non-success boundary.

## P1 — Independent JavaScript CP-TL-1 implementation

Added `interop/javascript/transfer-locator.mjs` and a Node.js known-answer runner for the EVM account-event CP-TL-1 vector. CI now reproduces the exact tagged preimage and SHA-256 locator hash in Python and JavaScript. UTXO remains future-only and is not claimed as v0.1 support.

## P1 — Independent JavaScript CP-RC-1 implementation

Added a dependency-free JavaScript CP-RC-1 recipient commitment implementation and known-answer runner. CI now checks the exact tagged preimage, SHA-256 commitment, and chain-scoped separation in Python and JavaScript.

## P1 — Independent JavaScript CP-OR-1 implementation

Added a dependency-free JavaScript CP-OR-1 order-reference commitment implementation and known-answer runner. CI now checks the exact tagged preimage, SHA-256 digest, and non-NFC rejection in Python and JavaScript.

## P1 — Independent JavaScript Receipt cryptography

Added a Node.js implementation of the Receipt Content Hash and detached Ed25519 issuer-attestation profile, reusing the independent JCS canonicalizer. CI now reproduces the published canonical Receipt bytes, content digest, signature-message bytes, and signature verification in JavaScript as well as Python.

## P1 — Merchant Identity Record and CP-MID-1 reference validation

Added the CP-MID-1 Merchant ID commitment and vector, Merchant Identity Record JSON Schema, and `reference/merchant_identity.py`. The reference helper validates canonical DNS Merchant IDs, Identity Anchor Ed25519 signatures, version/predecessor hash continuity, non-reusable domain challenges, immutable Merchant Signing Key history, Registry Authority epoch transitions, and comparison with a normalized Registry event. It explicitly does not authenticate HTTPS/TLS or DNS challenge evidence, live Registry events/finality, or legal identity. Initial Registry authority squatting remains a deployment blocker.

## P1 — Offline TRON TRC-20 transfer decoding

Added `reference/tron_transfer.py` and tests for TransactionInfo log decoding, including Base58Check address decoding, the 0x41 network prefix, exact Transfer event/contract/recipient/amount binding, execution-success checks, and preservation of the supplied log ordinal. This is an offline decoder only. TRON provider-to-canonical log mapping, solidified receipt acquisition, source independence, and finality remain unresolved; the TRON Chain Profile remains a candidate.

## P1 — On-chain Merchant Identity Record history anchoring

Extended the Registry interface and immutable draft implementation to store the current Identity Record Hash and monotonic identity version per Merchant ID. Initial registration anchors version 1; `updateMerchantIdentityRecord` anchors key/domain evidence updates against the exact predecessor; authority rotation atomically advances the identity version and authority epoch; terminal revocation atomically anchors a final signed record before disabling the authority. Added getters and versioned events, plus static governance checks. The contract still cannot parse or verify the signed record or domain challenge evidence; the Independent Verifier must validate those against the event history. Initial Merchant ID squatting remains unresolved.

## P1 — Executable Foundry Registry tests

Added `foundry.toml` and `test/CloudChainPayRegistryV0_1.t.sol`. CI now installs Foundry and executes EVM tests for identity record version anchoring, authority rotation/revocation, recipient and locator reservation permanence, settlement claim invalidation, exclusive expiry, active/expired replacement, and atomic rollback when replacement registration fails. The suite also includes three fuzz properties and a Namespace separation check; CI runs 512 fuzz cases per fuzz test. This remains limited coverage, not exhaustive invariant testing, formal verification, gas review, or independent audit.

The first expanded Foundry run passed: GitHub Actions [52307231095](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52307231095) completed with 158 Python tests, all JavaScript known-answer vectors, JSON syntax, Solidity 0.8.24 compilation, 13 EVM tests, 512 fuzz runs each for Payment ID, Recipient Commitment, and Transfer Locator uniqueness (1,536 fuzz cases total), and Markdown lint. No live network verification, audit, or deployment is implied.

## P1 — Receipt schema enforcement in offline preflight

The offline Receipt preflight now validates the complete top-level Receipt envelope against `schemas/payment-receipt.schema.json` with Draft 2020-12 and format checking before cryptographic processing. Structural violations are reported as Receipt integrity failures; tests cover unknown top-level fields and invalid timestamps. This remains offline package validation and does not authenticate live identity, Registry, chain inclusion, finality, or source independence.

## P1 — Registry adversarial regression coverage

Expanded Foundry tests to reject unauthorized mutation and claims, duplicate option identifiers, and payment-option arrays above the protocol's 16-option bound. Added an explicit test demonstrating the current first-registrar Merchant ID squatting behavior so the deployment blocker cannot be mistaken for a solved control. The 17-test Foundry suite and three 512-run fuzz properties passed in GitHub Actions run [52313628141](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52313628141). This is not an independent audit or formal verification.

## P1 — Repository documentation reconciliation

Reconciled the root README, Registry implementation guide, and test guide with the current repository contents and validation boundaries. In particular, the docs now distinguish the Solidity interface from the first-pass implementation and identify the non-recoverable Merchant ID bootstrap squatting risk as a deployment blocker.

## P1 — Strict input parsing and evidence-record hardening

Fixed the Payment Intent parser's UTF-8 BOM check and added negative tests for BOM and unpaired-surrogate input. Added preflight_receipt_document as a byte/text entry point that applies the strict JSON parser before Receipt schema, cryptographic, profile, and manifest preflight; duplicate JSON member names and UTF-8 BOMs are rejected before processing. Hardened Asset decimals evidence validation to enforce ChainRef-family/standard agreement, safe-integer block heights, unique read IDs and source-record IDs, valid expected decimals, and non-empty profile identity arguments. These helpers validate caller-supplied evidence; they do not acquire or authenticate live RPC responses.

GitHub Actions run [52313628141](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52313628141) passed with 176 Python tests, JavaScript known-answer vectors, Solidity compilation, 17 Foundry EVM tests, 1,536 fuzz cases, and Markdown lint. This validates the deterministic test suite only; live chain verification, identity bootstrap, frozen production profiles, independent audit, and deployment remain open.

## P1 — Architecture baseline reconciliation

Updated the architecture document to identify Ethereum Mainnet as the selected Registry Host, separate from the candidate payment networks, and to remove the stale TRON-only Registry-host claim from the architecture diagram and initial deployment description. Added a normative precedence section identifying historical TRON-only text as superseded and restating the candidate-only profile, immutable governance, Registry declaration, and Independent Verifier boundaries. The README specification inventory now includes CCP-SPEC-013. No Registry deployment or payment-network production support is implied.

## P1 — CP-REG-1 Python EVM encoding reference

Added `reference/registry_encoding.py` with a pure-Python Ethereum Keccak-256 implementation, fixed-word Solidity `abi.encode` option commitment, and dynamic ordered `bytes32[]` options commitment. Added `CP-REGISTRY-ENCODING-001` with intermediate hashes and exact ABI preimages, plus tests for Keccak-vs-SHA3 correctness, option order, profile/AssetRef/recipient binding, duplicate IDs, and the 16-option bound. CI now validates the vector JSON. This provides an independent reference check of the Solidity encoding; it is not proof of deployed contract behavior.

## P1 — Cross-language CP-REG-1 vector

Added `interop/javascript/registry-encoding.mjs` and its known-answer runner. The dependency-free JavaScript implementation independently reproduces Ethereum Keccak-256, restricted JCS profile-reference hashing, the Solidity fixed-word option commitment, and the dynamic ordered-options commitment. CI runs the same CP-REG-1 vector in Python and JavaScript. This is deterministic vector agreement, not broad interoperability or deployed-contract authentication.

## P1 — Solidity equivalence for CP-REG-1

Added a Foundry test that submits the published CP-REG-1 synthetic option and ordered-options commitments to the Solidity Registry. The contract accepted the registration and preserved the expected options commitment, directly checking agreement between the Solidity implementation and the Python/JavaScript known-answer vector. CI run [52314512048](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52314512048) passed 195 Python tests, all JavaScript known-answer runners including CP-REG-1, Solidity compilation, and all 18 Foundry tests with three 512-run fuzz properties. That run's Markdown lint found one documentation spacing issue, corrected separately; it is not being represented as an all-green run.

## P1 — Bounded ZIP Receipt archive reader

Added `reference/receipt_archive.py` with a documented optional archive convention: one root `receipt.json` plus manifest-addressed evidence files. The reader rejects traversal/absolute/Windows paths, duplicate paths, symlinks and special files, encrypted or unsupported compression entries, and archives exceeding configurable entry, file-size, total-uncompressed-size, or compression-ratio bounds. Extracted bytes are passed through strict JSON parsing, Receipt/Intent schema validation, cryptographic preflight, and manifest integrity checks. Unit tests cover hostile archive cases and an end-to-end synthetic ZIP preflight. ZIP is a packaging convention, not a change to Receipt cryptographic semantics.

## P1 — Merchant ID canonical DNS syntax

Aligned the Payment Intent JSON Schema and semantic reference validator on canonical lowercase ASCII DNS hostname syntax for `dns:` Merchant IDs, including label boundaries and maximum hostname length. Added positive and negative semantic tests. This prevents malformed or ambiguous DNS identifiers from entering signed Intent vectors.

## P1 — Registry Namespace derivation vector

Extended the CP-REG-1 reference package with an exact Registry Namespace ABI preimage and known-answer vector. Python and JavaScript implementations now reproduce the deployment/chain-scoped Namespace ID, and the Foundry suite asserts the contract's constructor derivation formula. The JavaScript runner maps the vector's snake_case JSON fields explicitly to the implementation's camelCase API.

## P1 — Receipt archive binding hardening

The ZIP Receipt reader now rejects an archive that treats its own root `receipt.json` as an Evidence Manifest item and rejects unmanifested extra files. Added regression tests for both cases in addition to path traversal, duplicate names, symlinks, decompression bounds, and end-to-end preflight.

## P1 — Governance and project operations

Added proposed ADR-0005 for Merchant ID bootstrap options, with DNSSEC trust-anchor rollover and EVM verification cost research. Added proposed ADR-0006 comparing repository licensing models; neither ADR is accepted and no license has been selected. Added `SECURITY.md` as a draft vulnerability disclosure policy, while repository private-reporting settings and response ownership remain maintainer actions.

## P1 — Reproducible CI toolchain and artifacts

Pinned the primary Python, Node.js, Foundry, Solidity compiler, and direct cryptographic/schema dependency versions. CI now builds Registry artifacts and uploads the ABI/bytecode JSON artifacts under a commit-addressed name. The direct dependencies are pinned, but transitive dependencies and GitHub Actions major-version tags are not hash-locked; this is not a fully hermetic build.

## P1 — EVM Registry event decoder

Added `reference/registry_events.py` to decode all v0.1 Registry events from normalized EVM RPC log objects. It validates event signature topics, indexed topic counts, static ABI word lengths, address padding, uint widths, enum values, expected Registry contract address, block/transaction metadata, and removed-log status. Added adversarial unit tests. This enables deterministic comparison of Registry events with signed identity history and payment/claim snapshots, but does not authenticate the RPC response, block inclusion, canonicality, or finality.

## P1 — RPC Observation integrity validation

Added `schemas/rpc-observation.schema.json` and `reference/rpc_observation.py`. The validator checks the observation schema, canonical endpoint-origin shape, request SHA-256, raw-response SHA-256, strict JSON parsing (including duplicate-key rejection), and equality between the parsed response and the preserved raw bytes. E1 is enforced as the only output assurance level. Tests cover tampering and malformed observations. This establishes record integrity only; it does not prove that a provider response is true or that its source is independent.

## P1 — Slither static-analysis gate

Pinned Slither 0.11.6 in CI with `--fail-high` and uploaded the JSON detector report with the commit-addressed Registry build artifacts. The latest run analyzed two contracts with 102 detectors and emitted 12 non-high results: exact enum sentinel equality, `block.timestamp` expiry-cutoff comparisons, and versioned contract naming. An `uninitialized-local` warning was removed by explicitly initializing the replacement state sentinel. The remaining findings are documented and intentionally visible; the static-analysis pass is not an independent audit.

## P1 — EVM/TRON RPC-bound transfer evidence assembly

Added `reference/chain_evidence.py` to bind portable RPC Observation records to the offline transfer decoders. EVM assembly validates Chain ID, transaction receipt identity, receipt-to-block hash/height consistency, and unique transaction membership in the containing block. TRON assembly binds the transaction-body `txID` to the same-ID solidified TransactionInfo, checks the block number and successful execution receipt, then preserves canonical log ordinals. Malformed RPC hash fields fail closed. The adapter emits E1 and UNKNOWN source independence and never marks finality satisfied.

## P1 — Ethereum finalized-tag signal

The EVM evidence adapter can optionally consume an `eth_getBlockByNumber("finalized")` observation plus a canonical block-at-receipt-height observation. It checks that the receipt block is canonical at its height and is not above the returned finalized height. This is explicitly a single-provider finalized-tag signal, not an authenticated consensus proof or a finality PASS. The current Ethereum Chain Profile remains a candidate, so the output remains `finality_satisfied=false`. TRON solidified TransactionInfo is likewise retained as a provider signal only.

CI run [52326394091](https://github.com/34176454611/cloudchainpay-protocol/actions/runs/52326394091) passed the Python/schema suite, JavaScript and Go cryptographic vector runners, JSON validation, Solidity compilation, Foundry EVM tests and fuzz properties, Slither high-severity gate, reproducible Registry artifact upload, and Markdown lint (zero issues). This run validates repository behavior only; it does not establish live RPC truth, provider independence, frozen finality profiles, or production verification.

## P1 — Multi-source RPC evidence comparison

Added `reference/rpc_corroboration.py` and adversarial tests. The helper compares canonical commitments over ChainRef, transaction ID, block reference, and the full ordered transfer-candidate set across distinct source IDs and endpoint origins. Divergent snapshots produce CONFLICT; no majority-vote selection is performed. Source-independence classification is kept separate from payload matching. Caller-supplied provenance remains untrusted, so matching snapshots remain E1, never upgrade to E2, and cannot satisfy finality or production promotion gates. The previous CI failure was isolated to one duplicate blank line in this revision log; that formatting defect is corrected.

## P1 — Historical Merchant Signing Key authorization

Added `authorize_intent_signature` to the Merchant Identity reference module. It validates the complete signed identity history, selects the identity snapshot applicable to the Intent's declared `issued_at`, and verifies the signature against the historical authorized Ed25519 key while enforcing `valid_from` and supersession/revocation effective times. Adversarial tests cover unknown keys, not-yet-valid keys, and valid pre-rotation signatures. The helper explicitly leaves trusted timestamping, independent domain-control evidence, initial identity-anchor enrollment, and canonical Registry event/finality verification unresolved.

## Registry Claim History Verification

- Added `reference/registry_claim_verification.py` to bind decoded Registry registration and settlement-claim events to successful transaction receipts, enforce target Payment ID and Transfer Locator uniqueness within supplied Namespace history, check claim ordering and invalidation semantics, and return INDETERMINATE when history completeness, Namespace identity, or canonicality/finality gates are absent.
- Added adversarial tests for mismatched Payment ID/Transfer Locator/option/claimant, failed receipts, duplicate claims, cross-Payment-ID Transfer Locator reuse, invalidation, out-of-order events, and missing external gates.
- This helper returns CONSISTENT at most; it never returns VERIFIED and does not authenticate RPC sources, prove complete history, block inclusion, deployed Registry identity, canonicality, or finality.
