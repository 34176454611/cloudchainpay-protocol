# AI Execution Backlog — Remaining Protocol Work

Status date: 2026-12-29  
Baseline: `protocol/v0.1-third-revision` synchronized to `main` at commit `febd90ee95502b7cba7586c37be28be063c7fe30`.

This backlog is an implementation plan, not a claim that the listed work is already complete. AI coding agents may execute items independently where dependencies permit. Update this file as work is completed, and attach commit IDs, test commands, and test results to each completed item.

## Non-negotiable protocol constraints

1. Preserve ADR-0004 exactly in substance: contracts are non-upgradeable; there is no global administrator and no global pause/resume authority; deployer authority is one-time and deployment-scoped; merchant authority is scoped to that merchant's own Merchant ID.
2. Do not introduce proxy upgrades, privileged rescue paths, global allowlists/denylists, global emergency controls, or any equivalent hidden administrative power.
3. A severe vulnerability response is migration to a newly deployed Namespace. Do not silently transfer uniqueness or authority from a retired Namespace into a replacement Namespace.
4. Do not weaken signature, domain-separation, replay-protection, evidence-independence, or canonical-chain verification requirements to make tests pass.
5. Do not claim that caller-supplied provenance assertions are independently authenticated evidence.
6. Do not deploy contracts, publish a release, merge unrelated branches, or make irreversible production configuration choices without explicit human authorization.
7. Keep protocol specifications, schemas, reference implementations, Solidity, SDKs, and test vectors mutually consistent. Prefer small, reviewable commits and batch related edits to avoid unnecessary CI runs.

## P0 — Complete the Independent Verifier

- [ ] Implement the end-to-end verifier orchestration that consumes a Payment Intent, the applicable Merchant Identity Record history, Registry Claim/event evidence, Payment Receipt, chain/asset profile, and independently collected RPC/chain observations.
- [ ] Define and document a deterministic input bundle format, including versioning, evidence provenance metadata, and explicit treatment of missing or unavailable evidence.
- [ ] Connect existing intent signature verification, historical merchant-key authorization, Registry claim verification, receipt signature/commitment validation, transfer matching, chain evidence corroboration, and profile resolution into one coherent verification pipeline.
- [ ] Enforce cross-object equality constraints: Merchant ID, Intent hash, Payment ID, Registry Namespace, claimant/recipient, asset, amount, transfer locator, option identifiers, and relevant chain identifiers must agree wherever the protocol binds them.
- [ ] Distinguish invalid, conflicting, incomplete, unavailable, and unverifiable evidence. Do not collapse uncertainty into success or a generic boolean.
- [ ] Produce a stable machine-readable verification report conforming to `schemas/verification-report.schema.json`, with per-check results, evidence references, failure codes, and verifier/spec version.
- [ ] Make verification deterministic and reproducible from an archived evidence bundle, without relying on mutable remote state during offline re-verification.
- [ ] Add positive, negative, boundary, malformed-input, and partial-evidence integration tests. Include conflicting RPC observations and stale/forked chain data.
- [ ] Add a documented CLI or callable entry point for the reference verifier, with exit codes suitable for automation.
- [ ] Add a complete end-to-end fixture and document exactly which trust assumptions remain external to the verifier.

Acceptance: one command verifies a complete fixture and emits a schema-valid report; tampering with any bound field or required signature causes the appropriate non-success result; incomplete evidence never yields a fully verified result.

## P0 — Merchant identity and registration trust

- [ ] Implement independent verification of domain-control evidence using actual HTTPS and/or DNS TXT observations, including challenge freshness, exact hostname binding, redirect policy, TLS/hostname validation, and evidence capture.
- [ ] Specify replay-resistant challenge generation, expiry, and one-time consumption for domain-control proofs.
- [ ] Design and implement first-registration anti-squatting controls for Merchant ID allocation. Address competing registrations, front-running, abandoned challenges, and recovery from interrupted registration.
- [ ] Specify the initial identity-anchor trust bootstrap: who or what is trusted at first registration, how the trust root is provisioned, and how verifiers obtain and pin it. Keep the trust boundary explicit.
- [ ] Verify Registry identity events against canonical contract address, chain ID, transaction receipt, event signature/topics/data, block hash, and finality policy.
- [ ] Define reorganization handling and the point at which an identity event is considered sufficiently final for each supported chain profile.
- [ ] Test key rotation, revocation, supersession, delayed publication, out-of-order history, duplicate events, malicious domain changes, and compromised historical keys.
- [ ] Preserve the limitation that an Intent's declared `issued_at` is not itself a trusted timestamp unless a separately specified trusted timestamp mechanism is added.
- [ ] Document the difference between cryptographic signature validity, domain control, identity-anchor trust, and canonical Registry inclusion; do not conflate them.

