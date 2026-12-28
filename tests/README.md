# Reference Model, Schema, and Interoperability Tests

Run the Python reference suite from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

The suite covers deterministic protocol encodings and reference behavior. The current categories are:

- CP-ENC-1 Payment ID derivation, exact byte preimage, and known-answer vector.
- RFC 8785 JCS Payment Intent canonicalization, Intent Hash, Ed25519 signing input/signature, strict JSON parsing, duplicate-key rejection, and malformed commitment rejection.
- CP-RC-1 recipient commitment and permanent chain-scoped reservation semantics.
- CP-OR-1 order-reference commitment, NFC normalization, and replacement equality.
- CP-TL-1 Transfer Locator canonical preimage and hash.
- Merchant Identity Record schema and reference validation, including CP-MID-1, signature/history consistency, key lifecycle, and authority epochs.
- Chain and Asset Profile schema validation, exact-version resolution, content-hash pinning, and frozen-profile gates.
- Direct `decimals()` evidence decoding and source-corroboration policy checks using caller-supplied records.
- Offline EVM ERC-20 and TRON TRC-20 Transfer event decoding against supplied receipt snapshots.
- Receipt Content Hash, detached Ed25519 issuer attestation, manifest byte integrity, path safety, and revision-chain consistency.
- Offline Receipt preflight, including strict raw JSON parsing, Receipt/Intent JSON Schema validation, Intent and issuer signatures, exact profile resolution, manifest verification, tamper rejection, and the requirement that offline preflight never returns `VERIFIED`.
- ZIP Receipt archive extraction with traversal, duplicate path, symlink, compression-ratio, entry-count, and file-size defenses.
- Evidence-source pairwise/aggregate independence classification, separate from E1/E2/E3 evidence assurance.
- In-memory Registry state-machine and uniqueness behavior.
- Strict decoding of all v0.1 Registry EVM event layouts, including topic/data width checks, address padding, event enum decoding, expected contract address, removed-log rejection, and successful transaction-receipt membership checks.
- Bounded EVM JSON-RPC and TRON HTTP evidence-acquisition clients, including HTTPS/redirect/size limits, strict JSON parsing, E1-only source-attributed snapshots, EVM Chain ID matching, and ordinary-versus-solidified TRON endpoints.
- RPC Observation schema and integrity validation, including request/response hashes, raw JSON equality, duplicate-key rejection, and endpoint-origin constraints.
- Verification Report schema, mandatory predicate completeness, and deterministic final-status precedence.

The Python suite validates deterministic local behavior. It does not authenticate live RPC responses, establish live chain inclusion or finality, prove DNS/domain control, authenticate deployed Registry state, establish real provider infrastructure independence, or replace a production verifier or security review.

## JavaScript interoperability

The dependency-free Node.js implementations and known-answer runners in `interop/javascript/` independently reproduce the published Payment ID, Intent, Merchant ID, Order Reference, Recipient Commitment, Transfer Locator, Registry CP-REG-1, and Receipt cryptographic vectors. GitHub Actions runs each runner. These checks establish cross-language agreement for the published vectors only; they do not establish broad implementation interoperability or production conformance.

## Go interoperability

The Go 1.24.13 known-answer harness in `interop/go/` independently reproduces CP-ENC-1, CP-MID-1, CP-RC-1, CP-OR-1, Payment Intent JCS/Hash/Ed25519, and Receipt Content JCS/Hash/Ed25519 vectors. It uses the pinned github.com/deszhou/jcs module for RFC 8785 and Go's standard library for SHA-256 and Ed25519. CI runs `go mod tidy -diff`, `go mod download`, `go mod verify`, and `go test -mod=readonly ./...`. The Go harness is a third-language vector implementation, not a production verifier.

## Solidity Registry tests

The 20-test Foundry suite is in `test/CloudChainPayRegistryV0_1.t.sol` and is run by CI with Solidity 0.8.24 and 512 fuzz runs per fuzz property. It covers Registry Namespace separation, Merchant Identity Record versioning and authority lifecycle, registration/claim uniqueness, permanent reservations, exclusive expiration, cancellation/invalidation, replacement behavior and atomic rollback, unauthorized mutation/claim attempts, option ID uniqueness, option-count limits, the first-registrar Merchant ID bootstrap risk, and direct equivalence between the CP-REG-1 Python/JavaScript vector and Solidity contract behavior.

The Foundry suite is regression and adversarial test coverage, not exhaustive invariant testing, formal verification, gas review, static analysis, or an independent smart-contract audit. The contract does not verify merchant signatures, domain ownership, external payment transfers, token semantics, or finality.
