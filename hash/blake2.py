#!/usr/bin/env python3
import argparse, hashlib

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("-s", "--string")
    src.add_argument("-f", "--file")
    ap.add_argument("--variant", choices=["b2b", "b2s"], default="b2b",
                    help="b2b = blake2b (64-byte), b2s = blake2s (32-byte)")
    args = ap.parse_args()

    data = args.string.encode() if args.string is not None else open(args.file, "rb").read()
    h = hashlib.blake2b(data) if args.variant == "b2b" else hashlib.blake2s(data)
    print(h.hexdigest())
