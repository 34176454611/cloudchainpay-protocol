import { createHash } from "node:crypto";

const DOMAIN = Buffer.from("CLOUDCHAINPAY-ORDER-REFERENCE-V1", "ascii");

function encode(tag, value) {
  const length = Buffer.alloc(4);
  length.writeUInt32BE(value.length);
  return Buffer.concat([Buffer.from([tag]), length, value]);
}

export function deriveOrderReferenceCommitment(orderReference) {
  if (typeof orderReference !== "string" || !orderReference ||
      orderReference.normalize("NFC") !== orderReference) {
    throw new TypeError("order_reference must be non-empty and already NFC");
  }
  const value = Buffer.from(orderReference, "utf8");
  if (value.length > 256) {
    throw new TypeError("order_reference exceeds 256 UTF-8 bytes");
  }
  const preimage = Buffer.concat([
    encode(0x01, DOMAIN),
    encode(0x02, value),
  ]);
  return {
    preimage,
    hash: createHash("sha256").update(preimage).digest("hex"),
  };
}
