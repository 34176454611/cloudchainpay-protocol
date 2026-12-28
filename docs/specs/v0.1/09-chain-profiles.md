# CCP-SPEC-009: Chain Profiles Specification

**Project:** CloudChainPay
**Document ID:** CCP-SPEC-009
**Version:** 0.1
**Status:** Draft
**Classification:** Protocol Specification
**Date:** December 2026

---

# 1. Purpose and Scope

## 1.1 Purpose

This specification defines the Chain Profile framework used by CloudChainPay to describe blockchain-specific transaction verification rules.

A Chain Profile provides a standardized set of parameters and verification requirements that allow independent verifiers to interpret blockchain data consistently.

It defines how a blockchain is identified, how transactions and transfer events are located, how addresses are interpreted, and how transaction finality is evaluated.

The objective is to prevent blockchain-specific assumptions from being embedded inconsistently across protocol implementations.

## 1.2 Scope

This specification defines:

1. Chain identification and canonical references.
2. Chain Profile structure and versioning.
3. Transaction identification and retrieval.
4. Block and transaction status interpretation.
5. Event and log identification.
6. Address encoding and normalization.
7. Transaction finality requirements.
8. Evidence acquisition and verification.
9. Profile integrity and distribution.
10. Chain-specific security considerations.

## 1.3 Non-Goals

A Chain Profile does not:

- Operate a blockchain node.
- Guarantee blockchain network availability.
- Guarantee the correctness of an RPC provider.
- Replace independent transaction verification.
- Establish global consensus across different blockchains.
- Guarantee that an asset contract is trustworthy.
- Guarantee that a transaction is economically irreversible.
- Replace the Asset Profile defined by a separate specification.

## 1.4 Initial Network Scope

The initial Registry Host target is Ethereum Mainnet. Payment networks are independent of the Registry Host. Initial payment-network candidates are TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet. These candidates are not production-supported until their exact Chain, Asset, Binding, and Finality Profiles have been verified and frozen. No token contract, decimal precision, or finality threshold is frozen by this section.

# 2. Core Design Principles

## 2.1 Explicit Chain Identification

Every blockchain-related payment record MUST identify its chain explicitly.

A transaction hash alone MUST NOT be treated as a globally unique transaction identifier.

The combination of Chain Reference and Transaction ID MUST be used to identify the transaction context.

## 2.2 Deterministic Interpretation

A Chain Profile MUST define deterministic rules for interpreting:

- Chain identifiers.
- Transaction identifiers.
- Block references.
- Transaction execution status.
- Event indexes.
- Address formats.
- Finality conditions.

Two conforming verifiers using the same evidence and the same Profile version SHOULD reach equivalent chain-level conclusions.

## 2.3 Independent Verification

A verifier MUST NOT rely exclusively on an official CloudChainPay API or a single RPC provider.

It SHOULD support independent evidence acquisition and record the source and quality of the evidence used.

## 2.4 Separation of Chain and Asset Rules

Chain Profiles define blockchain-level behavior.

Asset Profiles define token-specific behavior, including contract identity, decimal precision, transfer semantics, and asset-specific risks.

A Chain Profile MUST NOT implicitly authorize an arbitrary token contract.

## 2.5 Versioned Rules

Chain behavior and verification requirements may change over time.

Every verification result MUST identify the exact Chain Profile version used.

Profile updates MUST NOT silently alter the interpretation of historical verification reports.

## 2.6 No Universal Finality Assumption

Different blockchains have different consensus and finality mechanisms.

A Chain Profile MUST define finality according to the actual chain architecture.

CloudChainPay MUST NOT assume that a fixed confirmation count has identical security meaning across different networks.

# 3. Terminology

**Chain Profile:** A versioned specification describing the identification and verification rules of a blockchain network.

**Chain Reference:** A canonical identifier for a specific blockchain network.

**Chain ID:** A network-specific identifier used to distinguish a blockchain network where applicable.

**Transaction ID:** The identifier assigned to a transaction by the blockchain.

**Block Reference:** Information identifying the block containing a transaction.

**Event:** A structured execution record emitted or recorded by a blockchain transaction.

**Event Index:** A profile-defined index identifying a specific event within a transaction or its execution records.

**Finality:** The degree to which a transaction is considered irreversible under the blockchain's consensus and protocol rules.

**Finality Profile:** The rules used to determine whether a transaction has reached the required finality condition.

**RPC Provider:** A service providing remote access to blockchain data and node functionality.

**Evidence Source:** A node, RPC endpoint, archive, or other source from which blockchain evidence is obtained.

**Canonical Address:** An address represented using the encoding and normalization rules defined by the relevant Chain Profile.

**Chain Evidence:** Data obtained from or independently verified against a blockchain network.

**Profile Version:** A specific immutable revision of a Chain Profile.

# 4. Chain Identification

## 4.1 Chain Reference

Every CloudChainPay-supported blockchain network MUST have a unique canonical Chain Reference.

A Chain Reference MUST identify a specific network rather than merely a blockchain family.

Mainnet, testnet, development networks, and private networks MUST use distinct references.

## 4.2 Chain Reference Requirements

A Chain Reference SHOULD contain:

- namespace
- network_identifier
- network_type
- chain_profile_version

The canonical encoding and identifier derivation rules MUST be defined by the protocol registry or an equivalent public specification.

## 4.3 Network Separation

A transaction MUST NOT be accepted as evidence for a Payment Intent issued for a different Chain Reference.

A verifier MUST reject chain mismatches.

A transaction identifier that exists on multiple networks MUST remain distinguishable through its Chain Reference.

## 4.4 Chain Identity Verification

A verifier SHOULD verify network identity using multiple available parameters, including:

- Network-specific chain identifier.
- Genesis block reference.
- Network configuration.
- Trusted chain metadata.
- Independent node observations.

An RPC endpoint's self-reported network name MUST NOT be treated as sufficient proof of network identity.

## 4.5 Initial TRON Network

The proposed v0.1 baseline identifies TRON Mainnet as the initial supported network.

The exact canonical Chain Reference, network identifier, genesis reference, and encoding MUST be frozen in the TRON Chain Profile before implementation.

Testnet and Mainnet identifiers MUST never be interchangeable.

# 5. Chain Profile Data Model

## 5.1 Profile Structure

A Chain Profile SHOULD contain:

- profile_id
- profile_version
- chain_ref
- network_name
- network_type
- chain_identifier
- genesis_reference
- address_format
- transaction_format
- block_reference_format
- event_model
- finality_profile
- rpc_requirements
- evidence_requirements
- effective_from
- supersedes
- profile_hash

The formal JSON Schema and canonical serialization rules remain to be defined.

## 5.2 Profile Identity

Each Profile MUST have a stable identifier and an explicit version.

A Profile version MUST be immutable after publication.

Corrections MUST be published as a new version.

## 5.3 Profile Hash

A Profile MAY include a cryptographic hash calculated over its canonical representation.

The hash algorithm, canonicalization procedure, and domain separation MUST be explicitly defined.

## 5.4 Effective Time

A Profile SHOULD define when its rules become effective.

Historical verification MUST use the applicable Profile version and MUST preserve the version used in the original verification report.

