#!/usr/bin/env python3
import os
import socket
import struct
import threading
import sys
from typing import Dict, Tuple

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HOST = "127.0.0.1"
PORT = 9009
KEY_DIR = os.path.dirname(__file__)
PRIV_PATH = os.path.join(KEY_DIR, "server_private_key.pem")
PUB_PATH = os.path.join(KEY_DIR, "server_public_key.pem")

clients_lock = threading.Lock()
# Map: socket -> AES key (bytes)
client_keys: Dict[socket.socket, bytes] = {}

def gen_or_load_rsa():
    if os.path.exists(PRIV_PATH) and os.path.exists(PUB_PATH):
        with open(PRIV_PATH, "rb") as f:
            priv = serialization.load_pem_private_key(f.read(), password=None)
        with open(PUB_PATH, "rb") as f:
            pub = serialization.load_pem_public_key(f.read())
        return priv, pub

    priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pub = priv.public_key()
    with open(PRIV_PATH, "wb") as f:
        f.write(priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))
    with open(PUB_PATH, "wb") as f:
        f.write(pub.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))
    return priv, pub

def send_frame(conn: socket.socket, data: bytes):
    conn.sendall(struct.pack("!I", len(data)) + data)

def recv_exact(conn: socket.socket, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        chunk = conn.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("connection closed")
        buf += chunk
    return buf

def recv_frame(conn: socket.socket) -> bytes:
    hdr = recv_exact(conn, 4)
    (size,) = struct.unpack("!I", hdr)
    return recv_exact(conn, size)

def handle_client(conn: socket.socket, addr: Tuple[str, int], pub_pem: bytes):
    try:
        # 1) Send server public key (PEM) framed
        send_frame(conn, pub_pem)

        # 2) Receive RSA-OAEP encrypted AES key from client
        enc_key = recv_frame(conn)

        # 3) Decrypt AES key with server private key
        aes_key = priv_key.decrypt(
            enc_key,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                         algorithm=hashes.SHA256(),
                         label=None)
        )

        with clients_lock:
            client_keys[conn] = aes_key
        print(f"[+] {addr} handshake complete")

        # 4) Relay loop: receive encrypted frames from this client,
        #    decrypt, and broadcast re-encrypted to all others.
        while True:
            frame = recv_frame(conn)
            # Frame format: 12-byte nonce | ciphertext+tag
            if len(frame) < 12 + 16:
                print(f"[!] malformed frame from {addr}")
                break
            nonce = frame[:12]
            ct = frame[12:]
            aesgcm = AESGCM(aes_key)
            try:
                plaintext = aesgcm.decrypt(nonce, ct, None)
            except Exception as e:
                print(f"[!] decrypt failed from {addr}: {e}")
                break

            msg = f"[{addr[0]}:{addr[1]}] ".encode() + plaintext

            # Broadcast
            with clients_lock:
                dead = []
                for c, k in client_keys.items():
                    try:
                        aesgcm_out = AESGCM(k)
                        out_nonce = os.urandom(12)
                        out_ct = aesgcm_out.encrypt(out_nonce, msg, None)
                        send_frame(c, out_nonce + out_ct)
                    except Exception:
                        dead.append(c)
                for d in dead:
                    try:
                        del client_keys[d]
                        d.close()
                    except Exception:
                        pass

    except Exception as e:
        print(f"[!] client {addr} error: {e}")
    finally:
        with clients_lock:
            if conn in client_keys:
                del client_keys[conn]
        try:
            conn.close()
        except Exception:
            pass
        print(f"[-] {addr} disconnected")

if __name__ == "__main__":
    priv_key, pub_key = gen_or_load_rsa()
    pub_pem = pub_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    print(f"[*] Server listening on {HOST}:{PORT}")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(5)
        while True:
            conn, addr = s.accept()
            print(f"[+] {addr} connected")
            threading.Thread(target=handle_client, args=(conn, addr, pub_pem), daemon=True).start()
