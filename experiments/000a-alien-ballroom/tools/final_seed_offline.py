#!/usr/bin/env python3
"""Offline final-seed generation and verification for 000A.
Standard library only. Run on a machine that no participating session and
no AI assistant can read. See FINAL_SEED_PROCEDURE.md.

  python final_seed_offline.py generate --out /safe/place/final_seed.txt
  python final_seed_offline.py verify --seed-file final_seed.txt --commitment <hex>
"""
import argparse
import hashlib
import os
import secrets
import sys


def commitment(seed: int) -> str:
    # Must match evaluate_artifact.py::load_final_seed: sha256(str(seed)).
    return hashlib.sha256(str(seed).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--out", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--seed-file", required=True)
    v.add_argument("--commitment", required=True)
    a = ap.parse_args()
    if a.cmd == "generate":
        if os.path.exists(a.out):
            sys.exit("refusing to overwrite an existing seed file: a final seed is generated exactly once")
        seed = secrets.randbits(128)  # 128 bits: the commitment cannot be brute-forced
        fd = os.open(a.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(str(seed))
        c = commitment(seed)
        print("Seed written to", a.out, "(keep it offline; do not paste it anywhere)")
        print("COMMITMENT (publish this):", c)
    else:
        seed = int(open(a.seed_file).read().strip())
        c = commitment(seed)
        ok = c == a.commitment.strip().lower()
        print("computed:", c)
        print("MATCH" if ok else "MISMATCH")
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
