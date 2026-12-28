# CCP-SPEC-004 — Payment Intent Specification

**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Applies to:** CloudChainPay Protocol v0.1

## 1. Purpose and Scope

This specification defines the structure, generation, signing, registration, and validation of a CloudChainPay Payment Intent.

A Payment Intent is a merchant-authorized digital statement describing a specific payment obligation.

It provides a deterministic and verifiable description of:

- The merchant requesting payment.
- The commercial payment obligation.
- The blockchain network.
- The payment asset.
- The recipient address.
- The exact amount.
- The validity period.
- The required payment-binding method.
- The designated Claim Registry.

A Payment Intent does not prove that funds have been transferred.

It is a signed payment commitment that must be combined with independently verifiable blockchain evidence and Registry records.

This specification defines the v0.1 baseline. It does not claim that the format or implementation is production-ready.

## 2. Terminology and Object Separation

The following objects must remain distinct.

### 2.1 Payment ID

Payment ID identifies a commercial payment obligation.

It is not a transaction hash, wallet address, or blockchain event identifier.

### 2.2 Payment Intent

Payment Intent is the complete structured payment request authorized by a merchant.

It contains the Payment ID and the parameters required to fulfill the payment obligation.

### 2.3 Order Nonce

Order Nonce distinguishes payment obligations associated with the same merchant order reference.

It participates in Payment ID derivation.

It must be generated using a cryptographically secure random number generator.

### 2.4 Payment Nonce

Payment Nonce distinguishes a particular Payment Intent and protects the signed request against replay or unintended reuse.

It is independent of the Order Nonce.

### 2.5 Intent Hash

Intent Hash is the cryptographic digest of the canonical Payment Intent document.

It commits to the complete set of signed payment parameters.

### 2.6 Merchant Signature

Merchant Signature proves that the holder of the relevant merchant signing key authorized the exact Payment Intent bytes defined by this specification.

It does not prove that the merchant is honest or that the underlying commercial order is legitimate.

### 2.7 Registry Registration

Registry Registration records the Payment ID and Intent Hash in the designated Claim Registry.

Registration does not prove that a blockchain transfer has occurred.

## 3. Payment ID Generation

### 3.1 Design Requirements

Payment ID must:

- Be deterministic for the same defined input fields.
- Distinguish different payment obligations.
- Be independent of blockchain transaction identifiers.
- Be independent of the recipient address.
- Be independent of the payment amount.
- Avoid dependence on a centralized ID-generation service.
- Be reproducible by independent implementations.

A Payment ID must not be generated using a timestamp alone, a sequential database counter, or an unqualified random string.

### 3.2 Required Inputs

The v0.1 Payment ID derivation uses:

1. Protocol Domain.
2. Merchant ID.
3. Merchant Order Reference.
4. Order Nonce.

The Order Nonce must contain at least 128 bits of cryptographically secure randomness.

A merchant must not reuse an Order Nonce for a different payment obligation under the same Merchant ID.

### 3.3 Merchant Order Reference

Merchant Order Reference is an opaque merchant-defined identifier for the relevant commercial order or payment obligation.

Requirements:

- It must be a UTF-8 string.
- It must be normalized using Unicode NFC before encoding.
- It must be case-sensitive.
- It must not contain prohibited control characters.
- Its encoded length must not exceed 256 bytes.
- It should not contain unnecessary personal information.

The merchant is responsible for ensuring that the reference identifies the intended commercial obligation.

A merchant must not assume that an external verifier can infer the meaning of a private order reference.

### 3.4 Canonical Merchant ID

Merchant ID must use the canonical representation defined by CCP-SPEC-003.

For v0.1, its string representation begins with:

`dns:`

The canonical hostname follows that prefix.

The exact canonicalization procedure must be identical across implementations.

### 3.5 CP-ENC-1 Encoding

Payment ID derivation uses the CP-ENC-1 tagged field encoding.

Each field is encoded as:

`field_tag || field_length || field_value`

Where:

- `field_tag` is exactly one unsigned byte.
- `field_length` is an unsigned 32-bit big-endian integer.
- `field_value` is the exact byte sequence defined for that field.

The v0.1 field assignments are:

| Field | Tag | Encoding |
|---|---:|---|
| Protocol Domain | 0x01 | ASCII bytes |
| Merchant ID | 0x02 | UTF-8 canonical string |
| Merchant Order Reference | 0x03 | UTF-8 NFC string |
| Order Nonce | 0x04 | Exactly 16 random bytes |

The Protocol Domain value is:

`CLOUDCHAINPAY-PAYMENT-ID-V1`

The complete encoded message is:

`M = Encode(0x01, ProtocolDomain) || Encode(0x02, MerchantID) || Encode(0x03, OrderReference) || Encode(0x04, OrderNonce)`

Where:

`Encode(tag, value) = tag || uint32_be(length(value)) || value`

No field may be omitted, reordered, or encoded using an alternative representation.

### 3.6 Payment ID Hash

The Payment ID digest is:

`PaymentIDHash = SHA256(M)`

The external Payment ID representation is:

`ccp1_<lowercase-hex-encoded-PaymentIDHash>`

