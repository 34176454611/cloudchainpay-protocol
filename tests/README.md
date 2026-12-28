# Reference Model and Schema Tests

Run from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

The suite tests:

- The byte-level CP-ENC-1 Payment ID preimage and one deterministic SHA-256 known vector.
- Order Reference NFC normalization and the exact 16-byte Order Nonce requirement.
- In-memory payment-option matching, ambiguity, evidence-threshold handling, and Registry uniqueness-key behavior.
- Draft 2020-12 JSON Schema meta-validation and representative valid/invalid payload structures.

The suite does **not** test Ed25519 signatures, RFC 8785 JCS canonicalization, the final Intent Hash/signature preimage, live RPC data, chain finality, Solidity/TVM contracts, production concurrency, or production security. The in-memory claim model is not an implementation of on-chain atomicity.

- RFC 8785 JCS canonicalization, CP-ENC-1 consistency, Intent Hash, Ed25519 signing input/signature, strict duplicate-key parsing, and negative commitment-validation cases using `CP-INTENT-CRYPTO-001`.

The Intent cryptographic helper depends on `rfc8785` and `cryptography`. It implements the draft byte profile in CCP-SPEC-004 Section 18 and is not a production verifier. The deterministic private key in the vector is test-only public material.

- Pairwise and aggregate S0/S1/S2/S3/UNKNOWN source-independence classification, plus explicit minimum-independence and distinct-operator policy checks.
- Draft 2020-12 Evidence Source Record schema validation.

- Receipt Content Hash, RFC 8785 canonical content, detached issuer-signature message, Ed25519 known-answer verification, and tampering/identifier-substitution rejection using `CP-RECEIPT-CRYPTO-001`.

- CP-RC-1 recipient commitment known-answer vector and an in-memory atomic reservation model covering permanent, chain-scoped, asset-independent uniqueness.

- CP-OR-1 Merchant Order Reference commitment known-answer vector for Registry replacement equality.
- In-memory Registry state-machine tests for registration/recipient reservation atomicity, exclusive expiry, cancellation, invalidation, one-claim/one-locator rules, and atomic replacement linking.

- Static interface checks for the proposed no-global-admin/no-pause Registry profile. These checks apply to the interface draft only and do not prove deployed bytecode immutability.

## Receipt package integrity

`test_receipt_validation.py` covers local Evidence Manifest byte-length and SHA-256 checks, explicit missing/external states, path safety, duplicate manifest entries, and contiguous Receipt revision links. These are package-integrity checks only; they do not verify the truth of blockchain evidence or issuer authority.

## EVM event decoding

`test_evm_transfer.py` covers offline EVM ERC-20 Transfer log decoding, exact contract/recipient/amount binding, receipt execution status, indexed-address padding, multiple matching events, and preservation of the receipt-log ordinal. It does not authenticate RPC responses, establish canonical inclusion/finality, or certify Asset Profiles.

## Profile resolution

`test_profile_resolution.py` covers exact profile ID/version lookup, duplicate/missing version rejection, frozen-status gating, and exact ChainRef/standard/identifier/decimals equality. The helper operates on caller-supplied artifacts and does not authenticate their origin or immutability.

## Verification report

`test_verification_report.py` covers mandatory-predicate completeness, final-status precedence, conflict/ambiguity ordering, and deterministic predicate-reference normalization. The Verification Report JSON Schema is also meta-validated in the schema test suite.

## Cross-language cryptographic vector

The Node.js runner at `interop/javascript/verify-intent-vector.mjs` independently reproduces the Payment Intent JCS, Intent Hash, Ed25519 signature input, and signature verification from the shared known-answer vector. CI runs this after the Python test suite.

## Cross-language Payment ID vector

The Node.js runner `interop/javascript/verify-payment-id-vector.mjs` independently checks the CP-ENC-1 preimage and Payment ID. CI runs it with the Intent cryptographic vector runner.

## Offline Receipt preflight

`test_offline_preflight.py` builds synthetic signed Intent/Profile/Receipt fixtures and checks local signature/content-hash/profile/manifest validation, tamper rejection, unavailable evidence handling, and the invariant that offline preflight never returns VERIFIED.

## Cross-language Transfer Locator vector

The Node.js runner `interop/javascript/verify-transfer-locator-vector.mjs` independently checks the CP-TL-1 account-event preimage and hash. CI runs it with the Payment ID and Intent crypto vectors.

## Cross-language Recipient Commitment vector

The Node.js runner `interop/javascript/verify-recipient-commitment-vector.mjs` independently checks CP-RC-1 preimage/hash and chain separation. CI runs it with the other JavaScript known-answer vectors.

## Cross-language Order Reference vector

The Node.js runner `interop/javascript/verify-order-reference-vector.mjs` independently checks CP-OR-1 preimage/hash and NFC rejection. CI runs it with the other JavaScript known-answer vectors.

## Cross-language Receipt crypto vector

The Node.js runner `interop/javascript/verify-receipt-crypto-vector.mjs` independently checks Receipt JCS content, Content Hash, issuer-signature input, and Ed25519 verification. CI runs it with the other JavaScript known-answer vectors.

## Merchant Identity Record

`test_merchant_identity.py` covers CP-MID-1, canonical DNS Merchant ID syntax, Identity Anchor Ed25519 signatures, contiguous identity history, authority epoch transitions, challenge non-reuse, signing-key history, and normalized Registry-event binding. The tests explicitly preserve the boundary that domain-control evidence and live Registry events require independent acquisition and validation.

## TRON event decoding

`test_tron_transfer.py` covers offline TRC-20 Transfer decoding, Base58Check contract address decoding, exact contract/recipient/amount binding, execution status, ABI topic padding, multiple matches, and preservation of TransactionInfo log ordinals. It does not establish solidification, RPC authenticity, source independence, or finality.
