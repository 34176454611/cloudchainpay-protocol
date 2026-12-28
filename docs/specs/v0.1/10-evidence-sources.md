# CloudChainPay Evidence Sources and Reliability Specification

Version: v0.1
Status: Draft
Document: 10
Protocol: CloudChainPay

---

# 1. Purpose and Scope

## 1.1 Purpose

This specification defines how an Independent Verifier obtains, evaluates, corroborates, and records external blockchain evidence used in CloudChainPay payment verification.

Its purpose is to establish a consistent evidence acquisition and reliability framework that allows different Independent Verifiers to assess blockchain payment evidence using clearly defined source classifications, reliability criteria, and evidence limitations.

This specification addresses the reliability of evidence sources. It does not independently establish whether a payment satisfies a Payment Intent or whether a payment claim is valid.

Payment verification MUST continue to follow the requirements defined in the relevant CloudChainPay specifications, including Payment Intent, Payment Binding, Claim Registry, Independent Verifier, Payment Receipt, and Chain Profiles.

## 1.2 Scope

This specification defines requirements for:

- Blockchain data source classification.
- Full Node, SolidityNode, and RPC Provider usage.
- Evidence acquisition and source identification.
- Evidence source independence and correlation.
- Cross-source corroboration.
- Evidence consistency and completeness.
- Source reliability assessment.
- Historical evidence availability and reproducibility.
- Source failures, missing data, and conflicting responses.
- Evidence acquisition metadata and provenance.
- Security assumptions and trust limitations.

This specification applies to evidence obtained from external blockchain infrastructure, including publicly accessible nodes, independently operated nodes, and third-party RPC services.

## 1.3 Out of Scope

This specification does not define:

- Blockchain consensus algorithms.
- Chain-specific transaction finality rules.
- Smart contract execution semantics.
- Payment Intent construction or merchant authorization.
- Payment Binding rules.
- Claim Registry state transitions.
- Payment Receipt serialization.
- A universal blockchain data indexing service.
- A requirement to operate or maintain blockchain nodes.
- A guarantee that any external RPC Provider is honest, available, or accurate.

Chain-specific transaction retrieval and finality requirements MUST be defined by the applicable Chain Profile and Finality Profile.

## 1.4 Design Principles

Evidence acquisition and evaluation MUST follow these principles:

1. **Source Transparency:** Every acquired evidence item MUST identify its source and acquisition method.
2. **Verifiability:** Evidence MUST contain sufficient information to allow its relationship to the relevant blockchain transaction or state to be independently examined.
3. **Source Independence:** Multiple responses MUST NOT be treated as independent corroboration merely because they originate from different endpoints or service providers.
4. **Explicit Limitations:** A Verifier MUST distinguish observed data from cryptographically verified data and conclusions derived through protocol rules.
5. **Reproducibility:** Evidence acquisition MUST preserve sufficient metadata to support subsequent examination and, where possible, reproduction of the original verification process.
6. **Fail-Closed Evaluation:** Missing, inconsistent, or insufficient evidence MUST NOT be silently interpreted as successful verification.
7. **Non-Custodial Operation:** Evidence acquisition MUST NOT require the Verifier to obtain or control merchant or payer private keys.

## 1.5 Relationship with Other Specifications

This specification complements the following CloudChainPay specifications:

- Chain Profiles define chain-specific network parameters, transaction retrieval methods, event interpretation, and finality requirements.
- Independent Verifier defines the verification process and decision semantics.
- Payment Receipt defines the evidence package and verification result representation.
- Claim Registry defines the on-chain or externally maintained claim records.
- Payment Binding defines the relationship between a Payment Intent and an observed blockchain transfer.

In case of a conflict, chain-specific technical requirements MUST be interpreted according to the applicable Chain Profile, while evidence acquisition and reliability requirements MUST follow this specification unless a more specific normative requirement explicitly applies.

# 2. Evidence Source Classification

## 2.1 General Requirements

An Independent Verifier MAY obtain blockchain evidence from multiple categories of external data sources.

Each evidence source MUST be classified according to its actual technical role, operational model, and data retrieval mechanism.

A source MUST NOT be classified as an independent blockchain node solely because it exposes an RPC interface.

The Verifier MUST distinguish between:

- Blockchain nodes that maintain blockchain data and network state.
- Finality-aware nodes that expose data associated with a confirmed or solidified chain view.
- RPC services that expose blockchain data through remote interfaces.
- Indexing services that transform, aggregate, or organize blockchain data.
- Block explorers that present blockchain information through user-facing interfaces.
- Locally operated infrastructure maintained by the Verifier.

A source classification describes the source's operational role. It does not, by itself, establish the correctness, completeness, authenticity, or finality of the returned data.

## 2.2 Full Node

A Full Node is a blockchain node that maintains blockchain data and provides access to network information according to the relevant blockchain implementation.

Depending on the chain implementation and node configuration, a Full Node MAY provide:

- Block headers and block data.
- Transaction data.
- Transaction inclusion information.
- Transaction execution information.
- Account or contract state.
- Blockchain synchronization information.
- Other chain-specific data.

The exact capabilities MUST be determined by the applicable Chain Profile and the node's actual configuration.

A Full Node response MUST NOT automatically be treated as a cryptographic proof of the returned data.

The Verifier SHOULD record whether the node is independently operated, publicly accessible, or operated by a third party.

## 2.3 SolidityNode and Finality-Aware Nodes

Some blockchain implementations expose node interfaces that provide access to data associated with a confirmed, solidified, or otherwise finalized chain view.

For TRON, SolidityNode interfaces provide access to data associated with the solidified chain view.

A SolidityNode response MAY provide evidence relevant to transaction inclusion and finality assessment.

However:

- A SolidityNode response is still a response from a data source.
- Its availability does not independently prove that the response is authentic.
- Its response MUST be interpreted according to the applicable TRON Chain Profile and Finality Profile.
- A returned transaction MUST NOT automatically be interpreted as successful smart contract execution.
- The Verifier MUST distinguish solidification evidence from payment acceptance.

A finality-aware node is a source classification based on its data view and interface semantics. It is not a separate cryptographic trust guarantee.

## 2.4 RPC Provider

