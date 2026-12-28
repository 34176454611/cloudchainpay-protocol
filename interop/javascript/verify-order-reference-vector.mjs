import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { deriveOrderReferenceCommitment } from "./order-reference.mjs";

const vector = JSON.parse(readFileSync(
  new URL("../../tests/vectors/order-reference-commitment-v0.1.json", import.meta.url),
  "utf8",
));
const result = deriveOrderReferenceCommitment(vector.order_reference);
assert.equal(result.preimage.toString("hex"), vector.preimage_hex);
assert.equal(result.hash, vector.order_reference_commitment);
assert.throws(() => deriveOrderReferenceCommitment("cafe\u0301"));
assert.throws(() => deriveOrderReferenceCommitment("x".repeat(257)));
console.log("JavaScript CP-OR-1 order reference vector: PASS");
