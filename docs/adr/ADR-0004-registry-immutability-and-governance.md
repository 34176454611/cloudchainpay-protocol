# ADR-0004: Initial Registry Immutability and Governance Profile

- **Status:** Accepted
- **Decision date:** 2026-12-28
- **Scope:** CloudChainPay Protocol v0.1 initial Ethereum Mainnet Registry
- **Related specifications:** 01, 06, 07, 08, 11
- **Related ADRs:** ADR-0001, ADR-0003

## Context

ADR-0001 accepted the Registry Namespace boundary and distinguished Deployment Authority, Administrative Authority, and Protocol Authority. ADR-0003 selected Ethereum Mainnet as the initial Registry Host. Neither decision selected an upgrade, pause, recovery, or persistent administrative model.

The initial Registry is a coordination and merchant-claim record. A privileged administrator could alter the trust model by pausing claims, changing code, releasing reservations, or rewriting authorization state. Conversely, an immutable Registry cannot be patched or paused if a critical vulnerability is found.

## Accepted Decision

The recommended v0.1 initial Registry profile is:

1. **Immutable deployment:** deploy the Registry as a non-proxy contract. No upgrade function, implementation slot, delegatecall upgrade path, or self-destruction mechanism is permitted.
2. **No global Administrative Authority:** the deployed contract has no owner, superuser, guardian, pauser, upgrader, or recovery administrator.
3. **No global pause:** v0.1 has no privileged or permissionless global pause switch. This avoids an undisclosed actor being able to freeze all registrations and claims, but leaves incident response to client-side cessation of use.
4. **Deployment Authority is deploy-only:** the deployer may choose the deployment transaction and constructor configuration, but has no continuing privileged authority after deployment.
5. **Protocol Authority is off-chain only:** specification maintainers may publish versioned documents and profiles but have no on-chain power to alter a deployed Namespace.
6. **Merchant Registry Authority is scoped per Merchant ID:** it may perform only the merchant-scoped registration, claim, cancellation, invalidation, and replacement actions defined by CCP-SPEC-006. It cannot modify another Merchant ID's records or release permanent uniqueness reservations.
7. **No automatic migration:** a replacement Registry deployment creates a new Registry Namespace. It does not inherit Payment ID, RecipientCommitment, or Transfer Locator uniqueness from the old Namespace.
8. **Incident response:** if a deployed Namespace is compromised or materially defective, clients SHOULD stop creating new registrations against it. They MUST NOT silently redirect existing Payment Intents to a new Namespace. Existing Receipts and historical records remain tied to the original Namespace and require independent historical verification.

## Namespace Descriptor

After deployment, the Registry Namespace descriptor SHOULD bind at least:

- Registry Host ChainRef (eip155:1 for Ethereum Mainnet);
- Registry contract address;
- Registry protocol/deployment version;
- deployed runtime bytecode hash;
- deployment transaction and block reference.

The Namespace identity MUST be derived from the specific deployment instance. A new contract address, runtime code hash, host chain, or deployment version creates a distinct Namespace. The descriptor MUST be included in registration and Receipt references.

## Authority Matrix

| Authority | v0.1 initial profile |
|---|---|
| Deployment Authority | One-time deployer; no persistent admin capability |
| Administrative Authority | None |
| Protocol Authority | Off-chain specification/profile publication only |
| Merchant Registry Authority | Per-Merchant ID, narrowly scoped |
| Emergency Pause Authority | None |
| Upgrade Authority | None |
| Recovery Authority | None |

## Consequences and Residual Risks

- No hidden administrator can rewrite, release, or pause Registry state.
- The contract is not thereby decentralized; deployment concentration, RPC dependencies, chain governance, and merchant authority remain trust assumptions.
- A critical contract bug cannot be patched in place. A new Namespace is required.
- A new Namespace has independent uniqueness scope. Cross-Namespace duplicate registrations are possible and MUST be disclosed.
- No pause means a vulnerability may continue to be exploitable until users stop interacting with the contract.
- Users and Verifiers must pin the exact Namespace descriptor, not merely a project name or official website.

## Alternatives Considered

### Upgradeable proxy with multisig and timelock

Rejected for the proposed v0.1 baseline because no governance signers, threshold, timelock duration, emergency powers, or recovery process have been selected. An upgradeable profile could be introduced by a later ADR with explicit signer identities, quorum, delay, event history, and user exit policy.

### Immutable contract with emergency guardian pause

Not selected for the proposed baseline because the guardian would possess a global censorship/freeze capability. Adding such a role requires an explicit governance and key-custody decision.

### Automatic migration to a replacement Registry

Rejected because uniqueness cannot be preserved across independent Registry state without a verifiable migration protocol. A new deployment is a new Namespace.

## Approval Record

**Decision:** Approved by the project maintainer on 2026-12-28.

The accepted v0.1 governance profile is normative for the initial Registry design. This approval does not authorize production deployment, certify an implementation, or constitute a security audit.
