package interop

import (
	"bytes"
	"crypto/ed25519"
	"crypto/sha256"
	"encoding/base64"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"testing"

	"github.com/deszhou/jcs"
)

func readVector(t *testing.T, path string, target any) {
	t.Helper()
	raw, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("read vector %s: %v", path, err)
	}
	if err := json.Unmarshal(raw, target); err != nil {
		t.Fatalf("parse vector %s: %v", path, err)
	}
}

func decodeHex(t *testing.T, value string) []byte {
	t.Helper()
	decoded, err := hex.DecodeString(value)
	if err != nil {
		t.Fatalf("decode hex: %v", err)
	}
	return decoded
}

func encodeField(tag byte, value []byte) []byte {
	out := make([]byte, 5+len(value))
	out[0] = tag
	binary.BigEndian.PutUint32(out[1:5], uint32(len(value)))
	copy(out[5:], value)
	return out
}

func sha256Hex(value []byte) string {
	sum := sha256.Sum256(value)
	return hex.EncodeToString(sum[:])
}

func jcsBytes(t *testing.T, raw []byte) []byte {
	t.Helper()
	canonical, err := jcs.Transform(raw)
	if err != nil {
		t.Fatalf("JCS transform: %v", err)
	}
	return canonical
}

func signatureMessage(domain string, digest []byte, firstID, secondID string) []byte {
	out := append([]byte(domain), 0)
	out = append(out, digest...)
	var length [2]byte
	binary.BigEndian.PutUint16(length[:], uint16(len(firstID)))
	out = append(out, length[:]...)
	out = append(out, []byte(firstID)...)
	binary.BigEndian.PutUint16(length[:], uint16(len(secondID)))
	out = append(out, length[:]...)
	out = append(out, []byte(secondID)...)
	return out
}

func TestPaymentIDCPENC1(t *testing.T) {
	var v struct {
		Domain string `json:"protocol_domain_ascii"`
		MerchantID string `json:"merchant_id_utf8"`
		OrderReference string `json:"order_reference_unicode"`
		OrderNonce string `json:"order_nonce_hex"`
		Preimage string `json:"encoded_preimage_hex"`
		PaymentID string `json:"payment_id"`
	}
	readVector(t, "../../tests/vectors/payment-id-cp-enc-1.json", &v)
	nonce := decodeHex(t, v.OrderNonce)
	preimage := bytes.Join([][]byte{
		encodeField(1, []byte(v.Domain)),
		encodeField(2, []byte(v.MerchantID)),
		encodeField(3, []byte(v.OrderReference)),
		encodeField(4, nonce),
	}, nil)
	if hex.EncodeToString(preimage) != v.Preimage {
		t.Fatal("CP-ENC-1 preimage mismatch")
	}
	if "ccp1_"+sha256Hex(preimage) != v.PaymentID {
		t.Fatal("CP-ENC-1 Payment ID mismatch")
	}
}

func TestMerchantIDCPMID1(t *testing.T) {
	var v struct {
		MerchantID string `json:"merchant_id"`
		Preimage string `json:"preimage_hex"`
		Hash string `json:"merchant_id_hash"`
	}
	readVector(t, "../../tests/vectors/merchant-id-cp-mid-1.json", &v)
	preimage := append(
		encodeField(1, []byte("CLOUDCHAINPAY-MERCHANT-ID-V1")),
		encodeField(2, []byte(v.MerchantID))...,
	)
	if hex.EncodeToString(preimage) != v.Preimage || sha256Hex(preimage) != v.Hash {
		t.Fatal("CP-MID-1 vector mismatch")
	}
}

func TestRecipientCommitmentCPRC1(t *testing.T) {
	var v struct {
		ChainRef string `json:"chain_ref"`
		Recipient string `json:"canonical_recipient"`
		Preimage string `json:"preimage_hex"`
		Commitment string `json:"recipient_commitment"`
	}
	readVector(t, "../../tests/vectors/recipient-commitment-v0.1.json", &v)
	preimage := bytes.Join([][]byte{
		encodeField(1, []byte("CLOUDCHAINPAY-RECIPIENT-COMMITMENT-V1")),
		encodeField(2, []byte(v.ChainRef)),
		encodeField(3, []byte(v.Recipient)),
	}, nil)
	if hex.EncodeToString(preimage) != v.Preimage || sha256Hex(preimage) != v.Commitment {
		t.Fatal("CP-RC-1 vector mismatch")
	}
}