An RPC Provider is a service that exposes blockchain data through remote procedure call interfaces.

An RPC Provider MAY:

- Operate its own blockchain nodes.
- Route requests to multiple backend nodes.
- Use third-party node infrastructure.
- Cache blockchain responses.
- Aggregate data from multiple upstream sources.
- Apply service-specific filtering or response transformations.

The Verifier SHOULD record the RPC Provider identity and the endpoint used for each evidence acquisition operation.

Different RPC endpoints operated by the same provider MUST NOT automatically be considered independent sources.

Where the provider's backend infrastructure is unknown, source independence MUST be treated as unverified.

An RPC Provider response MUST be treated as externally supplied data unless the Verifier independently establishes stronger verification properties.

## 2.5 Indexing Service

An Indexing Service is a system that retrieves, processes, organizes, or transforms blockchain data to support efficient querying.

An Indexing Service MAY provide:

- Transaction search results.
- Account transaction histories.
- Event and log indexes.
- Token transfer records.
- Address activity summaries.
- Aggregated blockchain statistics.
- Structured representations of blockchain events.

Indexing services MAY introduce additional processing, normalization, filtering, aggregation, or caching layers between the original blockchain data and the returned result.

The Verifier MUST distinguish indexed or derived data from raw blockchain data.

An indexing result MUST NOT, by itself, be treated as conclusive proof of transaction inclusion, successful execution, or finality.

Where an indexing result is used to identify a candidate transaction or event, the Verifier SHOULD retrieve and examine the corresponding underlying blockchain data through an applicable node interface.

## 2.6 Block Explorer

A Block Explorer is a user-facing service that presents blockchain information through web pages, APIs, or other interfaces.

A Block Explorer MAY provide:

- Block details.
- Transaction details.
- Account information.
- Token transfer information.
- Smart contract information.
- Event and log information.
- Transaction status indicators.
- Human-readable interpretations of blockchain data.

A Block Explorer MAY obtain its data from its own nodes, third-party RPC Providers, indexing services, or combinations of these sources.

The Verifier MUST NOT assume that a Block Explorer is an independent source merely because it is operated under a different brand or domain.

A Block Explorer's displayed status or interpretation MUST NOT replace the applicable Chain Profile verification requirements.

A Block Explorer MAY be used as a supplementary reference or diagnostic source.

## 2.7 Verifier-Operated Infrastructure

Verifier-Operated Infrastructure refers to blockchain nodes, RPC services, indexing systems, or other evidence acquisition components operated and controlled by the Independent Verifier.

Such infrastructure MAY provide greater operational transparency and control over:

- Node software and version.
- Network configuration.
- Data retrieval methods.
- Synchronization monitoring.
- Local data retention.
- Access controls.
- Evidence acquisition logs.

The Verifier MUST NOT assume that locally operated infrastructure is automatically correct, complete, synchronized, or free from compromise.

The Verifier SHOULD monitor synchronization status and relevant node health indicators.

Verifier-Operated Infrastructure describes operational control, not an independent cryptographic proof of correctness.

## 2.8 Source Classification and Evidence Interpretation

The Verifier MUST record the source category associated with each acquired evidence item.

A source category MUST NOT be used as a substitute for evaluating the actual evidence content and its verification properties.

The following distinctions MUST be maintained:

- A node response is an observation obtained from a blockchain data interface.
- An indexing result is data processed or derived from blockchain information.
- A Block Explorer presentation is a user-facing representation of underlying data.
- A locally operated node is infrastructure under the Verifier's operational control.
- A cryptographic proof is evidence whose relevant properties can be independently verified using the applicable cryptographic verification procedure.

These categories are not interchangeable.

The Verifier MUST identify which type of evidence was actually obtained rather than infer its properties from the source category.

## 2.9 Source Classification Does Not Establish Trust

Source classification MUST NOT be interpreted as a universal ranking of source reliability.

Reliability MUST be evaluated using additional criteria, including:

- Source ownership and operational control.
- Backend infrastructure and upstream dependencies.
- Data retrieval and transformation methods.
- Synchronization and update status.
- Response consistency.
- Evidence completeness.
- Historical data availability.
- Cryptographic verification capabilities.
- Known operational or security limitations.

No source category alone MUST be sufficient to establish successful payment verification.

# 3. Source Identity and Provenance

## 3.1 Source Identification

Each evidence acquisition operation MUST identify the source from which the data was obtained.

Where available, the Verifier MUST record:

- Source category.
- Provider or operator identity.
- Endpoint or service identifier.
- Network identifier.
- Interface or API method.
- Request parameters.
- Acquisition timestamp.
- Response status.
- Relevant response metadata.

Sensitive authentication credentials, API keys, access tokens, and private configuration secrets MUST NOT be included in public evidence records.

## 3.2 Endpoint Identification

An endpoint identifier SHOULD identify the actual service endpoint used to retrieve the evidence.

Where an endpoint is load-balanced, routed, or backed by multiple nodes, the Verifier SHOULD record any available backend identification or routing metadata.

If the actual backend node cannot be identified, the Verifier MUST NOT claim that the request was served by a particular independent node.

Endpoint identity alone MUST NOT establish backend independence.

## 3.3 Provider Identity

The Verifier SHOULD maintain a stable identifier for each known provider or operator.

Provider identity MAY be established using:

- Provider documentation.
- Published service information.
- Configured provider identifiers.
- Operational records.
- Other available attribution information.

An unverified provider identity MUST be explicitly represented as unknown or unverified.

A provider's commercial brand MUST NOT be treated as proof of its underlying infrastructure ownership.

## 3.4 Acquisition Time

The Verifier MUST record the time at which evidence was acquired.

Acquisition timestamps SHOULD use UTC and a consistent machine-readable time format.

The Verifier MUST distinguish:

- Blockchain block timestamp.
- Transaction-related timestamp, where applicable.
- Source-reported timestamp.
- Verifier observation timestamp.
- Receipt issuance timestamp.

These timestamps represent different events and MUST NOT be treated as interchangeable.

A local observation timestamp MUST NOT be represented as a trusted external timestamp unless an independently verifiable trusted timestamp mechanism is used.

## 3.5 Request and Response Provenance

