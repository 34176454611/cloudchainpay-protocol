import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { deriveMerchantIdHash } from "./merchant-id.mjs";

const vector = JSON.parse(readFileSync(
  new URL("../../tests/vectors/merchant-id-cp-mid-1.json", import.meta.url),
  "utf8",
));
const result = deriveMerchantIdHash(vector.merchant_id);
assert.equal(result.preimage.toString("hex"), vector.preimage_hex);
assert.equal(result.hash, vector.merchant_id_hash);
assert.throws(() => deriveMerchantIdHash("dns:Merchant.example"));
assert.throws(() => deriveMerchantIdHash("https://merchant.example"));
console.log("JavaScript CP-MID-1 Merchant ID vector: PASS");
