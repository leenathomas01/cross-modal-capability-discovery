#!/usr/bin/env python3
"""Re-freeze 000A at a new evaluator version without touching packets.

Checks that all 34 frozen packets still reproduce byte-for-byte from the
generator, then writes FREEZE.json for the new version and appends the
previous freeze record to its history (nothing is overwritten).

  python freeze.py --eval-version 000A-eval-1.2 --note "..."
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from export_packet import make_packet  # noqa: E402
from alienballroom import world as W  # noqa: E402

FROZEN_GLOBS = ["alienballroom/*.py", "evaluate_artifact.py", "export_packet.py", "export_blind_bundle.py", "freeze.py",
                "SUBMISSION_CONTRACT.md", "PARTICIPANT_INSTRUCTIONS.md", "blind/check_submission.py",
                "blind/manifest.schema.json"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-version", required=True)
    ap.add_argument("--note", required=True)
    a = ap.parse_args()
    old = json.load(open(os.path.join(HERE, "FREEZE.json")))
    key = json.load(open(os.path.join(HERE, "blind", "packet_key.json")))
    split = W.build_split("dev")
    for pid, c in key.items():
        _, _, h = make_packet(split, c["group"], c["k"], c["shuffled"])
        if h != c["packet_sha256"] or pid != "P" + h[:10]:
            sys.exit(f"packet {pid} no longer reproduces: refusing to freeze")
    files = {}
    for g in FROZEN_GLOBS:
        for p in sorted(glob.glob(os.path.join(HERE, g))):
            files[os.path.relpath(p, HERE)] = sha(p)
    history = old.pop("history", [])
    history.append(old)
    new = {
        "generator_version": old["generator_version"],
        "eval_version": a.eval_version,
        "submission_version": old["submission_version"],
        "frozen_on": datetime.date.today().isoformat(),
        "note": a.note,
        "discovery_seed": old["discovery_seed"], "dev_query_seed": old["dev_query_seed"],
        "final_seed": "not generated (arranged independently; FINAL_SEED_PROCEDURE.md)",
        "packets_reproduced_byte_identical": len(key),
        "bundle_manifest_sha256": old["bundle_manifest_sha256"],
        "n_packets": len(key),
        "frozen_files_sha256": files,
        "history": history,
    }
    json.dump(new, open(os.path.join(HERE, "FREEZE.json"), "w"), indent=1)
    print(json.dumps({"eval_version": a.eval_version, "packets_ok": len(key), "history_len": len(history)}))


if __name__ == "__main__":
    main()
