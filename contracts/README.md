# CloudChainPay Registry Contract

**Status:** First-pass draft implementation; not audited or deployment-ready.  
**Target host:** Ethereum Mainnet (`eip155:1`) is the selected Registry Host network. No deployment is asserted.  
**Solidity:** 0.8.24, configured in `foundry.toml`.

## Scope

The repository contains both:

- `ICloudChainPayRegistryV0_1.sol`: the Solidity interface; and
- `CloudChainPayRegistryV0_1.sol`: a first-pass immutable implementation of that interface.

The implementation records merchant-authorized declarations. It does not verify merchant Ed25519 signatures, DNS/domain ownership, external payment-chain transactions, token events, Asset Profile authenticity, source independence, or payment-chain finality. Those checks belong to the Independent Verifier and its evidence adapters.

## Implemented contract behavior

- Deployment-scoped Registry Namespace ID bound to chain ID, contract address, schema version, and protocol version.
- Merchant-scoped Registry Authority registration, authority rotation, identity-record hash/version anchoring, and terminal revocation.
- Registration with a maximum of 16 alternative payment options.
- CP-REG-1 option commitment recomputation and ordered options commitment.
- Permanent chain-scoped recipient commitment reservations.
- Exclusive `expiresAt` cutoff and permissionless expiration.
- Merchant-authorized cancellation and invalidation.
- Atomic Payment ID replacement with same-Merchant and same-order-reference commitment checks.
- One accepted settlement claim per Payment ID and one owner per Transfer Locator hash in the Namespace.
- Invalidation retains Payment ID and Transfer Locator reservations.
- Read methods for registration, claim, replacement link, reservation owners, and merchant authority/identity history.

The contract does not itself derive the Payment ID, CP-RC-1 Recipient Commitment, CP-OR-1 Order Reference Commitment, or CP-TL-1 Transfer Locator. Callers supply the specified hashes; the Independent Verifier must independently recompute and compare them against the signed Intent and chain evidence.

## Accepted governance constraints

[ADR-0004](../docs/adr/ADR-0004-registry-immutability-and-governance.md) is Accepted for the v0.1 design:

- Non-proxy, non-upgradeable deployment.
- No global owner, administrator, guardian, pause, upgrade, or recovery authority.
- Deployer has no continuing privileged capability.
- Merchant authority is scoped to its own Merchant ID.
- A defective deployment is abandoned in favor of a new Registry Namespace; uniqueness does not carry over automatically.

These are design constraints, not a bytecode audit. Any deployment candidate must be checked against the accepted ADR and exact verified runtime bytecode.

## Critical deployment blocker: Merchant ID bootstrap

`registerMerchant` is first-come-first-served. The contract stores an opaque Identity Record hash but cannot prove DNS/domain control or validate the Identity Anchor signature. An attacker can register a victim's Merchant ID first and permanently occupy that authority slot in the Namespace.

Because ADR-0004 deliberately removes global recovery and administrator powers, this is a denial-of-service risk that cannot be repaired in place. The Registry MUST NOT be deployed until a non-custodial bootstrap mechanism is selected, specified, and independently reviewed. A verifier rejecting a fraudulent record after the fact does not prevent the initial slot from being squatted.

## Test coverage

`test/CloudChainPayRegistryV0_1.t.sol` contains deterministic EVM tests and fuzz properties for Merchant Identity Record version anchoring and authority lifecycle, permanent recipient and Transfer Locator reservations, exclusive expiration, claim invalidation, active and expired replacement semantics, atomic rollback when replacement registration fails, Payment ID uniqueness, and deployment-specific Namespace separation.

GitHub Actions runs Foundry tests with 512 fuzz cases per configured fuzz property. This is meaningful regression coverage, not exhaustive invariant testing, formal verification, gas review, static analysis, or an independent security audit.

## Reproducible build configuration

`foundry.toml` pins Solidity 0.8.24, Cancun EVM target, optimizer settings, via-IR compilation, and metadata/bytecode-hash behavior. A deployment review must reproduce and publish the exact compiler version, configuration, creation bytecode, runtime bytecode, and deployed code hash.

## Release boundary

The implementation is a research/reference artifact. No deployment, production readiness, security audit, or permission to deploy is implied. See [v0.1 Completion and Release Gates](../docs/RELEASE-GATES.md).
