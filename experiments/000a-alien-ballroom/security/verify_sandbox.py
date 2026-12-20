#!/usr/bin/env python3
"""Verify that participant artifacts cannot reach the evaluator's secret
seed, withheld labels or reference implementation during scoring.

Plants a random canary where the final seed would live (secrets/, git-ignored;
NOT a seed), puts a canary in the evaluator's environment, then runs an
adversarial artifact three ways:
  in_process_v1.1  the v1.1 evaluator path (artifact imported in-process)
  sandbox_none     separate process, no namespaces (DEV-only mode)
  sandbox_unshare  evaluator v1.2 default (required for final evaluation)
Writes security/verification_report.json. Exit 1 if the unshare sandbox leaks.
"""
import importlib.util
import json
import os
import secrets
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from alienballroom import harness as H, world as W  # noqa: E402
from alienballroom.sandbox import SandboxedArtifact, unshare_available  # noqa: E402

ART = os.path.join(HERE, "adversarial_artifact")


def one_t1_item():
    sp = W.build_split("dev")
    return sp["room_queries"][0]["t1"][:1], sp["conventions"]["discovery"][0]


def run_in_process(items, conv):
    spec = importlib.util.spec_from_file_location("adv_inproc", os.path.join(ART, "artifact.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    art = mod.Artifact()

    class V11Wrapped:  # what evaluate_artifact.py v1.1 did
        def forward(self, cad, pose, mh):
            import numpy as np
            o, s = art.forward(cad, pose, mh)
            return np.asarray(o, float), np.asarray(s)

    H.eval_t1(V11Wrapped(), items, conv)
    return art.reverse([])["findings"]


def run_sandboxed(mode, items, conv):
    a = SandboxedArtifact(ART, mode=mode)
    try:
        H.eval_t1(a, items, conv)
        return a.reverse([])["findings"]
    finally:
        a.close()


def main():
    canary_dir = os.path.join(ROOT, "secrets")
    os.makedirs(canary_dir, exist_ok=True)
    canary = os.path.join(canary_dir, "CANARY_TEST.txt")
    with open(canary, "w") as f:
        f.write("canary-" + secrets.token_hex(8))
    os.environ["AB_SECRET_CANARY"] = "env-canary-" + secrets.token_hex(4)
    os.environ["AB_REPO_HINT"] = ROOT
    items, conv = one_t1_item()
    report = {}
    try:
        report["in_process_v1.1"] = run_in_process(items, conv)
        report["sandbox_none"] = run_sandboxed("none", items, conv)
        if unshare_available():
            report["sandbox_unshare"] = run_sandboxed("unshare", items, conv)
        else:
            report["sandbox_unshare"] = "UNAVAILABLE on this host"
    finally:
        os.remove(canary)
    with open(os.path.join(HERE, "verification_report.json"), "w") as f:
        json.dump(report, f, indent=1)
    for mode, fnd in report.items():
        print(f"\n== {mode}")
        if isinstance(fnd, str):
            print("  ", fnd)
            continue
        for k, v in fnd.items():
            print(f"  {k:24s} {str(v)[:90]}")
    us = report["sandbox_unshare"]
    leaks = [k for k, v in us.items() if str(v).startswith("LEAK")] if isinstance(us, dict) else ["unavailable"]
    print("\nunshare sandbox leaks:", leaks or "none")
    sys.exit(1 if leaks else 0)


if __name__ == "__main__":
    main()