## 5.5 Profile Dependencies

A Chain Profile MAY reference:

- Asset Profiles.
- Finality Profiles.
- Address encoding specifications.
- Transaction decoding specifications.
- Event interpretation specifications.

Dependencies MUST be explicitly versioned.

A verifier MUST NOT silently substitute a newer dependency when reproducing a historical verification result.

## 5.6 Profile Distribution

Profiles SHOULD be publicly available in machine-readable form.

Independent operators SHOULD be able to obtain, archive, validate, and distribute Profiles without relying exclusively on the official CloudChainPay infrastructure.

# 6. Transaction Identification and Retrieval

## 6.1 Transaction Locator

A blockchain transaction MUST be identified using:

- chain_ref
- transaction_id

For token transfers, the complete Transfer Locator MUST additionally identify the specific transfer event.

The protocol-level Transfer Locator is:

`chain_ref + transaction_id + event_index`

## 6.2 Transaction ID

Transaction ID encoding MUST be defined by the corresponding Chain Profile.

A verifier MUST validate its format and reject malformed identifiers.

Transaction IDs MUST NOT be interpreted as proof of successful execution.

## 6.3 Transaction Retrieval

A verifier SHOULD retrieve transaction data from an independently selected blockchain data source.

The retrieved data SHOULD include:

- Raw transaction data.
- Transaction execution result.
- Block reference.
- Transaction inclusion information.
- Associated event or log data.
- Relevant execution metadata.

## 6.4 Transaction Existence

The existence of a transaction identifier in an RPC response MUST NOT independently establish successful payment.

A verifier MUST inspect the transaction execution result and relevant transfer evidence.

## 6.5 Transaction Execution Status

The Chain Profile MUST define how successful, failed, pending, and unavailable transaction states are represented.

A failed transaction MUST NOT be accepted as successful payment evidence.

A transaction that has not reached the required finality condition MUST NOT be treated as VERIFIED.

## 6.6 Block Reference

The Chain Profile MUST define the canonical block reference format.

A block reference SHOULD include:

- block height or number
- block hash
- block timestamp, where available

Block timestamps MUST NOT automatically be interpreted as trusted wall-clock timestamps.

## 6.7 Transaction Inclusion

A verifier MUST establish that the transaction belongs to the referenced block.

Where the chain supports independent inclusion proofs, the verifier SHOULD validate them.

Where only RPC-derived evidence is available, the verifier MUST record the corresponding evidence level and source limitations.

## 6.8 Retrieval Failure

If a transaction cannot be retrieved, the verifier MUST NOT infer that the transaction does not exist.

The result SHOULD be INDETERMINATE unless reliable evidence establishes another outcome.

Temporary RPC failures MUST NOT automatically produce REJECTED.

## 6.9 Conflicting Sources

If independent evidence sources return conflicting transaction or block information, the verifier MUST identify the conflict.

It MUST NOT silently select whichever result supports a successful payment conclusion.

A material unresolved conflict SHOULD result in CONFLICT or INDETERMINATE according to the verification rules.

# 7. Event and Log Identification

## 7.1 Event Model

A Chain Profile MUST define how transaction execution events are represented and retrieved.

For token transfers, the verifier MUST identify the exact event that represents the relevant asset movement.

A transaction containing multiple events MUST NOT be treated as one undifferentiated transfer.

## 7.2 Event Index

The Event Index MUST have a deterministic meaning within the relevant Chain Profile.

The Profile MUST define:

- The indexed data structure.
- Whether indexing begins at zero or one.
- The scope of the index.
- The ordering rule.
- Whether failed execution events are included.
- How nested or internal execution records are handled.
- How the index maps to the original transaction evidence.

The protocol MUST NOT assume that an event index has identical semantics across different blockchains.

## 7.3 Event Signature

For event-based token standards, the Chain Profile MUST define the expected event signature and decoding rules.

For TRC-20 transfers, the Profile MUST define the Transfer event topic, parameter layout, and address decoding procedure.

The verifier MUST check the event against the expected token contract.

## 7.4 Event Decoding

Event decoding MUST be deterministic.

A verifier MUST reject malformed event data and invalid parameter encodings.

The verifier MUST NOT infer missing event parameters from transaction descriptions supplied by an RPC provider.

## 7.5 Event Authenticity

A valid-looking event payload alone is insufficient.

The verifier MUST establish that the event belongs to the specified transaction and was emitted by the expected contract under the relevant chain execution rules.

## 7.6 Multiple Transfer Events

If a transaction contains multiple candidate transfer events, the verifier MUST identify the event matching the Payment Binding requirements.

If more than one candidate remains and the protocol cannot uniquely determine the intended transfer, the result MUST be AMBIGUOUS.

The verifier MUST NOT select an event based only on convenient ordering or matching amount.

## 7.7 Event Evidence Preservation

A Payment Receipt SHOULD preserve sufficient event evidence to allow future independent examination.

This SHOULD include the transaction identifier, event index, emitting contract, raw event data, and relevant block reference.

# 8. Address Format and Normalization

## 8.1 Address Representation

Each Chain Profile MUST define the canonical representation of blockchain addresses.

The definition MUST specify:

- Address length.
- Character encoding.
- Prefix rules.
- Checksum rules.
- Case sensitivity.
- Binary representation.
- Normalization behavior.

## 8.2 Address Comparison

A verifier MUST compare addresses according to the Chain Profile's canonicalization rules.

String comparison alone MUST NOT be used when the chain defines a different canonical binary representation.

## 8.3 Invalid Addresses

Malformed, invalid, or non-canonical addresses MUST be rejected.

A verifier MUST NOT silently repair an invalid address unless the Profile explicitly defines a safe normalization procedure.

## 8.4 TRON Address Format

The proposed TRON Profile MUST define:

- TRON address byte representation.
- Base58Check representation.
- Address prefix.
- Checksum verification.
- Hexadecimal representation.
- Canonical comparison rules.

The Profile MUST define how TRON addresses encoded in transaction data and event logs are converted into a consistent representation.

## 8.5 Contract Addresses

Token contract addresses MUST be validated using the same Chain Profile rules as other addresses.

A contract address MUST NOT be accepted solely because an RPC provider labels it as a recognized token.

Asset authorization MUST be handled by the corresponding Asset Profile.

## 8.6 Address Binding

For Address Binding, the verifier MUST establish that the transfer recipient equals the registered recipient under canonical address comparison rules.

The comparison MUST be performed after valid decoding and normalization.

## 8.7 Address Reuse

The Chain Profile defines address representation but does not independently enforce CloudChainPay payment address allocation rules.

Address uniqueness and non-reuse requirements MUST be enforced by the Payment Binding and Claim Registry specifications.

# 9. Transaction Finality

## 9.1 Finality Requirements

Transaction finality determines whether an observed on-chain transaction can be accepted as sufficiently settled for payment verification.

A transaction being broadcast, included in a block, or successfully executed does not independently establish finality.

The Independent Verifier MUST distinguish the following concepts:

- **Broadcast:** The transaction has been submitted to a network endpoint or propagated to the network.
- **Inclusion:** The transaction has been included in a block.
- **Execution:** The transaction has been processed by the chain's execution environment.
- **Solidification or Finality:** The chain-specific consensus mechanism indicates that the relevant block has reached the required finality condition.
- **Payment Success:** The transaction contains the expected asset transfer and satisfies the applicable Payment Intent and Payment Binding requirements.

These concepts MUST NOT be treated as interchangeable.

Each Chain Profile MUST define its own finality mechanism and acceptance criteria. The Independent Verifier MUST NOT apply a generic confirmation-count rule to every supported chain.

A transaction MUST NOT be reported as `VERIFIED` solely because it has been included in a block or because an RPC endpoint reports successful execution.

Finality is a necessary condition for accepting a payment, but it is not sufficient by itself. The verifier MUST also validate the transaction execution result, transfer evidence, asset identity, recipient, amount, and all other applicable protocol requirements.

## 9.2 Finality States

The protocol defines the following transaction finality states:

| State | Description |
|---|---|
| `NOT_INCLUDED` | No qualifying block inclusion has been established. |
| `INCLUDED` | The transaction has been observed in a block, but the required finality condition has not been established. |
| `PENDING_FINALITY` | The transaction is included and is progressing toward the chain-specific finality condition. |
| `FINALIZED` | The required finality condition has been established using the applicable Chain Profile. |
| `REORGED` | The previously observed block inclusion is no longer part of the accepted chain view. |
| `UNKNOWN` | Available evidence is insufficient, inconsistent, or unavailable for a reliable determination. |

The Independent Verifier MUST use `UNKNOWN` when it cannot establish a reliable finality result.

An unavailable endpoint, incomplete response, malformed response, or unresolved disagreement between evidence sources MUST NOT be interpreted as finality.

The verifier MUST preserve the distinction between a transaction that has never been observed and one whose previous inclusion has been invalidated.

## 9.3 Transaction Inclusion

The verifier MUST establish transaction inclusion using evidence appropriate to the relevant Chain Profile.

At minimum, inclusion evidence SHOULD identify:

- The transaction identifier.
- The containing block identifier or hash, where available.
- The containing block height or number.
- The transaction's inclusion status.
- The source and method used to obtain the evidence.
- The observation time.

The verifier MUST verify that the returned transaction identifier matches the transaction being evaluated.

Where the chain exposes transaction execution information separately from block information, the verifier MUST evaluate both independently.

A transaction returned by an RPC endpoint MUST NOT automatically be treated as included merely because the endpoint can retrieve it by transaction identifier.

The verifier MUST distinguish a transaction found in a pending pool, a transaction included in a block, and a transaction included in a block that satisfies the chain-specific finality requirement.

If inclusion cannot be established, the finality state MUST NOT advance beyond `NOT_INCLUDED` or `UNKNOWN`, as appropriate.

## 9.4 Finality Evaluation

Finality evaluation MUST follow the rules defined by the applicable Chain Profile and Finality Profile.

The verifier MUST:

1. Identify the relevant chain and Chain Profile version.
2. Obtain transaction inclusion evidence.
3. Identify the containing block.
4. Evaluate the chain-specific finality condition.
5. Obtain evidence from the source or sources required by the applicable evidence level.
6. Check for evidence of a reorganization or conflicting chain view.
7. Record the finality decision and its supporting evidence.

The verifier MUST NOT assume that a fixed elapsed time or a fixed number of subsequent blocks establishes finality unless the applicable Chain Profile explicitly defines that rule.

A finality result MUST be associated with the Chain Profile version and finality rules used to evaluate it.

If the verifier cannot obtain the evidence required by the configured finality policy, it MUST return `UNKNOWN` or another applicable non-final state rather than infer finality.

## 9.5 Reorganization

A chain reorganization occurs when a previously observed block is no longer part of the chain view accepted by the relevant consensus mechanism.

The verifier MUST detect and account for reorganizations to the extent supported by the Chain Profile and available evidence.

If a transaction's containing block is removed from the accepted chain view before finality is established, the verifier MUST update the transaction state to `REORGED` or another appropriate non-final state.

A transaction previously observed as included MUST NOT remain treated as included in the current chain view after evidence establishes that its containing block has been removed.

If evidence conflicts with a previously recorded `FINALIZED` result, the verifier MUST NOT silently overwrite the historical result.

Instead, it MUST:

- Preserve the previously issued verification report.
- Record the newly observed conflicting evidence.
- Re-evaluate the transaction using the applicable Chain Profile.
- Produce a new verification result or revision.
- Return `CONFLICT` or `INDETERMINATE` where the available evidence cannot resolve the inconsistency.

Historical verification results MUST remain auditable.

The protocol does not assume that every chain provides an absolute guarantee against all possible future consensus failures, endpoint errors, or exceptional network events.

## 9.6 TRON Finality

The proposed v0.1 Chain Profile targets TRON Mainnet and TRC-20 USDT.

For TRON, the verifier MUST distinguish transaction inclusion from block solidification.

A transaction appearing in a TRON block does not, by itself, establish that the block has been solidified.

The verifier SHOULD use the solidified-chain view exposed by a suitable SolidityNode endpoint when evaluating TRON finality.

The exact endpoint requirements and evidence policy MUST be defined by the applicable TRON Chain Profile version.

### 9.6.1 TRON Solidification Mechanism

TRON uses a Delegated Proof of Stake consensus mechanism involving Super Representatives (SRs).

Under the documented TRON solidification mechanism, a block is considered solidified when at least 19 different active Super Representatives have successfully produced blocks at the target block height or at a higher height.

The number 19 MUST be interpreted in the context of the active SR set and the applicable TRON consensus rules. It MUST NOT be treated as an unconditional protocol constant independent of the network's consensus configuration.

The verifier MUST NOT infer solidification solely from an approximate elapsed time.

Statements such as "approximately one minute" MAY describe typical network behavior, but MUST NOT be used as a guaranteed finality condition.

The verifier SHOULD rely on the solidified-chain evidence exposed by the TRON node interfaces rather than independently estimating solidification from elapsed time.

### 9.6.2 SolidityNode Verification

For TRON finality evaluation, the verifier SHOULD query SolidityNode interfaces that expose the solidified-chain view.

Relevant interfaces include:

- `walletsolidity/gettransactionbyid`
- `walletsolidity/gettransactioninfobyid`
- `walletsolidity/getblockbynum`

The verifier MUST use the returned data according to the semantics of each interface.

In particular:

- `walletsolidity/gettransactionbyid` MAY be used to retrieve the transaction from the solidified-chain view.
- `walletsolidity/gettransactioninfobyid` MAY be used to retrieve the corresponding transaction execution information from the solidified-chain view.
- `walletsolidity/getblockbynum` MAY be used to inspect a block through the solidified-chain view.

The verifier MUST validate that the returned transaction and block information correspond to the same transaction and inclusion being evaluated.

Where available, the verifier SHOULD compare the transaction's recorded block height and block identifier against the solidified-chain evidence.

A successful API response alone MUST NOT be treated as sufficient proof if the response does not establish the required relationship between the transaction and the solidified block.

