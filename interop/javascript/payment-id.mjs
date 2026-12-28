import { createHash } from "node:crypto";

const DOMAIN = Buffer.from("CLOUDCHAINPAY-PAYMENT-ID-V1", "ascii");

function encode(tag, value) {
  if (!Number.isInteger(tag) || tag < 1 || tag > 255) {
    throw new TypeError("tag must be an unsigned byte");
  }
  if (!Buffer.isBuffer(value)) throw new TypeError("field value must be bytes");
  const length = Buffer.alloc(4);
  length.writeUInt32BE(value.length);
  return Buffer.concat([Buffer.from([tag]), length, value]);
}

export function derivePaymentId(merchantId, orderReference, orderNonceHex) {
  if (typeof merchantId !== "string" || !/^dns:[a-z0-9.-]+$/.test(merchantId)) {
    throw new TypeError("Merchant ID must be canonical lowercase dns: form");
  }
  if (typeof orderReference !== "string" || orderReference.length === 0 ||
      orderReference.normalize("NFC") !== orderReference) {
    throw new TypeError("order_reference must be non-empty and already NFC");
  }
  if (Buffer.byteLength(orderReference, "utf8") > 256) {
    throw new TypeError("order_reference exceeds 256 UTF-8 bytes");
  }
  if (typeof orderNonceHex !== "string" || !/^[0-9a-f]{32}$/.test(orderNonceHex)) {
    throw new TypeError("order_nonce must be 16 raw bytes as lowercase hex");
  }
  const message = Buffer.concat([
    encode(0x01, DOMAIN),
    encode(0x02, Buffer.from(merchantId, "utf8")),
    encode(0x03, Buffer.from(orderReference, "utf8")),
    encode(0x04, Buffer.from(orderNonceHex, "hex")),
  ]);
  const digest = createHash("sha256").update(message).digest("hex");
  return { paymentId: "ccp1_" + digest, preimage: message };
}
