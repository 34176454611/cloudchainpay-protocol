# Go interoperability vectors

This directory contains a third-language known-answer test harness for the CloudChainPay v0.1 SHA-256 and Ed25519 protocol profiles.

Run with Go 1.24 or later:

```bash
go test ./...
```

The tests independently reproduce:

- CP-ENC-1 Payment ID preimage and SHA-256 digest.
- CP-MID-1 Merchant ID commitment.
- CP-RC-1 Recipient Commitment.
- CP-OR-1 Order Reference Commitment.
- Payment Intent RFC 8785 JCS bytes, Intent Hash, Ed25519 signature message, and signature verification.
- Receipt Content JCS bytes, Receipt Content Hash, issuer-signature message, and Ed25519 signature verification.

The JCS implementation is the pinned github.com/deszhou/jcs v1.0.0 module (Apache-2.0). Ed25519 and SHA-256 use Go's standard library. The harness consumes the same checked-in JSON vectors as Python and JavaScript.

This is an independent known-answer implementation, not a production Payment Verifier, RPC client, Registry client, DNS verifier, or finality engine. It does not authenticate live chain data or merchant/issuer authorization history.