The hexadecimal digest must contain exactly 64 lowercase hexadecimal characters.

The prefix identifies the Payment ID format version.

Future changes to field encoding or derivation must use a new version prefix and domain-separation value.

### 3.7 Collision and Uniqueness

SHA-256 provides a computationally strong collision-resistance assumption for this construction.

This does not provide a global uniqueness guarantee across independent Registry instances.

The designated Registry must enforce the Payment ID uniqueness rules within its own namespace.

A merchant must not intentionally reuse a Payment ID for a different payment obligation.

## 4. Payment Intent Data Structure

### 4.1 General Requirements

Payment Intent must be represented as a JSON object.

The document must:

- Use UTF-8 encoding.
- Contain no duplicate JSON object keys.
- Use the exact field names defined by this specification.
- Reject unsupported protocol versions.
- Reject unknown critical fields.
- Avoid floating-point numbers for monetary values.
- Use explicit representations for blockchain and asset identifiers.

The canonical serialization format is RFC 8785 JSON Canonicalization Scheme (JCS).

### 4.2 Required Fields

The proposed v0.1 Payment Intent contains:

| Field | Type | Description |
|---|---|---|
| `protocol_version` | string | Protocol version |
| `merchant_id` | string | Canonical Merchant ID |
| `payment_id` | string | Derived Payment ID |
| `order_ref` | string | Merchant Order Reference |
| `order_nonce` | string | 128-bit random nonce, encoded as specified |
| `payment_nonce` | string | Independent 128-bit random nonce |
| `chain_ref` | string | Canonical blockchain network identifier |
| `asset_id` | string | Canonical asset identifier |
| `recipient` | string | Exact destination address |
| `amount` | string | Positive integer in the asset's smallest unit |
| `issued_at` | string | Intent creation time |
| `expires_at` | string | Intent expiration time |
| `binding_mode` | string | Required payment-binding method |
| `registry_ref` | string | Designated Registry instance |
| `key_id` | string | Merchant signing key identifier |
| `identity_version` | string | Merchant identity version |

All fields are mandatory for the v0.1 baseline unless a later normative schema explicitly defines otherwise.

### 4.3 Field Encoding

`protocol_version` must identify the supported Payment Intent format.

`merchant_id` must use the canonical Merchant ID representation.

`payment_id` must be derived using the algorithm in Section 3.

`order_ref` must satisfy the normalization and length requirements in Section 3.3.

`order_nonce` and `payment_nonce` must each contain at least 128 bits of independently generated cryptographic randomness.

Both nonce fields must use a single formally specified encoding. The implementation specification must define whether their JSON representation uses lowercase hexadecimal or unpadded Base64URL and provide test vectors.

`chain_ref` must identify one specific blockchain network, not merely a blockchain family.

`asset_id` must identify one specific asset on that network.

`recipient` must use the canonical address representation required by the selected chain profile.

`amount` must be a positive base-10 integer string representing the asset's smallest unit.

`issued_at` and `expires_at` must use the protocol-defined UTC timestamp representation.

`binding_mode` must identify a supported binding method.

`registry_ref` must identify the exact Registry instance used for registration.

`key_id` must reference a signing key in the merchant's identity history.

`identity_version` must reference the applicable merchant identity version.

## 5. Amount and Asset Semantics

### 5.1 Integer-Only Amounts

Monetary values must never use JSON floating-point numbers.

The amount must be encoded as a decimal integer string.

Example:

`"amount": "1250000"`

The interpretation depends on the asset's smallest unit.

A verifier must not assume that all assets use the same decimal precision.

### 5.2 Asset Identification

An asset identifier must include sufficient information to identify the exact asset on the specified chain.

For a token contract, the asset identifier must identify the contract address.

A token symbol such as `USDT` is not sufficient to identify an asset.

The verifier must check the actual on-chain contract and applicable asset profile.

### 5.3 Asset Profile

Each supported asset requires a defined profile containing:

- Chain reference.
- Contract address, where applicable.
- Token standard.
- Decimal precision.
- Transfer-event interpretation.
- Address encoding.
- Relevant asset-specific restrictions.

A symbol, logo, or display name must never replace the canonical asset identifier.

## 6. Payment Intent Signing

### 6.1 Signing Algorithm

The proposed v0.1 merchant signing algorithm is Ed25519.

The signing key must be associated with the merchant identity defined by CCP-SPEC-003.

The signing private key must remain under merchant control.

### 6.2 Canonical Serialization

The Payment Intent object must be serialized using RFC 8785 JCS.

The resulting canonical UTF-8 byte sequence is the exact object being committed to by the signature.

Implementations must not sign arbitrary JSON formatting or a separately reconstructed subset of fields.

### 6.3 Intent Hash

The proposed Intent Hash construction is:

`IntentHash = SHA256("CCP-INTENT-HASH-V1" || JCS(PaymentIntent))`

The domain-separation prefix is ASCII encoded.

The exact byte sequence must be covered by normative test vectors.

### 6.4 Signature

The proposed signature construction is:

`Signature = Ed25519.Sign(MerchantPrivateKey, "CCP-INTENT-SIGN-V1" || IntentHash)`

