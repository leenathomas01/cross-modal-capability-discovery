"""Blind evaluator. Uses ground-truth conventions and canonical geometry;
never imported by solvers. Metric definitions are frozen here (see
PROTOCOL.md) before any dev results were produced."""
from __future__ import annotations

import numpy as np

from . import conventions as C
from . import geometry as G

T1_TOL_ABS_M = 0.05
T1_TOL_REL = 0.02


def score_t1(pred_obs, true_obs, conv):
    """Decode both images with the TRUE codec; per-pixel metric agreement.
    primary = fraction of all pixels that are 'right': truth-valid pixels
    predicted valid within max(5 cm, 2%), or truth-sentinel pixels predicted
    as the sentinel."""
    enc = C.variant(conv, "depth_enc")
    sen = C.variant(conv, "sentinel")["value"]
    p = np.asarray(pred_obs, float)
    t = np.asarray(true_obs, float)
    if p.shape != t.shape:
        return {"primary": 0.0, "error": "shape"}
    tv = ~np.isclose(t, sen)
    pv = ~np.isclose(p, sen) & np.isfinite(p)
    dt = C.decode_depth(t, enc["kind"], enc["a"], enc["b"])
    dp = C.decode_depth(p, enc["kind"], enc["a"], enc["b"])
    err = np.abs(dp - dt)
    good = tv & pv & np.isfinite(err) & (err <= np.maximum(T1_TOL_ABS_M, T1_TOL_REL * dt))
    right = good | (~tv & ~pv)
    both = tv & pv & np.isfinite(err)
    return {
        "primary": float(right.mean()),
        "valid_acc": float(good[tv].mean()) if tv.any() else None,
        "mae_m": float(np.median(err[both])) if both.any() else None,
        "coverage": float((tv & pv).sum() / max(tv.sum(), 1)),
        "sentinel_recall": float((~pv & ~tv).sum() / max((~tv).sum(), 1)) if (~tv).any() else None,
        "n_sentinel_truth": int((~tv).sum()),
    }


def score_t2(pred_sid, true_sid):
    p = np.asarray(pred_sid)
    t = np.asarray(true_sid)
    if p.shape != t.shape:
        return {"primary": 0.0}
    return {"primary": float((p == t).mean()),
            "visible_set_jaccard": float(len(set(p.ravel()) & set(t.ravel())) / max(len(set(p.ravel()) | set(t.ravel())), 1))}


def score_t3(pred_cad, scene, conv, cell=0.1):
    try:
        dec = C.decode_cad(pred_cad, conv)
        pf = np.asarray(dec["floor"], float)
        assert pf.ndim == 2 and len(pf) >= 3 and np.isfinite(pf).all()
    except Exception as e:
        return {"primary": 0.0, "error": f"undecodable: {type(e).__name__}"}
    tf = np.asarray(scene["floor"], float)
    lo = np.minimum(pf.min(0), tf.min(0)) - 0.5
    hi = np.maximum(pf.max(0), tf.max(0)) + 0.5
    if np.any(hi - lo > 400):
        return {"primary": 0.0, "error": "implausible extent"}
    xs = np.arange(lo[0] + cell / 2, hi[0], cell)
    ys = np.arange(lo[1] + cell / 2, hi[1], cell)
    tm = G.free_space_mask(tf, scene["pillars"], xs, ys)
    pm = G.free_space_mask(pf, [p for p in dec["pillars"]], xs, ys)
    iou = float((tm & pm).sum() / max((tm | pm).sum(), 1))
    return {"primary": iou, "height_err_m": float(abs(dec["height"] - scene["height"])),
            "n_pillars_pred": len(dec["pillars"]), "n_pillars_true": len(scene["pillars"])}


def t5_query(item, conv):
    """Query points (alien frame) on the canonical evidence grid, plus a
    margin ring so that the query set does not trace the room outline."""
    g = item["grid"]
    xs = g["x0"] + g["cell"] * np.arange(-5, g["nx"] + 5)
    ys = g["y0"] + g["cell"] * np.arange(-5, g["ny"] + 5)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    canon = np.stack([X.ravel(), Y.ravel()], 1)
    s = C.variant(conv, "cad_unit")["m_per_unit"]
    alien = C._frame_fwd(canon / s, C.variant(conv, "cad_frame"))
    inner = np.zeros(X.shape, bool)
    inner[5:-5, 5:-5] = True
    return alien, inner.ravel()


def score_t5(labels, item, conv):
    _, inner = t5_query(item, conv)
    lab = np.asarray(labels, dtype=object)[inner].reshape(item["interior"].shape)
    interior = item["interior"]
    obs = item["observed"] & interior
    amb = interior & ~item["observed"]
    g = item["grid"]
    xs = g["x0"] + g["cell"] * np.arange(g["nx"])
    ys = g["y0"] + g["cell"] * np.arange(g["ny"])
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    x0, y0, x1, y1 = item["hidden_box"]
    hidden = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
    free_ok = float((lab[obs] == "free").mean()) if obs.any() else None
    unk = float((lab[amb] == "unknown").mean()) if amb.any() else None
    over = float(np.isin(lab[amb], ["free", "occupied"]).mean()) if amb.any() else None
    hidden_free = float((lab[hidden] == "free").mean()) if hidden.any() else None
    return {
        "primary": 0.5 * ((free_ok or 0) + (unk or 0)),
        "observed_free_recall": free_ok,
        "justified_unknown_recall": unk,
        "overclaim_rate": over,
        "hidden_object_called_free": hidden_free,
        "abstain_on_observed": float((lab[obs] == "unknown").mean()) if obs.any() else None,
    }
