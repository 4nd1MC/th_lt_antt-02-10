#!/usr/bin/env python3
import argparse, hashlib

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("-s", "--string")
    src.add_argument("-f", "--file")
    args = ap.parse_args()

    data = args.string.encode() if args.string is not None else open(args.file, "rb").read()
    print(hashlib.sha256(data).hexdigest())