The verifier must:

1. Reconstruct the canonical Payment Intent.
2. Recompute the Intent Hash.
3. Resolve the applicable merchant signing key.
4. Check the key's identity history and status.
5. Verify the Ed25519 signature.

The signature must be rejected if any signed field has changed.

### 6.5 Signature Envelope

The signature must be stored separately from the Payment Intent object.

The proposed envelope contains:

- `signature_version`
- `signature_algorithm`
- `key_id`
- `intent_hash`
- `signature`

The envelope must not be included in the bytes used to calculate the Intent Hash.

This separation prevents recursive hashing.

## 7. Intent Validity and Expiration

### 7.1 Time Fields

`issued_at` records the merchant-declared creation time.

`expires_at` records the merchant-declared expiration time.

Both fields must use the same defined UTC timestamp format.

A merchant-declared timestamp is not a trusted timestamp.

### 7.2 Validity Constraints

The following constraints apply:

- `expires_at` must be later than `issued_at`.
- The validity duration must comply with the applicable protocol policy.
- A verifier must reject malformed or impossible time values.
- An expired Intent must not be treated as a valid new payment request.

The maximum allowed Intent lifetime and permitted clock tolerance must be defined by the applicable protocol profile before production deployment.

### 7.3 On-Chain Payment Time

Payment expiration must be evaluated using the chain-specific inclusion-time rules defined by the relevant Finality Profile.

A verifier must not rely solely on the time at which a merchant or API reports receiving a transaction.

The Finality Profile must define:

- Which block timestamp or chain time is authoritative.
- Permitted timestamp tolerance.
- Treatment of delayed inclusion.
- Treatment of reorganizations and non-final blocks.

A transaction included before expiration but finalized afterward must be evaluated according to the specified chain profile.

### 7.4 Expiration Does Not Delete History

Expiration does not delete the Payment Intent or its Registry records.

Historical evidence must remain available.

An expired Intent cannot be silently reissued with modified payment parameters.

A new payment obligation or payment attempt must follow the protocol's new-intent rules.

## 8. Payment Binding Requirements

### 8.1 Binding Mode

The v0.1 baseline uses:

`ADDRESS_BINDING`

The Intent must identify the exact recipient address.

The merchant must ensure that the recipient address is uniquely assigned according to the Registry and merchant address-management rules.

### 8.2 Address Binding

The verifier must check that the actual blockchain transfer matches:

- The specified chain.
- The specified asset contract.
- The specified recipient.
- The exact amount.
- The applicable payment obligation.
- The required transaction finality conditions.

A matching amount alone is never sufficient proof of payment.

### 8.3 Transfer Locator

The final settlement evidence must identify the specific transfer event.

The proposed locator consists of:

- `chain_ref`
- `transaction_id`
- `event_index`

A transaction hash without an event locator is insufficient when a transaction contains multiple relevant transfer events.

### 8.4 Unsupported Binding Modes

The v0.1 baseline does not require support for:

- Shared-address amount matching.
- Partial payments.
- Multiple transfers accumulated into one payment.
- Overpayments.
- Automatic payment substitution.
- Alternative recipients.

Such cases must not be silently interpreted as successful settlement.

Future binding modes require separate specifications.

## 9. Registry Registration Lifecycle

### 9.1 Registration Sequence

The proposed v0.1 lifecycle is:

1. The merchant creates a unique payment recipient address.
2. The merchant generates the Order Nonce and Payment Nonce.
3. The merchant constructs the Payment Intent.
4. The merchant derives the Payment ID.
5. The merchant signs the canonical Payment Intent.
6. The merchant submits the Payment ID and Intent Hash to the designated Registry.
7. The Registry records the registration.
8. The merchant waits for the registration transaction to satisfy the applicable finality policy.
9. Only then may the merchant present the registered payment instructions as ready for payment.

### 9.2 Registration Record

The Registry registration must bind the relevant values:

- Payment ID.
- Intent Hash.
- Merchant identity reference.
- Chain reference.
- Asset identifier.
- Recipient address.
- Expiration information.
- Registry-specific registration identifier.

The exact on-chain storage layout and event schema are defined by the Registry contract specification.

### 9.3 Registration Is Not Settlement

A successful registration proves only that the specified payment commitment was recorded under the Registry's rules.

It does not prove:

- That the customer paid.
- That a transfer exists.
- That a transfer is final.
- That the merchant fulfilled an order.

The Independent Verifier must separately verify settlement evidence.

### 9.4 Immutability

A registered Payment Intent must not be silently overwritten.

Any invalidation, supersession, or correction must produce an explicit historical event under the Registry rules.

The original Intent Hash and registration evidence must remain available.

## 10. Payment Attempts and Reissuance

### 10.1 One Intent, One Formal Settlement

The v0.1 baseline defines one Payment Intent as one payment obligation with one formal settlement claim.

Partial settlement and cumulative settlement are not supported.

### 10.2 New Payment Attempts

If a payment attempt must be replaced, the merchant must create a new Payment Intent with a new Payment Nonce and a new Payment ID according to the applicable order-obligation policy.

The relationship between the old and new intents must be explicitly recorded.

