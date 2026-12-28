"""Cryptographically secure Payment Intent nonce generation helpers."""
import secrets


NONCE_BYTES = 16


def generate_nonce(random_bytes=secrets.token_bytes):
    """Generate one independent 128-bit nonce as 32 lowercase hexadecimal characters."""
    raw = random_bytes(NONCE_BYTES)
    if not isinstance(raw, bytes) or len(raw) != NONCE_BYTES:
        raise ValueError("cryptographic random source must return exactly 16 bytes")
    return raw.hex()


def generate_payment_nonces(random_bytes=secrets.token_bytes):
    """Generate Order Nonce and Payment Nonce using two independent CSPRNG calls."""
    order_nonce = generate_nonce(random_bytes)
    payment_nonce = generate_nonce(random_bytes)
    return order_nonce, payment_nonce
