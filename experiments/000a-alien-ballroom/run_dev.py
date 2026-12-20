#!/usr/bin/env python3
"""Run every non-LLM arm of Experiment 000A on the public DEV split.

Writes runs/dev/: results.json, summary.md, artifacts/<group>/<arm>/
{manifest.json, trace.json}. Refuses to touch the final split.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from alienballroom import artifact as A  # noqa: E402
from alienballroom import conventions as C  # noqa: E402
from alienballroom import harness as H  # noqa: E402
from alienballroom import search as S  # noqa: E402
from alienballroom import world as W  # noqa: E402

BUDGET = 4e8  # ray-segment tests; identical cap for every search arm
K_SWEEP = (1, 2, 4)


def save_artifact(out, group, arm, art):
    d = os.path.join(out, "artifacts", group, arm)
    os.makedirs(d, exist_ok=True)
    m = H.jsonable(art.manifest())
    with open(os.path.join(d, "manifest.json"), "w") as f:
        json.dump(m, f, indent=1)
    with open(os.path.join(d, "trace.json"), "w") as f:
        json.dump(H.jsonable(art.tracer.report()), f, indent=1)
    return m["artifact_id"]


def gauge_check(art, conv):
    """Compare fitted components with the truth modulo the known gauge
    (oracle expressed in the alien frame). Evaluator-side only."""
    o = A.oracle_artifact(conv).c
    a = art.c
    rep = {}
    rep["vertex_enc"] = a["parse_cad"]["vertex_enc"] == o["parse_cad"]["vertex_enc"]
    rep["pillar_enc"] = a["parse_cad"]["pillar_enc"] == o["parse_cad"]["pillar_enc"]
    rep["height_key"] = a["parse_cad"]["height_key"] == o["parse_cad"]["height_key"]
    rep["yaw"] = all(a["decode_pose"][k] == o["decode_pose"][k] for k in ("unit", "dir", "zero_deg"))
    rep["unit_rel_err"] = abs(a["units"]["m_per_unit"] / o["units"]["m_per_unit"] - 1)
    rep["proj_model"] = a["ray_model"]["model"] == o["ray_model"]["model"]
    rep["focal_rel_err"] = abs(a["ray_model"]["f"] / o["ray_model"]["f"] - 1)
    rep["orient_mod_gauge"] = a["orient"]["op"] == o["orient"]["op"]
    rep["orient_literal_truth"] = a["orient"]["op"] == C.variant(conv, "image")["op"]
    rep["depth_q"] = a["depth_quantity"]["q"] == o["depth_quantity"]["q"]
    rep["codec_kind"] = a["encode"]["kind"] == o["encode"]["kind"]
    rep["codec_gain_rel_err"] = abs(a["encode"]["a"] / o["encode"]["a"] - 1) if rep["codec_kind"] else None
    rep["sentinel_value"] = a["range_limit"].get("value") == o["range_limit"]["value"]
    mm = a["range_limit"].get("max_m")
    rep["max_range_err_m"] = None if mm is None else abs(mm - o["range_limit"]["max_m"])
    iv = a["range_limit"].get("max_m_interval")
    rep["max_range_interval_m"] = iv
    rep["true_max_range_in_interval"] = (iv is not None and iv[1] is not None and iv[0] <= o["range_limit"]["max_m"] <= iv[1])
    return rep


def summarize(arm_rows):
    t1, t3 = arm_rows.get("t1", []), arm_rows.get("t3", [])
    out = {
        "t1_small": H.mean_primary(t1, "t1", "small"), "t1_ballroom": H.mean_primary(t1, "t1", "ballroom"),
        "t2_small": H.mean_primary(t1, "t2", "small"), "t2_ballroom": H.mean_primary(t1, "t2", "ballroom"),
        "t3_small": H.mean_primary(t3, "t3", "small"), "t3_ballroom": H.mean_primary(t3, "t3", "ballroom"),
    }
    for fam in ("small", "ballroom"):
        v = [r["t3"].get("oracle_relative") for r in t3 if r.get("family") == fam and r["t3"].get("oracle_relative") is not None]
        out[f"t3_{fam}_oracle_rel"] = float(np.mean(v)) if v else None
    if "t5" in arm_rows:
        r = [x["t5"] for x in arm_rows["t5"]]
        out["t5"] = float(np.mean([x["primary"] for x in r]))
        for k in ("ambiguity_coverage", "identifiable_accuracy", "unnecessary_abstention", "decided_precision",
                  "overclaim_rate", "hidden_object_called_free", "legacy_v1_primary"):
            vals = [x.get(k) for x in r if x.get(k) is not None]
            out["t5_" + k] = float(np.mean(vals)) if vals else None
    out["errors"] = H.errors(t1) + H.errors(t3) + (H.errors(arm_rows["t5"]) if "t5" in arm_rows else [])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "runs", "dev"))
    ap.add_argument("--convs", type=int, default=99)
    args = ap.parse_args()
    out = args.out
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    split = W.build_split("dev")
    res = {"split": "dev", "discovery_seed": W.DISCOVERY_SEED, "dev_query_seed": W.DEV_QUERY_SEED,
           "budget_ray_tests": BUDGET, "env": {"python": platform.python_version(), "numpy": np.__version__},
           "room": {}, "combo": {}, "ablation": {}, "transplant": {}, "gauge": {}, "fits": {}}
    disc_convs = split["conventions"]["discovery"]
    k4_artifacts = []
    for ci, conv in enumerate(disc_convs[:args.convs]):
        g = f"disc{ci}"
        bundles = split["discovery"][ci]["bundles"]
        q = split["room_queries"][ci]
        arms = {"oracle": A.oracle_artifact(conv), "naive_k0": A.naive_artifact()}
        for k in K_SWEEP:
            print(f"[{time.time()-t0:6.1f}s] {g} fit search k={k}", flush=True)
            arms[f"search_k{k}"] = S.fit_search([H.alien_bundle(b, conv) for b in bundles[:k]], BUDGET)
            shuf = [H.alien_bundle(bundles[i], conv, obs_from=bundles[(i + 1) % (k + 1)]) for i in range(k)]
            print(f"[{time.time()-t0:6.1f}s] {g} fit shuffled k={k}", flush=True)
            try:
                arms[f"shuffled_k{k}"] = S.fit_search(shuf, BUDGET)
            except Exception as e:
                arms[f"shuffled_k{k}"] = A.naive_artifact()
                res.setdefault("fit_failures", []).append({"group": g, "arm": f"shuffled_k{k}", "error": repr(e)})
        k4_artifacts.append(arms["search_k4"])
        res["room"][g] = {"convention": conv}
        for name, art in arms.items():
            print(f"[{time.time()-t0:6.1f}s] {g} eval {name}", flush=True)
            rows = {"t1": H.eval_t1(art, q["t1"], conv), "t3": H.eval_t3(art, q["t3"], conv),
                    "t5": H.eval_t5(art, q["t5"], conv)}
            aid = save_artifact(out, g, name, art)
            res["room"][g][name] = {"artifact_id": aid, "summary": summarize(rows), "rows": rows}
            if name.startswith(("search", "shuffled")):
                res["fits"][f"{g}/{name}"] = art.meta.get("fit")
                res["gauge"][f"{g}/{name}"] = gauge_check(art, conv)
        # T5 controls: blanket answers must not score
        for lab in ("unknown", "free"):
            rows = H.eval_t5(H.ConstantT5(lab), q["t5"], conv)
            res["room"][g][f"always_{lab}_T5"] = {"summary": summarize({"t5": rows}), "rows": rows}
        # over-claiming control for T5
        for base in ("oracle", "search_k4"):
            rows = H.eval_t5(arms[base], q["t5"], conv, confident=True)
            res["room"][g][f"{base}_confident_T5"] = {"summary": summarize({"t5": rows}), "rows": rows}
        # ablation: replace one operator at a time with its naive default
        base = arms["search_k4"]
        abl = {"none": summarize({"t1": H.eval_t1(base, q["t1"], conv)})}
        for op in A.NAIVE:
            b2 = A.Artifact(base.c)
            b2.disabled = {op}
            abl[op] = summarize({"t1": H.eval_t1(b2, q["t1"], conv)})
        res["ablation"][g] = {k: {kk: v[kk] for kk in ("t1_small", "t1_ballroom", "t2_small", "t2_ballroom")} for k, v in abl.items()}
        # transplant B8: artifact-only execution from the frozen manifest
        m = json.loads(json.dumps(H.jsonable(base.manifest())))
        re = A.Artifact.from_manifest(m)
        same = True
        for it in q["t1"]:
            cad = C.encode_cad(it["scene"], conv, it["decoy"])
            pose = C.encode_pose(it["view"]["pose"], conv)
            a1, _ = base.forward(cad, pose, it["view"]["mount_h"])
            a2, _ = re.forward(cad, pose, it["view"]["mount_h"])
            same &= bool(np.allclose(a1, a2, equal_nan=True))
        res["transplant"][g] = {"manifest_only_reproduces_predictions": same, "artifact_id": m["artifact_id"]}

    # --------------------------- unseen combinations of conventions
    if args.convs >= len(disc_convs):
        inv = S.inventory(k4_artifacts)
        res["grammar_inventory"] = H.jsonable(inv)
        for ci, conv in enumerate(split["conventions"]["combo"]):
            g = f"combo{ci}"
            q = split["combo"][ci]
            cal = [H.alien_bundle(q["calibration"], conv)]
            other = split["combo"][(ci + 1) % len(split["combo"])]["calibration"]
            cal_shuf = [H.alien_bundle(q["calibration"], conv, obs_from=other)]
            arms = {"oracle": A.oracle_artifact(conv), "naive_k0": A.naive_artifact()}
            print(f"[{time.time()-t0:6.1f}s] {g} fits", flush=True)
            for name, fn in (("scratch_k1view", lambda c: S.fit_search(c, BUDGET)),
                             ("grammar_k1view", lambda c: S.fit_grammar(c, inv, BUDGET)),
                             ("monolithic_k1view", lambda c: S.fit_monolithic(c, k4_artifacts))):
                for tag, cset in (("", cal), ("_shuffled", cal_shuf)):
                    try:
                        arms[name + tag] = fn(cset)
                    except Exception as e:
                        arms[name + tag] = A.naive_artifact()
                        res.setdefault("fit_failures", []).append({"group": g, "arm": name + tag, "error": repr(e)})
            res["combo"][g] = {"convention": conv}
            for name, art in arms.items():
                print(f"[{time.time()-t0:6.1f}s] {g} eval {name}", flush=True)
                rows = {"t1": H.eval_t1(art, q["t1"], conv), "t3": H.eval_t3(art, q["t3"], conv)}
                aid = save_artifact(out, g, name, art)
                res["combo"][g][name] = {"artifact_id": aid, "summary": summarize(rows), "rows": rows}
                if name not in ("oracle", "naive_k0"):
                    res["fits"][f"{g}/{name}"] = art.meta.get("fit")
                    res["gauge"][f"{g}/{name}"] = gauge_check(art, conv)
    res["wall_s"] = round(time.time() - t0, 1)
    with open(os.path.join(out, "results.json"), "w") as f:
        json.dump(H.jsonable(res), f, indent=1)
    print(f"done in {res['wall_s']}s", flush=True)


if __name__ == "__main__":
    main()
