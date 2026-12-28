// Dependency-free CP-REG-1 Ethereum Keccak-256 and ABI commitment helper.
const MASK64 = (1n << 64n) - 1n;
const RATE = 136;
const ROUND_CONSTANTS = [
  0x0000000000000001n,0x0000000000008082n,0x800000000000808an,0x8000000080008000n,
  0x000000000000808bn,0x0000000080000001n,0x8000000080008081n,0x8000000000008009n,
  0x000000000000008an,0x0000000000000088n,0x0000000080008009n,0x000000008000000an,
  0x000000008000808bn,0x800000000000008bn,0x8000000000008089n,0x8000000000008003n,
  0x8000000000008002n,0x8000000000000080n,0x000000000000800an,0x800000008000000an,
  0x8000000080008081n,0x8000000000008080n,0x0000000080000001n,0x8000000080008008n
];
const ROTATIONS = [
  [0,36,3,41,18],[1,44,10,45,2],[62,6,43,15,61],
  [28,55,25,21,56],[27,20,39,8,14]
];
const utf8 = value => new TextEncoder().encode(value);
const hex = bytes => Array.from(bytes, b => b.toString(16).padStart(2,"0")).join("");
const fromHex = value => {
  if (typeof value !== "string" || !/^[0-9a-f]{64}$/.test(value)) throw new TypeError("expected 32-byte lowercase hex");
  return Uint8Array.from(value.match(/../g), pair => parseInt(pair,16));
};
const concat = (...arrays) => {
  const out = new Uint8Array(arrays.reduce((n,a)=>n+a.length,0));
  let offset=0;
  for(const array of arrays){out.set(array,offset);offset+=array.length;}
  return out;
};
const rotl = (v,n) => n===0 ? v : ((v << BigInt(n)) | (v >> BigInt(64-n))) & MASK64;

function keccakF1600(state) {
  for (const rc of ROUND_CONSTANTS) {
    const c = Array(5);
    for(let x=0;x<5;x++) c[x]=state[x]^state[x+5]^state[x+10]^state[x+15]^state[x+20];
    const d=Array(5);
    for(let x=0;x<5;x++) d[x]=c[(x+4)%5]^rotl(c[(x+1)%5],1);
    for(let y=0;y<5;y++) for(let x=0;x<5;x++) state[x+5*y]^=d[x];
    const b=Array(25).fill(0n);
    for(let y=0;y<5;y++) for(let x=0;x<5;x++)
      b[y+5*((2*x+3*y)%5)]=rotl(state[x+5*y],ROTATIONS[x][y]);
    for(let y=0;y<5;y++) for(let x=0;x<5;x++)
      state[x+5*y]=(b[x+5*y]^((~b[(x+1)%5+5*y])&b[(x+2)%5+5*y]))&MASK64;
    state[0]^=rc;
  }
}

export function keccak256(input) {
  if (!(input instanceof Uint8Array)) throw new TypeError("Keccak input must be Uint8Array");
  const padded=Array.from(input);
  padded.push(0x01);
  while(padded.length%RATE!==RATE-1) padded.push(0);
  padded.push(0x80);
  const state=Array(25).fill(0n);
  for(let offset=0;offset<padded.length;offset+=RATE){
    for(let lane=0;lane<RATE/8;lane++){
      let word=0n;
      for(let i=0;i<8;i++) word|=BigInt(padded[offset+lane*8+i])<<BigInt(8*i);
      state[lane]^=word;
    }
    keccakF1600(state);
  }
  const out=new Uint8Array(32);
  for(let i=0;i<32;i++) out[i]=Number((state[Math.floor(i/8)]>>BigInt((i%8)*8))&0xffn);
  return out;
}