The Verifier SHOULD preserve sufficient request and response metadata to explain how an evidence item was obtained.

Such metadata MAY include:

- Request method.
- Request parameters.
- API version.
- Response status code.
- Response format.
- Relevant response headers.
- Response body or a content-addressed reference to it.
- Error information.
- Retry information.

The Verifier MUST avoid recording private credentials or unnecessary personal information.

## 3.6 Evidence Integrity

Where raw response data is retained, the Verifier SHOULD calculate a cryptographic digest of the retained evidence.

The digest MAY be used to detect later modification of the retained record.

A digest of an RPC response proves only that the retained bytes have not changed relative to the digest under the assumed hash function. It does not prove that the original response was truthful or correct.

Evidence integrity MUST be distinguished from evidence authenticity.

## 3.7 Provenance Preservation

The Verifier MUST preserve enough provenance information to identify the origin and acquisition context of evidence used in a verification result.

If provenance information is incomplete, the Verifier MUST disclose that limitation.

The Verifier MUST NOT invent missing provider identities, backend node identities, or acquisition details.

# 4. Evidence Acquisition Requirements

## 4.1 General Acquisition Requirements

Evidence MUST be acquired using methods defined or permitted by the applicable Chain Profile.

The Verifier MUST use the correct network and chain identifiers when retrieving evidence.

Evidence acquired from an unintended network MUST NOT be used to establish payment verification.

## 4.2 Transaction Identification

The Verifier MUST identify the target transaction using the transaction identifier defined by the applicable Chain Profile.

A transaction identifier MUST be interpreted within its chain context.

The Verifier MUST NOT assume that a transaction identifier alone proves:

- Transaction inclusion.
- Successful execution.
- Finality.
- Payment Intent satisfaction.
- Payment claim validity.

## 4.3 Block and Inclusion Evidence

Where required by the Chain Profile, the Verifier SHOULD retrieve relevant block information and transaction inclusion information.

The acquired evidence SHOULD identify:

- Transaction identifier.
- Block identifier or block hash.
- Block height, where applicable.
- Transaction position, where available.
- Inclusion status.
- Source and retrieval method.
- Observation timestamp.

The Verifier MUST distinguish a transaction returned by a lookup endpoint from independently established inclusion evidence.

## 4.4 Execution Evidence

Where payment verification depends on smart contract execution, the Verifier MUST retrieve the execution information required by the applicable Chain Profile.

For token transfers, the Verifier MUST examine the relevant event or transfer evidence and verify the identity of the emitting contract.

A transaction's existence MUST NOT be treated as proof of successful execution.

A transaction's inclusion MUST NOT be treated as proof that the intended token transfer occurred.

## 4.5 Finality Evidence

The Verifier MUST obtain finality evidence according to the applicable Finality Profile.

The Verifier MUST NOT substitute an arbitrary confirmation count or elapsed time for a chain-specific finality requirement.

Finality evidence MUST be associated with the relevant transaction and block context.

Where the source provides only an asserted finality status, the Verifier MUST identify that status as source-reported unless independently verified.

## 4.6 Repeated Acquisition

The Verifier MAY repeat an acquisition operation to examine source consistency or changing chain state.

Repeated responses from the same endpoint MUST NOT automatically be counted as independent corroboration.

The Verifier SHOULD preserve the observation times of repeated requests when those requests materially affect the verification result.

## 4.7 Acquisition Failures

A failed request MUST NOT be interpreted as evidence that a transaction does not exist.

A timeout, unavailable endpoint, malformed response, or service error MUST be recorded as an acquisition failure.

The Verifier MUST distinguish:

- Transaction not found.
- Data unavailable.
- Source unavailable.
- Request rejected.
- Response malformed.
- Evidence insufficient to determine the requested state.

# 5. Source Independence and Correlation

## 5.1 General Principle

Multiple data responses do not necessarily represent multiple independent sources of evidence.

Source independence MUST be evaluated according to the underlying infrastructure and data dependencies, not merely the number of endpoints, domains, or provider brands.

## 5.2 Independence Factors

The Verifier SHOULD consider the following factors when evaluating source independence:

- Provider ownership.
- Backend node ownership.
- Node software and implementation.
- Hosting infrastructure.
- Upstream RPC dependencies.
- Shared indexing infrastructure.
- Shared caches.
- Shared data pipelines.
- Common synchronization dependencies.
- Common operational control.

The absence of information about these factors MUST NOT be interpreted as proof of independence.

## 5.3 Same-Provider Endpoints

Different endpoints operated by the same provider MUST NOT automatically be treated as independent sources.

If the provider confirms that endpoints use separate infrastructure, the Verifier MAY record that information as an operational independence claim.

Such a claim MUST NOT be treated as a cryptographic guarantee.

## 5.4 Different Providers

Different commercial providers MAY use the same upstream node infrastructure or third-party data services.

Provider diversity alone MUST NOT establish infrastructure independence.

Where backend relationships are unknown, the Verifier MUST record the independence status as unknown or unverified.

## 5.5 Independence Classification

The Verifier MAY classify source relationships using the following values:

- **INDEPENDENT:** Sufficient operational evidence supports distinct underlying infrastructure and data acquisition paths.
- **CORRELATED:** Sources are known or reasonably established to share relevant infrastructure or dependencies.
- **UNKNOWN:** Available information is insufficient to determine the relationship.
- **UNVERIFIED:** Independence is claimed or assumed but has not been sufficiently established.

These classifications describe the available knowledge of source relationships. They do not establish the truth of returned blockchain data.

## 5.6 Correlated Evidence

Correlated responses MUST NOT be counted as fully independent corroboration.

The Verifier MAY use correlated sources as supplementary observations.

When multiple sources share a relevant upstream dependency, the Verifier SHOULD disclose that dependency when reporting the evidence assessment.

## 5.7 No Automatic Majority Rule

The Verifier MUST NOT determine blockchain truth solely by counting matching RPC responses.

A majority of responses MAY be useful as an operational consistency signal, but it is not automatically a consensus proof.

Conflicting responses MUST be evaluated according to the applicable Chain Profile, available cryptographic verification methods, and evidence quality.

# 6. Cross-Source Corroboration

