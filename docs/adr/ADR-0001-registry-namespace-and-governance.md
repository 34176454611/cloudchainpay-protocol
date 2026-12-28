# ADR-0001: Registry Namespace and Governance

- **Status:** Accepted
- **Decision date:** 2026-12-28
- **Scope:** CloudChainPay Protocol v0.1
- **Related specifications:** 01, 06, 07, 08, 11

## Context

Payment ID and Transfer Locator uniqueness require a precisely defined coordination boundary. Independent Registry deployments cannot be assumed to share state or provide global uniqueness. Registry governance also creates trust assumptions that must not be hidden behind the term "decentralized".

## Decision

1. A Registry Namespace is identified by the specific Registry deployment instance, its host chain, contract address, and protocol/deployment version.
2. v0.1 guarantees uniqueness only within one Registry Namespace. It makes no global uniqueness guarantee across independent Registries.
3. Within a Namespace, a Payment ID may have at most one successful settlement claim, and a Transfer Locator may be claimed at most once, subject to the Registry's atomic state-transition rules.
4. A Registry records merchant-authorized claims. It does not independently establish that an external-chain transfer occurred. Independent Verifiers must inspect the relevant payment chain.
5. The protocol distinguishes:
   - **Deployment Authority:** the actor or process that deploys the Registry.
   - **Administrative Authority:** the account or mechanism with operational permissions such as pause, upgrade, or recovery, if any.
   - **Protocol Authority:** the process that publishes and governs protocol specifications and profiles.
6. An immutable contract is not, by itself, proof of decentralization. Governance, key custody, upgrade paths, pause powers, and recovery procedures must be disclosed.
7. The v0.1 deployment must document whether privileged functions exist and the exact authority controlling each one. No default administrative arrangement is implied by this ADR.

## Consequences

- Clients and Receipts MUST identify the Registry Namespace used for a claim.
- Verifiers MUST NOT infer cross-Namespace uniqueness.
- If the selected Registry becomes unavailable, clients MUST NOT silently switch to another Registry while claiming continuity of uniqueness.
- Registry governance and deployment parameters remain deployment-specific configuration, not universal protocol constants.

## Unresolved deployment parameters

The following are not decided by this ADR: Registry contract address, deployer account, administrative account, upgradeability, pause authority, recovery process, and verified deployment bytecode. These MUST be frozen and published before a production deployment.
