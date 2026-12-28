import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  computeReceiptContentHash,
  receiptIssuerSignatureMessage,
  verifyReceiptIssuerSignature,
} from "./receipt-crypto.mjs";

const vector = JSON.parse(readFileSync(
  new URL("../../tests/vectors/receipt-crypto-v0.1.json", import.meta.url),
  "utf8",
));
const receipt = vector.receipt;
const canonicalContent = { ...receipt };
delete canonicalContent.content_hash;
delete canonicalContent.issuer_signature;

import { canonicalizeJcs } from "./intent-crypto.mjs";
assert.equal(
  canonicalizeJcs(canonicalContent).toString("utf8"),
  vector.canonical_receipt_content_utf8,
);
const digest = computeReceiptContentHash(receipt);
assert.equal(digest.toString("hex"), vector.content_hash);
assert.equal(
  receiptIssuerSignatureMessage(digest, vector.issuer_id, vector.key_id).toString("hex"),
  vector.signature_input_hex,
);
assert.equal(
  verifyReceiptIssuerSignature(receipt, Buffer.from(vector.public_key_hex, "hex")),
  true,
);
console.log("JavaScript Receipt cryptographic vector: PASS");
