import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { deriveRecipientCommitment } from "./recipient-commitment.mjs";

const vector = JSON.parse(readFileSync(
  new URL("../../tests/vectors/recipient-commitment-v0.1.json", import.meta.url),
  "utf8",
));
const result = deriveRecipientCommitment(vector.chain_ref, vector.canonical_recipient);
assert.equal(result.preimage.toString("hex"), vector.preimage_hex);
assert.equal(result.hash, vector.recipient_commitment);
assert.notEqual(
  deriveRecipientCommitment("eip155:56", vector.canonical_recipient).hash,
  vector.recipient_commitment,
);
console.log("JavaScript CP-RC-1 recipient commitment vector: PASS");
