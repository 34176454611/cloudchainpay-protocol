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
- A Registry Authority account authorized by the Ethereum Mainnet Registry deployment.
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

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 15. Normative Reconciliation Addendum — Stable Merchant Identity

**Status:** Draft normative clarification. This section controls over inconsistent earlier proposals.

### 15.1 Stable Merchant ID

Merchant ID is the stable identifier for the merchant identity namespace. It MUST NOT be derived from, or change with, a Merchant Signing Key, Registry Authority account, Receipt Issuer Key, domain-control challenge, or key rotation.

The v0.1 DNS-based representation MAY be used as a human-readable Merchant ID, but the DNS name is not a permanent cryptographic trust anchor. The identity record MUST separately identify the cryptographic identity anchor and the Registry authorization relationship.

### 15.2 Identity Anchor and Identity Record

A Merchant Identity Record MUST bind:

- Stable Merchant ID.
- Identity Record version and predecessor reference, where applicable.
- Identity anchor public-key fingerprint.
- Authorized Merchant Signing Keys and their key identifiers, algorithms, validity intervals, and status history.
- Registry Authority account or explicit Registry authorization relationship on the selected Registry Host.
- Domain Binding Evidence, if used, including challenge method, evidence reference, observation time, and validity/status.
- Record creation and supersession context.

The identity anchor MUST be cryptographically verifiable and MUST remain distinct from operational signing keys. The exact recovery and rotation mechanism for the identity anchor remains a v0.1 implementation blocker unless specified by a later normative identity profile.

### 15.3 Domain Binding Is Time-Bounded Evidence

DNS and HTTPS control challenges demonstrate control of a domain at an observation time. They MUST be treated as time-bounded binding evidence, not permanent proof of legal identity or permanent domain control.

A verifier MUST record when the domain evidence was observed and MUST evaluate whether it was valid under the applicable identity policy. Domain expiration, transfer, DNS control loss, or revocation MUST trigger an identity-status reassessment. Historical receipts MUST preserve the domain evidence and observation time used at issuance; a later domain transfer MUST NOT silently rewrite historical evidence.

### 15.4 Non-Domain Identity

A future or deployment-specific identity profile MAY define a Merchant ID that does not depend on DNS. Such identifiers MUST be collision-resistant within the relevant Registry Namespace and MUST bind to a verifiable identity anchor. This addendum does not define a final non-domain identifier syntax.

### 15.5 Historical Verification

A verifier MUST resolve the identity record and authorized signing-key history applicable to the signed Intent. It MUST NOT require the current domain or current signing key to be identical to the historical values. If historical authorization cannot be established, the result MUST be indeterminate rather than inferred from the current identity document alone.

## 16. Normative Reconciliation Addendum — v0.1 Identity Record and Registry Binding

This section controls over earlier statements in this document that identify a TRON Registry Authority, describe an unversioned identity statement, or leave identity-record hashing unspecified.

### 16.1 Canonical Merchant ID and CP-MID-1

The v0.1 Merchant ID is a lowercase ASCII DNS A-label hostname prefixed by `dns:`. It MUST contain at least two DNS labels, MUST NOT contain a URL scheme, path, port, query, fragment, user information, wildcard, IP literal, or terminal root dot, and MUST NOT use uppercase characters. Unicode domain input MUST be converted to its canonical IDNA A-label form before the Merchant ID is created. Public-suffix eligibility and registrable-domain control remain verifier policy checks and MUST NOT be inferred from syntax alone.

The Registry's `merchantIdHash` is derived using CP-MID-1:

```text
Encode(tag, value) = tag || uint32_be(length(value)) || value

M = Encode(0x01, ASCII("CLOUDCHAINPAY-MERCHANT-ID-V1"))
 || Encode(0x02, ASCII(canonical_merchant_id))

MerchantIDHash = SHA256(M)
```

The known-answer vector is `tests/vectors/merchant-id-cp-mid-1.json`. The hash identifies the canonical Merchant ID; it does not prove domain control or legal identity.

### 16.2 Merchant Identity Record

