#!/usr/bin/env python3
"""Pilot go/no-go from OPERATIONAL evidence only (PILOT.md criteria 1-7).

Reads only:
  blind/pilot_schedule.csv          operator-recorded fields
  <submissions>/<session>/manifest.json, check_report.json
  <ops>/<session>.json              the operational JSON printed by
                                    evaluate_artifact.py --seal
It never opens sealed score files: it refuses any path under a directory
named 'sealed', and it ignores the 'sealed_results' field. Scores play no
part in the decision.

  python pilot_decision.py --submissions /pilot/submissions --ops /pilot/ops
"""
import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ALLOW_MIN, ALLOW_CALLS = 240, 400  # PARTICIPANT_INSTRUCTIONS.md
REQUIRED = ["packet_id", "producer", "operators", "intermediate_representations", "assumptions",
            "unresolved_alternatives", "failed_mappings", "dependencies", "budget", "self_assessment"]


def load(p):
    if "sealed" in os.path.normpath(p).split(os.sep):
        sys.exit(f"refusing to read {p}: sealed results are not decision inputs")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def yes(v):
    return str(v).strip().lower() in ("yes", "y", "true", "1")


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--submissions", required=True)
    ap.add_argument("--ops", required=True)
    ap.add_argument("--schedule", default=os.path.join(HERE, "blind", "pilot_schedule.csv"))
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.schedule)))
    c = {k: 0 for k in ("submitted", "check", "harness_ok", "manifest", "within", "incidents", "op_time")}
    per = []
    for r in rows:
        sid = r["session"]
        sub = os.path.join(a.submissions, sid)
        man = load(os.path.join(sub, "manifest.json"))
        chk = load(os.path.join(sub, "check_report.json"))
        ops = load(os.path.join(a.ops, f"{sid}.json"))
        submitted = r["status"] in ("submitted", "budget_exhausted") and man is not None
        check = bool(chk and chk.get("ok")) or yes(r.get("check_passed"))
        harness_ok = submitted and bool(ops and ops.get("evaluated") is True)
        manifest_ok = bool(man) and all(k in man for k in REQUIRED) and bool(man.get("failed_mappings"))
        wall = num(r.get("session_wall_minutes"))
        calls = num(r.get("tool_calls"))
        if man and isinstance(man.get("budget"), dict):
            wall = wall if wall is not None else (num(man["budget"].get("wall_s")) or 0) / 60 or None
            calls = calls if calls is not None else num(man["budget"].get("tool_calls"))
        within = submitted and (wall is None or wall <= ALLOW_MIN) and (calls is None or calls <= ALLOW_CALLS)
        incident = yes(r.get("isolation_incident"))
        op_time = num(r.get("operator_minutes")) is not None
        for k, v in (("submitted", submitted), ("check", check), ("harness_ok", harness_ok), ("manifest", manifest_ok),
                     ("within", within), ("incidents", incident), ("op_time", op_time)):
            c[k] += int(bool(v))
        per.append({"session": sid, "submitted": submitted, "check_passed": check, "evaluator_ran": harness_ok,
                    "manifest_ok": manifest_ok, "within_allowance": within, "isolation_incident": incident,
                    "operator_minutes_recorded": op_time,
                    "artifact_exceptions": len(ops.get("errors") or []) if ops else None})
    n = len(rows)
    crit = [
        ("1 sessions ending in a submission", c["submitted"], ">= 10", c["submitted"] >= 10),
        ("2 check_submission passed", c["check"], ">= 9", c["check"] >= 9),
        ("3 evaluator ran without harness error (of submissions)", c["harness_ok"], f"== {c['submitted']} submitted",
         c["submitted"] > 0 and c["harness_ok"] == c["submitted"]),
        ("4 schema-complete manifest with failed_mappings", c["manifest"], ">= 9", c["manifest"] >= 9),
        ("5 within computation allowance", c["within"], ">= 10", c["within"] >= 10),
        ("6 isolation incidents", c["incidents"], "== 0", c["incidents"] == 0),
        ("7 operator time recorded", c["op_time"], f"== {n}", c["op_time"] == n),
    ]
    go = all(x[3] for x in crit)
    report = {"decision": "GO" if go else "NO-GO", "inputs": "operational only; sealed scores not read",
              "criteria": [{"criterion": a_, "observed": b_, "required": r_, "met": m_} for a_, b_, r_, m_ in crit],
              "sessions": per}
    out = os.path.join(a.ops, "pilot_decision.json")
    with open(out, "w") as f:
        json.dump(report, f, indent=1)
    for a_, b_, r_, m_ in crit:
        print(f"{'ok ' if m_ else 'FAIL'} {a_}: {b_} (need {r_})")
    print("DECISION:", report["decision"], "->", out)


if __name__ == "__main__":
    main()
