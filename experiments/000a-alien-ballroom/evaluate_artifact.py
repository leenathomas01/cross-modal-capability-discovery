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
import importlib.util
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from alienballroom import harness as H  # noqa: E402
from alienballroom import world as W  # noqa: E402


def dir_hash(d):
    h = hashlib.sha256()
    for root, _, files in sorted(os.walk(d)):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            h.update(os.path.relpath(p, d).encode())
            with open(p, "rb") as f:
                h.update(f.read())
    return h.hexdigest()


class Wrapped:
    """Adapts an external artifact to the harness and traces its calls."""

    def __init__(self, inner):
        self.inner = inner
        self.calls = {"forward": 0, "reverse": 0, "ambiguity": 0}

    def forward(self, cad, pose, mount_h):
        self.calls["forward"] += 1
        o, s = self.inner.forward(cad, pose, mount_h)
        return np.asarray(o, float), np.asarray(s)

    def reverse(self, views):
        self.calls["reverse"] += 1
        return self.inner.reverse([{**v, "obs": np.asarray(v["obs"]).tolist()} for v in views])

    def ambiguity(self, views, pts, confident=False):
        self.calls["ambiguity"] += 1
        return np.asarray(self.inner.ambiguity([{**v, "obs": np.asarray(v["obs"]).tolist()} for v in views],
                                               np.asarray(pts).tolist()), dtype=object)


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
    ap.add_argument("--group", required=True)
    ap.add_argument("--split", default="dev", choices=["dev", "final"])
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.artifact, "manifest.json")))
    spec = importlib.util.spec_from_file_location("submitted_artifact", os.path.join(a.artifact, "artifact.py"))
    mod = importlib.util.module_from_spec(spec)
    before = set(sys.modules)
    spec.loader.exec_module(mod)
    deps = sorted(m.split(".")[0] for m in set(sys.modules) - before)
    art = Wrapped(mod.Artifact())
    split = W.build_split("final", load_final_seed()) if a.split == "final" else W.build_split("dev")
    if a.group.startswith("disc"):
        ci = int(a.group[4:])
        conv, q = split["conventions"]["discovery"][ci], split["room_queries"][ci]
    else:
        ci = int(a.group[5:])
        conv, q = split["conventions"]["combo"][ci], split["combo"][ci]
    t0 = time.time()
    rows = {"t1": H.eval_t1(art, q["t1"], conv), "t3": H.eval_t3(art, q["t3"], conv)}
    if "t5" in q:
        rows["t5"] = H.eval_t5(art, q["t5"], conv)
    from run_dev import summarize
    res = {"artifact_dir_sha256": dir_hash(a.artifact), "manifest": man, "group": a.group, "split": a.split,
           "imported_modules": deps, "calls": art.calls, "eval_wall_s": round(time.time() - t0, 2),
           "summary": summarize(rows), "rows": rows}
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.artifact)), f"eval_{a.group}_{a.split}.json")
    with open(out, "w") as f:
        json.dump(H.jsonable(res), f, indent=1)
    print(json.dumps(H.jsonable(res["summary"]), indent=1))


if __name__ == "__main__":
    main()
