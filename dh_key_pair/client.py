#!/usr/bin/env python3
import binascii
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

pub_path = Path(__file__).with_name("server_public_key.pem")

if __name__ == "__main__":
    if not pub_path.exists():
        raise SystemExit(f"Missing {pub_path} — run server.py first to create it.")

    with open(pub_path, "rb") as f:
        server_pub = serialization.load_pem_public_key(f.read())

    client_priv = x25519.X25519PrivateKey.generate()
    shared = client_priv.exchange(server_pub)

    # Derive a 32-byte key via HKDF-SHA256
    hkdf = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"lab-04")
    key = hkdf.derive(shared)

    print("Shared secret (HKDF-SHA256, 32 bytes hex):")
    print(binascii.hexlify(key).decode())
