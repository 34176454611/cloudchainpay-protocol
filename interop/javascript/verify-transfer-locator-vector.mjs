import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { deriveTransferLocator } from "./transfer-locator.mjs";

const vector = JSON.parse(readFileSync(
  new URL("../../tests/vectors/transfer-locator-v0.1.json", import.meta.url),
  "utf8",
));
const result = deriveTransferLocator(
  vector.chain_ref,
  vector.locator_type,
  vector.transaction_id_hex,
  vector.event_index,
);
assert.equal(result.preimage.toString("hex"), vector.preimage_hex);
assert.equal(result.hash, vector.transfer_locator_hash);
assert.throws(() => deriveTransferLocator(
  vector.chain_ref, vector.locator_type, vector.transaction_id_hex, -1
));
console.log("JavaScript CP-TL-1 Transfer Locator vector: PASS");
