#!/usr/bin/env python3
"""SUPERSEDED (2026-12-20) by tools/final_seed_offline.py and FINAL_SEED_PROCEDURE.md
(128-bit seed, written outside the repository, with a verify command). Kept for history.

Create the private final-test seed and its public commitment.

Run this once, on a machine no discovering agent can read. Keep
secrets/final_seed.txt out of Git (it is in .gitignore) and out of every
agent's context. Commit only FINAL_SEED_COMMITMENT.txt. The final split
(new query rooms + new unseen combinations of conventions) is generated
from this seed only at final evaluation time and is never written to disk.
"""
import hashlib
import os
import secrets

HERE = os.path.dirname(os.path.abspath(__file__))
d = os.path.join(HERE, "secrets")
p = os.path.join(d, "final_seed.txt")
if os.path.exists(p):
    raise SystemExit("secrets/final_seed.txt already exists; refusing to overwrite")
os.makedirs(d, exist_ok=True)
seed = secrets.randbits(63)
with open(p, "w") as f:
    f.write(str(seed))
h = hashlib.sha256(str(seed).encode()).hexdigest()
with open(os.path.join(HERE, "FINAL_SEED_COMMITMENT.txt"), "w") as f:
    f.write(h + "  sha256(str(final_seed))\n")
print("commitment:", h)