Acceptance: an independent verifier can validate a complete identity-registration and key-history evidence package without trusting the merchant's own assertion alone, and returns an explicit indeterminate/failure result when required bootstrap or canonical-chain evidence is absent.

## P0 — Chain and Asset Profile governance

- [ ] Audit `schemas/chain-profile.schema.json`, `schemas/asset-profile.schema.json`, profile resolution, and all candidate profile files for consistent identifiers and validation rules.
- [ ] Define the profile lifecycle: candidate, reviewed, frozen/approved, deprecated, and revoked; specify who may propose changes and how clients pin profile versions.
- [ ] Bind chain identity to authoritative chain identifiers and genesis/checkpoint information where appropriate; do not rely on a display name or chain ID alone where ambiguity is possible.
- [ ] Bind each token profile to the exact network, contract address, token standard, decimals, and relevant transfer semantics.
- [ ] Validate decimals and token metadata against independently obtained on-chain evidence; handle proxy tokens, non-standard return values, fee-on-transfer behavior, rebasing, blacklist/freeze controls, and other transfer anomalies explicitly.
- [ ] Add profile integrity hashes/versioning and deterministic profile selection rules. A verifier must not silently substitute a newer profile for the profile referenced by an Intent or Receipt.
- [ ] Add tests for wrong-chain, wrong-contract, wrong-decimals, duplicate profile IDs, profile substitution, deprecated profiles, and unsupported token behavior.
- [ ] Keep candidate chain/asset entries clearly marked as candidates until the required independent review and human approval are complete.

Human decision required before production freeze: select the actual supported networks and assets, and approve their production profile values. AI agents may prepare evidence and candidate profiles but must not make this business/protocol decision.

Acceptance: profiles are reproducibly validated and pinned; unsupported or ambiguous chain/asset combinations fail closed; no candidate is represented as production-approved without explicit approval.

## P1 — Registry and evidence adversarial assurance

- [ ] Expand adversarial tests for forged Registry events, wrong contract addresses, wrong chain IDs, altered topics/data, transaction/receipt mismatch, non-canonical blocks, reorgs, insufficient confirmations, and malicious RPC responses.
- [ ] Test RPC source independence and corroboration against shared infrastructure, shared operators, common upstreams, stale caches, and correlated failure modes.
- [ ] Verify that quorum/corroboration logic cannot be satisfied by duplicated identities or multiple endpoints backed by the same provider where independence is required.
- [ ] Add replay tests across Namespace, chain, merchant, payment, and protocol-version boundaries.
- [ ] Test duplicate claims, race conditions, transaction replacement, nonce reuse, and conflicting observations.
- [ ] Review all hash preimages, ABI encodings, canonical JSON rules, integer widths, address normalization, and domain separation against cross-language vectors.
- [ ] Add mutation/property-based tests for parsers, schemas, signature verification, receipt validation, transfer matching, and Registry state transitions.
- [ ] Review denial-of-service exposure from unbounded arrays, oversized evidence bundles, RPC pagination, malformed payloads, and expensive cryptographic inputs.

Acceptance: each threat has a documented test and expected verifier/contract behavior; no test bypasses the production validation path.

## P1 — Independent implementation and security review

- [ ] Add a second independent implementation or interoperability harness for critical verification paths, especially the end-to-end verifier and canonical evidence interpretation.
- [ ] Run cross-language vectors for Python, JavaScript, Go, and Solidity wherever applicable; add missing vectors rather than relying on implementation-specific tests.
- [ ] Review Solidity storage layout, access control, reentrancy assumptions, arithmetic, event semantics, gas bounds, and deployment bytecode reproducibility.
- [ ] Commission an external independent Solidity/security audit before production deployment; track findings, severity, remediation commits, and retest evidence.
- [ ] Perform a protocol-level threat model review covering merchant impersonation, identity-anchor compromise, malicious RPCs, chain reorganization, replay, receipt forgery, and Namespace migration.
- [ ] Add a coordinated vulnerability disclosure and security-response process consistent with the immutable/no-global-admin governance model.
- [ ] Do not label the protocol production-ready solely because static analysis and unit tests pass.

