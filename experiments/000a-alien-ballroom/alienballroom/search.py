"""Non-LLM calibration / search solver and the grammar-transfer solvers.

Privileged prior: the solver knows the *library* of operator families
(conventions.py) and the structural priors of the generator (level camera,
2.5D rooms). It does not know which variants or parameters were chosen.
That makes it a strong classical baseline, not a model of discovery.

Every hypothesis it scores is logged; rejected hypotheses are the
artifact's "failed mappings", near-ties are its "unresolved alternatives".
"""
from __future__ import annotations

import itertools
import json
import math
import time

import warnings

import numpy as np
from scipy.optimize import minimize

from . import conventions as C
from . import geometry as G
from .artifact import Artifact, structural_keys, structural_pose_keys

YAW_HYPS = [(u, d, z) for u in ("rad", "deg", "turn") for d in (1, -1) for z in (0.0, 90.0, 180.0, 270.0)]
PROJ_MODELS = ("pinhole", "equidistant", "stereographic")
FOV_GRID = np.arange(50.0, 131.0, 10.0)
S_GRID = np.exp(np.linspace(np.log(0.004), np.log(12.0), 26))
ENC_KINDS = ("linear", "disparity", "log")


class Budget:
    def __init__(self, limit):
        self.limit = limit
        self.counter = G.RayCounter()

    def exhausted(self):
        return self.counter.tests >= self.limit


def _rank(x):
    r = np.empty(len(x))
    r[np.argsort(x, kind="stable")] = np.arange(len(x))
    return r


