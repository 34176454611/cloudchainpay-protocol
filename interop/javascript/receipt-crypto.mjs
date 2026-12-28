import { createHash, createPublicKey, verify } from "node:crypto";
import { canonicalizeJcs } from "./intent-crypto.mjs";

const CONTENT_DOMAIN = Buffer.from("CCP-RECEIPT-CONTENT-HASH-V1\0", "ascii");
const SIGN_DOMAIN = Buffer.from("CCP-RECEIPT-ISSUER-SIGN-V1\0", "ascii");
const IDENTIFIER = /^[A-Za-z0-9._:-]{1,128}$/;

export function computeReceiptContentHash(receipt) {
  if (!receipt || typeof receipt !== "object" || Array.isArray(receipt)) {
    throw new TypeError("Receipt must be an object");
  }
  const content = {};
  for (const [key, value] of Object.entries(receipt)) {
    if (key !== "content_hash" && key !== "issuer_signature") {
      content[key] = value;
    }
  }
  return createHash("sha256")
    .update(CONTENT_DOMAIN)
    .update(canonicalizeJcs(content))
    .digest();
}

export function receiptIssuerSignatureMessage(contentHash, issuerId, keyId) {
  const digest = Buffer.isBuffer(contentHash) ? contentHash : Buffer.from(contentHash, "hex");
  if (typeof contentHash === "string" && !/^[0-9a-f]{64}$/.test(contentHash)) {
    throw new TypeError("content hash must be lowercase 32-byte hex");
  }
  if (digest.length !== 32) throw new TypeError("content hash must be 32 bytes");
  if (!IDENTIFIER.test(issuerId) || !IDENTIFIER.test(keyId)) {
    throw new TypeError("invalid issuer_id or key_id");
  }
  const issuer = Buffer.from(issuerId, "ascii");
  const key = Buffer.from(keyId, "ascii");
  const issuerLength = Buffer.alloc(2);
  issuerLength.writeUInt16BE(issuer.length);
  const keyLength = Buffer.alloc(2);
  keyLength.writeUInt16BE(key.length);
  return Buffer.concat([
    SIGN_DOMAIN, digest, issuerLength, issuer, keyLength, key,
  ]);
}

export function verifyReceiptIssuerSignature(receipt, publicKeyRaw) {
  const envelope = receipt.issuer_signature;
  const digest = computeReceiptContentHash(receipt);
  if (receipt.content_hash?.algorithm !== "SHA-256" ||
      receipt.content_hash?.value !== digest.toString("hex")) {
    return false;
  }
  if (!envelope || envelope.algorithm !== "Ed25519") return false;
  const signature = Buffer.from(envelope.signature, "base64");
  if (signature.length !== 64 || signature.toString("base64") !== envelope.signature) {
    return false;
  }
  if (!Buffer.isBuffer(publicKeyRaw) || publicKeyRaw.length !== 32) {
    throw new TypeError("Ed25519 public key must be 32 raw bytes");
  }
  const prefix = Buffer.from("302a300506032b6570032100", "hex");
  const key = createPublicKey({
    key: Buffer.concat([prefix, publicKeyRaw]),
    format: "der",
    type: "spki",
  });
  return verify(
    null,
    receiptIssuerSignatureMessage(digest, envelope.issuer_id, envelope.key_id),
    key,
    signature,
  );
}
