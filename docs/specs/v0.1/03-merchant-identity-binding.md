# CCP-SPEC-003 — Merchant Identity Binding Protocol

**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Applies to:** CloudChainPay Protocol v0.1

## 1. Purpose and Scope

This specification defines how a CloudChainPay merchant establishes a verifiable relationship between:

- A Merchant ID.
- A merchant-controlled domain.
- An Ed25519 Merchant Signing Key.
- A TRON Registry Authority.
- A specific Claim Registry instance.

The objective is to allow independent verifiers to examine merchant identity claims without depending exclusively on CloudChainPay-operated services.

This specification defines identity binding, initial registration, domain-control challenges, key association, identity updates, and verification requirements.

It does not establish a universal legal identity system or guarantee permanent domain ownership.

## 2. Identity Model

### 2.1 Merchant ID

For v0.1, the Merchant ID is derived from a canonical DNS hostname controlled by the merchant.

The proposed representation is:

`dns:<canonical-hostname>`

Example:

`dns:merchant.example.com`

The canonical hostname shall:

- Be converted to lowercase.
- Use ASCII-compatible IDNA A-label encoding.
- Have any terminal DNS root dot removed.
- Contain no URL scheme, path, query, fragment, port, or user information.
- Not be an IP address.
- Not be a public suffix without a separately controlled registrable domain.
- Not contain wildcard labels.

The exact IDNA processing profile and test vectors must be specified in the implementation specification.

A hostname and its parent domain are separate Merchant IDs unless a future protocol version explicitly defines delegated identity relationships.

### 2.2 Identity Components

A merchant identity consists of the following components:

1. Merchant ID.
2. Domain control evidence.
3. Merchant Signing Key.
4. Registry Authority.
5. Registry reference.
6. Identity binding statement.
7. Registry registration record.

These components must be verified together.

No single component independently proves the complete merchant identity.

## 3. Domain Control Verification

### 3.1 Required Challenge Methods

CloudChainPay v0.1 proposes two complementary domain-control challenges:

- HTTPS challenge.
- DNS TXT challenge.

Both challenges must use the same unique challenge value.

The challenge value shall be generated using a cryptographically secure random number generator and contain at least 256 bits of entropy.

### 3.2 HTTPS Challenge

The merchant publishes a challenge response under:

`https://<merchant-domain>/.well-known/cloudchainpay-challenge`

The response must contain:

- Protocol identifier.
- Merchant ID.
- Challenge value.
- Challenge expiration time.
- Identity registration context.

The verifier must retrieve the response over HTTPS and validate the hostname and TLS certificate.

HTTPS validation establishes that the response was delivered through a valid Web PKI connection for the requested hostname. It does not independently establish legal ownership of the domain.

### 3.3 DNS TXT Challenge

The merchant publishes a TXT record at:

`_cloudchainpay-challenge.<merchant-domain>`

The TXT record contains the same challenge value used by the HTTPS challenge.

The verifier queries the authoritative DNS infrastructure and checks that the returned value matches the expected challenge.

DNS TXT validation establishes control over the relevant DNS zone at the time of observation.

Unless DNSSEC validation is performed independently, an ordinary DNS response must not be described as a cryptographically authenticated DNS proof.

### 3.4 Challenge Expiration and Reuse

Each challenge must:

- Be unique.
- Have a defined expiration time.
- Be associated with one registration attempt.
- Be rejected after expiration.
- Not be reused for another Merchant ID or registration attempt.

A challenge must not be accepted solely because it was previously valid.

### 3.5 Evidence Limitations

HTTPS and DNS challenges demonstrate control at an observation time.

They do not guarantee:

- Permanent domain ownership.
- Absence of domain compromise.
- Absence of DNS provider compromise.
- Absence of hosting provider compromise.
- Legal ownership of the business represented by the domain.

A verifier must record the observation time, evidence sources, and verification method.

A challenge response alone is not a trusted timestamp.

## 4. Identity Binding Statement

### 4.1 Purpose

The Identity Binding Statement associates the merchant's domain, Merchant ID, signing key, Registry Authority, and Registry instance.

