import { createHash } from "node:crypto";

const DOMAIN = Buffer.from("CLOUDCHAINPAY-MERCHANT-ID-V1", "ascii");
const MERCHANT_ID = /^dns:(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/;

function encode(tag, value) {
  const length = Buffer.alloc(4);
  length.writeUInt32BE(value.length);
  return Buffer.concat([Buffer.from([tag]), length, value]);
}

export function deriveMerchantIdHash(merchantId) {
  if (typeof merchantId !== "string" || !MERCHANT_ID.test(merchantId)) {
    throw new TypeError("Merchant ID must be a canonical lowercase ASCII dns: hostname");
  }
  const preimage = Buffer.concat([
    encode(0x01, DOMAIN),
    encode(0x02, Buffer.from(merchantId, "ascii")),
  ]);
  return {
    preimage,
    hash: createHash("sha256").update(preimage).digest("hex"),
  };
}
