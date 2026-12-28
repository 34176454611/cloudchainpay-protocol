# Reference Model Tests

Run from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

These tests exercise only the in-memory reference model. They do not test Ed25519, JCS, CP-ENC-1, live RPC data, chain finality, Solidity/TVM contracts, or production security.