The normative structural shape is `schemas/merchant-identity-record.schema.json`. An Identity Record MUST bind the stable Merchant ID, contiguous identity version, predecessor hash, Ed25519 Identity Anchor, Ethereum Mainnet Registry Namespace and deployment address, current Registry Authority address/epoch/status, time-bounded domain challenge evidence references, and the complete Merchant Signing Key status history.

v0.1 requires both HTTPS and DNS TXT challenge methods to use the same unique 256-bit challenge value. The record MUST retain observation and expiry times and evidence-manifest item identifiers for both methods. The challenge demonstrates control at an observation time; it is not a trusted timestamp, permanent domain ownership proof, or legal-entity attestation. A verifier MUST independently inspect the preserved HTTPS/TLS and DNS evidence and its acquisition provenance. The reference helper does not perform those network checks.

### 16.3 Identity Record Hash and Signature

The Identity Record Hash excludes only the top-level `signature` envelope:

```text
IdentityRecordHash = SHA256(
    ASCII("CCP-MERCHANT-IDENTITY-RECORD-HASH-V1") || 0x00
 || JCS(identity_record_without_signature)
)
```

The Identity Anchor signature message is:

```text
ASCII("CCP-MERCHANT-IDENTITY-SIGN-V1") || 0x00
|| IdentityRecordHash_raw_32
|| uint16_be(length(key_id_ascii))
|| key_id_ascii
```

The signature is Ed25519 with canonical padded Base64 encoding of exactly 64 raw signature bytes. The signature key ID MUST equal the Identity Anchor key ID in the record. The Identity Anchor is distinct from every Merchant Signing Key and the Registry Authority account.

### 16.4 Identity and Signing-Key History

Identity versions MUST be contiguous, start at 1, preserve the same Merchant ID and Identity Anchor, and link each version to the prior Identity Record Hash. v0.1 does not define Identity Anchor rotation or recovery; loss or compromise of the anchor is an unresolved identity-continuity risk.

Each record MUST preserve all previously introduced Merchant Signing Key IDs and public keys. Key IDs MUST never be rebound to different public keys. Key lifecycle transitions are ACTIVE to SUPERSEDED or REVOKED; a superseded or revoked key MUST NOT be reactivated. Historical status metadata MUST NOT be rewritten. A verifier MUST evaluate the key authorization record applicable to the signed Intent and MUST NOT infer historical authorization from the latest key status alone.

The record's `issued_at` and domain observation timestamps are signed assertions, not trusted timestamps. Historical key authorization that depends on ordering MUST be anchored to independently verified Registry event/block history or another explicitly accepted time-evidence mechanism. If the ordering cannot be established, the verifier MUST return INDETERMINATE.

### 16.5 Registry Authority and Registry Event Binding

The Registry Host is Ethereum Mainnet (`eip155:1`). The identity record's Registry Authority address MUST be a lowercase canonical 20-byte EVM address authorized by the exact Registry Namespace. It is not a TRON address and is not the Merchant Signing Key.

The CP-MID-1 MerchantIDHash, IdentityRecordHash, Registry Namespace, Authority address, and authority epoch MUST be compared with the independently authenticated Registry event history. The initial `MerchantAuthorityRegistered`, `MerchantAuthorityRotated`, and `MerchantIdentityRecordUpdated` events carry the relevant Identity Record Hash and version. Terminal revocation MUST submit a new signed Identity Record with `authority_status = REVOKED` and atomically pass its predecessor hash, new hash, and version to `revokeMerchantAuthority`; the `MerchantAuthorityRevoked` event records that hash and version. This anchors key-history changes and revocation transitions in the immutable Registry event history.

The current immutable Registry draft stores the latest Identity Record Hash/version and requires each update, authority rotation, and terminal revocation to extend the exact on-chain predecessor. This makes key-history updates and authority changes auditable against the Registry event history. The draft remains first-come-first-served for initial Merchant ID registration. It cannot validate the HTTPS/DNS evidence itself. An invalid first registration can squat the Merchant ID and deny service to the legitimate domain owner. This is a deployment blocker under the no-admin/no-recovery governance model.