## 6.1 Purpose

Cross-source corroboration evaluates whether evidence obtained from different sources is consistent with the same blockchain transaction, block, or state.

Corroboration MAY increase confidence in an observation when source independence and evidence quality are adequately established.

Corroboration MUST NOT be represented as cryptographic proof unless the underlying evidence has been cryptographically verified.

## 6.2 Corroboration Requirements

When cross-source corroboration is used, the Verifier SHOULD compare relevant fields, including:

- Network identity.
- Transaction identifier.
- Block identifier.
- Block height.
- Inclusion status.
- Execution result.
- Relevant event or log data.
- Finality status.
- Observation time.

Only fields that are meaningful and comparable under the applicable Chain Profile SHOULD be compared.

## 6.3 Evidence Equivalence

Responses MUST NOT be considered equivalent merely because they return the same transaction identifier.

The Verifier SHOULD examine the underlying transaction, block, execution, and event information required by the payment verification process.

A response that omits relevant fields MUST be treated as incomplete for the purpose of comparing those fields.

## 6.4 Corroboration Levels

The Verifier MAY describe corroboration using the following qualitative levels:

- **SINGLE_SOURCE:** Evidence was obtained from one identifiable source.
- **MULTI_SOURCE_CORRELATED:** Evidence was obtained from multiple sources with known or suspected shared dependencies.
- **MULTI_SOURCE_UNVERIFIED:** Evidence was obtained from multiple sources whose independence has not been established.
- **MULTI_SOURCE_INDEPENDENT:** Evidence was obtained from sources with sufficiently established operational independence.
- **CRYPTOGRAPHICALLY_VERIFIED:** Relevant evidence has passed the applicable cryptographic verification procedure.

These levels MUST NOT be interpreted as universal probability scores or guarantees.

## 6.5 Cryptographic Verification

Where a blockchain provides cryptographic proofs for relevant data, the Verifier MAY verify those proofs using the applicable chain-specific verification procedure.

Examples MAY include:

- Merkle inclusion proofs.
- Transaction inclusion proofs.
- State proofs.
- Header validation against an independently established trust anchor.
- Other chain-specific cryptographic verification mechanisms.

The Verifier MUST identify the exact property established by the proof.

A proof of inclusion does not automatically prove successful execution, payment correctness, or finality.

The absence of a cryptographic proof MUST NOT be concealed by describing multiple RPC responses as cryptographic corroboration.

## 6.6 Corroboration Limitations

Cross-source corroboration MAY fail to detect errors when sources share the same incorrect upstream data.

Different sources MAY also return different results because they observe different chain states or have different synchronization positions.

The Verifier MUST consider timing and chain-state differences before classifying responses as contradictory.

# 7. Evidence Quality and Consistency

## 7.1 Evidence Completeness

Evidence MUST contain the fields required by the applicable verification procedure.

The Verifier SHOULD identify missing or unavailable fields explicitly.

Missing evidence MUST NOT be silently replaced with inferred values.

Where required evidence is unavailable, the Verifier MUST report the verification limitation.

## 7.2 Evidence Consistency

The Verifier MUST examine whether acquired evidence is internally consistent.

Relevant consistency checks MAY include:

- Network identifier consistency.
- Transaction identifier consistency.
- Block reference consistency.
- Transaction inclusion consistency.
- Execution result consistency.
- Event and transfer consistency.
- Finality status consistency.

A consistency check MUST be based on the applicable Chain Profile and verification requirements.

## 7.3 Evidence Freshness

The Verifier SHOULD consider whether the acquired evidence is sufficiently recent for the requested verification operation.

Freshness requirements MAY differ according to the chain, evidence type, and verification purpose.

A source-reported update timestamp MUST NOT automatically be treated as proof that all returned data is current.

The Verifier SHOULD record relevant acquisition and observation times.

## 7.4 Evidence Completeness Versus Correctness

Completeness and correctness are separate properties.

A complete response MAY contain incorrect data.

A correct response MAY be incomplete for a particular verification purpose.

The Verifier MUST evaluate both properties independently.

## 7.5 Conflicting Evidence

If relevant sources return conflicting information, the Verifier MUST NOT silently select the response that supports payment acceptance.

The Verifier MUST:

1. Preserve the conflicting observations.
2. Identify the affected evidence fields.
3. Examine source dependencies and synchronization status.
4. Consider whether the conflict results from different observation times or chain states.
5. Apply the relevant Chain Profile and Finality Profile.
6. Report the unresolved conflict where it cannot be reliably resolved.

An unresolved material conflict MUST prevent a positive verification conclusion that depends on the conflicting evidence.

# 8. Source Reliability Assessment

## 8.1 General Requirements

The Verifier SHOULD assess source reliability using documented operational and technical criteria.

Source reliability MUST NOT be inferred solely from a provider's reputation, brand, commercial size, or number of available endpoints.

The reliability assessment SHOULD consider:

- Operational transparency.
- Infrastructure ownership.
- Backend independence.
- Synchronization status.
- Historical data availability.
- Response consistency.
- Data completeness.
- Service availability.
- Security controls.
- Evidence provenance.
- Known limitations.

## 8.2 Reliability Dimensions

The Verifier MAY evaluate sources using separate dimensions:

**Availability:** Whether the source can be reached and responds within the required operational conditions.

**Consistency:** Whether repeated or comparable requests produce results consistent with the relevant chain state.

**Completeness:** Whether the source provides the fields required for the verification operation.

**Freshness:** Whether the returned information reflects a sufficiently current chain view.

**Transparency:** Whether the provider's identity, infrastructure, and operational characteristics are sufficiently documented.

**Independence:** Whether the source has sufficiently distinct underlying infrastructure and data dependencies.

**Verifiability:** Whether the returned evidence can be independently checked, including through applicable cryptographic procedures.

These dimensions MUST NOT be collapsed into an unsupported claim of absolute trustworthiness.

## 8.3 Evidence Source Levels

For consistent reporting, CloudChainPay MAY use the following source evidence levels:

