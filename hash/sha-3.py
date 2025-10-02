#!/usr/bin/env python3
import argparse, hashlib

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("-s", "--string")
    src.add_argument("-f", "--file")
    ap.add_argument("--bits", type=int, default=256, choices=[224, 256, 384, 512])
    args = ap.parse_args()

    data = args.string.encode() if args.string is not None else open(args.file, "rb").read()

    if args.bits == 224:
        h = hashlib.sha3_224(data)
    elif args.bits == 256:
        h = hashlib.sha3_256(data)
    elif args.bits == 384:
        h = hashlib.sha3_384(data)
    else:
        h = hashlib.sha3_512(data)

    print(h.hexdigest())
