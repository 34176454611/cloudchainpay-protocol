# CCP-SPEC-002 — Merchant-Controlled Registry Authority

**Version:** 0.1
**Status:** Draft
**Governance Model:** Merchant-Controlled Authority
**Applies to:** CloudChainPay Protocol v0.1

## 1. Design Principle

Each merchant independently controls its Registry Authority.

The CloudChainPay project, its developers, and its official service operators shall not possess default administrative authority over merchant registrations or payment records.

Registry permissions shall be enforced by publicly specified smart-contract rules. No official CloudChainPay approval shall be required for a merchant to register or operate its own Registry Authority.

## 2. Separation of Keys

CloudChainPay v0.1 distinguishes two independent cryptographic identities.

### 2.1 Merchant Signing Key

- Algorithm: Ed25519.
- Purpose: Sign Payment Intents and merchant-originated protocol statements.
- Controlled exclusively by the merchant.
- Must not be used as the Registry transaction authority.

### 2.2 Registry Authority

- Initial Registry Host network: Ethereum Mainnet (target network; deployment parameters remain unresolved).
- Identity: A merchant-controlled TRON account address.
- Purpose: Authorize merchant operations on the Claim Registry.
- Controlled exclusively by the merchant.
- Must not be treated as proof that an external blockchain transfer has occurred.

Compromise of one key must not automatically imply compromise of the other.

## 3. Merchant Registration

A merchant may independently register its identity and Registry Authority.

The proposed registration record contains:

- `merchant_id_hash`
- `authority_address`
- `authority_epoch`
- `registration_nonce`
- `registration_block`
- `registration_status`

The merchant initiates Registry operations through a transaction authorized by its own Registry Authority account on the Ethereum Mainnet Registry deployment.

The Registry records the registration and emits a publicly observable event.

The Registry shall not require an official CloudChainPay account, API key, approval, or administrative signature.

A registration record establishes that an Authority address registered a particular merchant identifier. It does not, by itself, prove ownership of the corresponding domain name.

## 4. Merchant Identity Binding

The merchant publishes its identity document at:

`https://<merchant-domain>/.well-known/cloudchainpay.json`

The document shall identify:

- Merchant ID.
- Registry reference.
- Current Registry Authority address.
- Merchant Signing Key.
- Key identifiers and applicable status information.

The document must contain verifiable proof connecting the merchant-controlled Registry Authority to the published merchant identity.

Independent Verifiers shall check both:

1. The merchant's published identity document and its cryptographic signatures.
2. The corresponding Registry records and Authority history.

The Registry contract does not independently establish DNS or domain ownership.

A mismatch between the published identity document and the Registry record must not be accepted as a valid merchant identity binding.

Multiple conflicting claims for the same Merchant ID must be handled explicitly. A first-registered record must not automatically be treated as proof of domain ownership.

## 5. Authority Rotation

A merchant may replace its Registry Authority without requiring approval from CloudChainPay.

The proposed rotation procedure is:

1. The current Authority authorizes a rotation to a new TRON address.
2. The Registry verifies the authorization.
3. The Registry records the new Authority and increments `authority_epoch`.
4. The Registry emits an Authority Rotation event.
5. The merchant updates its published identity document.

The previous Authority shall no longer authorize new operations after the rotation becomes effective.

Historical registrations and settlement records must remain verifiable.

The exact transaction authorization, effective-block semantics, and recovery procedure must be specified in the Registry contract specification.

## 6. Authority Revocation

A merchant may revoke its Registry Authority using the currently authorized account.

Revocation must:

- Prevent new operations under the revoked Authority.
- Preserve historical registration and settlement records.
- Emit a publicly verifiable revocation event.
- Preserve sufficient information for historical verification.

Revocation must not silently delete or rewrite historical records.

Revocation of an Authority must not automatically invalidate all historical merchant signatures. Historical verification must consider the relevant key history and available time evidence.

## 7. Key Loss and Recovery

CloudChainPay v0.1 must not assume that a lost Authority can be recovered through an official administrator.

A recovery mechanism must be explicitly defined before production deployment.

Possible mechanisms for future specification include:

- A merchant-designated recovery address.
- A merchant-controlled multi-signature arrangement.
- A time-delayed recovery procedure.
- An independently verifiable recovery authorization.

No recovery mechanism shall grant CloudChainPay unilateral control over merchant permissions.

Until a recovery mechanism is implemented and tested, loss of the controlling Authority may result in permanent loss of the ability to administer that merchant's Registry identity.

## 8. Registry Administrative Boundaries

The Registry shall not provide CloudChainPay officials with unilateral capabilities to:

- Change a merchant's Authority.
- Sign or submit claims on behalf of a merchant.
- Delete historical payment registrations.
- Rewrite settlement records.
- Freeze merchant permissions without a protocol-defined authorization mechanism.

Any exceptional administrative or emergency mechanism must be explicitly documented, publicly observable, and subject to independent security review.

The v0.1 deployment should prefer an immutable Registry contract without privileged upgrade controls.

## 9. Independent Verification Requirements

An Independent Verifier must independently evaluate:

