# Draft Registry Contract Interface

**Status:** Draft interface and first-pass implementation; not audited or deployment-ready.  
**Target host:** Ethereum Mainnet (selected target network only; no deployment is asserted).  
**Interface:** `ICloudChainPayRegistryV0_1.sol`

This interface is a discussion artifact for the Registry boundary. It is not an implementation, audited contract, ABI freeze, or deployment recommendation.

## Intended invariants

- The Registry is hosted on Ethereum Mainnet, independently of payment networks.
- A Registry Namespace is tied to a specific deployment instance and schema/version context.
- Payment ID uniqueness and Transfer Locator uniqueness are scoped to that Namespace.
- Payment Intent options are alternatives. A Payment ID may have at most one successful claim across all options.
- Claim acceptance records an authorized merchant declaration. The contract does not verify an external-chain transaction, event, recipient, asset, amount, or finality.
- Registry Authority is distinct from the Ed25519 Merchant Signing Key and Receipt Issuer Key.
- Registration and claim operations must preserve historical records and enforce both uniqueness keys atomically.

## Deliberately unresolved

Before this interface can become normative, the project must specify and test:

- Exact canonical hashing of option commitments and Transfer Locator. Payment ID, CP-RC-1 recipient commitment, and CP-OR-1 order reference commitment byte encodings are specified in the protocol documents.
- Implement the permanent CP-RC-1 reservation map: key by the chain-scoped canonical recipient commitment (AssetRef excluded), allow repeated commitments only for the same Payment ID, and reject cross-Payment-ID reuse atomically.
- The Registry cannot independently prove that a supplied recipient commitment matches the signed recipient string; an Independent Verifier MUST recompute CP-RC-1 before VERIFIED.
- Implement the normative registration, exclusive expiration cutoff, cancellation, invalidation, atomic replacement, claim, and historical uniqueness semantics in CCP-SPEC-006 Section 19.
- Implement and test that invalidated claims continue to consume Payment ID and Transfer Locator uniqueness.
- Merchant authority recovery behavior; no recovery is implied by this interface.
- Deployment, administrative, protocol-governance, pause, upgrade, and emergency powers.
- Event versioning, storage layout, ABI compatibility, gas bounds, and reorganization handling on the Registry Host.
- Solidity compiler version, build reproducibility, formal verification, and security audit.

## Important limitation

The draft interface uses hash commitments for option and Transfer Locator values. Their canonical preimages remain unresolved. A caller cannot safely invent these hashes; a future normative Registry Encoding Profile and cross-language test vectors must define them. CP-RC-1 recipient and CP-OR-1 order-reference commitments are defined separately in the protocol specifications.

The interface MUST NOT be deployed or advertised as a production Registry.

The draft interface now exposes `orderReferenceHash`, `replacesPaymentIdHash`, permissionless expiration, cancellation/invalidation, atomic replacement, and reservation-owner queries. It remains an interface draft only; none of these methods is implemented or deployed by this repository.

## Accepted governance profile

[ADR-0004](../docs/adr/ADR-0004-registry-immutability-and-governance.md) is **Accepted**. The v0.1 initial Registry profile is a non-proxy immutable deployment with no global owner, admin, guardian, pause, upgrade, or recovery authority. The Solidity file remains an interface draft only; compiling it does not enforce immutability or prove that a future deployment has no privileged bytecode paths. A production deployment MUST be checked against verified runtime bytecode and the accepted governance ADR.


## Draft implementation added

`CloudChainPayRegistryV0_1.sol` now provides a first Solidity implementation of the interface, including merchant-scoped authority registration/rotation/revocation, Payment ID and recipient reservation uniqueness, CP-REG-1 option commitments, exclusive expiration, cancellation/invalidation, atomic replacement, and one-claim-per-Payment-ID/Transfer-Locator behavior.

The implementation is intentionally not production-ready. It does not verify merchant Ed25519 signatures, DNS/domain identity, external-chain transfers, Asset Profile authenticity, or finality. The initial merchant authority slot is first-come-first-served; `identityRecordHash` is opaque and is not checked by the contract. A verifier must validate the off-chain identity binding. Authority-slot squatting is a denial-of-service risk and a deployment blocker until the identity bootstrap process is independently reviewed.

The contract has no owner/admin, pause, upgrade, or recovery surface, consistent with accepted ADR-0004. This also means a deployed defect cannot be patched in place. No contract deployment is authorized or claimed.

## Executable EVM tests

The repository includes a Foundry test suite at `test/CloudChainPayRegistryV0_1.t.sol` covering Merchant Identity Record version anchoring, authority rotation/revocation, permanent recipient and Transfer Locator reservations, exclusive expiry, settlement claim invalidation, active/expired replacement, and replacement rollback atomicity. CI runs `forge test` using the pinned Solidity compiler version in `foundry.toml`.

The suite includes deterministic state-transition tests and fuzz properties for permanent recipient reservation, Transfer Locator uniqueness, Payment ID uniqueness, and Namespace separation. CI runs 512 fuzz cases per fuzz test. This is not exhaustive invariant coverage, formal verification, gas audit, or independent security review.

## Reproducible compiler configuration

`foundry.toml` pins Solidity 0.8.24, Cancun EVM target, optimizer settings, via-IR compilation, and metadata/bytecode-hash behavior. Any future deployment review MUST reproduce and publish the exact compiler version, configuration, creation bytecode, runtime bytecode, and deployed code hash. The current CI compilation is a syntax/build check, not a deployment artifact approval.