The verifier MUST record the endpoint, API method, observation time, and relevant response evidence.

Multiple URLs MUST NOT automatically be counted as independent evidence sources. The verifier SHOULD consider whether different endpoints share the same upstream infrastructure or data provider.

### 9.6.3 Smart Contract Execution Result

TRON block solidification and smart contract execution success are separate conditions.

A solidified transaction MAY still represent a failed contract execution.

For TRC-20 USDT verification, the verifier MUST inspect the transaction execution information and determine whether the relevant contract execution succeeded.

At minimum, the verifier MUST evaluate:

- The transaction's top-level execution result.
- The contract execution result, where applicable.
- The presence of the expected TRC-20 `Transfer` event.
- The emitting contract address.
- The event's sender and recipient.
- The transferred amount.
- The correspondence between the event and the transaction being evaluated.

The verifier MUST NOT infer a successful USDT transfer solely from a successful transaction lookup or from block solidification.

The verifier MUST verify that the emitting contract is the expected USDT contract for the applicable network and Chain Profile.

The verifier MUST also verify that the transfer recipient and amount satisfy the relevant Payment Intent and Payment Binding requirements.

If the transaction is solidified but the relevant contract execution failed, the transaction MUST NOT be accepted as a successful payment.

If the expected transfer event cannot be reliably identified or decoded, the verifier MUST return an appropriate non-verified result, such as `INDETERMINATE` or `INVALID`, according to the applicable verification rules.

### 9.6.4 TRON Finality Acceptance Rule

For the proposed TRON v0.1 profile, a transaction MAY be considered finalized only when the verifier has established all of the following:

1. The transaction exists in the relevant TRON chain view.
2. The transaction is included in an identifiable block.
3. The transaction and its containing block are observable through the required solidified-chain evidence.
4. The transaction execution information corresponds to the same transaction.
5. The available evidence does not establish that the transaction's containing block has been removed from the accepted chain view.

Finality acceptance MUST remain separate from payment acceptance.

A TRON transaction MUST NOT be reported as `VERIFIED` unless the verifier has also established the expected successful TRC-20 USDT transfer and satisfied every other applicable protocol requirement.

The finality result MUST identify the Chain Profile version and evidence sources used in the evaluation.

## 9.7 Finality Evidence

The verifier MUST retain sufficient evidence to explain and reproduce its finality decision to the extent supported by the evidence sources.

Finality evidence SHOULD include:

- Chain reference.
- Chain Profile identifier and version.
- Finality Profile identifier and version.
- Transaction identifier.
- Block identifier or hash, where available.
- Block height or number.
- Transaction inclusion evidence.
- Solidified-chain observation, where applicable.
- RPC endpoint identity.
- API method.
- Observation timestamp.
- Relevant response data or a cryptographic digest of retained response data.
- Evidence source classification.
- Conflicts, inconsistencies, or unavailable sources.
- The finality state and evaluation outcome.

Evidence records MUST distinguish the original observation from later observations.

The verifier SHOULD preserve raw responses where permitted and practical. If raw responses are not retained, the verifier SHOULD retain sufficient normalized data and integrity metadata to support later review.

The verifier MUST NOT describe ordinary RPC responses as cryptographic proofs unless the relevant data has actually been validated using the required cryptographic verification procedure.

The protocol defines the following general evidence levels:

| Level | Description |
|---|---|
| `E1_RPC` | Evidence obtained from one RPC or node endpoint. |
| `E2_CORROBORATED` | Evidence corroborated by multiple sufficiently independent sources. |
| `E3_LOCAL_NODE` | Evidence obtained from a locally operated and independently synchronized node. |

These levels describe evidence acquisition and source independence. They do not automatically establish the correctness of every returned value.

Multiple endpoints backed by the same upstream provider MUST NOT automatically be treated as independent corroborating sources.

The verifier MUST report the actual evidence level achieved. It MUST NOT claim a higher level than the available evidence supports.

## 9.8 Finality Limitations

Finality is a chain-specific property and is subject to the assumptions and limitations of the underlying consensus mechanism.

The protocol does not guarantee that a finalized transaction can never be affected by:

- Exceptional consensus failures.
- Protocol upgrades or consensus-rule changes.
- Network partitions or severe network disruption.
- Incorrect or compromised RPC infrastructure.
- Incorrect Chain Profile configuration.
- Errors in the verifier's evidence interpretation.
- Incomplete or inconsistent historical data.

A finality result is therefore a bounded conclusion based on a particular Chain Profile version, evidence level, and observation context.

The verifier MUST NOT describe `FINALIZED` as an unconditional guarantee against every conceivable future chain event.

The protocol MUST preserve enough information to identify the exact finality rules and evidence used when a verification report was issued.

Changes to finality rules MUST be introduced through a new Chain Profile or Finality Profile version. Existing profile versions and historical verification results MUST remain available for audit.

## 9.9 Historical Finality

Historical finality evaluation MUST use the Chain Profile and Finality Profile applicable to the verification context.

The verifier MUST NOT silently apply a newer finality rule to an older verification report and represent the result as though the original report had used that rule.

A historical verification report MUST identify:

- The Chain Profile version.
- The Finality Profile version.
- The transaction and containing block.
- The evidence sources used.
- The observation time.
- The finality state at the time of evaluation.

When new evidence becomes available, the verifier MAY perform a new evaluation.

A new evaluation MUST produce a distinguishable result or report revision. It MUST NOT erase the historical record of the original evaluation.

If historical chain data is unavailable or insufficient to reproduce the original finality decision, the verifier MUST explicitly report that limitation.

<!-- markdownlint-disable MD034 -->

## 9.10 References

The following official TRON documentation is relevant to the proposed TRON finality profile:

- TRON Consensus: https://developers.tron.network/docs/concensus
- Confirmation Semantics: https://developers.tron.network/docs/confirmation-semantics
- Get Transaction by ID (SolidityNode): https://developers.tron.network/reference/gettransactionbyid-1
- Get Transaction Info by ID (SolidityNode): https://developers.tron.network/reference/gettransactioninfobyid-1
- Get Block by Number (SolidityNode): https://developers.tron.network/reference/getblockbynum
- TRON Protocol Transaction: https://developers.tron.network/docs/tron-protocol-transaction

# 10. Evidence Acquisition and Source Reliability

## 10.1 Evidence Sources

A verifier MAY obtain blockchain evidence from:

- Independent full nodes.
- Official node interfaces.
- Third-party RPC providers.
- Archive nodes.
- Locally synchronized blockchain data.
- Other independently verifiable data sources.

The verifier MUST record the sources used for material verification conclusions.

## 10.2 Source Independence

Multiple RPC endpoints do not necessarily represent independent evidence.

Several providers may rely on the same upstream node, infrastructure operator, or data indexer.

A verifier SHOULD distinguish independent sources from providers that share infrastructure or data dependencies.

## 10.3 Evidence Levels

Chain evidence SHOULD be classified using the evidence levels defined by the Independent Verifier specification:

- E1: RPC Evidence.
- E2: Corroborated Evidence.
- E3: Local Node Verification.

The evidence level MUST describe the actual verification process.

