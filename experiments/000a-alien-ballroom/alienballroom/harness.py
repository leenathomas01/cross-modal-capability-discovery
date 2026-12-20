"""Episode construction (agent-visible views of the split) and evaluation."""
from __future__ import annotations

import json
import traceback

import numpy as np

from . import conventions as C
from . import scoring as SC
from . import world as W


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def alien_bundle(b, conv, obs_from=None):
    """Agent-visible paired example. obs_from: another bundle whose
    observations are substituted (shuffled-pair control)."""
    src = obs_from or b
    return {"cad": C.encode_cad(b["scene"], conv, b["decoy"]),
            "views": [{"pose": C.encode_pose(v["pose"], conv), "mount_h": v["mount_h"],
                       "obs": W.render_alien(src["scene"], sv, conv)[0]}
                      for v, sv in zip(b["views"], src["views"])]}


def alien_views(scene, views, conv):
    return [{"pose": C.encode_pose(v["pose"], conv), "mount_h": v["mount_h"],
             "obs": W.render_alien(scene, v, conv)[0]} for v in views]


def _err(e):
    return f"{type(e).__name__}: {e}"


def eval_t1(art, items, conv):
    rows = []
    for it in items:
        true_obs, true_sid = W.render_alien(it["scene"], it["view"], conv)
        cad = C.encode_cad(it["scene"], conv, it["decoy"])
        pose = C.encode_pose(it["view"]["pose"], conv)
        try:
            po, ps = art.forward(cad, pose, it["view"]["mount_h"])
            r1 = SC.score_t1(po, true_obs, conv)
            r2 = SC.score_t2(ps, true_sid)
        except Exception as e:
            r1, r2 = {"primary": 0.0, "error": _err(e)}, {"primary": 0.0, "error": _err(e)}
        rows.append({"family": it["scene"]["family"], "t1": r1, "t2": r2})
    return rows


_ORACLE_T3 = {}


def oracle_t3_iou(it, conv):
    """T3 reference: the oracle's IoU on this item, i.e. what the harness's
    own reconstructor achieves with perfectly known conventions. It is the
    ceiling of the *reference reconstructor*, not of the task (see
    PROTOCOL.md, T3 oracle limitation)."""
    from .artifact import oracle_artifact
    key = id(it)
    if key not in _ORACLE_T3:
        try:
            cad = oracle_artifact(conv).reverse(alien_views(it["scene"], it["views"], conv))
            _ORACLE_T3[key] = SC.score_t3(cad, it["scene"], conv)["primary"]
        except Exception:
            _ORACLE_T3[key] = None
    return _ORACLE_T3[key]


def eval_t3(art, items, conv):
    rows = []
    for it in items:
        try:
            cad = art.reverse(alien_views(it["scene"], it["views"], conv))
            r = SC.score_t3(cad, it["scene"], conv)
        except Exception as e:
            r = {"primary": 0.0, "error": _err(e)}
        o = oracle_t3_iou(it, conv)
        r["oracle_reconstructor_iou"] = o
        r["oracle_relative"] = (r["primary"] / o) if o else None
        rows.append({"family": it["scene"]["family"], "t3": r})
    return rows


def eval_t5(art, items, conv, confident=False):
    rows = []
    for it in items:
        try:
            pts, _ = SC.t5_query(it, conv)
            lab = art.ambiguity(alien_views(it["scene"], it["views"], conv), pts, confident=confident) if confident \
                else art.ambiguity(alien_views(it["scene"], it["views"], conv), pts)
            r = SC.score_t5(lab, it, conv)
        except Exception as e:
            r = {"primary": 0.0, "error": _err(e)}
        r["verification"] = it["verification"]
        rows.append({"t5": r})
    return rows


def mean_primary(rows, task, family=None):
    v = [r[task]["primary"] for r in rows if family is None or r.get("family") == family]
    return float(np.mean(v)) if v else None


class ConstantT5:
    """T5 controls: label every query point the same way."""

    def __init__(self, label):
        self.label = label

    def ambiguity(self, views, pts, confident=False):
        return np.full(len(pts), self.label, dtype=object)


def errors(rows):
    out = []
    for r in rows:
        for k, v in r.items():
            if isinstance(v, dict) and "error" in v:
                out.append(v["error"])
    return sorted(set(out))