Acceptance: audit findings are resolved or explicitly risk-accepted by an authorized human; the audit report and remediation evidence are retained.

## P1 — Operational reliability and recovery

- [ ] Specify RPC outage, provider disagreement, rate limiting, timeout, and retry behavior without treating unavailable evidence as proof of failure or success.
- [ ] Define evidence archival, retention, integrity checks, and reproducible offline verification procedures.
- [ ] Test interrupted workflows, duplicate submissions, process restarts, partial archives, corrupted archives, and recovery from inconsistent local state.
- [ ] Define monitoring signals and operational runbooks that do not depend on privileged protocol-level pause or upgrade controls.
- [ ] Document Namespace retirement and migration procedures, including user communication, new Namespace initialization, and explicit non-inheritance of old uniqueness state.
- [ ] Define backup/restore procedures for off-chain evidence and identity history while preserving cryptographic integrity and privacy requirements.

Acceptance: documented fault-injection tests demonstrate deterministic recovery and safe handling of unavailable/conflicting evidence.

## P1 — Developer tooling and integration

- [ ] Provide a stable reference CLI/API for creating and validating Payment Intents, Merchant Identity Records, Receipts, evidence bundles, and verification reports.
- [ ] Add SDKs or clearly scoped reference packages for the selected implementation languages; keep canonical serialization and crypto behavior aligned with test vectors.
- [ ] Add examples for merchant onboarding, key rotation/revocation, payment initiation, receipt issuance, claim registration, and independent verification.
- [ ] Add local development instructions, pinned toolchain/dependency versions, reproducible build steps, and a clean-environment CI reproduction guide.
- [ ] Define compatibility/versioning rules for schemas, profiles, SDKs, contracts, and protocol revisions.
- [ ] Add API/CLI negative examples showing invalid signatures, stale identity history, wrong assets, conflicting RPC evidence, and incomplete verification.

Acceptance: a new developer can run the complete example and reproduce the expected verification report using only documented steps.

## P2 — Documentation, conformance, and release engineering

- [ ] Review every v0.1 specification for normative language, cross-reference correctness, terminology consistency, and agreement with executable behavior.
- [ ] Complete conformance vectors for all normative requirements and ensure each vector is consumed by at least one independent implementation.
- [ ] Review `docs/RELEASE-GATES.md` and convert each release gate into an automated check or a clearly assigned human sign-off.
- [ ] Fix the current Markdown lint failure on baseline commit `febd90ee95502b7cba7586c37be28be063c7fe30`; record the exact lint command and clean result.
- [ ] Run the full CI suite from a clean checkout and record the exact commit SHA, workflow run URL, tool versions, and results.
- [ ] Verify reproducible Solidity artifacts and checksum stability from a clean environment.
- [ ] Review licensing status, third-party dependency licenses, notices, and repository security reporting instructions.
- [ ] Prepare release notes, migration notes, known limitations, and a clear non-production warning until all production gates are satisfied.
- [ ] Do not create a release, publish packages, deploy contracts, or announce production support without explicit human approval.

Acceptance: every release gate has evidence and an owner; all automated checks pass on the release candidate; external audit and human sign-offs are complete before production release.

## Suggested execution order for AI agents

1. Fix and rerun baseline Markdown lint; do not mix unrelated cleanup with protocol changes.
2. Complete the end-to-end Independent Verifier using existing modules and schemas.
3. Complete identity evidence verification and Registry canonical inclusion/finality checks.
4. Complete adversarial tests for the verifier, Registry events, RPC corroboration, and replay boundaries.
5. Finish profile lifecycle tooling and prepare candidate chain/asset evidence for human review.
6. Complete SDK/CLI, examples, conformance vectors, and operational documentation.
7. Run independent security review and close all release gates.

## Agent completion report template

For every completed task, report:

- Task IDs and files changed.
- Commit SHA(s).
- Exact commands executed.
- Test and CI results, including failures.
- Security/trust assumptions introduced or changed.
- Remaining limitations and follow-up tasks.

Never mark a task complete based only on code being written. Completion requires tests and documentation evidence.