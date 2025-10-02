#!/usr/bin/env python3
import argparse, hashlib, binascii

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("-s", "--string")
    src.add_argument("-f", "--file")
    args = ap.parse_args()

    if args.string is not None:
        data = args.string.encode()
    else:
        with open(args.file, "rb") as fh:
            data = fh.read()

    print(hashlib.md5(data).hexdigest())