- Merchant identity and domain binding.
- Merchant Signing Key validity.
- Registry Authority ownership and authorization.
- Authority rotation and revocation history.
- Payment Intent signatures.
- Payment Registration records.
- Settlement Claim authorization.
- Actual blockchain transfer evidence.

A successful Registry transaction alone does not establish that a payment has been completed.

## 10. Security and Governance Limitations

Merchant-controlled Authority removes the need for an official intermediary to approve routine merchant operations.

It does not eliminate:

- Private-key compromise.
- Domain compromise.
- Malicious merchant behavior.
- Incorrect identity publication.
- Registry smart-contract vulnerabilities.
- Blockchain consensus and finality risks.
- Loss of merchant credentials.

The Registry contract and its authorization state machine must undergo implementation testing and independent security review before production deployment.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 14. Normative Reconciliation Addendum — Registry Authority Host and Key Separation

**Status:** Draft normative clarification. This section supersedes earlier statements that identify TRON as the initial Registry Authority network.

### 14.1 Registry Host

The initial Claim Registry target network is Ethereum Mainnet. The Registry Authority account is therefore an account authorized by the specific Ethereum Mainnet Registry deployment. This does not mean that the Registry Authority account is the Merchant Signing Key or the Merchant Identity Anchor.

Payment networks are independent of the Registry Host. A merchant may accept a payment option on a supported payment network while its registration and claim records are written to the Ethereum Mainnet Registry.

### 14.2 Distinct Key Roles

The protocol distinguishes at least:

- **Merchant Identity Anchor:** Establishes continuity of the merchant identity record.
- **Merchant Signing Key:** Ed25519 key used to sign Payment Intents and merchant statements.
- **Registry Authority Account:** Ethereum account authorized by the Registry to submit registration, claim, and other permitted Registry operations.
- **Receipt Issuer Key:** Key used by a Receipt Issuer to sign receipt commitments.

These roles MUST have separately defined authorization and status histories. Compromise, rotation, or revocation of one role MUST NOT automatically be treated as compromise, rotation, or revocation of another.

### 14.3 Authority Epoch and Historical Operations

Registry Authority rotation MUST increment a Registry-defined authority epoch and preserve the historical account/epoch mapping. New operations MUST satisfy the currently effective authorization rules. Historical registration and claim records MUST remain attributable to the authority epoch under which they were accepted.

The handling of transactions submitted before rotation but finalized after rotation MUST be defined by the Registry contract's deterministic ordering and finality rules before implementation. No off-chain operator discretion may silently decide the result.

### 14.4 Recovery Scope

The v0.1 protocol MUST NOT imply that a compromised or lost Registry Authority can always be recovered. Recovery is supported only if the deployed Registry contract exposes an explicit, documented, and independently verifiable recovery mechanism. If no such mechanism is deployed, the protocol MUST state that on-chain authority recovery is unsupported for that Registry instance. A project operator MUST NOT claim unilateral recovery authority unless it is explicitly encoded in the verified deployment.

### 14.5 Deployment Configuration Is Unresolved

The Ethereum Mainnet Registry contract address, deployment account, Registry Authority administration, upgradeability, pause authority, timelock, and emergency recovery configuration remain unresolved. This specification does not assert that a contract has been deployed or that any particular governance model is active.


## 15. Key Lifecycle State Separation

The following key/authority lifecycles MUST be modeled independently. A single generic "merchant key status" MUST NOT be used for all roles.

### 15.1 Merchant Signing Key

A Merchant Signing Key record MUST identify the key ID, Ed25519 public key, Merchant ID, authorization record, validity context, and status history. The minimum logical states are ACTIVE, SUPERSEDED, and REVOKED.

- ACTIVE: authorized for new signatures under the current identity record.
- SUPERSEDED: no longer authorized for new signatures, but historical signatures remain evaluable under the historical authorization record.
- REVOKED: authorization has been withdrawn or the key is reported compromised; the revocation record MUST identify its effective-time/block semantics and reason category where disclosable.

A key's current status MUST NOT be used as a substitute for its historical status at the relevant signing time. If the effective time of revocation cannot be established reliably, the verifier MUST report the uncertainty.

### 15.2 Registry Authority Account

Registry Authority status and authority_epoch are determined by the deployed Registry's state and finality rules. Rotation, revocation, and any recovery operation MUST be represented by verifiable Registry state transitions. Merchant Signing Key status MUST NOT automatically rotate or revoke the Registry Authority Account.

### 15.3 Merchant Identity Anchor

The Merchant Identity Anchor establishes continuity of the identity record and has its own authorization and recovery lifecycle. v0.1 MUST NOT imply that an identity-anchor recovery path exists unless the applicable identity profile and Registry implementation define and enforce it. If no recovery mechanism is available, loss or compromise of the anchor MUST be disclosed as an unresolved identity-continuity risk.

### 15.4 Receipt Issuer Key

Receipt Issuer Key lifecycle is controlled by the Receipt Issuer's own identity and authorization policy. It MUST NOT be inferred from merchant signing-key or Registry Authority status. Receipt issuer key status MUST be recorded separately in the receipt trust evidence.
