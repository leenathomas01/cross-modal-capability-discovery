#!/usr/bin/env python3
"""Blind evaluation of a submitted (e.g. LLM-written) artifact.

Run in a process the discovering agent cannot reach. The artifact
directory must follow ARTIFACT_CONTRACT.md. Scores are written next to,
not inside, the artifact directory; nothing is fed back to the agent
until its artifact is frozen.

  python evaluate_artifact.py --artifact path/to/artifact_dir --group disc0
  python evaluate_artifact.py --artifact ... --group disc0 --split final   # needs secrets/final_seed.txt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from alienballroom import harness as H  # noqa: E402
from alienballroom.final_split import build_final  # noqa: E402
from alienballroom.sandbox import SandboxedArtifact, unshare_available  # noqa: E402

EVAL_VERSION = "000A-eval-1.2"
from alienballroom import world as W  # noqa: E402


def dir_hash(d):
    """Identical to blind/check_submission.py::dir_hash (participant side)."""
    h = hashlib.sha256()
    for root, dirs, files in os.walk(d):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for fn in sorted(files):
            if fn.endswith(".pyc") or fn == "check_report.json":
                continue
            p = os.path.join(root, fn)
            h.update(os.path.relpath(p, d).replace(os.sep, "/").encode())
            with open(p, "rb") as f:
                h.update(f.read())
    return h.hexdigest()


def verify_freeze(allow_unfrozen):
    fz = os.path.join(HERE, "FREEZE.json")
    if not os.path.exists(fz):
        return {"frozen": False, "note": "no FREEZE.json"}
    freeze = json.load(open(fz))
    bad = []
    for rel, want in freeze["frozen_files_sha256"].items():
        p = os.path.join(HERE, rel)
        got = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
        if got != want:
            bad.append(rel)
    if bad and not allow_unfrozen:
        sys.exit(f"frozen sources changed since freeze: {bad} (use --allow-unfrozen to override; recorded)")
    return {"frozen": not bad, "versions": [freeze["generator_version"], freeze["eval_version"], freeze["submission_version"]],
            "changed_files": bad}


def load_final_seed():
    p = os.path.join(HERE, "secrets", "final_seed.txt")
    if not os.path.exists(p):
        sys.exit("final split refused: secrets/final_seed.txt not present (see make_final_seed.py)")
    seed = int(open(p).read().strip())
    com = os.path.join(HERE, "FINAL_SEED_COMMITMENT.txt")
    if os.path.exists(com):
        want = open(com).read().split()[0]
        if hashlib.sha256(str(seed).encode()).hexdigest() != want:
            sys.exit("final seed does not match the published commitment")
    return seed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact", required=True)
    ap.add_argument("--group", default=None, help="disc0..3 / combo0..2 (ad hoc runs)")
    ap.add_argument("--packet-id", default=None, help="opaque id from the blind bundle (resolved via blind/packet_key.json)")
    ap.add_argument("--allow-unfrozen", action="store_true")
    ap.add_argument("--split", default="dev", choices=["dev", "final"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--sandbox", default="auto", choices=["auto", "unshare", "none"],
                    help="artifact isolation; final evaluation requires unshare")
    ap.add_argument("--seal", action="store_true", help="write scores to file but print only operational status (pilot)")
    a = ap.parse_args()
    freeze = verify_freeze(a.allow_unfrozen)
    cond = None
    if a.packet_id:
        key = json.load(open(os.path.join(HERE, "blind", "packet_key.json")))
        cond = key[a.packet_id]
        a.group = cond["group"]
        if a.split == "dev":
            from export_packet import make_packet
            _, _, h = make_packet(W.build_split("dev"), cond["group"], cond["k"], cond["shuffled"])
            if h != cond["packet_sha256"]:
                sys.exit("generator no longer reproduces the frozen packet")
    if a.group is None:
        sys.exit("give --packet-id or --group")
    man = json.load(open(os.path.join(a.artifact, "manifest.json")))
    frozen_hash = dir_hash(a.artifact)
    if a.split == "final" and a.sandbox != "unshare":
        if not unshare_available():
            sys.exit("final evaluation requires the namespace sandbox (Linux unshare). Run on Linux or in a "
                     "Linux container started with --network none; see SECURITY.md")
        a.sandbox = "unshare"
    if a.split == "final":
        split = build_final(load_final_seed())
    else:
        split = W.build_split("dev")
    if a.group.startswith("disc"):
        ci = int(a.group[4:])
        conv, q = split["conventions"]["discovery"][ci], split["room_queries"][ci]
    else:
        ci = int(a.group[5:])
        conv, q = split["conventions"]["combo"][ci], split["combo"][ci]
    art = SandboxedArtifact(a.artifact, mode=a.sandbox)
    t0 = time.time()
    try:
        rows = {"t1": H.eval_t1(art, q["t1"], conv), "t3": H.eval_t3(art, q["t3"], conv)}
        if "t5" in q:
            rows["t5"] = H.eval_t5(art, q["t5"], conv)
    finally:
        art.close()
    if dir_hash(a.artifact) != frozen_hash:
        sys.exit("artifact directory changed during evaluation")
    from run_dev import summarize
    summ = summarize(rows)
    res = {"evaluator_version": EVAL_VERSION, "artifact_dir_sha256": frozen_hash, "manifest": man, "group": a.group,
           "split": a.split, "final_split_version": split.get("final_split_version"),
           "packet_id": a.packet_id, "condition": cond, "freeze": freeze, "sandbox": art.report(),
           "eval_wall_s": round(time.time() - t0, 2), "summary": summ, "rows": rows}
    tag = a.packet_id or a.group
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.artifact)), f"eval_{tag}_{a.split}.json")
    with open(out, "w") as f:
        json.dump(H.jsonable(res), f, indent=1)
    if a.seal:
        # feasibility mode: report only whether evaluation ran, never scores
        op = {"evaluated": True, "sealed_results": out, "results_sha256": hashlib.sha256(open(out, "rb").read()).hexdigest(),
              "errors": summ.get("errors"), "sandbox": art.report(), "eval_wall_s": res["eval_wall_s"]}
        print(json.dumps(H.jsonable(op), indent=1))
    else:
        print(json.dumps(H.jsonable(summ), indent=1))


if __name__ == "__main__":
    main()