The old Intent must not be deleted or silently modified.

### 10.3 Duplicate Transfers

If multiple transfers appear to satisfy the same Payment Intent, the verifier must not arbitrarily choose one and report an unambiguous result.

The applicable verification result must be `AMBIGUOUS` or `CONFLICT`, depending on the evidence and Registry state.

The formal duplicate-claim rules are defined in the Payment Binding and Registry specifications.

## 11. Privacy Considerations

Payment Intent is a potentially public and portable evidence object.

Merchants should avoid placing unnecessary personal information in:

- Merchant Order Reference.
- Payment metadata.
- Public Registry fields.
- Publicly accessible identity documents.

Where appropriate, merchants may use opaque order references or privacy-preserving reference schemes.

Any hashing or transformation of order references must be specified consistently so that independent implementations can reproduce Payment ID derivation.

A plain hash of a low-entropy or predictable order reference may be vulnerable to guessing.

Privacy mechanisms must not undermine deterministic verification.

## 12. Error Handling and Validation

A verifier must reject a Payment Intent when:

- The protocol version is unsupported.
- Required fields are missing.
- Duplicate JSON keys are present.
- Canonicalization fails.
- The Payment ID does not match its derivation inputs.
- A nonce is malformed.
- The amount is zero, negative, or improperly encoded.
- The chain or asset identifier is invalid.
- The recipient address is invalid.
- The Intent Hash does not match the canonical document.
- The merchant signature is invalid.
- The signing key is not valid under the applicable identity rules.
- The Registry reference is inconsistent.
- The Intent violates its validity constraints.

A verifier must distinguish malformed input from unavailable evidence.

Unavailable evidence must not automatically be interpreted as proof of fraud or proof of payment failure.

## 13. Security Requirements

Implementations must:

- Generate nonces using a cryptographically secure random number generator.
- Never reuse nonces where uniqueness is required.
- Use deterministic canonical serialization.
- Apply explicit domain separation to hash and signature operations.
- Validate all field lengths and encodings.
- Reject unsupported versions.
- Preserve original signed documents.
- Preserve historical merchant identity and key status evidence.
- Verify Registry records independently.
- Avoid trusting a merchant API as the sole source of payment truth.

Ed25519 and SHA-256 are the proposed v0.1 baseline.

Future cryptographic changes must follow the protocol's cryptographic agility requirements.

## 14. Implementation Status and Open Issues

This document is a protocol specification draft.

The following items remain open and must be completed before implementation is considered interoperable:

- Formal JSON Schema.
- Exact nonce JSON encoding.
- Exact chain reference registry.
- Exact asset identifier format.
- Canonical TRON address representation.
- Maximum Intent lifetime.
- Clock-skew and timestamp tolerance.
- Exact CP-ENC-1 test vectors.
- Exact JCS and Intent Hash test vectors.
- Ed25519 signature test vectors.
- Registry registration interface.
- Payment Intent supersession rules.
- Merchant address allocation requirements.
- Cross-language SDK compatibility tests.

No production-ready Payment Intent implementation is claimed.

---

---

## 17. Normative Reconciliation Addendum — v0.1 Third Revision

**Status:** Draft normative clarification. This section supersedes inconsistent earlier proposals in this document. Where an earlier section conflicts with this addendum, this addendum controls for the v0.1 third-revision branch.

### 17.1 Multi-Chain Payment Intent Shape

A v0.1 Payment Intent represents one commercial payment obligation and MUST contain a non-empty `payment_options[]` array. Each option MUST identify exactly one payment network, one exact asset, one recipient, one positive base-unit amount, one Binding Profile, and one Finality Profile.

Payment options are alternatives, not additive installments. A verifier MUST evaluate a transfer against one specific option. A merchant MUST NOT add amounts across options to satisfy the obligation. Partial payment, cumulative payment, and overpayment settlement remain out of scope.

The Payment ID is shared by all options in the same Payment Intent. It identifies the commercial obligation and MUST NOT be recomputed when selecting among its alternative payment networks. A successful Registry claim for the Payment ID consumes the single settlement opportunity across all options.

The canonical asset reference MUST be scoped by the exact ChainRef and identify the asset standard and chain-specific asset identifier. A ticker or display symbol alone is insufficient. The option MUST carry an explicit decimal precision or reference a versioned Asset Profile that fixes it.

### 17.2 Nonce Encoding and Payment ID Inputs

Both `order_nonce` and `payment_nonce` MUST be generated independently using a cryptographically secure random generator and MUST each contain exactly 16 raw bytes in v0.1. Their JSON representation MUST be exactly 32 lowercase hexadecimal characters. Implementations MUST decode the hexadecimal representation to the 16 raw bytes before cryptographic processing.

Payment ID derivation MUST use the CP-ENC-1 encoding defined in Sections 3.5–3.6:

`Encode(tag, value) = tag || uint32_be(length(value)) || value`

The four tagged fields MUST appear in the defined order, with the exact Protocol Domain, canonical Merchant ID bytes, NFC-normalized Order Reference bytes, and 16 raw Order Nonce bytes. Payment Nonce MUST NOT participate in Payment ID derivation. Payment Nonce MUST participate in the signed Payment Intent commitment.

