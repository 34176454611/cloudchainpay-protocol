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

## Technical research update — 2026-12-28

Option A is technically plausible, but its operational and governance consequences are more substantial than the initial alternatives table suggests.

### On-chain DNSSEC feasibility

ENS provides a production precedent for proving DNS TXT records on Ethereum with an on-chain DNSSEC oracle. Its documentation states that submitting an on-chain DNSSEC proof can require up to a few million gas and that not all top-level domains support DNSSEC. ENS also documents an off-chain proof-fetching path (CCIP Read) where the proof is still verified on-chain; the gateway is a data-availability dependency, not the cryptographic trust anchor.

References:

- ENS DNS registrar and DNSSEC overview: [ENS DNS registrar and DNSSEC overview](https://docs.ens.domains/registry/dns/)
- ENSIP-17 gasless DNS resolution: [ENSIP-17 gasless DNS resolution](https://docs.ens.domains/ensip/17/)
- ENS DNSSEC oracle source: [ENS DNSSEC oracle source](https://github.com/ensdomains/ens-contracts/tree/staging/contracts/dnssec-oracle)

### Root trust-anchor rollover is a critical immutable-contract problem

The IANA root KSK rollover to KSK-2024 took effect on 11 October 2026. A verifier that continues to trust only the previous root KSK cannot validate the new root DNSKEY RRset. ENS's earlier DNSSEC oracle had fixed trust anchors and could no longer validate proofs after the old key stopped signing; ENS therefore proposed replacing the oracle/registrar and introducing DAO-updatable anchors.

References:

- IANA DNSSEC trust anchors and rollover schedule: [IANA DNSSEC trust anchors and rollover schedule](https://www.iana.org/dnssec/files)
- ENS proposal for the 2026 root KSK rollover: [ENS proposal for the 2026 root KSK rollover](https://docs.ens.domains/dao/proposals/7.13/)
- ENS proposal discussion and deployment details: [ENS proposal discussion and deployment details](https://discuss.ens.domains/t/executable-upgrade-dnssec-oracle-and-registrar-fro-the-2026-root-ksk-rollover/22497)

This is directly relevant to ADR-0004. A fixed trust anchor in an immutable CloudChainPay Registry would eventually become stale. Replacing the Registry would create a new Namespace and would not inherit the old Merchant ID/payment uniqueness state. Allowing an administrator or DAO to update anchors would conflict with the accepted no-global-admin/no-upgrade model.

### RFC 5011 as a possible non-admin rollover mechanism

RFC 5011 defines automated DNSSEC trust-anchor updates, including a 30-day add hold-down (or the original TTL expiry, if longer), repeated validated observations, and revocation handling. A deterministic, permissionless on-chain implementation could in principle encode this state machine into immutable bytecode instead of relying on a mutable administrator.

Reference: [RFC 5011](https://www.rfc-editor.org/rfc/rfc5011.html)

This is a research candidate, not a completed design. The contract would need to authenticate the full DNSSEC chain, preserve validated DNSKEY RRset observations and their ordering, enforce hold-down rules, support the required DNSSEC algorithms/digests, and define failure behavior for trust-anchor compromise, algorithm deprecation, and exceptional root-key recovery. Chain timestamps alone do not prove that a resolver observed two independent DNSKEY RRsets; the proof format and replay rules must be specified and tested.

### Cryptographic gas improvements do not remove the whole problem

Ethereum's P-256 precompile materially reduces the cost of P-256 signature verification, and ENS has integrated it into DNSSEC work. This does not establish that all DNSSEC algorithms used by the root and delegated zones are cheap or supported. RSA verification, RRset parsing, chain-of-trust processing, proof size, and total transaction gas still require measurements against the exact supported algorithm set.

References:

- ENS discussion of EIP-7951 and DNSSEC verification: [ENS discussion of EIP-7951 and DNSSEC verification](https://discuss.ens.domains/t/updating-dnssec-verification-with-eip-7951/21754)
- ENS 2026 DNSSEC proposal's supported algorithm and trust-anchor details: [ENS 2026 DNSSEC proposal's supported algorithm and trust-anchor details](https://discuss.ens.domains/t/pq-guidance-for-v2-native-dnssec-implementation/22570)

### Identity-profile mismatch

The current v0.1 Merchant Identity Record requires both HTTPS and DNS TXT challenge evidence. An on-chain DNSSEC proof authenticates DNS records; it does not by itself validate an HTTPS/TLS response. The maintainer must decide whether HTTPS remains a separate off-chain verifier predicate, whether the bootstrap proof is DNSSEC-only, or whether a different challenge protocol is adopted. The two methods MUST NOT be described as jointly verified by a DNSSEC proof alone.

### Preliminary conclusion

Option A remains the most compatible research direction for a permissionless DNS Merchant ID, but it is not ready for acceptance. A concrete prototype must demonstrate: current root trust-anchor initialization; RFC 5011-compatible rollover without an administrator; exact TXT challenge binding to Merchant ID, Registry Namespace, and Registry Authority; supported DNSSEC algorithm coverage; measured worst-case gas; front-running/replay resistance; and independent verifier reproduction. If any of these cannot be achieved under ADR-0004, the maintainer must choose a different identity namespace or explicitly revise the governance model. The current first-come-first-served implementation remains a deployment blocker.

## Decision record

No option is accepted by this ADR. The current first-come-first-served contract MUST NOT be deployed as a production Registry while this issue remains unresolved. The implementation and tests intentionally preserve the observed squatting behavior so it remains visible rather than being mistaken for a solved problem.

The maintainer must approve a specific option and its trust assumptions before this ADR can move to Accepted and before the Registry deployment gate can close.
