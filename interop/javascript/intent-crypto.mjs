import { createHash, createPublicKey, verify } from "node:crypto";

const HASH_DOMAIN = Buffer.from("CCP-INTENT-HASH-V1\0", "ascii");
const SIGN_DOMAIN = Buffer.from("CCP-INTENT-SIGN-V1\0", "ascii");
const KEY_ID_PATTERN = /^[A-Za-z0-9._:-]{1,128}$/;

function assertUnicodeScalarString(value) {
  for (let i = 0; i < value.length; i += 1) {
    const unit = value.charCodeAt(i);
    if (unit >= 0xD800 && unit <= 0xDBFF) {
      const next = value.charCodeAt(i + 1);
      if (!(next >= 0xDC00 && next <= 0xDFFF)) {
        throw new TypeError("unpaired high surrogate");
      }
      i += 1;
    } else if (unit >= 0xDC00 && unit <= 0xDFFF) {
      throw new TypeError("unpaired low surrogate");
    }
  }
}

function canonicalizeValue(value) {
  if (value === null) return "null";
  if (typeof value === "boolean") return value ? "true" : "false";
  if (typeof value === "string") {
    assertUnicodeScalarString(value);
    return JSON.stringify(value);
  }
  if (typeof value === "number") {
    if (!Number.isSafeInteger(value)) {
      throw new TypeError("only I-JSON safe integers are supported");
    }
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) {
    return "[" + value.map(canonicalizeValue).join(",") + "]";
  }
  if (typeof value === "object") {
    const keys = Object.keys(value).sort();
    return "{" + keys.map((key) => {
      assertUnicodeScalarString(key);
      return JSON.stringify(key) + ":" + canonicalizeValue(value[key]);
    }).join(",") + "}";
  }
  throw new TypeError("unsupported JSON value");
}

export function canonicalizeJcs(value) {
  return Buffer.from(canonicalizeValue(value), "utf8");
}

export function canonicalizeIntent(intent) {
  return canonicalizeJcs(intent);
}

export function computeIntentHash(intent) {
  return createHash("sha256")
    .update(HASH_DOMAIN)
    .update(canonicalizeIntent(intent))
    .digest();
}

export function signatureMessage(intentHash, keyId) {
  if (typeof intentHash === "string" && !/^[0-9a-f]{64}$/.test(intentHash)) {
    throw new TypeError("Intent Hash hex must be 64 lowercase hexadecimal characters");
  }
  const digest = Buffer.isBuffer(intentHash) ? intentHash : Buffer.from(intentHash, "hex");
  if (digest.length !== 32) throw new TypeError("Intent Hash must be 32 bytes");
  if (typeof keyId !== "string" || !KEY_ID_PATTERN.test(keyId)) {
    throw new TypeError("invalid key_id");
  }
  const key = Buffer.from(keyId, "ascii");
  const length = Buffer.alloc(2);
  length.writeUInt16BE(key.length);
  return Buffer.concat([SIGN_DOMAIN, digest, length, key]);
}

export function verifyIntentSignature(intent, envelope, publicKeyRaw) {
  const digest = computeIntentHash(intent);
  if (envelope.intent_hash !== digest.toString("hex")) return false;
  if (envelope.signature_algorithm !== "Ed25519" || envelope.signature_version !== "0.1") {
    return false;
  }
  const signature = Buffer.from(envelope.signature, "base64");
  if (signature.length !== 64 || signature.toString("base64") !== envelope.signature) {
    return false;
  }
  if (!Buffer.isBuffer(publicKeyRaw) || publicKeyRaw.length !== 32) {
    throw new TypeError("Ed25519 public key must be 32 raw bytes");
  }
  const spkiPrefix = Buffer.from("302a300506032b6570032100", "hex");
  const publicKey = createPublicKey({
    key: Buffer.concat([spkiPrefix, publicKeyRaw]),
    format: "der",
    type: "spki",
  });
  return verify(null, signatureMessage(digest, envelope.key_id), publicKey, signature);
}