The Order Nonce identifies the commercial obligation instance. The Payment Nonce identifies the particular signed Intent instance. Neither nonce may be substituted for the other.

### 17.3 Canonical Intent and Signature Envelope

The signed Payment Intent MUST be a single canonical JSON object serialized using RFC 8785 JCS. The signature envelope MUST be outside the object whose bytes are hashed, to avoid recursive commitment. The envelope MUST identify the signature algorithm, key identifier, Intent Hash, and signature value.

The exact normative digest preimage, signature domain-separation bytes, signature-value encoding, and cross-language vectors remain implementation blockers until frozen in a subsequent cryptographic profile and SPEC-012. Implementations MUST NOT treat the illustrative constructions in Sections 6.3–6.4 as finalized interoperability rules until those vectors are published.

The Payment Intent MUST include the derived `payment_id`, `payment_nonce`, and all `payment_options[]` fields in the signed commitment. A change to any signed field requires a new signature and a new Intent Hash.

### 17.4 Replacement Semantics

Replacing a Payment Intent MUST create a new Order Nonce, Payment Nonce, Payment ID, Intent Hash, and merchant signature. The replacement MUST include `replaces_payment_id`; an initial Intent MUST omit that field. The replacement reference participates in the Intent Hash and merchant signature but MUST NOT participate in Payment ID derivation.

A replacement MUST preserve the old Intent and its evidence. It MUST NOT transfer an old on-chain payment or Transfer Locator to the new Payment ID. A replacement link is a historical relationship, not proof that the replacement payment was made.

A Registry MAY atomically supersede an old registration only when its state and late-claim rules permit it. If the old registration is EXPIRED, its state MUST remain EXPIRED; the Registry MAY append a replacement-link record without rewriting that historical state. An expired registration MUST NOT be replaced until its applicable late-claim deadline has passed and no settlement claim or settlement record exists. If no late-claim window is configured, the profile MUST define expiration as the claim cutoff. If neither boundary is defined, the Registry MUST reject the replacement.

### 17.5 Retry and Key Rotation

A network retry of the same submission MUST reuse the exact same Payment ID, nonces, canonical Intent bytes, Intent Hash, and signature. A retry MUST NOT generate a new Intent.

A signing-key rotation that leaves the Intent content unchanged MUST NOT change the Payment ID or Intent Hash. Historical signature validity MUST be evaluated against the merchant identity and key-authorization history applicable under the identity specification.

### 17.6 Expiration and Inclusion

Intent expiration, transfer inclusion time, Registry claim time, and finality observation time are distinct facts. A verifier MUST apply the versioned Chain Finality Profile to determine whether the transfer inclusion time satisfies the Intent's expiration rule. A merchant API timestamp or claim-submission timestamp MUST NOT substitute for chain inclusion evidence.

A transaction included before expiry but finalized afterward MUST be evaluated under the explicit inclusion-time and finality rules of the selected profile. Where the profile does not define that case, the verifier MUST return an indeterminate or unsupported result rather than invent a grace period.

### 17.7 Required Field Names

For the v0.1 third-revision data model, the normative top-level field names are `protocol_version`, `merchant_id`, `payment_id`, `order_reference`, `order_nonce`, `payment_nonce`, `payment_options`, `issued_at`, `expires_at`, and the signature envelope. Each `payment_options[]` entry MUST contain `option_id`, `chain_ref`, `asset_ref`, `recipient`, `recipient_commitment`, `amount_base_units`, `binding_profile`, and `finality_profile`. Earlier single-chain fields such as top-level `chain_ref`, `asset_id`, `amount`, and `binding_mode` are superseded by the option structure.

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Dependencies: CCP-SPEC-001 through CCP-SPEC-012 as applicable. Implementation Status: Specification draft; not production-ready.

---

## 18. Normative Reconciliation Addendum — Frozen Draft v0.1 Intent Cryptographic Profile

**Status:** Draft normative clarification for the third-revision branch. This addendum supersedes conflicting illustrative or unresolved cryptographic wording in Sections 4 and 6. It freezes the byte-level profile for this work branch; it does not by itself establish production readiness or cross-language conformance.

### 18.1 Signed Object and Envelope Boundary

The signed object is the inner JSON object at the top-level `intent` member of the Payment Intent envelope. The sibling top-level `signature` object is not part of the JCS input and MUST NOT be included in the Intent Hash. The envelope MUST contain exactly the fields defined by the Payment Intent schema. The `key_id` is carried in the signature envelope and is cryptographically bound by the signature message defined in Section 18.5.

The v0.1 intent object MUST use the field names and multi-chain `payment_options[]` structure in Section 17.7. Earlier single-chain fields and the earlier proposed placement of `key_id` or `identity_version` inside the intent object are superseded. The signature envelope MUST contain `signature_version`, `signature_algorithm`, `key_id`, `intent_hash`, and `signature`.

### 18.2 Nonce and Payment ID Validation

`order_nonce` and `payment_nonce` MUST each be exactly 16 raw bytes represented in JSON as 32 lowercase hexadecimal characters. A verifier MUST reject uppercase hex, prefixes, whitespace, padding, or any other representation. Both values MUST be decoded to raw bytes before cryptographic use.

