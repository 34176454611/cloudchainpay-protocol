import { createHash } from "node:crypto";

const DOMAIN = Buffer.from("CLOUDCHAINPAY-TRANSFER-LOCATOR-V1", "ascii");

function encode(tag, value) {
  if (!Buffer.isBuffer(value)) throw new TypeError("field value must be bytes");
  const length = Buffer.alloc(4);
  length.writeUInt32BE(value.length);
  return Buffer.concat([Buffer.from([tag]), length, value]);
}

export function deriveTransferLocator(chainRef, locatorType, transactionIdHex, index) {
  if (typeof chainRef !== "string" || !/^[a-z0-9][a-z0-9:._-]{0,127}$/.test(chainRef)) {
    throw new TypeError("invalid canonical ChainRef");
  }
  if (!["account_event", "utxo_output"].includes(locatorType)) {
    throw new TypeError("unsupported Transfer Locator type");
  }
  if (typeof transactionIdHex !== "string" || !/^[0-9a-f]{64}$/.test(transactionIdHex)) {
    throw new TypeError("transaction ID must be 32 raw bytes as lowercase hex");
  }
  if (!Number.isInteger(index) || index < 0 || index > 0xffffffff) {
    throw new TypeError("locator index must be uint32");
  }
  const indexBytes = Buffer.alloc(4);
  indexBytes.writeUInt32BE(index);
  const indexTag = locatorType === "account_event" ? 0x05 : 0x06;
  const preimage = Buffer.concat([
    encode(0x01, DOMAIN),
    encode(0x02, Buffer.from(chainRef, "ascii")),
    encode(0x03, Buffer.from(locatorType, "ascii")),
    encode(0x04, Buffer.from(transactionIdHex, "hex")),
    encode(indexTag, indexBytes),
  ]);
  return {
    preimage,
    hash: createHash("sha256").update(preimage).digest("hex"),
  };
}