### 16.6 Reference Implementation Boundary

`reference/merchant_identity.py` implements CP-MID-1, Identity Record JCS hashing, Identity Anchor signature verification, contiguous record-history validation, key lifecycle checks, authority-epoch checks, and comparison against a caller-supplied normalized Registry event. It does not fetch DNS/HTTPS evidence, authenticate TLS/DNS responses, authenticate Registry logs or finality, validate public-suffix status, or establish legal identity. Those remain Independent Verifier responsibilities.

## 17. Normative Reconciliation Addendum — Non-Backdating Identity History

**Status:** Draft normative clarification for the third-revision branch.

Identity Record versions MUST form a monotonically ordered history. A later record's signed issued_at MUST NOT precede the prior record's issued_at. A newly introduced Merchant Signing Key MUST NOT declare valid_from earlier than the preceding Identity Record's issued_at. A transition of an existing ACTIVE signing key to SUPERSEDED or REVOKED MUST NOT declare status_effective_at earlier than the preceding Identity Record's issued_at.

These constraints prevent a later signed record from silently backdating key introduction or revocation across the immediately preceding record boundary. They do not turn issued_at, valid_from, or status_effective_at into trusted timestamps. Those values remain signed assertions. A verifier MUST use authenticated, canonical Registry event/block history or another explicitly accepted time-evidence mechanism to establish the actual order in which identity versions and key transitions became effective. If that order cannot be established, historical key authorization MUST remain INDETERMINATE.

The reference implementation reference/merchant_identity.py enforces non-decreasing record issuance assertions and the non-backdating constraints for new keys and key-status transitions. Negative tests cover backdated new-key validity, backdated key revocation, and backwards record issuance time.

## 18. Normative Reconciliation Addendum — Registry Identity Event Type

The verifier MUST bind the final signed Identity Record version to the exact Registry event type that represents its transition:

- Identity version 1 MUST match MerchantAuthorityRegistered.
- A transition to a new Registry Authority address with the corresponding authority-epoch increment MUST match MerchantAuthorityRotated.
- A non-rotating active identity-record update MUST match MerchantIdentityRecordUpdated.
- A terminal Registry Authority revocation MUST match MerchantAuthorityRevoked.

A verifier MUST NOT accept any event from this set merely because the final address and version fields happen to match. It MUST derive the expected transition from the ordered signed Identity Record history and compare the exact event type against the authenticated Registry log and transaction context.

An ACTIVE Merchant Signing Key MUST NOT carry status_effective_at or reason_code. SUPERSEDED and REVOKED keys MUST carry both fields. Historical key status and public-key bindings MUST remain immutable after the transition.

The EVM event decoder MUST normalize the event's actual fields without inventing data. MerchantAuthorityRotated identifies the current authority through newAuthority; MerchantAuthorityRevoked identifies the terminal authority through previousAuthority. MerchantIdentityRecordUpdated does not emit an authority address, so the verifier MUST bind it to the unchanged authority already established by the preceding authenticated Registry event and confirm the unchanged authority epoch. The Registry Namespace ID is obtained from the deployed contract's immutable getter and independently checked against the chain/address-specific Namespace derivation.


## 18. Historical Merchant Signing Key authorization

The reference helper `authorize_intent_signature` validates the complete anchor-signed Merchant Identity Record history, selects the latest identity snapshot whose declared `issued_at` is not later than the Payment Intent's declared `issued_at`, and verifies the Intent Ed25519 signature with the key authorized by that snapshot. The selected key must have reached `valid_from`; a superseded or revoked key is rejected when its declared `status_effective_at` is at or before the Intent's declared issuance time. Historical key status is not retroactively rewritten.

This is a cryptographic consistency check over signed records and a merchant-asserted Intent timestamp. It does not create a trusted timestamp. It does not independently prove domain control from HTTPS/DNS TXT evidence, authenticate the corresponding Registry event against the canonical Ethereum Registry deployment and finality, or validate the initial enrollment of the identity anchor. Those predicates remain separate and must not be inferred as PASS from successful signature verification.
