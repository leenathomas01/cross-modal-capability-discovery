#!/usr/bin/env python3
"""Freeze 000A and export the blind participant bundle (organizer side).

Writes, inside the repo (evaluator side, never given to participants):
  FREEZE.json            versions + SHA-256 of every frozen source file
  blind/packet_key.json  opaque packet id -> condition (group, k, paired/shuffled)
Writes, outside the repo (the only thing participants receive):
  <out>/PARTICIPANT_README.md, SUBMISSION_CONTRACT.md, manifest.schema.json,
  check_submission.py, BUNDLE_MANIFEST.json (ids + hashes only), packets/<id>/

  python export_blind_bundle.py --out /path/outside/repo/000A_blind_bundle
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from export_packet import make_packet, write_packet  # noqa: E402
from alienballroom import world as W  # noqa: E402

GENERATOR_VERSION = "000A-gen-1.0"   # unchanged since the 2026-12-19 DEV run
EVAL_VERSION = "000A-eval-1.1"       # T5 metric amended 2026-12-20 (scoring.T5_METRIC_VERSION)
SUBMISSION_VERSION = "000A-sub-1.0"
FROZEN_GLOBS = ["alienballroom/*.py", "evaluate_artifact.py", "export_packet.py", "export_blind_bundle.py",
                "SUBMISSION_CONTRACT.md", "blind/check_submission.py", "blind/manifest.schema.json"]

CONDITIONS = ([(f"disc{c}", 0, False) for c in range(4)]
              + [(f"disc{c}", k, s) for c in range(4) for k in (1, 2, 4) for s in (False, True)]
              + [(f"combo{c}", 1, s) for c in range(3) for s in (False, True)])

PARTICIPANT_README = """# 000A blind discovery bundle

Each directory under `packets/` is one independent task. Give each
participating session exactly one packet directory, plus
SUBMISSION_CONTRACT.md, manifest.schema.json and check_submission.py.
Nothing else: no web access, no repository, no other packets.

Packet ids are opaque. They don't reveal the experimental condition.

Versions: {gen} / {ev} / {sub}. Packet hashes: BUNDLE_MANIFEST.json.
"""


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def frozen_files():
    out = {}
    for g in FROZEN_GLOBS:
        for p in sorted(glob.glob(os.path.join(HERE, g))):
            out[os.path.relpath(p, HERE)] = sha(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if out.startswith(os.path.dirname(os.path.dirname(HERE))):
        sys.exit("write the bundle outside the repository")
    if os.path.exists(out):
        sys.exit(f"{out} exists; bundles are write-once")
    split = W.build_split("dev")
    key, manifest = {}, {}
    for group, k, shuf in CONDITIONS:
        pk, body, h = make_packet(split, group, k, shuf)
        pid = "P" + h[:10]
        write_packet(os.path.join(out, "packets", pid), pid, body, len(pk["examples"]))
        key[pid] = {"group": group, "k": k, "shuffled": shuf, "n_examples": len(pk["examples"]),
                    "packet_sha256": h, "split": "dev", "queries": {t: len(v) for t, v in pk["queries"].items()}}
        manifest[pid] = {"packet_sha256": h}
    for f in ("SUBMISSION_CONTRACT.md", "blind/check_submission.py", "blind/manifest.schema.json"):
        shutil.copy(os.path.join(HERE, f), os.path.join(out, os.path.basename(f)))
    with open(os.path.join(out, "PARTICIPANT_README.md"), "w") as f:
        f.write(PARTICIPANT_README.format(gen=GENERATOR_VERSION, ev=EVAL_VERSION, sub=SUBMISSION_VERSION))
    with open(os.path.join(out, "BUNDLE_MANIFEST.json"), "w") as f:
        json.dump({"versions": [GENERATOR_VERSION, EVAL_VERSION, SUBMISSION_VERSION],
                   "packets": dict(sorted(manifest.items()))}, f, indent=1)
    os.makedirs(os.path.join(HERE, "blind"), exist_ok=True)
    with open(os.path.join(HERE, "blind", "packet_key.json"), "w") as f:
        json.dump(dict(sorted(key.items())), f, indent=1)
    freeze = {"generator_version": GENERATOR_VERSION, "eval_version": EVAL_VERSION,
              "submission_version": SUBMISSION_VERSION, "discovery_seed": W.DISCOVERY_SEED,
              "dev_query_seed": W.DEV_QUERY_SEED, "final_seed": "not generated (arranged independently after submissions freeze)",
              "frozen_files_sha256": frozen_files(),
              "bundle_manifest_sha256": sha(os.path.join(out, "BUNDLE_MANIFEST.json")),
              "n_packets": len(key)}
    with open(os.path.join(HERE, "FREEZE.json"), "w") as f:
        json.dump(freeze, f, indent=1)
    print(json.dumps({"bundle": out, "n_packets": len(key), "bundle_manifest_sha256": freeze["bundle_manifest_sha256"]}))


if __name__ == "__main__":
    main()