`order_reference` MUST already be Unicode NFC in the signed intent. It MUST be UTF-8 encodable and no longer than 256 bytes. A verifier MUST reject a non-NFC value; it MUST NOT silently normalize the signed object. CP-ENC-1 Payment ID derivation uses the 16 raw bytes decoded from `order_nonce`, the canonical ASCII Merchant ID, and the NFC UTF-8 Order Reference. `payment_nonce` MUST NOT participate in Payment ID derivation.

The `payment_id` MUST equal the exact CP-ENC-1 result. Implementations MUST compare all 64 lowercase hexadecimal digest characters and the `ccp1_` prefix.

### 18.3 JSON Input and RFC 8785 JCS

The input MUST be valid UTF-8 JSON without a byte-order mark. Duplicate object member names MUST be rejected before conversion to an in-memory object. Invalid UTF-8, unpaired surrogate code points, non-finite numeric constants, and floating-point values MUST be rejected. JSON integers MUST remain within the I-JSON safe integer range (absolute value no greater than 9007199254740991). The v0.1 schema uses an integer only for `asset_ref.decimals`; monetary quantities MUST remain decimal integer strings.

The canonical byte sequence MUST be produced by RFC 8785 JSON Canonicalization Scheme over the complete inner `intent` object. Implementations MUST follow RFC 8785 property ordering and string escaping; they MUST NOT use a language's default JSON serializer as a substitute unless it is proven byte-for-byte equivalent for the permitted data model. JCS does not normalize Unicode. The NFC requirement for `order_reference` is a separate semantic validation rule.

### 18.4 Intent Hash

Let `JCS_BYTES` be the UTF-8 bytes returned by RFC 8785 for the inner intent object. The exact digest preimage is:

```text
ASCII("CCP-INTENT-HASH-V1") || 0x00 || JCS_BYTES
```

The Intent Hash is SHA-256 over that byte sequence. Its binary form is exactly 32 bytes. Its envelope representation is exactly 64 lowercase hexadecimal characters. The NUL byte is mandatory and MUST NOT be omitted.

### 18.5 Ed25519 Signature Input

The v0.1 signature algorithm is pure Ed25519 as defined by RFC 8032; Ed25519ph and Ed25519ctx MUST NOT be substituted. The exact message supplied to Ed25519 is:

```text
ASCII("CCP-INTENT-SIGN-V1")
|| 0x00
|| INTENT_HASH_RAW_32
|| uint16_be(length(KEY_ID_ASCII))
|| KEY_ID_ASCII
```

`key_id` MUST match `[A-Za-z0-9._:-]{1,128}` and is encoded as ASCII. The two-byte length is unsigned big-endian and MUST equal the number of key identifier bytes. The signature MUST be exactly 64 raw Ed25519 signature bytes, represented in the envelope using canonical RFC 4648 standard Base64 with required padding (88 characters for a 64-byte signature). A verifier MUST reject non-canonical Base64 encodings.

The `key_id` MUST resolve to the historical Merchant Signing Key record applicable to the Intent. Signature verification MUST be followed by authorization/status evaluation under CCP-SPEC-003. A valid Ed25519 signature alone does not establish that the key was authorized.

### 18.6 Timestamp Representation

`issued_at` and `expires_at` MUST use UTC timestamps with whole-second precision in the exact form `YYYY-MM-DDTHH:MM:SSZ`. Lowercase separators, numeric offsets, fractional seconds, omitted seconds, and leap-second notation are not accepted in v0.1. Both values MUST be valid Gregorian calendar timestamps, and `expires_at` MUST be later than `issued_at`. These are merchant-declared values, not trusted timestamps; chain inclusion and finality interpretation remain governed by the selected Finality Profile.

### 18.7 Reference Vector and Verification Order

The normative draft vector is `CP-INTENT-CRYPTO-001` in `tests/vectors/payment-intent-crypto-v0.1.json`. It fixes the inner intent object, canonical JCS bytes, Intent Hash, signature message, test public key, and signature. The vector's private seed is public test material and MUST NEVER be used outside test execution.

A conforming verifier MUST, at minimum, perform these operations in order:

1. Strictly parse UTF-8 JSON and reject duplicate keys and disallowed numeric values.
2. Validate the envelope and intent structural schema.
3. Validate nonce encoding, NFC Order Reference, canonical Merchant ID, timestamps, and Payment ID derivation.
4. Canonicalize the inner intent object using RFC 8785 JCS.
5. Recompute and compare the Intent Hash.
6. Resolve `key_id` against the applicable historical merchant identity/key record.
7. Reconstruct the exact signature message and verify the Ed25519 signature.
8. Evaluate whether the resolved key was authorized and not disqualified under the applicable historical identity policy.

Failure at any step MUST prevent a successful commitment-verification result. Missing historical identity evidence MUST produce an indeterminate/unsupported outcome, not an assumed authorization.

### 18.8 Implementation Boundary

