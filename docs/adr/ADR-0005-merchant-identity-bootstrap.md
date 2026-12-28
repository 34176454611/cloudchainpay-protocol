# ADR-0005: Merchant Identity Bootstrap for the Initial Registry

- **Status:** Proposed — maintainer decision required
- **Date:** 2026-12-28
- **Scope:** Initial v0.1 Ethereum Mainnet Registry
- **Related decisions:** ADR-0004 (immutable Registry and no global administrator)
- **Related specifications:** CCP-SPEC-003, CCP-SPEC-006, CCP-SPEC-007

## Context

The current Solidity implementation allows the first caller of `registerMerchant(merchantIdHash, identityRecordHash)` to occupy a Merchant ID authority slot. The contract stores the Identity Record hash but does not validate its signature or prove control of the DNS name represented by the Merchant ID.

A later verifier can reject a fraudulent identity record, but this does not restore the legitimate merchant's ability to register that Merchant ID in the same Namespace. The current behavior therefore permits permanent first-registration squatting and denial of service.

ADR-0004 intentionally excludes a global administrator, recovery authority, pause, and upgrade mechanism. Adding an undisclosed privileged registrar or recovery role would contradict that accepted governance decision.

## Requirements

A production bootstrap mechanism must:

1. Bind the canonical Merchant ID to the initial Registry Authority address and the exact Identity Anchor/Identity Record commitment.
2. Prevent an unrelated party from winning registration by front-running or submitting an arbitrary identity hash.
3. Bind the proof to the target Registry Namespace, host chain, protocol version, and a fresh challenge to prevent replay.
4. Define proof expiry, revocation, key rotation, domain transfer, and DNSSEC trust-anchor/key rollover behavior.
5. Preserve the no-global-admin and no-recovery constraints in ADR-0004, or explicitly propose an amendment rather than silently adding privileged powers.
6. Be independently reproducible by Verifiers and covered by adversarial tests.
7. State all remaining trust assumptions; a verifier's later rejection is not a substitute for preventing initial slot occupation.

## Alternatives

### A. Verify DNSSEC proofs on-chain

The merchant publishes a challenge record under its DNS name. The registration transaction supplies a DNSSEC proof chain and the contract verifies it against a pinned trust anchor before accepting the Merchant ID and authority binding.

**Advantages:** Potentially permissionless and does not require a trusted registrar quorum.

**Costs and risks:** DNSSEC proof verification is complex and potentially expensive; supported algorithms and proof formats must be tightly scoped. The root trust anchor and rollover policy become part of the immutable contract's security model. A trust-anchor update cannot be installed in place under ADR-0004; a new Namespace may be required. This approach requires technical feasibility research, an audited verifier implementation, gas bounds, and extensive adversarial tests before adoption.

### B. Threshold identity attestations

A configured quorum of independent identity attestors signs a statement binding the DNS Merchant ID, Registry Authority address, challenge, and Identity Record hash.

**Advantages:** More practical to implement and can use independently operated attestors.

**Costs and risks:** Introduces a trust committee, signer selection, threshold, key rotation, compromise, equivocation, and availability assumptions. If the contract must accept a mutable signer set, that conflicts with the immutable/no-global-admin profile unless a new immutable attestor epoch or a new ADR is approved. A fixed signer set is difficult to rotate safely.

### C. Use an on-chain name system as the Merchant ID anchor

Replace or supplement DNS Merchant IDs with an identifier whose ownership and resolver state can be checked directly on the Registry Host chain, such as a chain-native naming system.

**Advantages:** Contract-verifiable ownership avoids relying on off-chain DNS observations during initial registration.

**Costs and risks:** Changes the Merchant ID namespace and identity semantics, introduces dependence on the selected naming system and its resolver/governance model, and requires migration and interoperability rules. DNS names would no longer be the sole canonical identity form.

### D. Permissioned registrar

A designated registrar authorizes initial Merchant ID registration.

**Advantages:** Simple contract and verifier implementation.

**Costs and risks:** Creates a centralized authority that can censor or mis-authorize merchants. It conflicts with the current permissionless/non-custodial positioning and the no-global-administrator decision unless the maintainer explicitly changes that governance model. Not recommended for the current baseline.

### E. Keep first-come-first-served registration

This is the current implementation.

**Advantages:** Minimal contract complexity and no registrar role.

**Costs and risks:** Permanent Merchant ID squatting remains possible. This is not acceptable for a production Registry and is not recommended.

## Preliminary engineering direction

Research Option A (on-chain DNSSEC proof verification) first because it is the closest fit to DNS-based Merchant IDs and ADR-0004's no-global-admin constraint. This is a research direction, not an accepted decision or a claim that a secure, gas-bounded implementation is already available.

If on-chain DNSSEC verification is not viable, the maintainer must choose whether to change the Merchant ID namespace (Option C) or explicitly accept and govern a threshold-attestation trust model (Option B). Option D requires a material governance amendment. Option E must remain a deployment blocker.

## Decision record

No option is accepted by this ADR. The current first-come-first-served contract MUST NOT be deployed as a production Registry while this issue remains unresolved. The implementation and tests intentionally preserve the observed squatting behavior so it remains visible rather than being mistaken for a solved problem.

The maintainer must approve a specific option and its trust assumptions before this ADR can move to Accepted and before the Registry deployment gate can close.
