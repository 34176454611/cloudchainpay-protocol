# Revision Notes — v0.1 Third-Revision Work Branch

**Status:** In progress  
**Branch:** `protocol/v0.1-third-revision`  
**Base:** `main` at `4c7c6745f10418223c61e16ddce4d3f0a1671eb8`

## Scope of this branch

This branch is a controlled revision of the protocol-design repository. It is not a production release and must not be described as implementation-ready.

## Changes currently recorded

- Added ADR-0001 defining Registry Namespace-scoped uniqueness and distinguishing Deployment Authority, Administrative Authority, and Protocol Authority.
- Added ADR-0002 recording the chain-neutral multi-chain payment architecture and the distinction between Registry host chain and payment chains.
- Added ADR-0003 selecting Ethereum Mainnet as the target host network for the initial Registry deployment, without inventing a contract address or governance configuration.
- Reworked the README to reflect the accepted architecture decisions and accurately state unresolved implementation requirements.

## Important repository-state qualification

The twelve files under `docs/specs/v0.1/` are inherited from the original repository baseline on this branch. They have not yet all been reconciled against the complete revision backlog. The ADRs and README therefore record decisions, but do not by themselves prove that every normative specification clause has been updated consistently.

## Decisions retained

- Payment ID identifies a commercial payment obligation, not a transaction.
- A Payment ID can have at most one successful claim across its alternative payment options within one Registry Namespace.
- The Registry records merchant-authorized claims; an Independent Verifier independently evaluates external-chain evidence.
- Ethereum Mainnet is the selected Registry host network; the initial payment-network candidates are TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet.
- Exact payment Chain Profiles, asset identifiers, token addresses, decimals, and Finality Profile parameters remain open until independently checked and frozen.
- v0.1 account-based profiles are in scope; UTXO support is reserved for a future profile.
- No cross-Registry global uniqueness is claimed.

## Open implementation blockers

1. Byte-exact CP-ENC-1 encoding and cross-language test vectors.
2. Frozen JCS restrictions, Intent signing digest, domain separation, and Receipt signature profile.
3. Registry contract interface, ABI, compiler settings, deployment address, and governance/upgrade/pause/recovery model.
4. Exact chain anchors, token identifiers, decimals, allowlists, and versioned finality parameters.
5. Normative address Binding Profile and wallet/address lifecycle requirements.
6. Receipt content-hash and issuer-signature verification rules, evidence manifest semantics, and revalidation/revocation behavior.
7. Operational evidence-source independence thresholds and verifier conformance requirements.
8. Validated JSON Schemas, complete test vectors, and cross-language conformance tests.
9. License selection and independent security review.

## Validation boundary

No production deployment, independent audit, or complete protocol implementation is claimed by this branch. Any test result must identify exactly what code and properties it exercises; a passing reference-model test is not proof of cryptographic, RPC, finality, or contract correctness.
