import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  canonicalizeIntent,
  computeIntentHash,
  signatureMessage,
  verifyIntentSignature,
} from "./intent-crypto.mjs";

const vector = JSON.parse(readFileSync(
  new URL("../../tests/vectors/payment-intent-crypto-v0.1.json", import.meta.url),
  "utf8",
));
const canonical = canonicalizeIntent(vector.intent);
assert.equal(canonical.toString("utf8"), vector.canonical_intent_utf8);

const digest = computeIntentHash(vector.intent);
assert.equal(digest.toString("hex"), vector.intent_hash);
assert.equal(
  signatureMessage(digest, vector.signature_key_id).toString("hex"),
  vector.signature_input_hex,
);

const envelope = {
  signature_version: "0.1",
  signature_algorithm: "Ed25519",
  key_id: vector.signature_key_id,
  intent_hash: vector.intent_hash,
  signature: vector.signature_base64,
};
assert.equal(
  verifyIntentSignature(vector.intent, envelope, Buffer.from(vector.public_key_hex, "hex")),
  true,
);

const changed = structuredClone(vector.intent);
changed.payment_options[0].asset_ref.profile_version = "0.1.1";
assert.notEqual(computeIntentHash(changed).toString("hex"), vector.intent_hash);

assert.throws(() => canonicalizeIntent({ value: Number.MAX_SAFE_INTEGER + 1 }));
assert.throws(() => canonicalizeIntent({ value: "\uD800" }));

console.log("JavaScript Payment Intent cryptographic vector: PASS");