function canonicalJcs(value) {
  if (value === null) return "null";
  if (typeof value === "string" || typeof value === "boolean") return JSON.stringify(value);
  if (typeof value === "number") {
    if (!Number.isSafeInteger(value)) throw new TypeError("CP-REG-1 profile references permit only safe integer numbers");
    return JSON.stringify(Object.is(value,-0)?0:value);
  }
  if (Array.isArray(value)) return "["+value.map(canonicalJcs).join(",")+"]";
  if (typeof value === "object" && Object.getPrototypeOf(value)===Object.prototype) {
    const keys=Object.keys(value).sort();
    return "{"+keys.map(key=>JSON.stringify(key)+":"+canonicalJcs(value[key])).join(",")+"}";
  }
  throw new TypeError("value is outside the restricted JCS data model");
}
const jcsHash = value => keccak256(utf8(canonicalJcs(value)));
const ascii = (value,field) => {
  if(typeof value!=="string" || value.length===0 || /[^\x00-\x7f]/.test(value))
    throw new TypeError(field+" must be a non-empty ASCII string");
  return utf8(value);
};
const word = bytes => {
  if(!(bytes instanceof Uint8Array) || bytes.length!==32) throw new TypeError("ABI bytes32 word must be 32 bytes");
  return bytes;
};
const wordUint = n => {
  const out=new Uint8Array(32);
  let value=BigInt(n);
  for(let i=31;i>=0;i--){out[i]=Number(value&0xffn);value>>=8n;}
  return out;
};

const OPTION_DOMAIN=keccak256(utf8("CLOUDCHAINPAY-REGISTRY-OPTION-V1"));
const OPTIONS_DOMAIN=keccak256(utf8("CLOUDCHAINPAY-REGISTRY-OPTIONS-V1"));

export function optionCommitmentPreimage(option) {
  if(!option || typeof option!=="object" || Array.isArray(option)) throw new TypeError("option must be an object");
  const required=["option_id","chain_ref","chain_profile_ref","asset_ref","recipient_commitment","binding_profile","finality_profile"];
  for(const key of required) if(!(key in option)) throw new TypeError("missing CP-REG-1 field: "+key);
  if(typeof option.option_id!=="string" || option.option_id.length===0) throw new TypeError("option_id must be non-empty");
  const recipient=fromHex(option.recipient_commitment);
  return concat(
    word(OPTION_DOMAIN),
    word(keccak256(utf8(option.option_id))),
    word(keccak256(ascii(option.chain_ref,"chain_ref"))),
    word(jcsHash(option.chain_profile_ref)),
    word(jcsHash(option.asset_ref)),
    word(recipient),
    word(keccak256(ascii(option.binding_profile,"binding_profile"))),
    word(keccak256(ascii(option.finality_profile,"finality_profile")))
  );
}
export function deriveOptionCommitment(option) {
  return keccak256(optionCommitmentPreimage(option));
}
export function optionsCommitmentPreimage(options) {
  if(!Array.isArray(options)||options.length<1||options.length>16) throw new TypeError("payment_options must contain 1 through 16 options");
  const ids=options.map(item=>item?.option_id);
  if(ids.some(id=>typeof id!=="string"||id.length===0)||new Set(ids).size!==ids.length)
    throw new TypeError("payment option identifiers must be non-empty and unique");
  const hashes=options.map(deriveOptionCommitment);
  return concat(word(OPTIONS_DOMAIN),wordUint(64),wordUint(hashes.length),...hashes);
}
export function deriveOptionsCommitment(options) {
  return keccak256(optionsCommitmentPreimage(options));
}

const NAMESPACE_DOMAIN = utf8("CLOUDCHAINPAY-REGISTRY-NAMESPACE-V1");
export function registryNamespacePreimage({
  chainId,
  registryAddress,
  schemaVersion = 1,
  protocolVersion = "0.1"
}) {
  let chain;
  try { chain = BigInt(chainId); } catch { throw new TypeError("chainId must be a positive uint256"); }
  if (chain < 1n || chain >= (1n << 256n)) throw new TypeError("chainId must be a positive uint256");
  if (typeof registryAddress !== "string" || !/^0x[0-9a-f]{40}$/.test(registryAddress))
    throw new TypeError("registryAddress must be canonical lowercase 20-byte hex");
  if (!Number.isInteger(schemaVersion) || schemaVersion < 1 || schemaVersion > 0xffffffff)
    throw new TypeError("schemaVersion must be a positive uint32");
  const versionBytes = ascii(protocolVersion, "protocolVersion");
  const addressBytes = Uint8Array.from(registryAddress.slice(2).match(/../g), pair => parseInt(pair, 16));
  return concat(
    word(keccak256(NAMESPACE_DOMAIN)),
    wordUint(chain),
    word(concat(new Uint8Array(12), addressBytes)),
    wordUint(schemaVersion),
    word(keccak256(versionBytes))
  );
}
export function deriveRegistryNamespaceId(args) {
  return keccak256(registryNamespacePreimage(args));
}
export const toHex = hex;