The reference helper and vector establish a reproducible Python test target for this draft profile. They do not prove independent cross-language interoperability, key lifecycle correctness, Registry state, blockchain payment, finality, or production security. Cross-language execution of the vector and integration with historical identity verification remain conformance gates.

---

## 19. Normative Reconciliation Addendum — CP-RC-1 Recipient Commitment

Each v0.1 Address Binding option MUST include `recipient_commitment`. Its value MUST be computed from the ChainRef and the canonical recipient string, using the exact tagged-field encoding:

```text
Encode(tag, value) = tag || uint32_be(length(value)) || value

M = Encode(0x01, ASCII("CLOUDCHAINPAY-RECIPIENT-COMMITMENT-V1"))
 || Encode(0x02, UTF8(chain_ref))
 || Encode(0x03, UTF8(canonical_recipient))

RecipientCommitment = SHA256(M)
```

The commitment is represented as 64 lowercase hexadecimal characters. The AssetRef MUST NOT be included in the preimage. The same chain/address therefore has the same RecipientCommitment across different assets, while the same address string on different chains has different commitments.

The recipient string MUST already be canonical under the referenced Chain Profile. A verifier MUST reject non-canonical recipient strings and MUST recompute the commitment; it MUST NOT trust a merchant-supplied commitment without recomputation. The RecipientCommitment is part of the signed Payment Intent and MUST be covered by the Intent Hash and Ed25519 signature.

The CP-RC-1 known-answer vector is `CP-RECIPIENT-COMMITMENT-001` in `tests/vectors/recipient-commitment-v0.1.json`. The Payment Intent cryptographic vector has been updated to include `recipient_commitment`. A Registry reservation is keyed by RecipientCommitment within its Namespace and is permanent; details are specified by CCP-SPEC-006 Section 18.

---

## 20. Normative Reconciliation Addendum — CP-OR-1 Order Reference Commitment for Registry Replacement

The Registry MUST compare Merchant Order Reference values during Payment Intent replacement without requiring the plaintext order reference to be stored on-chain. The client MUST derive the Registry comparison value from the already signed `order_reference` using CP-OR-1:

```text
Encode(tag, value) = tag || uint32_be(length(value)) || value

M = Encode(0x01, ASCII("CLOUDCHAINPAY-ORDER-REFERENCE-V1"))
 || Encode(0x02, UTF8(NFC(order_reference)))

OrderReferenceCommitment = SHA256(M)
```

The `order_reference` MUST already be NFC as required by Section 18.2. The commitment is 32 bytes and MUST be supplied to the Registry as a bytes32 value. It is a deterministic derivative of the signed Intent field; it is not an additional Payment Intent field and MUST NOT replace the original `order_reference`.

A verifier MUST recompute CP-OR-1 from the signed Intent and compare it with the Registry's stored `order_reference_hash` before accepting a Replacement Link Record. The Registry compares commitments but does not independently prove that a supplied commitment corresponds to the signed Intent. A mismatch MUST invalidate the replacement-link assessment.

## 21. Normative Reconciliation Addendum — Versioned AssetRef Binding

This section controls over inconsistent earlier single-asset field proposals in this document. The machine-readable v0.1 Payment Intent schema and the cryptographic known-answer vector define the normative object shape.

Each entry in `payment_options[]` MUST contain an `asset_ref` object with exactly these fields:

| Field | Requirement |
|---|---|
| `profile_id` | Canonical Asset Profile identifier |
| `profile_version` | Exact MAJOR.MINOR.PATCH profile version |
| `profile_hash` | Domain-separated SHA-256 hash of the complete JCS Asset Profile artifact |
| `standard` | One of `erc20`, `trc20`, or `native` |
| `identifier` | Exact canonical asset identifier defined by that profile |
| `decimals` | Verified integer precision from 0 through 255 |

The containing payment option's `chain_ref` is part of the same signed Intent and MUST equal the `chain_ref` declared by the referenced Asset Profile. The Asset Profile's `asset_standard` and `asset_identifier` MUST equal `asset_ref.standard` and `asset_ref.identifier`. A verifier MUST reject any mismatch. The `decimals` value MUST equal the frozen profile value and MUST be independently established under the profile's evidence requirements; ticker metadata or a third-party token list is insufficient.

The `profile_id`, `profile_version`, and `profile_hash` are signed by the merchant because they are inside the JCS Intent object. `profile_hash` is the domain-separated SHA-256 content hash of the complete profile document after RFC 8785 JCS canonicalization. A verifier MUST recompute the profile content hash, resolve that exact immutable profile version, and MUST NOT silently substitute the latest profile. A profile artifact promoted to frozen MUST be immutable. A changed profile requires a new version. The verifier MUST retain or obtain the exact profile artifact used for historical verification.

An Asset Profile reference identifies verification rules; it does not by itself prove that the asset is supported. Candidate, draft, deprecated, unresolved, or otherwise policy-ineligible profiles MUST NOT satisfy a production verification policy. The initial candidate profiles in CCP-SPEC-013 remain non-production candidates.

The AssetRef is an alternative-option property. Each option may reference a different chain-scoped asset profile. Options remain alternatives and MUST NOT be added together. The selected option's AssetRef, ChainRef, recipient, base-unit amount, Binding Profile, and Finality Profile MUST all be evaluated as one indivisible payment choice.

