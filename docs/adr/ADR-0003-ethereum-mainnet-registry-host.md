# ADR-0003: Ethereum Mainnet as the Initial Registry Host

- **Status:** Accepted
- **Decision date:** 2026-12-28
- **Scope:** CloudChainPay Protocol v0.1
- **Related specifications:** 01, 06, 09, 11

## Context

The protocol requires an explicit initial Registry host so that Registry Namespace semantics and deployment planning have a concrete reference point. This choice must not constrain which payment chains can be verified.

## Decision

1. Ethereum Mainnet is selected as the target host network for the initial v0.1 Claim Registry deployment.
2. The Registry host chain is independent of the payment chain. Supported payment transfers may be observed on other chains under their respective Chain Profiles.
3. The initial Registry Namespace will be determined by the specific Registry deployment instance on Ethereum Mainnet, including its contract address and protocol/deployment version.
4. Namespace-scoped uniqueness applies only within that Registry Namespace. This decision does not create global uniqueness across other Registry deployments.
5. The Independent Verifier remains responsible for independently querying and evaluating the payment chain. The Ethereum Registry does not verify external-chain transfers.
6. If the Ethereum Registry is unavailable, clients MUST NOT automatically switch to another Registry and claim that the original Namespace's uniqueness guarantees are preserved.
7. The Registry Authority account belongs to the Registry deployment and governance model. It MUST NOT be conflated with a Merchant Signing Key.

## Not decided

This ADR selects the target network only. It does not select or assert:

- a Registry contract address;
- a deployer or administrative account;
- an upgrade, pause, or recovery model;
- verified bytecode or compiler settings;
- a production deployment date.

These parameters require a separate deployment specification and MUST be reviewed before deployment.
