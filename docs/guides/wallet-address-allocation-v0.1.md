# Wallet Address Allocation Guide — v0.1 Draft

**Status:** Implementation guidance; not a protocol requirement for wallet vendors  
**Version:** 0.1  
**Applies to:** Account-model Address Binding options

## 1. Scope and Separation

This guide describes how a merchant-controlled wallet implementation can allocate and preserve receiving addresses for CloudChainPay Payment Intents.

The protocol defines the canonical recipient representation, CP-RC-1 RecipientCommitment, and Registry Namespace reservation rule. It does not define a universal HD derivation path, seed format, wallet vendor, key hierarchy, or recovery process.

The merchant MUST retain control of all wallet seed material and private keys. CloudChainPay, the Registry, the Receipt Issuer, and an Independent Verifier MUST NOT require or receive a merchant wallet seed phrase or private key.

## 2. Allocation Record

A wallet implementation SHOULD persist a durable local record containing at least:

- Payment ID and option_id.
- ChainRef and AssetRef.
- Binding Profile identifier and version.
- Canonical recipient string.
- CP-RC-1 RecipientCommitment.
- Wallet-specific derivation profile identifier.
- Account and address index metadata, where applicable.
- Allocation lifecycle state and local timestamps.
- Registry Namespace and registration reference after registration.

The record MUST NOT contain a plaintext seed phrase or private key. Derivation metadata and extended public keys can reveal wallet relationships and SHOULD be access-controlled and encrypted at rest where appropriate. They SHOULD NOT be embedded in a public Payment Intent or Receipt unless a separate privacy-reviewed profile explicitly requires it.

## 3. HD Derivation Guidance

A wallet SHOULD use a documented and independently reviewed derivation scheme supported by the target chain and wallet implementation. There is no universal CloudChainPay derivation path. A derivation path suitable for one chain or wallet MUST NOT be assumed valid for another.

A wallet SHOULD use a monotonically increasing allocation index within its derivation account and MUST NOT recycle an address index after an address has been derived and assigned to a Payment ID. The exact path, account index, and address index are wallet-local implementation metadata; the protocol consumes only the canonical recipient string and its CP-RC-1 commitment.

Key rotation MUST NOT silently change the recipient of an already signed Payment Intent. Existing Payment IDs and option IDs retain their original recipient mapping. A replacement Intent with a new Payment ID MUST use a new recipient commitment on the same chain.

## 4. Allocation Lifecycle

A recommended local lifecycle is:

1. **ALLOCATED:** The wallet derives a new recipient and computes its canonical representation and CP-RC-1 commitment.
2. **INTENT_SIGNED:** The merchant creates and signs the Payment Intent containing that recipient and commitment.
3. **REGISTRATION_PENDING:** The merchant submits the registration to the designated Registry.
4. **RESERVED:** The Registry registration is final under the Registry Host Finality Profile and the recipient commitment is reserved to the Payment ID.
5. **ACTIVE:** The merchant presents the registered payment instructions.
6. **TERMINAL:** The payment becomes settled, expired, cancelled, superseded, or invalidated under the applicable rules.

A retry of the same registration MUST reuse the same Payment ID, option IDs, recipient, RecipientCommitment, nonces, canonical Intent bytes, Intent Hash, and signature.

Once a signed Intent or payment instruction has been disclosed, the wallet MUST NOT reassign that recipient to another Payment ID, even if registration fails or the Intent later becomes terminal. A merchant SHOULD treat the local allocation as non-reusable before external publication; this avoids races between publication, customer payment, and Registry registration.

## 5. Address Reuse Rule

Within one Registry Namespace, a CP-RC-1 RecipientCommitment is permanently associated with one Payment ID. The commitment includes ChainRef and canonical recipient but excludes AssetRef.

Consequences:

- The same canonical address on the same chain MUST NOT be reused by a different Payment ID, even for a different token or asset.
- Alternative options within the same Payment ID MAY reuse the same chain-scoped recipient commitment, including when the options refer to different assets.
- The same address string on different chains produces different commitments because ChainRef is included.
- Expiration, cancellation, supersession, invalidation, or settlement MUST NOT release the Registry reservation.
- A replacement Payment ID on the same chain requires a new receiving address.

A Registry enforces uniqueness of the supplied commitment. The Independent Verifier MUST independently recompute CP-RC-1 from the signed Intent and the canonical recipient rules of the selected Chain Profile. A mismatched commitment MUST NOT be accepted.

## 6. Fees and Consolidation

The Payment Intent amount is the exact base-unit amount required by the selected Asset Profile and transfer semantics. Network fees are separate from the amount unless a specific Chain/Asset Profile explicitly defines otherwise.

A merchant MAY consolidate funds from a receiving address to a treasury address using merchant-controlled wallet operations. Consolidation is a separate transaction and MUST NOT replace, rewrite, or be confused with the original customer transfer evidence or Transfer Locator. A consolidation transaction MUST NOT be claimed as the customer's settlement transfer unless it independently satisfies the original signed Intent, which ordinary sweeps do not.

## 7. UTXO Boundary

This guide covers account-model Address Binding only. Bitcoin and other UTXO chains are not supported by the v0.1 baseline. A future UTXO profile will need to define output-script commitments, output-index reservation, change-output treatment, spent-output state, transaction replacement, and reorganization handling.