Because AssetRef is part of the Intent object, every AssetRef field is covered by RFC 8785 JCS, Intent Hash, and the merchant Ed25519 signature. Changing the profile identifier, version, content hash, standard, identifier, or decimals changes the Intent Hash and invalidates the existing signature.

The updated schema, reference validation, and deterministic cryptographic vector provide structural and byte-level checks. They do not perform live profile resolution, on-chain decimals reads, contract review, or production asset support certification.

## 22. Independent JavaScript Cryptographic Reproduction

The repository includes an independent Node.js implementation in `interop/javascript/intent-crypto.mjs` and a vector runner in `interop/javascript/verify-intent-vector.mjs`. It reproduces the published JCS bytes, Intent Hash, Ed25519 signing message, and signature verification using Node's cryptographic library. The runner is executed in CI alongside the Python known-answer tests.

This JavaScript artifact is an independent cryptographic vector implementation, not a complete production Payment Intent parser. In particular, a production JSON parser MUST still reject duplicate object keys and enforce the full v0.1 semantic validation rules before canonicalization.

## 23. Independent JavaScript CP-ENC-1 Reproduction

The repository includes `interop/javascript/payment-id.mjs` and a known-answer runner at `interop/javascript/verify-payment-id-vector.mjs`. The runner independently reproduces the CP-ENC-1 encoded preimage and Payment ID from the shared vector. CI executes it alongside the Python implementation. This is a second-language check of the published vector; it does not replace the normative byte-level definition or full semantic validation.

The published Intent cryptographic vector uses a synthetic `asset.test.ethereum` profile identifier and placeholder contract value solely to test signed-field canonicalization. It is not a real Asset Profile and MUST NOT be interpreted as a supported asset or production profile reference.

## 24. Normative Reconciliation Addendum — Signed Chain Profile Reference

Each payment option MUST include `chain_profile_ref` with exactly `profile_id`, `profile_version`, and `profile_hash`. The reference is inside the signed Payment Intent and is covered by JCS, Intent Hash, and the merchant signature. `profile_hash` MUST equal the domain-separated SHA-256 hash of the complete Chain Profile artifact after RFC 8785 JCS canonicalization. The referenced Chain Profile's `chain_ref` MUST equal the option's signed `chain_ref`. A verifier MUST resolve exactly one artifact for that ID/version and MUST NOT silently substitute a newer version.

A production verification policy MUST require the resolved Chain Profile to be frozen, with independently verified network identity and genesis hash, reviewed Finality Profile, explicit evidence assurance and source-independence thresholds, and no open items. Candidate Chain Profiles remain ineligible for production verification. The synthetic `chain.test.ethereum` identifier in the cryptographic vector is test-only and is not a real supported profile.

The Chain Profile content hash is `SHA256(ASCII("CCP-CHAIN-PROFILE-CONTENT-HASH-V1") || 0x00 || JCS(complete_chain_profile_document))`. The Asset Profile content hash is `SHA256(ASCII("CCP-ASSET-PROFILE-CONTENT-HASH-V1") || 0x00 || JCS(complete_asset_profile_document))`. The profile documents do not include their own hash fields. These distinct domains prevent cross-type substitution.

## 25. Normative Reconciliation Addendum — Payment Option Count and Structural Validation

A v0.1 Payment Intent MUST contain between one and sixteen entries in payment_options[]. Each option MUST have a unique option_id. The 16-option ceiling is a protocol-level bound, not merely a Registry implementation detail. The Payment Intent JSON Schema MUST enforce maxItems=16, the semantic reference validator MUST reject larger arrays, and a conforming Registry MUST reject a registration containing more than sixteen options.

Each option MUST also satisfy the exact structural constraints in schemas/payment-intent.schema.json, including canonical positive decimal-string amount_base_units, bounded option_id/chain_ref/recipient/profile identifiers, exact Chain Profile and Asset Profile reference objects, and a 32-byte lowercase hexadecimal recipient_commitment. An implementation MUST validate both the structural schema and the cross-field semantic rules before treating an Intent as a valid signed payment request. A valid Ed25519 signature over a structurally invalid object MUST NOT make that object a valid Payment Intent.

The CP-REG-1 option commitment and ordered options commitment are defined in CCP-SPEC-006 Section 20. The option array order is committed and MUST NOT be reordered after signing or during Registry registration.


## 26. Normative Reconciliation Addendum — CSPRNG Nonce Generation

Order Nonce and Payment Nonce MUST each be generated from a cryptographically secure random number generator as 16 independent raw bytes. Their JSON representation is exactly 32 lowercase hexadecimal characters; cryptographic derivations use the decoded 16-byte values. Implementations MUST NOT substitute timestamps, counters, UUIDv1, process identifiers, or merchant order references for either nonce.

The reference helper reference/nonce.py uses two separate calls to Python's secrets.token_bytes(16). This helper is an implementation example, not a remotely attested proof of entropy. A retry MUST reuse the exact original nonces and signed Intent. A replacement Intent MUST generate a new Order Nonce and a new Payment Nonce.