- **E1_RPC:** Evidence obtained from one or more RPC or external data interfaces without established independent cryptographic verification.
- **E2_CORROBORATED:** Evidence corroborated by additional sources, with the source relationship and independence status explicitly recorded.
- **E3_LOCAL_NODE:** Evidence obtained through infrastructure operated by the Verifier, with relevant synchronization and operational status recorded.

These levels describe evidence acquisition and operational characteristics.

They are not cryptographic security grades.

E2_CORROBORATED MUST NOT automatically imply independent infrastructure.

E3_LOCAL_NODE MUST NOT automatically imply correctness or cryptographic verification.

A cryptographically verified property SHOULD be recorded separately from these source levels.

## 8.4 Reliability Changes

Source reliability MAY change over time.

A previously reliable source MAY become unavailable, inconsistent, compromised, or dependent on a different backend infrastructure.

The Verifier SHOULD record material changes in source configuration or operational status when such information is available.

A historical verification result MUST retain the source information and evidence limitations applicable at the time of verification.

## 8.5 No Absolute Trust Guarantee

No external source MUST be treated as universally trustworthy.

A source reliability assessment is a bounded evaluation based on available evidence and known operational conditions.

The Verifier MUST NOT represent a source reliability assessment as a guarantee against malicious behavior, infrastructure compromise, or incorrect blockchain data.

# 9. Historical Evidence, Retention, and Reproducibility

## 9.1 Historical Evidence Availability

Historical blockchain evidence MAY become unavailable because of:

- Provider retention policies.
- Node pruning.
- Indexing limitations.
- API changes.
- Service discontinuation.
- Network infrastructure changes.
- Historical data corruption or loss.

The Verifier SHOULD identify whether the required historical data is available at the time of verification.

## 9.2 Evidence Retention

The Verifier SHOULD retain sufficient evidence and metadata to support later examination of the verification result.

Retained information MAY include:

- Original response data.
- Relevant block and transaction identifiers.
- Source identity.
- Endpoint information.
- Request parameters.
- Acquisition timestamps.
- Response metadata.
- Cryptographic digests.
- Verification procedure version.
- Chain Profile version.
- Finality Profile version.
- Relevant verification conclusions.

Retention policies SHOULD account for storage limitations, privacy requirements, and applicable legal obligations.

## 9.3 Evidence Integrity During Retention

Where evidence is retained, the Verifier SHOULD protect it against unauthorized modification.

Possible controls MAY include:

- Cryptographic digests.
- Append-only records.
- Access controls.
- Signed evidence manifests.
- Versioned storage.
- Audit logs.

These controls protect retained records against certain forms of modification.

They do not independently prove that the original external source response was truthful.

## 9.4 Reproducibility

The Verifier SHOULD preserve sufficient information to allow a later reviewer to understand how the original result was produced.

Reproduction MAY be limited by changes in:

- External service availability.
- Node software.
- Chain state availability.
- API behavior.
- Historical data retention.
- Protocol versions.
- Verification configuration.

The Verifier MUST distinguish between:

- Reproducing the original verification procedure.
- Rechecking retained evidence.
- Reacquiring historical data from an external source.
- Independently establishing the original blockchain state.

These operations are not equivalent.

## 9.5 Historical Verification Limitations

If historical chain data is unavailable, or insufficient to reproduce the original finality assessment, the Verifier MUST explicitly report this limitation.

The Verifier MUST NOT claim that a historical result has been independently reproduced when the necessary evidence is unavailable.

A previously issued Receipt MAY remain available as a historical record, but its continued availability does not establish that its original conclusion can still be independently reproduced.

# 10. Failures, Security, and Trust Boundaries

## 10.1 Source Unavailability

If an evidence source becomes unavailable, the Verifier MAY attempt retrieval through another applicable source.

The Verifier MUST record the failed acquisition attempt when it materially affects the verification process.

Source unavailability MUST NOT be interpreted as proof of transaction absence or payment failure.

## 10.2 Malformed Responses

The Verifier MUST validate the structure and required fields of external responses before using them.

Malformed, incomplete, or unexpected responses MUST NOT be silently accepted as valid evidence.

The Verifier SHOULD preserve relevant error information for diagnostic purposes without exposing sensitive credentials or unnecessary personal information.

## 10.3 Source Manipulation

An external source MAY return incorrect, incomplete, delayed, selectively filtered, or manipulated information.

The Verifier SHOULD consider these risks when determining the required level of corroboration and cryptographic verification.

A successful API response MUST NOT be treated as proof that the source is honest.

## 10.4 Denial of Service and Availability Risks

The Verifier SHOULD consider service outages, rate limits, network failures, and denial-of-service conditions.

The Verifier MAY use multiple sources or retry strategies to improve operational availability.

Retrying a request MUST NOT be treated as independent corroboration.

## 10.5 Configuration and Endpoint Security

The Verifier SHOULD use authenticated and appropriately protected connections where supported.

API credentials MUST be protected and MUST NOT be included in public Receipts or evidence manifests.

The Verifier SHOULD avoid accepting untrusted endpoint configuration that could redirect evidence requests to unintended networks or malicious services.

## 10.6 Data Handling

The Verifier SHOULD minimize the collection and retention of personal or sensitive information that is not necessary for payment verification.

Public evidence records MUST NOT disclose private keys, seed phrases, authentication credentials, or confidential provider configuration.

## 10.7 Trust Boundaries

CloudChainPay MUST distinguish between:

- The blockchain network and its consensus rules.
- External data providers.
- The Verifier's own infrastructure.
- Cryptographic verification procedures.
- Protocol-level verification conclusions.
- Payment acceptance decisions made by merchants or other authorized parties.

Evidence source reliability does not independently establish payment acceptance.

The final payment verification result MUST be derived from the applicable protocol requirements and sufficient evidence.

## 10.8 Security Limitations

This specification does not eliminate the risks of:

- Malicious or compromised RPC Providers.
- Incorrect or manipulated indexing data.
- Shared infrastructure failures.
- Incomplete historical data.
- Node synchronization errors.
- Incorrect Chain Profile configuration.
- Cryptographic implementation defects.
- Incorrect interpretation of blockchain events.
- Consensus failures or chain reorganizations.

Implementations MUST document material limitations relevant to their evidence acquisition and verification process.

# 11. Evidence Source Record

## 11.1 General Requirements

