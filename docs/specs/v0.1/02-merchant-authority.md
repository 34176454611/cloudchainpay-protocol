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

- Initial network: TRON.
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

The merchant initiates registration through a transaction authorized by its own TRON Authority account.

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
