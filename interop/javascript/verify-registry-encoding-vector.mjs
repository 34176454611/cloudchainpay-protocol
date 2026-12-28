import fs from "node:fs";
import {
  keccak256,
  optionCommitmentPreimage,
  deriveOptionCommitment,
  optionsCommitmentPreimage,
  deriveOptionsCommitment,
  deriveRegistryNamespaceId,
  registryNamespacePreimage,
  toHex
} from "./registry-encoding.mjs";

const vector=JSON.parse(fs.readFileSync(new URL("../../tests/vectors/registry-encoding-v0.1.json",import.meta.url),"utf8"));
const expected=vector.expected;
const option=vector.option;
if(toHex(keccak256(new Uint8Array()))!==vector.keccak256_empty) throw new Error("Keccak-256 empty vector mismatch");
if(toHex(optionCommitmentPreimage(option))!==expected.option_abi_preimage) throw new Error("CP-REG-1 option ABI preimage mismatch");
if(toHex(deriveOptionCommitment(option))!==expected.option_commitment_hash) throw new Error("CP-REG-1 option commitment mismatch");
if(toHex(optionsCommitmentPreimage([option]))!==expected.options_abi_preimage) throw new Error("CP-REG-1 options ABI preimage mismatch");
if(toHex(deriveOptionsCommitment([option]))!==expected.options_commitment) throw new Error("CP-REG-1 options commitment mismatch");
if(toHex(registryNamespacePreimage({ chainId: vector.namespace.chain_id, registryAddress: vector.namespace.registry_address, schemaVersion: vector.namespace.schema_version, protocolVersion: vector.namespace.protocol_version }))!==expected.namespace_abi_preimage) throw new Error("Registry Namespace ABI preimage mismatch");
if(toHex(deriveRegistryNamespaceId({ chainId: vector.namespace.chain_id, registryAddress: vector.namespace.registry_address, schemaVersion: vector.namespace.schema_version, protocolVersion: vector.namespace.protocol_version }))!==expected.registry_namespace_id) throw new Error("Registry Namespace ID mismatch");
const changed={...option,asset_ref:{...option.asset_ref,decimals:18}};
if(toHex(deriveOptionCommitment(changed))===expected.option_commitment_hash) throw new Error("AssetRef mutation was not committed");
console.log("CP-REG-1 JavaScript known-answer vector: OK");
