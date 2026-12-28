# Reproducible Build and CI Artifacts

## Pinned primary toolchain

The protocol validation workflow pins the primary build/test runtimes and direct dependencies:

| Tool | Version |
|---|---|
| Python | 3.11.18 |
| Node.js | 24.24.0 |
| Foundry | v1.11.0 |
| Slither | 0.11.6 |
| Go | 1.24.13 |
| Go JCS module | github.com/deszhou/jcs v1.0.0 |
| Solidity compiler | 0.8.24 |
| EVM target | Cancun |
| Python jsonschema[format] | 4.26.0 |
| Python rfc8785 | 0.1.4 |
| Python cryptography | 46.0.7 |

The Python direct dependencies are pinned, but this repository does not yet maintain a complete hash-locked transitive dependency file. The Go harness pins its JCS module version and CI verifies module checksums using the Go checksum database; the committed go.sum file is the lock record. GitHub-hosted runner images and GitHub Actions major-version tags are also external inputs. Therefore this is a controlled, repeatable CI configuration, not a fully hermetic software supply-chain build.

## Solidity configuration

`foundry.toml` defines the compiler version, EVM target, optimizer, via-IR behavior, metadata settings, source/test paths, and output directory. CI runs both the standalone Solidity compiler and Foundry compilation/tests.

After the test suite, CI runs:

```bash
forge build --config-path foundry.toml --force
forge test --config-path foundry.toml --fuzz-runs 512 -vv
```

The workflow also runs Slither 0.11.6 with a high-severity failure gate. Its `slither-report.json` is retained in the same commit-addressed artifact. See [Static Security Analysis](SECURITY-ANALYSIS.md) for the current detector triage.

The workflow uploads these artifacts:

- `out/CloudChainPayRegistryV0_1.sol/CloudChainPayRegistryV0_1.json`
- `out/ICloudChainPayRegistryV0_1.sol/ICloudChainPayRegistryV0_1.json`
- `out/registry-artifacts.sha256`: SHA-256 checksums for the two JSON artifacts.
- `out/build-tool-versions.txt`: the exact Forge and solc version output used by CI.

The artifact name includes the source commit SHA. Downloading a CI artifact does not imply that the contract was deployed or audited.

## Reproduction

From the repository root, install the pinned tool versions and direct Python dependencies listed above, then run:

```bash
python -m unittest discover -s tests -v
node interop/javascript/verify-merchant-id-vector.mjs
node interop/javascript/verify-payment-id-vector.mjs
node interop/javascript/verify-order-reference-vector.mjs
node interop/javascript/verify-intent-vector.mjs
node interop/javascript/verify-receipt-crypto-vector.mjs
node interop/javascript/verify-recipient-commitment-vector.mjs
node interop/javascript/verify-transfer-locator-vector.mjs
node interop/javascript/verify-registry-encoding-vector.mjs
(cd interop/go && go test -mod=readonly ./... && go mod verify)
forge build --config-path foundry.toml --force
forge test --config-path foundry.toml --fuzz-runs 512 -vv
```

The exact compiler build information, ABI, creation bytecode, runtime bytecode, and metadata must be retained for any future deployment candidate. A deployment review must independently reproduce the artifact, compare the deployed runtime bytecode and code hash, and verify the target chain, address, constructor arguments, and Registry Namespace ID.

## Security boundary

A reproducible build proves only that the declared source and toolchain produce a particular artifact. It does not prove that the source is correct, that dependencies are safe, that the artifact is free of vulnerabilities, or that a deployed address contains that artifact. Independent source review, dependency review, bytecode verification, and smart-contract audit remain mandatory.