When source information is included in a Payment Receipt or verification record, the Verifier SHOULD use a structured representation.

The record SHOULD contain sufficient information to identify the evidence source, acquisition context, request parameters, response data, and known evidence limitations.

The record SHOULD support independent review and, where retained data permits, reproduction of the evidence acquisition process.

A source record MUST distinguish information reported by the source from information independently observed or recorded by the Verifier.

The absence of a source record or optional field MUST NOT be interpreted as proof that an acquisition operation did not occur or that a particular source property exists.

## 11.2 Recommended Fields

The following fields are recommended:

| Field | Description |
|---|---|
| source_id | Unique identifier of the evidence source record |
| evidence_item_refs | Stable identifiers or Manifest paths of the evidence items associated with this source observation, where applicable |
| source_type | FULL_NODE, SOLIDITY_NODE, RPC_PROVIDER, INDEXER, BLOCK_EXPLORER, or LOCAL_NODE |
| provider_id | Provider or operator identifier, if known |
| endpoint | Endpoint identifier or URL, where appropriate |
| network_id | Blockchain network identifier |
| chain_ref | Reference to the applicable Chain Profile or chain configuration |
| method | API method or retrieval operation |
| requested_identifiers | Transaction identifiers, block identifiers, block heights, or other requested targets |
| request_reference | Reference to retained request parameters or acquisition metadata |
| request_fingerprint | Digest of a canonically represented request, if calculated |
| acquired_at | Time when the Verifier initiated or recorded the acquisition operation |
| response_received_at | Time when the Verifier received the response, if applicable |
| source_timestamp | Source-reported timestamp, if available |
| response_status | SUCCESS, ERROR, TIMEOUT, PARTIAL, or another defined status |
| response_digest | Digest of the retained raw response, if calculated |
| response_digest_algorithm | Algorithm used to calculate response_digest |
| raw_response_location | Location or reference of the retained raw response, if available |
| independence_status | INDEPENDENT, CORRELATED, UNKNOWN, or UNVERIFIED |
| upstream_dependencies | Known upstream providers, nodes, indexing services, or shared dependencies |
| node_client_version | Node or client software version, if available |
| error_details | Relevant error codes, timeout information, or response anomalies |
| evidence_level | E1_RPC, E2_CORROBORATED, or E3_LOCAL_NODE |
| limitations | Known limitations associated with the source, acquisition, or evidence |

Implementations MAY define additional fields.

Implementations MAY omit fields that are unavailable or inapplicable, provided that their absence does not create a misleading representation of evidence quality or acquisition history.

Sensitive credentials MUST NOT be included in source records.

API keys, access tokens, authentication headers, private credentials, and other secrets MUST be redacted or excluded.

## 11.3 Request and Response Preservation

Where practical, the Verifier SHOULD retain the original request parameters and raw response data.

Retained acquisition data SHOULD preserve sufficient information to identify:

- The requested API method or operation.
- The relevant request parameters.
- The target network and requested identifiers.
- The source endpoint or provider.
- The acquisition and response observation times.
- The returned response or error information.

A request fingerprint MUST NOT be treated as a substitute for the original request parameters.

A response digest MUST NOT be treated as a substitute for the retained raw response.

If raw request or response data cannot be retained, the Verifier SHOULD record this limitation explicitly.

Where raw data is retained externally, the source record SHOULD contain a stable reference to its storage location.

Storage references SHOULD be designed to support later retrieval and integrity checking.

Sensitive authentication information MUST NOT be retained as part of the reproducibility record.

## 11.4 Digest and Integrity Semantics

A response digest MAY be calculated to support integrity checking of retained response data.

The digest SHOULD be calculated over a clearly defined representation of the retained data.

The implementation SHOULD identify the digest algorithm and any canonicalization procedure used.

A digest calculated over raw response bytes and a digest calculated over normalized response content represent different integrity claims.

Implementations MUST NOT treat these two forms as interchangeable.

A matching response digest establishes only that the compared data matches the data represented by that digest, subject to the integrity of the digest calculation and reference.

A response digest MUST NOT be interpreted as proof that:

- The source returned truthful blockchain data.
- The response represented the canonical chain state.
- The transaction was successfully executed.
- The relevant transaction reached finality.
- The payment satisfied the Payment Intent.

Cryptographic authenticity and blockchain correctness MUST be evaluated separately under the applicable verification procedures.

## 11.5 Field Interpretation

A missing optional field MUST NOT be interpreted as proof of a particular source property.

For example:

- An absent provider identifier does not establish provider independence.
- An absent source timestamp does not establish data freshness.
- An absent response digest does not establish that the response was modified.
- An absent raw response does not establish that the original response was invalid.
- An absent upstream dependency record does not establish infrastructure independence.
- An E3_LOCAL_NODE designation does not establish cryptographic correctness.
- A successful response status does not establish that the returned blockchain data is correct.

The Verifier MUST interpret fields according to their defined semantics.

## 11.6 Reproducibility and Historical Limitations

A source record SHOULD contain sufficient acquisition metadata to support later review.

Reproduction of an acquisition operation MAY be impossible when:

- The source no longer retains historical data.
- The provider has changed its endpoint or backend infrastructure.
- The original request parameters were not retained.
- The source response is no longer available.
- The relevant chain data has been pruned.
- The source has changed its response format or behavior.

The Verifier MUST NOT claim that an acquisition process is fully reproducible when the required historical data or metadata is unavailable.

Known reproducibility limitations SHOULD be recorded.

A later acquisition that returns different data MUST NOT silently replace the original retained evidence.

The original record and subsequent observations SHOULD remain distinguishable.

## 11.7 Relationship with Payment Receipts

When evidence source records are included in a Payment Receipt, they SHOULD be associated with the corresponding evidence items and verification evaluation.

The Receipt SHOULD preserve enough information to identify which source observations supported a reported verification conclusion.

Source records MUST NOT be interpreted as independent proof of payment validity.

The Payment Receipt MUST preserve the distinction between:

- Source-reported information.
- Verifier-observed acquisition metadata.
- Retained raw evidence.
- Cryptographically verified properties.
- Verification conclusions.