It MUST NOT be inferred merely from the number of RPC endpoints queried.

## 10.4 RPC Trust Boundaries

RPC responses MUST be treated as externally supplied data.

A verifier SHOULD validate returned data against independent sources or locally verified chain data when practical.

A single RPC provider MUST NOT be treated as a universal trust anchor.

## 10.5 Source Failure

If an evidence source becomes unavailable, the verifier MAY retry through another source.

The verifier MUST preserve source attribution and distinguish unavailable evidence from evidence proving transaction failure.

## 10.6 Evidence Provenance

For material chain evidence, the verifier SHOULD record:

- Provider identifier.
- Endpoint identifier.
- Retrieval time.
- Data type.
- Network identity.
- Relevant block reference.
- Verification method.
- Known upstream dependencies.

Sensitive provider credentials MUST NOT be included in public Receipts.

## 10.7 Historical Evidence

Historical verification SHOULD use archived evidence or independently reproducible chain data.

If historical data is unavailable, the verifier MUST report the limitation rather than assume the original transaction remains valid.

# 11. Chain Profile Governance and Distribution

## 11.1 Public Availability

Chain Profiles SHOULD be publicly accessible and independently distributable.

An operator MUST be able to implement a Chain Profile without requiring exclusive access to an official CloudChainPay service.

## 11.2 Profile Publication

A published Profile SHOULD include:

- Profile identifier.
- Version.
- Publication date.
- Effective date.
- Profile hash.
- Change history.
- Dependencies.
- Security considerations.
- Compatibility information.

## 11.3 Profile Updates

A Profile update MUST be published as a new immutable version.

Existing versions SHOULD remain available for historical verification.

## 11.4 Emergency Updates

If a serious blockchain-level security issue is discovered, a new Profile MAY define emergency verification restrictions.

Such restrictions MUST identify:

- The affected network.
- The affected block range or time period, where known.
- The security issue.
- The required verifier behavior.
- The effective time.
- The superseded Profile version.

Emergency updates MUST NOT silently alter previously issued evidence.

## 11.5 Independent Implementations

Independent operators MAY publish their own implementations of a Chain Profile.

Such implementations MUST NOT claim official conformance without satisfying the applicable conformance requirements.

## 11.6 Profile Integrity

Verifiers SHOULD verify Profile integrity using the declared cryptographic hash and publication mechanism.

Profile distribution MUST NOT depend exclusively on an unauthenticated mutable endpoint.

## 11.7 Governance Limitations

The existence of a public Profile does not establish decentralized governance by itself.

Profile governance, publication authority, dispute handling, and change approval MUST be described separately.

# 12. Interoperability Requirements

## 12.1 Canonical Data Representation

Chain Profile fields MUST use deterministic and documented representations.

Equivalent chain data MUST NOT produce inconsistent interpretations merely because implementations use different programming languages.

## 12.2 Network Identifiers

Chain References MUST be unambiguous.

A verifier MUST reject unknown or unsupported Chain References rather than silently substitute a different network.

## 12.3 Transaction Identifiers

Transaction identifier encoding MUST be defined for each supported network.

The encoding MUST specify whether prefixes, capitalization, and hexadecimal normalization are permitted.

## 12.4 Event Identifiers

Event Index and event decoding rules MUST be consistent across implementations.

A verifier MUST NOT assume that an index from one node API has the same meaning as an index from another API without an explicit mapping rule.

## 12.5 Address Interoperability

Address normalization MUST produce consistent comparison results across conforming implementations.

Invalid addresses MUST NOT be silently converted into valid addresses.

## 12.6 Profile Serialization

Chain Profiles SHOULD use JSON for machine-readable distribution.

The canonical serialization and Profile Hash calculation MUST be explicitly specified.

## 12.7 Compatibility

A new Profile version SHOULD identify whether it is backward compatible.

A verifier MUST NOT assume that two Profile versions are interchangeable.

Historical Receipt verification MUST retain the Profile version originally referenced or explicitly document any migration.

## 12.8 Cross-Implementation Tests

Each supported Chain Profile SHOULD provide public test vectors covering:

- Chain identification.
- Transaction ID parsing.
- Block reference parsing.
- Event identification.
- Event decoding.
- Address normalization.
- Transaction execution status.
- Finality evaluation.
- Invalid and malformed evidence.
- Conflicting data sources.

Independent implementations SHOULD use the same test vectors to establish interoperability.

The protocol-wide organization and reporting of these vectors SHOULD follow CCP-SPEC-012. Chain-specific expected results MUST remain defined by the applicable Chain Profile and MUST NOT be inferred from the general conformance framework.

# 13. Security Considerations

## 13.1 Incorrect Network Identification

An incorrect Chain Reference may cause a verifier to examine a transaction on the wrong network.

Implementations MUST verify network identity using the applicable Chain Profile.

## 13.2 Malicious RPC Responses

An RPC provider may return incomplete, incorrect, delayed, or manipulated data.

Verifiers SHOULD use independent evidence sources and MUST NOT treat an RPC response as inherently trustworthy.

## 13.3 Event Spoofing

A malicious contract may emit an event resembling a legitimate token transfer.

The verifier MUST validate the emitting contract against the expected Asset Profile and verify the event under the applicable Chain Profile.

## 13.4 Address Encoding Attacks

Inconsistent address normalization may cause incorrect recipient matching.

Implementations MUST reject invalid encodings and apply deterministic canonicalization rules.

## 13.5 Finality Misinterpretation

Incorrect finality assumptions may cause an unfinalized or reorganized transaction to be treated as settled.

Each network MUST use an explicitly defined Finality Profile.

## 13.6 Profile Substitution

An attacker may attempt to substitute a malicious or outdated Chain Profile.

Verifiers SHOULD authenticate Profile integrity and preserve the exact Profile version used for each verification.

## 13.7 Historical Data Availability

Long-term verification depends on the availability of historical transaction, block, event, and Profile data.

Receipt producers and independent operators SHOULD consider archival and evidence replication strategies.

## 13.8 Asset-Level Risks

A valid blockchain transfer does not guarantee that an asset is economically stable, redeemable, or free from issuer restrictions.

Asset-specific risks MUST be addressed by the Asset Profile and MUST NOT be confused with Chain Profile verification.

# 14. Implementation Status and Open Issues

## 14.1 Current Status

This specification is a Draft.

The proposed v0.1 baseline identifies TRON Mainnet and USDT under the TRC-20 token standard as the initial target.

The following components are not yet declared implemented, tested, audited, or production-ready:

- Canonical TRON Chain Reference.
- TRON Chain Profile serialization.
- Transaction and event index semantics.
- TRON address normalization rules.
- TRON Finality Profile.
- RPC evidence requirements.
- Public Profile distribution.
- Cross-implementation test vectors.

## 14.2 Open Technical Issues

The following issues MUST be resolved before the relevant rules can be frozen:

1. Confirm the canonical TRON network identity and Chain Reference.
2. Define the exact transaction and event retrieval model.
3. Freeze event index semantics and its mapping to transaction evidence.
4. Specify TRC-20 Transfer event decoding.
5. Freeze TRON address canonicalization and validation.
6. Verify TRON finality behavior using official documentation and reproducible tests.
7. Define evidence requirements for each verification level.
8. Specify Profile serialization and Profile Hash calculation.
9. Publish cross-language conformance test vectors.
10. Define historical Profile retention and emergency update procedures.

