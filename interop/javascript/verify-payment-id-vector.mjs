import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { derivePaymentId } from "./payment-id.mjs";

const vector = JSON.parse(readFileSync(
  new URL("../../tests/vectors/payment-id-cp-enc-1.json", import.meta.url),
  "utf8",
));
const result = derivePaymentId(
  vector.merchant_id_utf8,
  vector.order_reference_unicode,
  vector.order_nonce_hex,
);
assert.equal(result.preimage.toString("hex"), vector.encoded_preimage_hex);
assert.equal(result.paymentId, vector.payment_id);
assert.throws(() => derivePaymentId(
  vector.merchant_id_utf8,
  "cafe\u0301",
  vector.order_nonce_hex,
));
console.log("JavaScript CP-ENC-1 Payment ID vector: PASS");