A source record does not replace the applicable Payment Binding, Claim Registry, Chain Profile, or Independent Verifier requirements.

# 12. Conformance Requirements

## 12.1 General Conformance

An implementation claiming conformance with this specification MUST:

1. Classify evidence sources according to their actual technical roles.
2. Record source identity and acquisition context.
3. Distinguish external observations from cryptographically verified evidence.
4. Avoid treating endpoint diversity as proof of source independence.
5. Identify relevant source dependencies where known.
6. Preserve material evidence limitations.
7. Handle missing and conflicting evidence explicitly.
8. Avoid interpreting source unavailability as proof of transaction absence.
9. Maintain sufficient provenance for verification review.
10. Follow the applicable Chain Profile and Finality Profile.

## 12.2 Optional Capabilities

Implementations MAY additionally support:

- Multiple independent node operators.
- Automated source dependency analysis.
- Cryptographic proof verification.
- Historical evidence archives.
- Signed evidence manifests.
- Automated source health monitoring.
- Reproducible verification reports.

Optional capabilities MUST NOT be represented as implemented unless they are actually supported.

## 12.3 Conformance Limitations

Conformance with this specification does not guarantee:

- That every external source is honest.
- That all blockchain data is available.
- That all evidence can be cryptographically verified.
- That source independence can always be established.
- That historical verification can always be reproduced.
- That a payment is valid or accepted.

Conformance establishes adherence to the defined evidence acquisition, classification, reliability, and reporting requirements.

# 13. References

The following specifications are relevant to evidence source classification, acquisition, and reliability:

- CloudChainPay Architecture Specification.
- CloudChainPay Payment Intent Specification.
- CloudChainPay Payment Binding Specification.
- CloudChainPay Claim Registry Specification.
- CloudChainPay Independent Verifier Specification.
- CloudChainPay Payment Receipt Specification.
- CloudChainPay Chain Profiles Specification.
- Applicable blockchain protocol documentation.
- Applicable node and RPC interface documentation.
- Applicable cryptographic proof specifications.

---

**Document governance:** Status: Draft. Version: 0.1. Last Updated: 2026-12-28. Implementation Status: Specification draft; not production-ready.

---

## 17. Normative Reconciliation Addendum — Source Independence

**Status:** Draft normative clarification. This section supplements the E1/E2/E3 evidence-assurance classification. Evidence assurance and source independence are separate dimensions and MUST NOT be conflated.

### 17.1 Independence Is a Separate Attribute

Each material external evidence observation MUST record both:

- Evidence assurance level (E1, E2, or E3), describing the technical nature of the evidence and acquisition/validation method.
- Source independence level (S0, S1, S2, S3, or UNKNOWN), describing operational and infrastructure correlation among the sources used.

A higher evidence assurance level does not automatically imply independent sources. Multiple sources do not automatically upgrade the technical assurance of the underlying evidence.

### 17.2 Source Independence Classes

The following classes apply:

- **S0 — Same source / correlated observation:** Repeated requests to the same endpoint, same node, same provider backend, or sources known to share the same data pipeline. This is one source for corroboration purposes.
- **S1 — Same operator:** Different endpoints or nodes controlled by the same operator or organization, with no demonstrated independent backend or validation path. They MUST NOT be counted as independent corroboration.
- **S2 — Distinct operators, independence bounded:** Distinct operators are identified and their operational separation is documented, but shared upstream infrastructure, common data vendors, or common failure domains have not been ruled out.
- **S3 — Independently operated validation:** Sources are operated by distinct entities with documented independent infrastructure or validation paths, and no material shared upstream dependency is known for the observation. S3 is an operational assessment, not a cryptographic proof of honesty.
- **UNKNOWN — Independence not established:** Operator identity, backend topology, or relevant dependency information is unavailable or insufficient. UNKNOWN MUST NOT be silently promoted to S1, S2, or S3.

The source record MUST identify the basis and confidence for the assigned class. If independence cannot be established, it MUST be UNKNOWN.

### 17.3 Corroboration Counting

Multiple endpoints operated by one provider MUST count as one source unless independently documented backend separation satisfies the applicable policy. Different brand names or API domains are insufficient evidence of independence.

A Verifier MUST record provider/operator identity where known, endpoint identifier, acquisition method, observation time, relevant request parameters, response content hash, and any known upstream dependency.

### 17.4 Minimum Threshold Policy

Each versioned Chain Profile / Finality Profile / Verification Policy MUST declare the minimum evidence assurance level and minimum source-independence threshold required for VERIFIED. Thresholds may differ by chain and by verification predicate.

If the required minimum is not met, or the independence class is UNKNOWN where independence is required, the Verifier MUST NOT return VERIFIED. It MUST return INDETERMINATE or an explicitly defined insufficient-evidence result.

E1/E2/E3 and S0/S1/S2/S3 are orthogonal dimensions. The protocol MUST NOT define an implicit conversion such as E2 equals S2.

### 17.5 Evidence Source Record Fields

An Evidence Source Record SHOULD include:

- source_record_version and stable source_record_id;
- source_id and operator_id, where known;
- endpoint_id or node identity;
- source_type;
- acquisition_method;
- observation_time and time basis;
- request/query commitment;
- raw_response content hash and byte length, where retained;
- evidence_item_id;
- evidence_assurance_level;
- source_independence_level;
- independence_basis, dependency_ids, dependency_review_complete, and known_shared_dependencies;
- errors, omissions, and transformations;
- verifier assessment and policy identifier.

A source record describes provenance. It does not establish that the provider's response is factually correct.

### 17.6 Conflicts and Missing Provenance

If sources conflict, the Verifier MUST preserve the conflicting observations and MUST NOT select a preferred response merely because it came from an official or familiar provider.

If provenance or independence is missing, the Verifier MUST disclose that limitation. Lack of evidence is not proof of malicious behavior, but it cannot satisfy a policy threshold that requires established independence.

### 17.7 No Permanent Source Trust

Source independence is an assessment for a particular observation and policy context. Operators may change ownership, infrastructure, upstream providers, or operating practices. Historical source records MUST be retained and MUST NOT be treated as proof that the source remains independent in later observations.

---

## 18. Normative Reconciliation Addendum — Operational Source-Independence Assessment

