# ADR-0006: Repository Licensing and Intellectual Property Boundaries

- **Status:** Proposed — maintainer decision required
- **Date:** 2026-12-28
- **Scope:** Protocol documents, code, schemas, vectors, and project branding

## Context

The repository is publicly accessible, but no license has been selected. Public visibility does not grant permission to copy, modify, redistribute, or use the code or documentation. A license is required before describing the project as open source or inviting unrestricted third-party implementations.

The project contains different kinds of material: protocol specifications, Solidity/Python/JavaScript reference code, JSON Schemas, test vectors, and branding. Their desired reuse conditions may differ.

## Licensing options

### A. One Apache License 2.0 license for code and documentation

**Advantages:** Simple repository-wide policy; includes an express patent license and patent termination provisions; familiar to software implementers.

**Costs:** Attribution and notice requirements remain; it may not express a documentation-specific attribution/reuse preference as clearly as a Creative Commons license. Trademarks are not granted.

### B. Split license: Apache License 2.0 for software; Creative Commons Attribution 4.0 International for specifications and documentation

**Advantages:** Express patent licensing for software; a familiar attribution framework for documents and standards text; clear separation of implementation code and specification prose.

**Costs:** Two license regimes must be tracked; CC BY 4.0 does not provide the same patent grant as Apache 2.0. The scope of schemas, examples, and generated vectors must be assigned unambiguously.

### C. MIT or BSD-style software license plus a documentation license

**Advantages:** Short, permissive software terms and low compliance overhead.

**Costs:** No express patent license comparable to Apache 2.0; patent and contribution expectations may be less clear for cryptographic/payment protocol implementations.

### D. No open-source license

**Advantages:** No premature grant of rights while ownership, third-party contributions, and patent questions are unresolved.

**Costs:** Third parties cannot assume permission to reuse or redistribute repository contents. The project cannot accurately be marketed as open source.

## Separate branding boundary

Regardless of the selected software/documentation license, project names, logos, and marks should not be treated as freely licensed trademarks unless a separate trademark policy expressly says so. A software license does not automatically grant trademark rights.

## Preliminary engineering recommendation

If the maintainer wants broad implementation reuse with explicit patent terms and minimal administration, Option A is the simplest baseline. If attribution-focused specification reuse is important, Option B is a reasonable alternative. This is an engineering recommendation only; it is not a legal opinion and does not select a license on behalf of the maintainer.

Before adoption, review contributor ownership, any third-party copied material, dependency licenses, generated artifacts, and whether contributors need a CLA or DCO. Do not add a license file until the maintainer approves the exact scope and terms.

## Decision record

No license is selected by this ADR. Until the maintainer approves an option, the repository MUST NOT claim to be open source and MUST retain the current no-license status.
