#!/usr/bin/env python3
import socket
import sys
import struct
import os
import threading

from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HOST = "127.0.0.1"
PORT = 9009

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

def rx_loop(conn: socket.socket, aes_key: bytes):
    aesgcm = AESGCM(aes_key)
    try:
        while True:
            frame = recv_frame(conn)
            if len(frame) < 12 + 16:
                print("[!] malformed frame")
                break
            nonce = frame[:12]
            ct = frame[12:]
            try:
                pt = aesgcm.decrypt(nonce, ct, None)
                print(pt.decode(errors="replace"))
            except Exception as e:
                print(f"[!] decrypt failed: {e}")
                break
    except Exception as e:
        print(f"[!] rx error: {e}")
    finally:
        try:
            conn.close()
        except Exception:
            pass

def tx_loop(conn: socket.socket, aes_key: bytes):
    aesgcm = AESGCM(aes_key)
    try:
        for line in sys.stdin:
            msg = line.rstrip("\n").encode()
            nonce = os.urandom(12)
            ct = aesgcm.encrypt(nonce, msg, None)
            send_frame(conn, nonce + ct)
    except Exception as e:
        print(f"[!] tx error: {e}")
    finally:
        try:
            conn.shutdown(socket.SHUT_RDWR)
            conn.close()
        except Exception:
            pass

if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        # 1) Receive server public key (PEM) framed
        pub_pem = recv_frame(s)
        pub = load_pem_public_key(pub_pem)

        # 2) Generate AES key and send encrypted with RSA-OAEP
        aes_key = AESGCM.generate_key(bit_length=256)
        enc = pub.encrypt(
            aes_key,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                         algorithm=hashes.SHA256(),
                         label=None)
        )
        send_frame(s, enc)

        # 3) Start RX/TX threads
        threading.Thread(target=rx_loop, args=(s, aes_key), daemon=True).start()
        tx_loop(s, aes_key)