**Status:** Draft normative clarification. This addendum makes the S0/S1/S2/S3/UNKNOWN model operational for a single evidence item and verification-policy context.

### 18.1 Assessment Unit and Required Inputs

Source independence MUST be assessed for the set of source observations used to support the same material evidence item, under one identified verification policy. A verifier MUST NOT combine source observations from different evidence items or materially different chain-state contexts into one independence assessment.

Each source record MUST use the Evidence Source Record structure in `schemas/evidence-source-record.schema.json`. The record MUST identify a stable `source_id`; where known, it MUST identify a verified `operator_id`, endpoint, backend group, and upstream dependency identifiers. The `dependency_review_complete` flag MUST be true only when the verifier has reviewed the relevant upstream dependency inventory for that source; missing or incomplete review prevents S3. Operator identity MUST be based on attributable operational evidence, not merely a different brand, hostname, or API product name.

The verifier SHOULD record `direct_node_operation`, `infrastructure_owner_id`, `independent_infrastructure`, and `independence_evidence_ref` only when supported by documented evidence. A self-assertion without attributable supporting material MUST NOT establish S3.

### 18.2 Pairwise Classification Rules

For each pair of source records used for the same evidence item, the verifier MUST apply the following rules in order:

1. **S0:** The records identify the same source, same backend group, or a known shared upstream data dependency. They MUST be treated as one corroboration source.
2. **S1:** The source identifiers differ, no S0 condition is established, and both records resolve to the same verified operator. Different endpoints or products under one operator MUST NOT be counted as independent operators.
3. **S2:** The records resolve to distinct verified operators, and both operators are established to operate the relevant node/data acquisition path directly, but independent infrastructure ownership or validation paths are not fully documented. Shared dependencies that are unknown MUST remain disclosed as unknown.
4. **S3:** The records resolve to distinct verified operators; both directly operate the relevant node/data acquisition path; distinct infrastructure owners are identified; each operator has attributable evidence of independent infrastructure or validation operation; each source record marks dependency review complete with supporting evidence; and no material shared upstream dependency is known for the observation.
5. **UNKNOWN:** Required source or operator identity is missing, operator identity is unverified, direct operation cannot be established where required, or available provenance is insufficient to apply the preceding rules.

A known shared upstream data dependency takes precedence over provider-brand diversity and MUST result in S0 for that pair. A common cloud vendor alone does not automatically prove a shared data pipeline, but it MUST be disclosed as a shared infrastructure/failure-domain factor and prevents S3 unless the verifier can establish independent validation paths and the applicable policy explicitly permits that configuration.

### 18.3 Aggregate Classification

The aggregate independence level for a source set MUST be the weakest pairwise classification among all source pairs used for the same evidence item. If any required pair is UNKNOWN, the aggregate MUST be UNKNOWN. A single identifiable source has aggregate level S0. An empty source set has aggregate level UNKNOWN.

The verifier MUST record the pairwise classifications and their bases. It MUST NOT average independence levels, count endpoints as operators, or infer independence from matching responses.

### 18.4 Policy Thresholds and Operator Count

Each Verification Policy MUST explicitly declare both:

- `minimum_source_independence_level`: one of S0, S1, S2, or S3.
- `minimum_distinct_verified_operator_count`: a positive integer.

A policy requiring S2 or S3 SHOULD require at least two distinct verified operators. If the configured operator-count threshold is not met, the evidence MUST NOT satisfy the policy even if a source-level label was previously assigned. If the aggregate level is UNKNOWN, or is below the policy threshold, the verifier MUST return INDETERMINATE for any VERIFIED predicate that depends on that evidence.

The E1/E2/E3 evidence-assurance threshold MUST be evaluated separately. Passing the source-independence threshold MUST NOT upgrade E1 to E2/E3; passing an evidence-assurance threshold MUST NOT upgrade S0/S1/UNKNOWN to S2/S3.

### 18.5 Required Assessment Output

For each assessment, the verifier MUST preserve:

- Evidence item identifier and verification-policy identifier.
- All source-record identifiers used.
- Aggregate source-independence level.
- Pairwise source identifiers, pairwise level, and classification basis.
- Distinct verified operator count.
- Required independence and operator-count thresholds.
- Whether the thresholds were satisfied.
- Assessment time and verifier implementation/version.
- Known shared dependencies, unknown dependency areas, and limitations.

The aggregate level MUST be copied consistently into the corresponding source records and Verification Report, or the records MUST explicitly identify the assessment object that contains it. A missing assessment MUST NOT be represented as S0 or as successful independence.

### 18.6 No Truth or Consensus Guarantee

S2 and S3 are operational provenance assessments, not cryptographic proof that sources are honest or correct. Even S3 sources may share software defects, consensus vulnerabilities, compromised upstream networks, or correlated incentives. A verifier MUST continue to validate the underlying transaction, event, block, execution, and finality evidence under the applicable Chain and Finality Profiles.

## 19. Reference RPC Evidence Acquisition Adapters

The repository includes reference/rpc_clients.py with bounded EVM JSON-RPC and TRON HTTP acquisition adapters. The EVM adapter exposes chain ID, transaction receipt, block-by-hash/number, code, eth_call, and log queries. The TRON adapter distinguishes ordinary transaction-info queries from solidified transaction-info queries and exposes ordinary/solidified current-block endpoints.

The transport requires HTTPS by default, rejects redirects and URL credentials, applies request/response byte limits and timeouts, uses strict UTF-8 JSON parsing with duplicate-key rejection, float/BOM rejection, and exact arbitrary-precision integer preservation, and preserves the raw response bytes, request/response SHA-256 commitments, source identifier, observation time, endpoint origin, and parsed result. HTTP is permitted only for explicit localhost test configurations. No automatic retry or provider failover is performed; every endpoint observation remains separately attributable.

Every observation produced by these adapters MUST conform to schemas/rpc-observation.schema.json and is labelled E1 (RPC observation). The adapters do not establish provider/operator identity, source independence, cryptographic proof, block inclusion, canonicality, or finality. Operators MUST supply attributable Source Records and a policy-defined independent source set. A successful RPC response MUST NOT by itself produce VERIFIED.
