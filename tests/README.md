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