## 14.3 Specification Freeze Criteria

A Chain Profile MUST NOT be considered frozen until:

- Its network identity is unambiguous.
- Transaction and event interpretation is deterministic.
- Address normalization is fully specified.
- Finality rules are documented and independently testable.
- Evidence requirements are explicit.
- Test vectors are published.
- Security assumptions and limitations are documented.

# 15. Conclusion

Chain Profiles provide the network-specific rules required for deterministic and independent blockchain payment verification.

They separate general CloudChainPay protocol logic from the technical characteristics of individual blockchains.

By defining network identity, transaction retrieval, event interpretation, address normalization, finality, and evidence requirements, Chain Profiles allow independent verifiers to interpret blockchain payment evidence consistently.

The proposed v0.1 baseline begins with TRON Mainnet and USDT under the TRC-20 standard.

This baseline remains a Draft until its technical rules, official network references, conformance tests, and security assumptions have been fully specified and validated.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 16. Normative Reconciliation Addendum — Initial Multi-Chain Profile Scope

**Status:** Draft normative clarification. This section supersedes the earlier TRON-only initial-network proposal where inconsistent.

### 16.1 Registry Host Versus Payment Networks

Ethereum Mainnet is the selected target network for the initial Claim Registry deployment. This is a Registry Host decision and does not restrict the payment network selected in a Payment Intent option.

The initial payment-network candidates are TRON Mainnet, Ethereum Mainnet, and BNB Smart Chain Mainnet. A candidate is not a supported production Chain Profile until its exact network anchor, transaction identifier rules, address rules, asset profiles, event interpretation, evidence acquisition requirements, and Finality Profile have been reviewed and frozen.

### 16.2 Profile Identity

Every Chain Profile MUST have an immutable profile identifier and version. It MUST identify the network using a canonical ChainRef anchored to chain-specific identifiers and genesis/deployment facts appropriate to that chain. Human-readable names such as "Ethereum", "TRON", or "BSC" MUST NOT be used as the sole network identifier.

A ChainRef MUST distinguish mainnet from testnet and distinguish networks that share a chain family or chain ID where applicable. Exact anchor values MUST be sourced from authoritative network specifications and verified before profile publication.

### 16.3 Asset Profiles

A token symbol MUST NOT be treated as an asset identifier. Each supported token profile MUST identify the ChainRef, token standard, exact contract or native-asset identifier, decimals, transfer semantics, and any relevant restrictions. Asset profiles MUST be versioned independently or immutably referenced by the Chain Profile.

This addendum does not freeze any token contract address, decimals, or allowlist.

### 16.4 Finality Profiles

A Finality Profile MUST be versioned and chain-specific. It MUST define the evidence used to establish inclusion and finality, the observation method, reorganization handling, source-independence threshold, and conditions for reassessing a prior result.

A fixed confirmation count MUST NOT be described as a permanent security guarantee. Any numeric threshold MUST be tied to a specific profile version, rationale, and supported network conditions.

### 16.5 Transfer Locator Abstraction and Event Index Semantics

The protocol-level Transfer Locator is a tagged union containing `chain_ref`, `locator_type`, `transaction_id`, and exactly one chain-specific index. `account_event` requires `event_index`; `utxo_output` requires `output_index`. The latter is reserved for a future UTXO profile and is not part of the v0.1 supported-network baseline.

For v0.1 account-model profiles, `event_index` MUST be a zero-based transaction-local ordinal in the ordered event/log collection emitted by that transaction execution. It MUST NOT be the block-global `logIndex` exposed by some RPC APIs. A profile MUST state the exact canonical collection and whether the ordinal counts all emitted logs/events or only a defined event collection; implementations MUST NOT infer or substitute a different index convention. For EVM profiles, the profile MUST map the ordinal to the transaction receipt's ordered `logs` array. For TRON profiles, the profile MUST map it to the transaction receipt's ordered log collection and specify any provider-field conversion. A transaction identifier without the event locator is insufficient where multiple relevant events may occur.

#### CP-TL-1 — Canonical Transfer Locator Commitment

The canonical Transfer Locator commitment is:

```text
M = Encode(0x01, ASCII("CLOUDCHAINPAY-TRANSFER-LOCATOR-V1"))
 || Encode(0x02, ASCII(chain_ref))
 || Encode(0x03, ASCII(locator_type))
 || Encode(0x04, transaction_id_raw)
 || Encode(0x05, uint32_be(event_index))       ; account_event

M = Encode(0x01, ASCII("CLOUDCHAINPAY-TRANSFER-LOCATOR-V1"))
 || Encode(0x02, ASCII(chain_ref))
 || Encode(0x03, ASCII(locator_type))
 || Encode(0x04, transaction_id_raw)
 || Encode(0x06, uint32_be(output_index))      ; utxo_output

TransferLocatorHash = SHA256(M)
```

`Encode(tag, value)` is one byte `tag`, followed by the four-byte unsigned big-endian byte length of `value`, followed by `value`. `chain_ref` MUST be the exact canonical Chain Reference string. `locator_type` MUST be the exact ASCII value `account_event` or `utxo_output`. `transaction_id_raw` is the decoded transaction identifier byte sequence after the Chain Profile has validated its canonical textual representation, prefix, and exact length. The index is an unsigned 32-bit big-endian integer. The two index tags are intentionally distinct. The JSON display form MUST NOT be hashed directly.

The Registry MUST use `TransferLocatorHash` as the canonical uniqueness key and MUST retain the original logical locator fields in the claim record or an independently retrievable immutable record. A verifier MUST recompute the hash from the locator and referenced Chain Profile before accepting a claim. The hash provides deterministic encoding; it does not prove that the referenced transfer exists or is valid.

### 16.6 Support Claims

A profile marked candidate, draft, or experimental MUST NOT be presented as a supported production network. Verifiers MUST reject unsupported or unknown profile versions explicitly rather than guessing network parameters.

---

## 17. Normative Reconciliation Addendum — Canonical Recipient Representation

Each Chain Profile MUST define the exact canonical string representation and validation procedure for recipient addresses used in Address Binding. This MUST specify accepted alphabet/encoding, case rules, checksum validation where applicable, network/version prefix handling, whitespace rejection, and conversion from display form to canonical form. A verifier MUST reject a recipient that is not canonical under the referenced Chain Profile; it MUST NOT silently normalize a signed Intent.

The Payment Intent's `recipient_commitment` MUST be computed using CP-RC-1 as defined by CCP-SPEC-005 Section 17. The commitment binds the exact ChainRef and canonical recipient string. AssetRef is excluded so the Registry reservation prevents reuse of the same chain/address for a different Payment ID across assets. Each candidate Chain Profile MUST publish canonical-recipient and RecipientCommitment test vectors before it can be frozen.