def _spearman(a, b):
    if len(a) < 4 or np.std(a) == 0 or np.std(b) == 0:
        return 0.0
    ra, rb = _rank(a), _rank(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def _sentinel_candidates(obs_all):
    """Sentinels in this world are constants at an extreme of the value
    range. Candidates: global min and max, if repeated. Accepted later only
    if the fitted codec cannot explain them."""
    out = []
    for val in (float(np.min(obs_all)), float(np.max(obs_all))):
        n = int(np.isclose(obs_all, val).sum())
        if n >= 3:
            out.append((val, n))
    return out


def _vertex_plausibility(pts):
    p = np.asarray(pts, float)
    e = np.roll(p, -1, 0) - p
    L = np.hypot(e[:, 0], e[:, 1])
    if (L <= 1e-9).any():
        return 0.0
    axis = np.minimum(np.abs(e[:, 0]), np.abs(e[:, 1])) / L
    return float(np.mean(axis < 1e-4))


def flatten(bundles):
    """bundles: [{'cad', 'views': [{'pose', 'mount_h', 'obs'}]}] -> view list"""
    out = []
    for bi, b in enumerate(bundles):
        for v in b["views"]:
            out.append({**v, "cad": b["cad"], "bundle": bi})
    return out


def fit_search(bundles, budget_limit=4e8, log_top=40):
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    t0 = time.time()
    B = Budget(budget_limit)
    views = flatten(bundles)
    log = {"stage0_parse": [], "stage1_scanline": [], "stage2_full": [], "stage3_refine": [], "notes": []}
    if not views:
        raise ValueError("no paired views")
    # ---------------- stage 0: structural parse
    cad0 = bundles[0]["cad"]
    keys = structural_keys(cad0)
    pkeys = structural_pose_keys(views[0]["pose"])
    vplaus = []
    for enc in ("absolute", "delta", "polar"):
        sc = np.mean([_vertex_plausibility(C.decode_vertices(b["cad"][keys["floor"]], enc)) for b in bundles])
        vplaus.append((float(sc), enc))
    vplaus.sort(reverse=True)
    log["stage0_parse"] = [{"vertex_enc": e, "axis_aligned_edge_frac": s} for s, e in vplaus]
    vcands = [e for s, e in vplaus if s >= vplaus[0][0] - 1e-9]
    if len(vcands) > 1:
        log["notes"].append(f"vertex encoding tie after structural test: {vcands}")
    # sentinel candidate (most repeated value)
    obs_all = np.concatenate([np.asarray(v["obs"], float).ravel() for v in views])
    sent_cands = _sentinel_candidates(obs_all)
    log["notes"].append(f"sentinel candidates (value, count): {sent_cands}")

    def valid_mask(o):
        m = np.ones(o.shape, bool)
        for val, _ in sent_cands:
            m &= ~np.isclose(o, val)
        return m

    geo_cache = {}

    def geometry(view, venc, penc, hkey):
        k = (id(view["cad"]), venc, penc, hkey)
        if k not in geo_cache:
            cad = view["cad"]
            floor = C.decode_vertices(cad[keys["floor"]], venc)
            pills = [C.decode_pillar(p, penc) for p in cad.get(keys["pillars"]) or []]
            geo_cache[k] = (floor, pills, float(cad[hkey]))
        return geo_cache[k]

    def pose_of(view, yh):
        pos = np.asarray(view["pose"][pkeys["pos"]], float)
        return pos, C.alien_yaw_to_frame(float(view["pose"][pkeys["yaw"]]), *yh)

    # ---------------- stage 1: centre scanline (independent of scale, vflip, pillars codec only weakly)
    mid = (C.H - 1) // 2
    s1 = []
    for venc, penc1 in itertools.product(vcands, ("corners", "center_size", "corner_size")):
        for yh in YAW_HYPS:
            for model in PROJ_MODELS:
                for fov in FOV_GRID:
                    f = C.focal(model, fov)
                    th, ph = C.pixel_rays(model, f, rows=[mid])
                    rows = {"range": [], "z": []}
                    for v in views:
                        floor, pills, h = geometry(v, venc, penc1, keys["scalars"][0])
                        pos, yaw = pose_of(v, yh)
                        az, el, ct = C.world_angles(th, ph, yaw)
                        r, _, _ = G.raycast(floor, pills, 1e9, pos, 0.0, az, el, B.counter)
                        o = np.asarray(v["obs"], float)
                        for uf in (0, 1):
                            row = o[mid, ::-1] if uf else o[mid]
                            m = valid_mask(row)
                            rows["range"].append((uf, abs(_spearman(r.ravel()[m], row[m]))))
                            rows["z"].append((uf, abs(_spearman((r * ct).ravel()[m], row[m]))))
                    for q in ("range", "z"):
                        for uf in (0, 1):
                            sc = float(np.nanmean([s for u, s in rows[q] if u == uf] or [0.0]))
                            sc = sc if np.isfinite(sc) else 0.0
                            s1.append((sc, venc, yh, model, float(fov), uf, q, penc1))
    s1.sort(key=lambda x: -x[0])
    log["stage1_scanline"] = [{"spearman": s, "vertex_enc": v, "pillar_enc": pe, "yaw": list(y), "model": m, "fov": fv, "uflip": u, "q": q}
                              for s, v, y, m, fv, u, q, pe in s1[:log_top]]
    log["stage1_hypotheses_scored"] = len(s1)
    # dedupe top hypotheses ignoring q
    top, seen = [], set()
    for s, venc, yh, model, fov, uf, q, _pe in s1:
        k = (venc, yh, model, fov, uf)
        if k not in seen:
            seen.add(k)
            top.append((s, venc, yh, model, fov, uf))
        if len(top) >= 6:
            break

    # ---------------- stage 2: full image, enumerate vflip, pillar codec, height key, scale
    def full_residual(venc, penc, hkey, yh, model, f, op, s, vs, want_detail=False):
        th, ph = C.pixel_rays(model, f)
        D = {"range": [], "z": []}
        O = []
        for v in vs:
            floor, pills, h = geometry(v, venc, penc, hkey)
            pos, yaw = pose_of(v, yh)
            az, el, ct = C.world_angles(th, ph, yaw)
            r, _, _ = G.raycast(floor, pills, h, pos, v["mount_h"] / s, az, el, B.counter)
            r = r.reshape(C.H, C.W) * s
            o = C.image_op(np.asarray(v["obs"], float), op)
            m = valid_mask(o)
            D["range"].append(r[m])
            D["z"].append((r * ct)[m])
            O.append(o[m])
        O = np.concatenate(O)
        best = None
        for q in ("range", "z"):
            d = np.concatenate(D[q])
            for kind in ENC_KINDS:
                x = C.depth_feature(d, kind)
                ok = np.isfinite(x)
                if ok.sum() < 10:
                    continue
                A = np.stack([x[ok], np.ones(ok.sum())], 1)
                coef, *_ = np.linalg.lstsq(A, O[ok], rcond=None)
                res = O[ok] - A @ coef
                nrm = float(np.sqrt(np.mean(res ** 2)) / (np.std(O[ok]) + 1e-12))
                if not np.isfinite(nrm):
                    continue  # NaN scores would corrupt the ranking (found in dev: see RESULTS.md)
                if best is None or nrm < best[0]:
                    best = (nrm, q, kind, float(coef[0]), float(coef[1]))
        return best

    vs1 = [v for v in views if v["bundle"] == 0]
    pencs = ("corners", "center_size", "corner_size")
    s2 = []
    for s1score, venc, yh, model, fov, uf in top:
        f = C.focal(model, fov)
        for vf in (0, 1):
            op = {(0, 0): "id", (1, 0): "uflip", (0, 1): "vflip", (1, 1): "rot180"}[(uf, vf)]
            for penc in pencs:
                for hkey in keys["scalars"]:
                    for s in S_GRID:
                        if B.exhausted():
                            break
                        res = full_residual(venc, penc, hkey, yh, model, f, op, s, vs1)
                        if res:
                            s2.append((res[0], venc, penc, hkey, yh, model, float(fov), op, float(s), res[1:]))
    s2.sort(key=lambda x: x[0])
    log["stage2_full"] = [{"norm_rms": r, "vertex_enc": v, "pillar_enc": p, "height_key": hk, "yaw": list(y), "model": m,
                           "fov": fv, "orient": op, "m_per_unit": s, "q_kind_a_b": list(rest)}
                          for r, v, p, hk, y, m, fv, op, s, rest in s2[:log_top]]
    log["stage2_hypotheses_scored"] = len(s2)

    # ---------------- stage 3: continuous refinement of (fov, scale) on all views
    cands = []
    seen = set()
    for row in s2:
        k = row[1:5] + row[5:8]
        k = (row[1], row[2], row[3], row[4], row[5], row[7])
        if k in seen:
            continue
        seen.add(k)
        cands.append(row)
        if len(cands) >= 5:
            break
    refined = []
    for r0, venc, penc, hkey, yh, model, fov, op, s, rest in cands:
        def obj(x):
            fv, ls = x
            if not (20 < fv < 175):
                return 10.0
            res = full_residual(venc, penc, hkey, yh, model, C.focal(model, fv), op, math.exp(ls), views)
            return res[0] if res else 10.0
        if B.exhausted():
            x, fun = np.array([fov, math.log(s)]), r0
        else:
            out = minimize(obj, np.array([fov, math.log(s)]), method="Nelder-Mead",
                           options={"xatol": 1e-3, "fatol": 1e-7, "maxfev": 90, "initial_simplex": [[fov, math.log(s)], [fov + 4, math.log(s)], [fov, math.log(s) + 0.15]]})
            x, fun = out.x, float(out.fun)
        det = full_residual(venc, penc, hkey, yh, model, C.focal(model, x[0]), op, math.exp(x[1]), views)
        refined.append((fun, venc, penc, hkey, yh, model, float(x[0]), op, float(math.exp(x[1])), det[1:]))
        log["stage3_refine"].append({"norm_rms": fun, "vertex_enc": venc, "pillar_enc": penc, "height_key": hkey,
                                     "yaw": list(yh), "model": model, "fov": float(x[0]), "orient": op,
                                     "m_per_unit": float(math.exp(x[1])), "q_kind_a_b": list(det[1:])})
    refined.sort(key=lambda x: x[0])
    best = refined[0]
    fun, venc, penc, hkey, yh, model, fov, op, s, (q, kind, a, b) = best
    alts = [r for r in refined[1:] if r[0] <= fun * 1.05 + 1e-4]

    # ---------------- sentinel / max range interval
    th, ph = C.pixel_rays(model, C.focal(model, fov))
    rend = []
    for v in views:
        floor, pills, h = geometry(v, venc, penc, hkey)
        pos, yaw = pose_of(v, yh)
        az, el, ct = C.world_angles(th, ph, yaw)
        r, _, _ = G.raycast(floor, pills, h, pos, v["mount_h"] / s, az, el, B.counter)
        r = r.reshape(C.H, C.W) * s
        d = r if q == "range" else r * ct
        rend.append((r, C.encode_depth(d, kind, a, b, 0), C.image_op(np.asarray(v["obs"], float), op)))
    sent, max_m, max_lo, max_hi = None, None, 0.0, math.inf
    for val, n in sent_cands:
        errs, rin, rout = [], [], []
        for r, pred, o in rend:
            m = np.isclose(o, val)
            if m.any():
                errs.append(np.abs(pred[m] - val) / (np.abs(pred[m]) + np.abs(val) + 1e-9))
                rin.append(r[m])
            rout.append(r[~np.isclose(o, val)])
        e = float(np.median(np.concatenate(errs)))
        lo = float(np.max(np.concatenate(rout)))
        hi = float(np.min(np.concatenate(rin)))
        verdict = "codec explains it (ordinary extreme value)" if e < 0.05 else (
            "sentinel, range-separable" if hi >= lo else "unexplained constant, not range-separable")
        log["sentinel_tests"] = log.get("sentinel_tests", []) + [
            {"value": val, "count": n, "median_rel_err_under_codec": e, "max_valid_range_m": lo, "min_sentinel_range_m": hi, "verdict": verdict}]
        if e >= 0.05 and hi >= lo and sent is None:
            sent, max_lo, max_hi = val, lo, hi
            max_m = 0.5 * (lo + hi)
    sch_decoy = [k for k in keys["scalars"] if k != hkey]
    comps = {
        "parse_cad": {"floor_key": keys["floor"], "pillars_key": keys["pillars"], "height_key": hkey,
                      "decoy_key": sch_decoy[0] if sch_decoy else None, "vertex_enc": venc, "pillar_enc": penc},
        "decode_pose": {"pos_key": pkeys["pos"], "yaw_key": pkeys["yaw"], "unit": yh[0], "dir": yh[1], "zero_deg": yh[2]},
        "units": {"m_per_unit": s},
        "ray_model": {"model": model, "f": C.focal(model, fov), "fov_deg": fov},
        "orient": {"op": op},
        "depth_quantity": {"q": q},
        "encode": {"kind": kind, "a": a, "b": b},
        "range_limit": {"value": sent if max_m is not None else None, "max_m": max_m,
                        "max_m_interval": [max_lo, max_hi if math.isfinite(max_hi) else None]},
    }
    if sent is None:
        max_lo = float(max(np.max(r) for r, _, _ in rend))
    pillar_views = sum(1 for v in views if (v["cad"].get(keys["pillars"]) or []))
    meta = {
        "fit": {"norm_rms_all_views": fun, "n_views": len(views), "n_bundles": len(bundles),
                "budget_limit_ray_tests": budget_limit, "budget_used_ray_tests": B.counter.tests,
                "budget_exhausted": B.exhausted(), "wall_s": round(time.time() - t0, 2)},
        "unresolved_alternatives": [
            {"norm_rms": r[0], "vertex_enc": r[1], "pillar_enc": r[2], "height_key": r[3], "yaw": list(r[4]),
             "model": r[5], "fov": r[6], "orient": r[7], "m_per_unit": r[8], "q_kind_a_b": list(r[9])} for r in alts],
        "assumptions": [
            "camera optical axis level (pitch = roll = 0) -- generator prior, not learned",
            "geometry is a 2.5D extrusion with full-height box pillars -- generator prior",
            "operator families are those of the library; variants/parameters learned",
            "CAD frame is a gauge (not identifiable, not needed); mirror absorbed into orient",
            "quantisation of sensor values not modelled",
            "range limit: " + (f"sentinel {sent} beyond {max_m:.3f} m (interval {max_lo:.3f}..{max_hi:.3f})" if max_m is not None
                               else "no separable sentinel observed; no range limit modelled"),
        ],
        "identifiability_flags": {
            "vertex_enc_tie": len(vcands) > 1,
            "height_key_choices": len(keys["scalars"]),
            "views_with_pillars_in_cad": pillar_views,
            "sentinel_observed": sent is not None,
        },
        "dependencies": {"library": "alienballroom.conventions (operator library = privileged hypothesis space)",
                         "substrate": "alienballroom.geometry.raycast", "numpy": np.__version__},
        "search_log": log,
    }
    return Artifact(comps, meta)


# ------------------------------------------------------------------ grammar transfer
def inventory(artifacts):
    """Component inventory recovered from discovery artifacts (the 'grammar')."""
    inv = {k: [] for k in ("vertex_enc", "pillar_enc", "yaw", "units", "proj", "orient", "q", "enc", "limit")}
    def add(k, v):
        if v not in inv[k]:
            inv[k].append(v)
    for a in artifacts:
        c = a.c
        add("vertex_enc", c["parse_cad"]["vertex_enc"])
        add("pillar_enc", c["parse_cad"]["pillar_enc"])
        add("yaw", (c["decode_pose"]["unit"], c["decode_pose"]["dir"], c["decode_pose"]["zero_deg"]))
        add("units", round(c["units"]["m_per_unit"], 6))
        add("proj", (c["ray_model"]["model"], round(c["ray_model"]["f"], 6)))
        add("orient", c["orient"]["op"])
        add("q", c["depth_quantity"]["q"])
        add("enc", (c["encode"]["kind"], round(c["encode"]["a"], 9), round(c["encode"]["b"], 9)))
        add("limit", (c["range_limit"]["value"], c["range_limit"]["max_m"]))
    return inv


def fit_grammar(bundles, inv, budget_limit=4e8, image_ops_closed=True):
    """Identify a new combination using only recovered components: discrete
    selection, no continuous fitting. image_ops_closed: also allow the
    orientation group closure (all four flips), since flips compose."""
    t0 = time.time()
    B = Budget(budget_limit)
    views = flatten(bundles)
    keys = structural_keys(bundles[0]["cad"])
    pkeys = structural_pose_keys(views[0]["pose"])
    orients = ["id", "uflip", "vflip", "rot180"] if image_ops_closed else inv["orient"]
    scored = []
    obs = [np.asarray(v["obs"], float) for v in views]
    for venc, penc, hkey, yh, s, (model, f), op in itertools.product(
            inv["vertex_enc"], inv["pillar_enc"], keys["scalars"], inv["yaw"], inv["units"], inv["proj"], orients):
        if B.exhausted():
            break
        th, ph = C.pixel_rays(model, f)
        rs, cts = [], []
        for v in views:
            cad = v["cad"]
            floor = C.decode_vertices(cad[keys["floor"]], venc)
            pills = [C.decode_pillar(p, penc) for p in cad.get(keys["pillars"]) or []]
            pos = np.asarray(v["pose"][pkeys["pos"]], float)
            yaw = C.alien_yaw_to_frame(float(v["pose"][pkeys["yaw"]]), *yh)
            az, el, ct = C.world_angles(th, ph, yaw)
            r, _, _ = G.raycast(floor, pills, float(cad[hkey]), pos, v["mount_h"] / s, az, el, B.counter)
            rs.append(r.reshape(C.H, C.W) * s)
            cts.append(ct)
        for q in inv["q"]:
            for kind, a, b in inv["enc"]:
                for lim in inv["limit"]:
                    err = []
                    for r, ct, o in zip(rs, cts, obs):
                        d = r if q == "range" else r * ct
                        pred = C.encode_depth(d, kind, a, b, 0)
                        if lim[1] is not None:
                            pred = np.where(r > lim[1], lim[0], pred)
                        oo = C.image_op(o, op)
                        sc = np.abs(pred - oo) / (np.abs(oo) + 1e-6)
                        err.append(np.mean(np.where(np.isfinite(sc), np.minimum(sc, 1.0), 1.0)))
                    scored.append((float(np.mean(err)), venc, penc, hkey, yh, s, model, f, op, q, (kind, a, b), lim))
    scored.sort(key=lambda x: x[0])
    e, venc, penc, hkey, yh, s, model, f, op, q, enc, lim = scored[0]
    sd = [k for k in keys["scalars"] if k != hkey]
    comps = {
        "parse_cad": {"floor_key": keys["floor"], "pillars_key": keys["pillars"], "height_key": hkey,
                      "decoy_key": sd[0] if sd else None, "vertex_enc": venc, "pillar_enc": penc},
        "decode_pose": {"pos_key": pkeys["pos"], "yaw_key": pkeys["yaw"], "unit": yh[0], "dir": yh[1], "zero_deg": yh[2]},
        "units": {"m_per_unit": s},
        "ray_model": {"model": model, "f": f},
        "orient": {"op": op},
        "depth_quantity": {"q": q},
        "encode": {"kind": enc[0], "a": enc[1], "b": enc[2]},
        "range_limit": {"value": lim[0], "max_m": lim[1]},
    }
    ties = [x for x in scored if x[0] <= e + 1e-9]
    names = ["vertex_enc", "pillar_enc", "height_key", "yaw", "units", "proj", "proj_f", "orient", "q", "enc", "limit"]
    unidentified = sorted({names[i - 1] for x in ties for i in range(1, 12) if x[i] != scored[0][i]})
    ties = ties[1:20]
    meta = {"fit": {"mean_rel_err": e, "hypotheses_scored": len(scored), "budget_used_ray_tests": B.counter.tests,
                    "budget_limit_ray_tests": budget_limit, "wall_s": round(time.time() - t0, 2), "n_views": len(views)},
            "unresolved_alternatives": [{"err": x[0], "vertex_enc": x[1], "pillar_enc": x[2], "height_key": x[3], "yaw": list(x[4]),
                                         "m_per_unit": x[5], "model": x[6], "orient": x[8], "q": x[9], "enc": list(x[10]),
                                         "limit": list(x[11])} for x in ties],
            "unidentified_families_from_calibration": unidentified,
            "assumptions": ["new convention is a recombination of components recovered in discovery",
                            "no continuous parameters refit",
                            "families listed as unidentified were chosen by enumeration order, not evidence"],
            "search_log": {"top": [{"err": x[0], "orient": x[8], "q": x[9], "enc": list(x[10]), "yaw": list(x[4]), "m_per_unit": x[5],
                                    "model": x[6]} for x in scored[:30]]}}
    return Artifact(comps, meta)


def fit_monolithic(bundles, artifacts):
    """Transfer a whole discovery artifact unchanged: pick the one that best
    explains the calibration view. Tests whether a non-compositional
    artifact survives a new combination."""
    views = flatten(bundles)
    best = None
    for i, a in enumerate(artifacts):
        b = Artifact(a.c)
        errs = []
        for v in views:
            try:
                pred, _ = b.forward(v["cad"], v["pose"], v["mount_h"])
                o = np.asarray(v["obs"], float)
                sc = np.abs(pred - o) / (np.abs(o) + 1e-6)
                errs.append(float(np.mean(np.where(np.isfinite(sc), np.minimum(sc, 1.0), 1.0))))
            except Exception:
                errs.append(1.0)
        e = float(np.mean(errs))
        if best is None or e < best[0]:
            best = (e, i)
    a = Artifact(artifacts[best[1]].c, {"fit": {"mean_rel_err": best[0], "source_artifact_index": best[1]},
                                         "assumptions": ["the new convention equals one discovered convention"]})
    return a
