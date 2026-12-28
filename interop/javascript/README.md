# JavaScript Interoperability Vectors

These dependency-free Node.js modules independently reproduce selected v0.1 canonical encodings and cryptographic profiles. Run all known-answer checks from the repository root:

```sh
node interop/javascript/verify-merchant-id-vector.mjs
node interop/javascript/verify-payment-id-vector.mjs
node interop/javascript/verify-order-reference-vector.mjs
node interop/javascript/verify-intent-vector.mjs
node interop/javascript/verify-receipt-crypto-vector.mjs
node interop/javascript/verify-recipient-commitment-vector.mjs
node interop/javascript/verify-transfer-locator-vector.mjs
```

CI runs the same commands. The Intent/Receipt JCS helper supports the restricted v0.1 I-JSON profile used by the known-answer vectors (safe integers only; no floating-point values). It is not a duplicate-key JSON parser and MUST NOT be treated as a complete production parser. The modules do not implement chain RPC, profile acquisition, Registry ABI execution, merchant identity evidence acquisition, or finality.

A passing vector proves reproduction of the published test cases, not broad protocol conformance or production security.
