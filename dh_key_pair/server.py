#!/usr/bin/env python3
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization

from pathlib import Path

pub_path = Path(__file__).with_name("server_public_key.pem")
priv_path = Path(__file__).with_name("server_private_key.pem")

if __name__ == "__main__":
    priv = x25519.X25519PrivateKey.generate()
    pub = priv.public_key()

    with open(priv_path, "wb") as f:
        f.write(priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))

    with open(pub_path, "wb") as f:
        f.write(pub.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    print(f"Wrote {pub_path.name} and {priv_path.name}")
