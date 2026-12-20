#!/usr/bin/env python3
"""results.json -> runs/dev/summary.md (tables + automatically collected negatives)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "runs", "dev", "results.json")
r = json.load(open(path))


def f(x):
    return "—" if x is None else f"{x:.3f}"


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


L = [f"# DEV summary (auto-generated)\n\nSplit `dev`, discovery seed {r['discovery_seed']}, query seed {r['dev_query_seed']}, "
     f"search budget {r['budget_ray_tests']:.0e} ray tests per fit, wall {r['wall_s']} s.\n"]

cols = ["t1_small", "t1_ballroom", "t2_small", "t2_ballroom", "t3_small", "t3_ballroom",
        "t3_small_oracle_rel", "t3_ballroom_oracle_rel"]
t5cols = ["t5", "t5_ambiguity_coverage", "t5_identifiable_accuracy", "t5_unnecessary_abstention",
          "t5_decided_precision", "t5_hidden_object_called_free", "t5_legacy_v1_primary"]
arms = [a for a in next(iter(r["room"].values())) if a != "convention"]
L.append("## Unseen rooms, discovery conventions (mean over 4 conventions)\n")
L.append("| arm | " + " | ".join(cols) + " |")
L.append("|---" * (len(cols) + 1) + "|")
for a in arms:
    if a.endswith("_T5"):
        continue
    vals = [mean([r["room"][g][a]["summary"].get(c) for g in r["room"]]) for c in cols]
    L.append(f"| {a} | " + " | ".join(f(v) for v in vals) + " |")

L.append("\n## T5 v1.1 (mean over 4 conventions): primary = harmonic mean(ambiguity coverage, identifiable accuracy)\n")
L.append("| arm | " + " | ".join(c.replace("t5_", "") for c in t5cols) + " |")
L.append("|---" * (len(t5cols) + 1) + "|")
for a in arms:
    vals = [mean([r["room"][g][a]["summary"].get(c) for g in r["room"]]) for c in t5cols]
    if vals[0] is not None:
        L.append(f"| {a} | " + " | ".join(f(v) for v in vals) + " |")

L.append("\n## Per convention, T1 (small / ballroom)\n")
L.append("| arm | " + " | ".join(r["room"]) + " |")
L.append("|---" * (len(r["room"]) + 1) + "|")
for a in arms:
    if a.endswith("_T5"):
        continue
    L.append(f"| {a} | " + " | ".join(f"{f(r['room'][g][a]['summary']['t1_small'])} / {f(r['room'][g][a]['summary']['t1_ballroom'])}" for g in r["room"]) + " |")

if r.get("combo"):
    ccols = None
    carms = [a for a in next(iter(r["combo"].values())) if a != "convention"]
    L.append("\n## Unseen combinations of conventions (one calibration view)\n")
    L.append("| arm | " + " | ".join(f"{g} T1 small/ball" for g in r["combo"]) + " | mean T3 small |")
    L.append("|---" * (len(r["combo"]) + 2) + "|")
    for a in carms:
        cells = [f"{f(r['combo'][g][a]['summary']['t1_small'])} / {f(r['combo'][g][a]['summary']['t1_ballroom'])}" for g in r["combo"]]
        t3 = mean([r["combo"][g][a]["summary"]["t3_small"] for g in r["combo"]])
        t3o = mean([r["combo"][g][a]["summary"].get("t3_small_oracle_rel") for g in r["combo"]])
        L.append(f"| {a} | " + " | ".join(cells) + f" | {f(t3)} (oracle-rel {f(t3o)}) |")

L.append("\n## Ablation: search_k4 with one operator replaced by its naive default (T1 small / ballroom)\n")
ops = list(next(iter(r["ablation"].values())))
L.append("| operator | " + " | ".join(r["ablation"]) + " |")
L.append("|---" * (len(r["ablation"]) + 1) + "|")
for op in ops:
    L.append(f"| {op} | " + " | ".join(f"{f(r['ablation'][g][op]['t1_small'])} / {f(r['ablation'][g][op]['t1_ballroom'])}" for g in r["ablation"]) + " |")

L.append("\n## Fitted mechanism vs truth (modulo gauge)\n")
L.append("| fit | yaw | vertex | pillar | height key | proj | orient (mod gauge / literal) | q | codec | sentinel | unit err | focal err | max-range interval (m) | truth in interval | budget used |")
L.append("|---" * 15 + "|")
for k, gch in r["gauge"].items():
    fit = r["fits"].get(k) or {}
    iv = gch.get("max_range_interval_m")
    ivs = "—" if not iv else f"{iv[0]:.2f}–{iv[1]:.2f}" if iv[1] is not None else f"{iv[0]:.2f}–∞"
    b = fit.get("budget_used_ray_tests")
    L.append(f"| {k} | {gch['yaw']} | {gch['vertex_enc']} | {gch['pillar_enc']} | {gch['height_key']} | {gch['proj_model']} | "
             f"{gch['orient_mod_gauge']} / {gch['orient_literal_truth']} | {gch['depth_q']} | {gch['codec_kind']} | {gch['sentinel_value']} | "
             f"{gch['unit_rel_err']:.1e} | {gch['focal_rel_err']:.1e} | {ivs} | {gch['true_max_range_in_interval']} | "
             f"{'—' if b is None else f'{b:.1e}'} |")

L.append("\n## Transplant (artifact-only execution from frozen manifest)\n")
for g, v in r["transplant"].items():
    L.append(f"- {g}: reproduces predictions = {v['manifest_only_reproduces_predictions']} (artifact {v['artifact_id']})")

L.append("\n## Errors and failures collected automatically\n")
seen = False
for grp in ("room", "combo"):
    for g, arms_ in r.get(grp, {}).items():
        for a, v in arms_.items():
            if a == "convention":
                continue
            errs = v["summary"].get("errors") or []
            if errs:
                seen = True
                L.append(f"- {g}/{a}: {'; '.join(errs)}")
for ff in r.get("fit_failures", []):
    seen = True
    L.append(f"- fit failure {ff['group']}/{ff['arm']}: {ff['error']}")
if not seen:
    L.append("- none")
out = os.path.join(os.path.dirname(path), "summary.md")
open(out, "w").write("\n".join(L) + "\n")
print(out)