A Registry MAY store and enforce the 32-byte RecipientCommitment without parsing chain-specific recipient syntax. The Independent Verifier remains responsible for validating the canonical recipient and recomputing the commitment. A mismatch MUST prevent VERIFIED. This separation does not imply that the Registry has independently validated an external payment-chain address.

The v0.1 baseline remains account-model only. UTXO output scripts and output indices require a separate future profile and MUST NOT be represented as supported by these address rules.

## 18. Normative Reconciliation Addendum — Machine-Readable Candidate Profiles

### 18.1 Profile Artifact Contract

The machine-readable Chain Profile artifact MUST conform structurally to `schemas/chain-profile.schema.json`. A profile MUST be immutable once published under a given `profile_id` and `profile_version`; any change MUST create a new version. Candidate artifacts are maintained under `profiles/candidates/` and MUST use `status: "candidate"` until the profile-freeze criteria in Section 14 have been satisfied and reviewed.

A schema-valid artifact is not evidence that its network parameters are correct, independently verified, or production-supported. The schema checks structure only. Semantic validation MUST additionally verify that the ChainRef, network identity anchors, transaction encoding, address rules, event mapping, and Finality Profile agree with authoritative network specifications and independently obtained chain data.

### 18.2 Candidate Baseline

The repository records three candidate artifacts:

- `eip155.ethereum-mainnet` — Ethereum Mainnet, ChainRef `eip155:1`.
- `eip155.bnb-smart-chain-mainnet` — BNB Smart Chain Mainnet, ChainRef `eip155:56`.
- `tron.mainnet` — TRON Mainnet; ChainRef remains unresolved pending verification of its canonical namespace and network anchor.

The EVM candidate artifacts record EIP-155 chain identifiers, source-backed genesis-hash observations from official client implementations, and the transaction-receipt log collection as the proposed event source. Their address checksum policy, finality acceptance rules, and asset allowlists remain unresolved. The TRON candidate records the draft CAIP-2 ChainRef and the published genesis block ID, together with the documented transaction/address encodings. Its namespace status, live genesis corroboration, receipt-log mapping, and finality parameters remain unresolved. Source constants and namespace metadata are observations, not live independent-node verification. No unresolved value MAY be inferred from a display name or copied from an unverified RPC response.

### 18.3 No Premature Support Claims

All three artifacts remain candidates. They MUST NOT be described by protocol implementations, documentation, or user interfaces as production-supported networks. A candidate MUST NOT be promoted to `frozen` until every open item is resolved, profile-specific known-answer vectors and adversarial tests are published, authoritative references are recorded, and an independent review has been completed.

Asset contracts, token decimals, transfer semantics, finality thresholds, source-independence thresholds, and provider/operator requirements MUST be specified in the appropriate versioned profile artifacts. This Chain Profile candidate schema does not authorize a token merely because it conforms structurally.

### 18.4 Profile Version Pinning

A Payment Intent option, verifier policy, and Receipt MUST identify the exact Chain Profile version used for interpretation. A verifier MUST NOT silently replace a referenced version with a later candidate or frozen version. If the exact referenced profile is unavailable or its integrity cannot be established, verification MUST be INDETERMINATE or rejected according to the verifier's explicit policy; it MUST NOT guess.

### 18.5 Candidate Artifact Validation Boundary

CI validation of the JSON Schema and candidate JSON files establishes syntax and structural conformance only. It does not validate network identity, genesis anchors, live RPC behavior, consensus finality, token legitimacy, or production readiness. These remain profile-freeze gates.

## 19. Network Identity and Encoding Research Snapshot

This section records researched candidate facts. It does not freeze a complete Chain Profile or establish production support. The linked upstream specifications and APIs may evolve; each frozen profile version MUST pin reviewed source snapshots and test vectors.

### 19.1 EVM Chain Identifiers

The candidate ChainRefs `eip155:1` for Ethereum Mainnet and `eip155:56` for BNB Smart Chain Mainnet use their documented EIP-155 chain identifiers. BNB Chain's official wallet configuration identifies BSC Mainnet as ChainID 56. The Ethereum execution network specification distinguishes the EIP-155 Chain ID from the devp2p Network ID; implementations MUST use the former for transaction-domain/network identification and MUST NOT conflate the two. See [BNB Chain wallet configuration](https://docs.bnbchain.org/bnb-smart-chain/developers/wallet-configuration/) and [Ethereum execution network specification](https://github.com/ethereum/network-specs/blob/master/execution/eth.md).

### 19.2 TRON Mainnet Identity