func TestOrderReferenceCPOR1(t *testing.T) {
	var v struct {
		OrderReference string `json:"order_reference"`
		Preimage string `json:"preimage_hex"`
		Commitment string `json:"order_reference_commitment"`
	}
	readVector(t, "../../tests/vectors/order-reference-commitment-v0.1.json", &v)
	preimage := append(
		encodeField(1, []byte("CLOUDCHAINPAY-ORDER-REFERENCE-V1")),
		encodeField(2, []byte(v.OrderReference))...,
	)
	if hex.EncodeToString(preimage) != v.Preimage || sha256Hex(preimage) != v.Commitment {
		t.Fatal("CP-OR-1 vector mismatch")
	}
}

func TestPaymentIntentJCSHashAndEd25519(t *testing.T) {
	var v struct {
		Intent json.RawMessage `json:"intent"`
		Canonical string `json:"canonical_intent_utf8"`
		IntentHash string `json:"intent_hash"`
		KeyID string `json:"signature_key_id"`
		SignatureInput string `json:"signature_input_hex"`
		Seed string `json:"test_only_private_seed_hex"`
		PublicKey string `json:"public_key_hex"`
		Signature string `json:"signature_base64"`
	}
	readVector(t, "../../tests/vectors/payment-intent-crypto-v0.1.json", &v)
	canonical := jcsBytes(t, v.Intent)
	if string(canonical) != v.Canonical {
		t.Fatal("Payment Intent JCS mismatch")
	}
	digest := sha256.Sum256(append([]byte("CCP-INTENT-HASH-V1\x00"), canonical...))
	if hex.EncodeToString(digest[:]) != v.IntentHash {
		t.Fatal("Payment Intent Hash mismatch")
	}
	message := signatureMessage("CCP-INTENT-SIGN-V1", digest[:], v.KeyID, "")
	if hex.EncodeToString(message) != v.SignatureInput {
		t.Fatal("Payment Intent signature message mismatch")
	}
	seed := decodeHex(t, v.Seed)
	privateKey := ed25519.NewKeyFromSeed(seed)
	publicKey := privateKey.Public().(ed25519.PublicKey)
	if hex.EncodeToString(publicKey) != v.PublicKey {
		t.Fatal("Payment Intent Ed25519 public key mismatch")
	}
	signature, err := base64.StdEncoding.DecodeString(v.Signature)
	if err != nil {
		t.Fatal(err)
	}
	if !ed25519.Verify(publicKey, message, signature) {
		t.Fatal("Payment Intent Ed25519 signature mismatch")
	}
}

func TestReceiptContentHashAndIssuerSignature(t *testing.T) {
	var v struct {
		Receipt map[string]json.RawMessage `json:"receipt"`
		Canonical string `json:"canonical_receipt_content_utf8"`
		ContentHash string `json:"content_hash"`
		IssuerID string `json:"issuer_id"`
		KeyID string `json:"key_id"`
		SignatureInput string `json:"signature_input_hex"`
		Seed string `json:"test_only_private_seed_hex"`
		PublicKey string `json:"public_key_hex"`
		Signature string `json:"signature_base64"`
	}
	readVector(t, "../../tests/vectors/receipt-crypto-v0.1.json", &v)
	delete(v.Receipt, "content_hash")
	delete(v.Receipt, "issuer_signature")
	raw, err := json.Marshal(v.Receipt)
	if err != nil {
		t.Fatal(err)
	}
	canonical := jcsBytes(t, raw)
	if string(canonical) != v.Canonical {
		t.Fatal("Receipt JCS mismatch")
	}
	digest := sha256.Sum256(append([]byte("CCP-RECEIPT-CONTENT-HASH-V1\x00"), canonical...))
	if hex.EncodeToString(digest[:]) != v.ContentHash {
		t.Fatal("Receipt Content Hash mismatch")
	}
	message := signatureMessage("CCP-RECEIPT-ISSUER-SIGN-V1", digest[:], v.IssuerID, v.KeyID)
	if hex.EncodeToString(message) != v.SignatureInput {
		t.Fatal("Receipt issuer signature message mismatch")
	}
	seed := decodeHex(t, v.Seed)
	privateKey := ed25519.NewKeyFromSeed(seed)
	publicKey := privateKey.Public().(ed25519.PublicKey)
	if hex.EncodeToString(publicKey) != v.PublicKey {
		t.Fatal("Receipt issuer Ed25519 public key mismatch")
	}
	signature, err := base64.StdEncoding.DecodeString(v.Signature)
	if err != nil {
		t.Fatal(err)
	}
	if !ed25519.Verify(publicKey, message, signature) {
		t.Fatal("Receipt issuer Ed25519 signature mismatch")
	}
}

func ExampleInterop() {
	fmt.Println("CloudChainPay cross-language vectors")
	// Output: CloudChainPay cross-language vectors
}
