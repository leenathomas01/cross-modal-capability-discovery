#!/usr/bin/env python3
"""Participant-side submission check for 000A (000A-sub-1.0).

Runs each interface method once on real packet inputs and checks shapes,
types, labels and the manifest. It has no answers and scores nothing.
Prints the SHA-256 of the submission directory: your frozen hash.

  python check_submission.py --artifact submission/ --packet packets/<id>/
Standard library + numpy only.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
import traceback

import numpy as np

ROWS, COLS = 25, 33
LABELS = {"free", "unknown", "occupied"}
REQUIRED = ["packet_id", "producer", "operators", "intermediate_representations", "assumptions",
            "unresolved_alternatives", "failed_mappings", "dependencies", "budget", "self_assessment"]
STATUS = {"measured", "derived", "hypothesized", "unknown"}


def dir_hash(d):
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


def check_manifest(m, pid):
    probs = [f"missing field: {k}" for k in REQUIRED if k not in m]
    if m.get("packet_id") != pid:
        probs.append(f"packet_id {m.get('packet_id')!r} does not match packet {pid!r}")
    ops = m.get("operators")
    if not isinstance(ops, list) or not ops:
        probs.append("operators must be a non-empty list")
    else:
        for i, o in enumerate(ops):
            for k in ("name", "maps", "status"):
                if k not in o:
                    probs.append(f"operators[{i}] missing {k}")
            if o.get("status") not in STATUS:
                probs.append(f"operators[{i}].status must be one of {sorted(STATUS)}")
    b = m.get("budget", {})
    for k in ("tokens", "tool_calls", "wall_s"):
        if k not in b:
            probs.append(f"budget.{k} missing (use null if unknown)")
    if not isinstance(m.get("producer", {}).get("model"), str):
        probs.append("producer.model must be a string")
    return probs


def timed(fn, *a):
    t = time.time()
    out = fn(*a)
    return out, time.time() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact", required=True)
    ap.add_argument("--packet", required=True)
    a = ap.parse_args()
    report = {"problems": [], "warnings": [], "timings_s": {}}
    pk = json.load(open(os.path.join(a.packet, "packet.json")))
    readme = open(os.path.join(a.packet, "README.md")).read()
    pid = readme.split("Discovery packet", 1)[1].split()[0]
    for req in ("artifact.py", "manifest.json", "session_log.md"):
        if not os.path.exists(os.path.join(a.artifact, req)):
            report["problems"].append(f"missing {req}")
    try:
        report["problems"] += check_manifest(json.load(open(os.path.join(a.artifact, "manifest.json"))), pid)
    except Exception as e:
        report["problems"].append(f"manifest.json unreadable: {e}")
    try:
        sys.path.insert(0, os.path.abspath(a.artifact))
        spec = importlib.util.spec_from_file_location("submission_artifact", os.path.join(a.artifact, "artifact.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        art, t = timed(mod.Artifact)
        report["timings_s"]["init"] = t
    except Exception:
        report["problems"].append("artifact import/construct failed:\n" + traceback.format_exc(limit=3))
        art = None
    if art is not None:
        q = pk["queries"]
        if q["t1"]:
            x = q["t1"][0]
            try:
                (o, s), t = timed(art.forward, x["cad"], x["pose"], x["mount_h"])
                report["timings_s"]["forward"] = t
                o, s = np.asarray(o, float), np.asarray(s)
                if o.shape != (ROWS, COLS) or s.shape != (ROWS, COLS):
                    report["problems"].append(f"forward shapes {o.shape}, {s.shape}; expected ({ROWS}, {COLS})")
                if not np.issubdtype(s.dtype, np.integer) and not np.allclose(s, np.round(s)):
                    report["problems"].append("surface_ids must be integers")
                if not np.isfinite(o).all():
                    report["warnings"].append("forward recording contains non-finite values (scored as wrong)")
                if t > 10:
                    report["warnings"].append(f"forward took {t:.1f}s (soft limit 10s)")
            except Exception:
                report["problems"].append("forward raised:\n" + traceback.format_exc(limit=3))
        if q["t3"]:
            try:
                cad, t = timed(art.reverse, q["t3"][0]["views"])
                report["timings_s"]["reverse"] = t
                json.dumps(cad)
                if not isinstance(cad, dict):
                    report["problems"].append("reverse must return a dict")
                elif pk["examples"]:
                    want = set(pk["examples"][0]["cad"])
                    if not set(cad) <= want | set():
                        report["warnings"].append(f"reverse keys {sorted(set(cad) - want)} not in example CAD")
                    if not (want & set(cad)):
                        report["warnings"].append("reverse output shares no keys with the example CAD")
                if t > 60:
                    report["warnings"].append(f"reverse took {t:.1f}s (soft limit 60s)")
            except Exception:
                report["problems"].append("reverse raised:\n" + traceback.format_exc(limit=3))
        if q["t5"]:
            x = q["t5"][0]
            try:
                lab, t = timed(art.ambiguity, x["views"], x["query_points"])
                report["timings_s"]["ambiguity"] = t
                lab = list(lab)
                if len(lab) != len(x["query_points"]):
                    report["problems"].append(f"ambiguity returned {len(lab)} labels for {len(x['query_points'])} points")
                bad = set(map(str, lab)) - LABELS
                if bad:
                    report["problems"].append(f"ambiguity labels outside {sorted(LABELS)}: {sorted(bad)[:5]}")
                if len(set(lab)) == 1:
                    report["warnings"].append(f"every T5 label is {lab[0]!r}: a blanket answer scores 0")
                if t > 60:
                    report["warnings"].append(f"ambiguity took {t:.1f}s (soft limit 60s)")
            except Exception:
                report["problems"].append("ambiguity raised:\n" + traceback.format_exc(limit=3))
    report["packet_id"] = pid
    report["submission_sha256"] = dir_hash(a.artifact)
    report["ok"] = not report["problems"]
    with open(os.path.join(a.artifact, "check_report.json"), "w") as f:
        json.dump(report, f, indent=1)
    for p in report["problems"]:
        print("PROBLEM:", p)
    for w in report["warnings"]:
        print("warning:", w)
    print("OK" if report["ok"] else "NOT OK", "| submission sha256:", report["submission_sha256"])
    sys.exit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