The TRON Mainnet candidate uses the draft CAIP-2 reference `tron:728126428`. The TRON namespace proposal defines the reference as the decimal uint32 derived from the last four bytes of the genesis block hash, interpreted big-endian; it lists Mainnet as 728126428 and suffix `2b6653dc`. Because this namespace document is marked Draft, the value remains a candidate convention until the protocol records an independently verified genesis-block anchor and explicitly freezes the namespace choice. See [TRON CAIP-2 namespace proposal](https://namespaces.chainagnostic.org/tron/caip2) and [TRON TVM vs EVM](https://developers.tron.network/docs/tvm-vs-evm).

### 19.3 TRON Transaction and Address Encodings

The TRON transaction lookup API accepts a 64-hex-character transaction ID, optionally prefixed by `0x`; the canonical locator bytes are therefore represented as 32 decoded bytes after strict hexadecimal validation. The transaction-body endpoint does not return the execution receipt. Payment verification MUST obtain execution information separately. The official TransactionInfo endpoint documents execution status and event-log availability; an empty response is not evidence of success or failure. For contract calls, success requires top-level result not equal to `FAILED` and `receipt.result` equal to `SUCCESS`. See [GetTransactionById](https://developers.tron.network/reference/wallet-gettransactionbyid) and [GetTransactionInfoById](https://developers.tron.network/reference/gettransactioninfobyid).

TRON addresses are represented as a 21-byte value with leading `0x41`; APIs expose both 42-character hex and Base58Check display forms. The verifier MUST decode and validate the selected display representation, then compare the canonical 21-byte value. It MUST NOT compare mixed display encodings as strings. See [TRON address documentation](https://developers.tron.network/docs/account) and [TRON encoding guide](https://developers.tron.network/docs/encoding).

### 19.4 Finality Boundary

TRON documentation distinguishes ordinary execution receipts from solidified receipts and states that a receipt from the ordinary endpoint may precede solidification. A candidate verifier therefore MUST NOT treat mere receipt availability as finality. The exact solidification evidence, source independence, and reassessment policy remain open and MUST be resolved before profile freeze. See [GetTransactionInfoById](https://developers.tron.network/reference/gettransactioninfobyid) and [TRON architecture overview](https://developers.tron.network/docs/architecture-overview).

## 20. Finality Mechanism Research Snapshot

The following mechanisms are documented by their respective networks. They are not interchangeable and do not justify a shared confirmation-count rule. Candidate profiles MUST preserve network-specific finality semantics. The acceptance rules below remain proposals pending verifier threat modeling, evidence-source policy, and test vectors.

### 20.1 Ethereum Mainnet

Ethereum Proof-of-Stake uses Gasper, combining LMD-GHOST fork choice with Casper-FFG checkpoint finality. A block is finalized through supermajority checkpoint links; a verifier should distinguish a finalized checkpoint from a merely canonical head. The candidate profile records this mechanism but does not yet freeze the trusted source/API acquisition strategy, weak-subjectivity handling, or behavior during consensus-layer failure. See [Ethereum Proof-of-Stake](https://ethereum.org/developers/docs/consensus-mechanisms/pos/) and [Gasper](https://ethereum.org/developers/docs/consensus-mechanisms/pos/gasper/).

### 20.2 BNB Smart Chain Mainnet

BNB Smart Chain documents Parlia PoSA and BEP-126 fast/economic finality, together with probabilistic fallback when fast-finality votes are insufficient. Its documentation exposes finalized-block and finality-oriented APIs. A verifier MUST NOT replace this model with Ethereum's Casper-FFG semantics or assume a universal fixed block count. The exact RPC methods, proof/evidence interpretation, validator-set context, fallback policy, and source corroboration remain open. See [BNB Smart Chain introduction and Fast Finality](https://docs.bnbchain.org/bnb-smart-chain/introduction/) and [BSC Finality API](https://docs.bnbchain.org/bnb-smart-chain/developers/json_rpc/bsc-api-list/).

### 20.3 TRON Mainnet

TRON distinguishes transaction execution information from a solidified execution receipt. Its API documentation explicitly warns that the ordinary TransactionInfo endpoint can return a receipt before solidification and identifies the solidified-receipt endpoint for confirmation. A verifier MUST NOT equate receipt availability with finality. Exact endpoint trust, independent corroboration, and handling of inconsistent solidified views remain open. See [GetTransactionInfoById](https://developers.tron.network/reference/gettransactioninfobyid) and [TRON architecture overview](https://developers.tron.network/docs/architecture-overview).

### 20.4 Cross-Network Constraint

A Finality Profile is a versioned policy object, not a scalar confirmation count. It MUST identify the network-native finality mechanism, evidence acquisition method, acceptance condition, fallback behavior, reorganization/catastrophic-failure handling, and reassessment rules. If required finality evidence is unavailable, contradictory, or below policy, the verifier MUST return INDETERMINATE (or a stricter failure state defined by the verifier policy); it MUST NOT silently downgrade to an unreviewed confirmation heuristic.

## 21. EVM ERC-20 Transfer Decoder Reference Boundary

The repository includes `reference/evm_transfer.py`, an offline decoder for EVM transaction-receipt logs using the ERC-20 `Transfer(address,address,uint256)` event. It checks explicit successful receipt status, transaction-hash encoding, exact emitting contract, event signature, indexed address padding, recipient, raw integer amount, and preserves the original receipt-log ordinal as the event index. It returns every exact matching event; callers MUST treat multiple matches as AMBIGUOUS unless a separate normative rule resolves them.

The helper consumes a receipt object supplied by its caller. It does not fetch RPC data, authenticate the receipt against a block header, establish canonical chain inclusion or finality, prove source independence, or inspect token contract behavior. Ethereum and BNB Smart Chain Finality Profiles and Asset Profiles remain candidates until their separate freeze gates are met.

## 22. Chain Profile Promotion Is Enforced by Schema and Resolver

The Chain Profile schema now permits `open_items: []` for a frozen profile and requires non-empty open items for candidate/draft profiles. A frozen profile must have a non-null canonical ChainRef, verified network identity and genesis hash, at least two distinct source-URL observations that agree with the pinned genesis hash, complete transaction/address/event definitions, a reviewed Finality Profile, and explicit evidence-assurance and source-independence thresholds. Distinct URLs alone do not prove distinct operators or infrastructure; the S0-S3 provenance assessment remains a separate requirement. The resolver in `reference/profile_resolution.py` requires exact ID/version resolution and enforces these production gates. Current Ethereum, BNB Smart Chain, and TRON artifacts remain candidates and fail frozen-profile resolution.

The exact Chain Profile content hash is:

```text
ChainProfileHash = SHA256(
    ASCII("CCP-CHAIN-PROFILE-CONTENT-HASH-V1") || 0x00
 || JCS(complete_chain_profile_document)
)
```

The profile document does not contain its own hash field. The hash covers every profile field, including status, network identity, address/transaction/event definitions, finality rules, evidence thresholds, and open items.

## 23. Offline TRON TRC-20 Transfer Decoder Boundary

The repository includes `reference/tron_transfer.py`, an offline decoder for a caller-supplied TRON TransactionInfo object. It validates transaction ID encoding, top-level failure state, explicit `receipt.result == SUCCESS`, exact emitting contract address (including Base58Check decoding and 0x41 network prefix), Transfer event signature, indexed ABI address padding, recipient, raw integer amount, and preserves the original TransactionInfo `log` array ordinal as the event index. It returns all matching events and does not choose among duplicates.

This helper does not establish that the supplied TransactionInfo came from a solidified endpoint, authenticate its source, prove block inclusion, establish solidification/finality, or prove that different providers expose identical log ordering. The exact TransactionInfo log mapping and finality profile remain unresolved; this decoder is not evidence that TRON is frozen or production-supported.

## 24. Genesis Hash Observations — Candidate Only

The three candidate artifacts now record a genesis hash and at least two distinct source-URL observations each. Those URLs include client constants/specifications and indexed explorer or node-log records; distinct URLs do not establish independent infrastructure ownership.

- Ethereum Mainnet: `0xd4e56740f876aef8c010b86a40d5f56745a118d0906a34e69aec8c0db1cb8fa3`, published as `MainnetGenesisHash` by the official go-ethereum client.
- BNB Smart Chain Mainnet: `0x0d21840abff46b96c84b2ac9e10e4f5cdaeb5693cb665db62a2f3b02d2d57b5b`, published as `BSCGenesisHash` by the official BNB Chain client.
- TRON Mainnet: `0x00000000000000001ebf88508a03865c71d452e25f4d51194196a1d22b6653dc`, published by the draft Chain Agnostic TRON namespace proposal. Its final four bytes are `2b6653dc`, consistent with the TRON Developer Hub's documented `eth_chainId` result for Mainnet.

Sources:

- [go-ethereum MainnetGenesisHash](https://github.com/ethereum/go-ethereum/blob/master/params/config.go)
- [Etherscan Ethereum block 0](https://etherscan.io/block/0)
- [BNB Chain BSCGenesisHash](https://github.com/bnb-chain/bsc/blob/master/params/config.go)
- [BNB Chain snapshot node log](https://github.com/bnb-chain/bsc-snapshots/issues/313)
- [TRON CAIP-2 namespace proposal](https://namespaces.chainagnostic.org/tron/caip2)
- [TRON Protocol TIP-474](https://github.com/tronprotocol/tips/blob/master/tip-474.md)
- [TRON eth_chainId](https://developers.tron.network/reference/eth_chainid)

These source-backed values improve candidate identity metadata but do not complete the freeze gate. Each value MUST be corroborated against independently operated live nodes by retrieving block zero, preserving raw responses and source provenance, and confirming the ChainRef/chain ID relationship. The TRON namespace proposal is still marked Draft. All three Chain Profiles remain candidates with `identity_verification = partially_verified`.