The statement must be deterministic and cryptographically verifiable.

### 4.2 Required Fields

The proposed v0.1 statement contains:

- `protocol_version`
- `merchant_id`
- `registry_ref`
- `chain_ref`
- `authority_address`
- `authority_epoch`
- `signing_algorithm`
- `signing_key`
- `key_id`
- `challenge`
- `challenge_expires_at`
- `issued_at`
- `identity_version`

All required fields must have formally defined types, encoding rules, and validation constraints.

Timestamps must use a single specified representation.

### 4.3 Canonicalization

The statement shall use RFC 8785 JSON Canonicalization Scheme (JCS).

The protocol must define the exact serialization and hashing procedure before implementation.

The proposed hash construction is:

`IdentityBindingHash = SHA256("CCP-IDENTITY-BINDING-V1" || JCS(statement))`

The exact byte encoding, domain-separation prefix, and test vectors must be normative.

### 4.4 Merchant Signature

The merchant signs the Identity Binding Statement using its Ed25519 Merchant Signing Key.

The proposed signature construction is:

`Signature = Ed25519.Sign(private_key, "CCP-IDENTITY-SIGN-V1" || IdentityBindingHash)`

The exact signing bytes and signature encoding must be specified in the cryptographic specification.

The private key must remain under merchant control and must never be submitted to CloudChainPay services.

## 5. Registry Authority Proof

The merchant submits the Identity Binding Hash to the designated Claim Registry using its own TRON Registry Authority.

The Registry transaction must:

- Originate from the registered merchant Authority.
- Identify the Merchant ID or its defined hash.
- Identify the Registry instance.
- Commit to the Identity Binding Hash.
- Include the applicable authority epoch.
- Follow the Registry's registration and uniqueness rules.

The Registry records the transaction and emits a publicly observable event.

The transaction establishes that the submitting TRON account authorized the on-chain registration of the specified hash.

It does not prove that the Registry contract independently verified the off-chain HTTPS or DNS challenge.

The Independent Verifier must obtain and validate the underlying identity evidence.

## 6. Initial Registration Procedure

The proposed initial registration procedure is:

1. The merchant selects its canonical domain and Merchant ID.
2. The merchant generates its Ed25519 Signing Key.
3. The merchant controls a TRON Registry Authority account.
4. The merchant obtains the designated Registry reference.
5. The merchant generates a unique domain challenge.
6. The merchant publishes the HTTPS challenge response.
7. The merchant publishes the matching DNS TXT challenge.
8. The verifier checks both challenge methods.
9. The merchant constructs the Identity Binding Statement.
10. The merchant signs the statement with its Ed25519 key.
11. The merchant computes the Identity Binding Hash.
12. The merchant submits the hash to the Registry using its TRON Authority.
13. The merchant waits for the Registry transaction to satisfy the applicable finality policy.
14. The merchant publishes its identity document at the well-known location.

The identity document must reference the corresponding Registry record and Identity Binding Statement.

The verifier must not treat a pending Registry transaction as a completed registration.

## 7. Well-Known Identity Document

The merchant publishes:

`https://<merchant-domain>/.well-known/cloudchainpay.json`

The document should contain:

- `protocol_version`
- `merchant_id`
- `identity_version`
- `registry_ref`
- `chain_ref`
- `authority_address`
- `authority_epoch`
- `signing_algorithm`
- `signing_key`
- `key_id`
- `identity_binding_hash`
- `identity_binding_signature`
- `registry_transaction_reference`
- `previous_identity_reference`, when applicable

The document is a discovery mechanism.

It is not, by itself, sufficient proof of identity.

Independent verifiers must compare its contents against the signed Identity Binding Statement, domain-control evidence, and Registry history.

## 8. Identity Uniqueness and Registration Conflicts

A first-registration-wins policy is not sufficient to prove domain ownership.

The Registry must not treat registration order alone as proof that an entity controls a domain.

The v0.1 implementation must define:

- The exact canonical Merchant ID key.
- The uniqueness scope within a Registry instance.
- Whether an existing identity can be updated.
- How conflicting registration attempts are rejected or investigated.
- How compromised identity records are handled.

