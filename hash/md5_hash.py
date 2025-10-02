#!/usr/bin/env python3
# Pure-Python MD5 implementation following RFC 1321.
# Suitable for small inputs for learning purposes.

import argparse
import struct
import sys
import binascii

# Left-rotate 32-bit integer
def _rol(x, n):
    return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF

# Nonlinear functions
def F(x, y, z): return (x & y) | (~x & z)
def G(x, y, z): return (x & z) | (y & ~z)
def H(x, y, z): return x ^ y ^ z
def I(x, y, z): return y ^ (x | ~z)

# Constants (T[i])
T = [0] * 65
for i in range(1, 65):
    T[i] = int(abs(__import__("math").sin(i)) * (2**32)) & 0xFFFFFFFF

# Round shift amounts
S = [
    [7, 12, 17, 22],
    [5, 9, 14, 20],
    [4, 11, 16, 23],
    [6, 10, 15, 21]
]

def md5(data: bytes) -> bytes:
    # Initialize MD buffer
    A = 0x67452301
    B = 0xEFCDAB89
    C = 0x98BADCFE
    D = 0x10325476

    # Padding: 1 bit then zeros then length in bits (64-bit little-endian)
    orig_len_bits = (len(data) * 8) & 0xFFFFFFFFFFFFFFFF
    data += b"\x80"
    while (len(data) % 64) != 56:
        data += b"\x00"
    data += struct.pack("<Q", orig_len_bits)

    # Process 512-bit chunks
    for offset in range(0, len(data), 64):
        X = list(struct.unpack("<16I", data[offset:offset+64]))
        a, b, c, d = A, B, C, D

        # Round 1
        for i in range(16):
            k = i
            s = S[0][i % 4]
            f = F(b, c, d)
            temp = (a + f + X[k] + T[i+1]) & 0xFFFFFFFF
            a, d, c, b = d, c, b, (b + _rol(temp, s)) & 0xFFFFFFFF

        # Round 2
        for i in range(16):
            k = (5 * i + 1) % 16
            s = S[1][i % 4]
            g = G(b, c, d)
            temp = (a + g + X[k] + T[i+17]) & 0xFFFFFFFF
            a, d, c, b = d, c, b, (b + _rol(temp, s)) & 0xFFFFFFFF

        # Round 3
        for i in range(16):
            k = (3 * i + 5) % 16
            s = S[2][i % 4]
            h = H(b, c, d)
            temp = (a + h + X[k] + T[i+33]) & 0xFFFFFFFF
            a, d, c, b = d, c, b, (b + _rol(temp, s)) & 0xFFFFFFFF

        # Round 4
        for i in range(16):
            k = (7 * i) % 16
            s = S[3][i % 4]
            ii = I(b, c, d)
            temp = (a + ii + X[k] + T[i+49]) & 0xFFFFFFFF
            a, d, c, b = d, c, b, (b + _rol(temp, s)) & 0xFFFFFFFF

        A = (A + a) & 0xFFFFFFFF
        B = (B + b) & 0xFFFFFFFF
        C = (C + c) & 0xFFFFFFFF
        D = (D + d) & 0xFFFFFFFF

    # Output little-endian A,B,C,D
    return struct.pack("<4I", A, B, C, D)

def main():
    p = argparse.ArgumentParser(description="Pure-Python MD5 (education)")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("-s", "--string", help="hash this string")
    src.add_argument("-f", "--file", help="hash this file")
    args = p.parse_args()

    if args.string is not None:
        data = args.string.encode()
    else:
        with open(args.file, "rb") as fh:
            data = fh.read()

    digest = md5(data)
    print(binascii.hexlify(digest).decode())

if __name__ == "__main__":
    main()
