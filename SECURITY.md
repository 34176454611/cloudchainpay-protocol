# Security Policy

## Project status

CloudChainPay is a draft protocol and reference-engineering project. There is currently no production release and no supported deployment intended to receive real funds. The Solidity Registry, Python/JavaScript references, schemas, and candidate profiles have not received a complete independent security audit.

Do not rely on this repository to authorize, settle, custody, or route real payments.

## Reporting a vulnerability

Please do not publish exploit details, private keys, personal data, or a weaponized proof of concept in a public issue.

1. If GitHub private vulnerability reporting is enabled for this repository, use the repository **Security** tab and select **Report a vulnerability**.
2. If private reporting is not enabled, contact the repository maintainer through the GitHub account associated with this repository and request a private disclosure channel before sending technical details.

Include the affected commit or file, impact, preconditions, reproduction steps, and any suggested mitigation. Do not include secrets belonging to real accounts or production systems.

There is no guaranteed response or remediation SLA at this draft stage. A public disclosure timeline should be coordinated with the maintainer after receipt and triage.

## Scope

Security reports are relevant to, among other things:

- Payment Intent canonicalization, hashing, signatures, nonce and replacement semantics;
- Merchant Identity Record validation and identity bootstrap;
- Registry state transitions, authorization, uniqueness, and Namespace isolation;
- Chain/Asset Profile interpretation and transfer evidence decoding;
- Receipt integrity, manifest path handling, archive extraction, and revision history;
- Verification outcome precedence, ambiguity handling, and evidence-source assumptions.

A CI pass, deterministic test vector, or reference implementation is not an audit or proof of production security.