A Registry instance may enforce uniqueness within its own namespace.

Multiple independent Registry instances do not automatically provide global identity uniqueness.

Cross-Registry identity conflicts require a separate coordination or verification mechanism.

## 9. Identity Updates and Key Rotation

A merchant may update its identity information and rotate its signing key.

An identity update must:

- Reference the previous identity version.
- Identify the new identity version.
- Include the new signing key.
- Include the applicable Registry Authority information.
- Be authorized by the required existing or recovery credentials.
- Produce a new verifiable identity binding record.

The exact authorization requirements for routine key rotation and compromised-key recovery must be defined separately.

Historical identity records must remain available for verification.

A new identity document must not silently overwrite historical identity information.

## 10. Revocation and Recovery

A merchant must be able to publish an identity revocation statement.

The protocol must distinguish:

- Signing key revocation.
- Registry Authority revocation.
- Domain-control failure.
- Merchant identity suspension.
- Merchant identity recovery.

These events have different security meanings and must not be treated as interchangeable.

Revocation must preserve historical records.

A compromised signing key must not be allowed to authorize its own replacement after compromise has been established.

The v0.1 production specification must define an independent recovery procedure before claiming secure recovery support.

CloudChainPay officials must not possess unilateral authority to recover or take over merchant identities.

## 11. Independent Verification Procedure

An Independent Verifier should perform the following checks:

1. Parse and validate the identity document.
2. Canonicalize the Merchant ID.
3. Check the HTTPS challenge.
4. Check the DNS TXT challenge.
5. Confirm that both challenges use the same valid nonce.
6. Check challenge expiration and registration context.
7. Reconstruct the Identity Binding Statement.
8. Recompute the Identity Binding Hash.
9. Verify the Ed25519 signature.
10. Verify the Registry transaction and its finality.
11. Confirm that the submitting TRON address matches the authorized Registry Authority at the relevant block.
12. Check authority epoch and historical identity events.
13. Check for conflicting, revoked, or superseded identity records.

If required evidence is unavailable or contradictory, the verifier must not return a successful identity verification result.

The verifier should distinguish between:

- `VERIFIED`
- `PENDING`
- `INDETERMINATE`
- `CONFLICT`
- `REJECTED`

The meaning of each result must be consistent with the protocol-wide verification status model.

## 12. Evidence Preservation

The merchant should preserve an identity evidence package containing:

- Identity Binding Statement.
- Merchant Ed25519 signature.
- HTTPS challenge response.
- DNS TXT challenge evidence.
- Registry transaction reference.
- Registry event data.
- Relevant block reference.
- Verification metadata.
- Previous identity versions, when applicable.

The evidence package should include a manifest containing hashes of its constituent evidence files.

Evidence must be retained independently of the official CloudChainPay website and API.

The availability of a historical evidence package does not automatically prove that every included observation was authentic at the claimed time.

## 13. Privacy and Security Considerations

Merchant identity documents should not contain private keys, account passwords, or unnecessary personal information.

Merchants should consider the privacy implications of publishing business identifiers and operational metadata.

Security threats include:

- Domain hijacking.
- DNS compromise.
- Hosting compromise.
- Private-key theft.
- Registry Authority compromise.
- Replay of old challenges.
- Identity document substitution.
- Conflicting identity registrations.
- Compromised recovery credentials.

The protocol must use unique challenges, explicit versioning, domain-separated signatures, and historical event preservation.

## 14. Implementation Status and Open Issues

This document is a protocol design draft.

The following items remain to be specified and tested:

- Exact IDNA canonicalization profile.
- Formal JSON schema.
- Exact Identity Binding Hash byte encoding.
- Ed25519 signature test vectors.
- HTTPS challenge response schema.
- DNS TXT record format.
- Challenge expiration and clock-skew rules.
- Registry identity registration interface.
- Merchant ID uniqueness rules.
- Authority and signing-key rotation state machine.
- Identity recovery procedure.
- Historical verification and evidence retention rules.

No production-ready identity verification capability is claimed by this draft.

---
