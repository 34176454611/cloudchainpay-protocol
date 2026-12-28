import { createHash } from "node:crypto";

const DOMAIN = Buffer.from("CLOUDCHAINPAY-RECIPIENT-COMMITMENT-V1", "ascii");

function encode(tag, value) {
  const length = Buffer.alloc(4);
  length.writeUInt32BE(value.length);
  return Buffer.concat([Buffer.from([tag]), length, value]);
}

export function deriveRecipientCommitment(chainRef, canonicalRecipient) {
  if (typeof chainRef !== "string" || !chainRef) {
    throw new TypeError("chain_ref must be non-empty");
  }
  if (typeof canonicalRecipient !== "string" || !canonicalRecipient) {
    throw new TypeError("canonical recipient must be non-empty");
  }
  const preimage = Buffer.concat([
    encode(0x01, DOMAIN),
    encode(0x02, Buffer.from(chainRef, "utf8")),
    encode(0x03, Buffer.from(canonicalRecipient, "utf8")),
  ]);
  return {
    preimage,
    hash: createHash("sha256").update(preimage).digest("hex"),
  };
}
