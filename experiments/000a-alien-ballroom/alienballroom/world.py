"""Procedural worlds, conventions and splits.

Everything here is generator-side. Agent-visible packets are produced by
packet.py and never include canonical geometry, convention ids or answers
for query items.
"""
from __future__ import annotations

import itertools
import math

import numpy as np
from scipy import ndimage

from . import conventions as C
from . import geometry as G

FAMILY_SPECS = {
    # cells of 0.5 m; nx, ny ranges; bites; height range; pillars
    "small": dict(cell=0.5, nx=(6, 12), ny=(6, 12), bites=(0, 2), bite=(2, 4), h=(2.6, 3.2), pillars=(0, 1), psize=(0.4, 0.8)),
    "medium": dict(cell=0.5, nx=(11, 16), ny=(10, 15), bites=(0, 2), bite=(2, 4), h=(2.8, 3.4), pillars=(2, 3), psize=(0.9, 1.5)),
    "hall": dict(cell=0.5, nx=(26, 40), ny=(8, 14), bites=(0, 2), bite=(2, 4), h=(2.6, 3.4), pillars=(1, 2), psize=(0.4, 0.8)),
    "ballroom": dict(cell=0.5, nx=(30, 46), ny=(24, 38), bites=(2, 5), bite=(4, 10), h=(5.0, 8.0), pillars=(4, 12), psize=(0.6, 1.0)),
}


# ------------------------------------------------------------------ rooms
def _carve_mask(rng, spec):
    nx = int(rng.integers(*spec["nx"], endpoint=True))
    ny = int(rng.integers(*spec["ny"], endpoint=True))
    m = np.ones((nx, ny), bool)
    for _ in range(int(rng.integers(*spec["bites"], endpoint=True))):
        bw = int(rng.integers(*spec["bite"], endpoint=True))
        bh = int(rng.integers(*spec["bite"], endpoint=True))
        side = rng.integers(4)
        if side == 0:
            x0, y0 = int(rng.integers(0, max(nx - bw, 1))), 0
        elif side == 1:
            x0, y0 = int(rng.integers(0, max(nx - bw, 1))), ny - bh
        elif side == 2:
            x0, y0 = 0, int(rng.integers(0, max(ny - bh, 1)))
        else:
            x0, y0 = nx - bw, int(rng.integers(0, max(ny - bh, 1)))
        m[max(x0, 0):x0 + bw, max(y0, 0):y0 + bh] = False
    return m


def _mask_ok(m):
    if m.sum() < 0.4 * m.size:
        return False
    lab, n = ndimage.label(m)
    if n != 1:
        return False
    a, b, c, d = m[:-1, :-1], m[1:, :-1], m[:-1, 1:], m[1:, 1:]
    pinch = (a & d & ~b & ~c) | (b & c & ~a & ~d)
    return not pinch.any()


def _pillar_ok(box, floor, pillars, margin):
    x0, y0, x1, y1 = box
    pts = np.array([[x0 - margin, y0 - margin], [x1 + margin, y0 - margin],
                    [x1 + margin, y1 + margin], [x0 - margin, y1 + margin],
                    [(x0 + x1) / 2, y0 - margin], [(x0 + x1) / 2, y1 + margin],
                    [x0 - margin, (y0 + y1) / 2], [x1 + margin, (y0 + y1) / 2]])
    if not G.points_in_polygon(pts, floor).all():
        return False
    for (a, b, c, d) in pillars:
        if not (x1 + margin < a or c + margin < x0 or y1 + margin < b or d + margin < y0):
            return False
    return True


def _asymmetric(floor, pillars, tol=0.93):
    lo = np.min(floor, 0)
    hi = np.max(floor, 0)
    xs = np.arange(lo[0] + 0.05, hi[0], 0.1)
    ys = np.arange(lo[1] + 0.05, hi[1], 0.1)
    m = G.free_space_mask(floor, pillars, xs, ys)
    cands = [m[::-1, :], m[:, ::-1], m[::-1, ::-1]]
    if m.shape[0] == m.shape[1]:
        t = m.T
        cands += [t, t[::-1, :], t[:, ::-1], t[::-1, ::-1]]
    for c in cands:
        if c.shape == m.shape:
            iou = (c & m).sum() / max((c | m).sum(), 1)
            if iou > tol:
                return False
    return True


def gen_room(rng, family: str, require_asymmetric=False, tries=200):
    spec = FAMILY_SPECS[family]
    for _ in range(tries):
        m = _carve_mask(rng, spec)
        if not _mask_ok(m):
            continue
        floor = G.mask_to_polygon(m, spec["cell"])
        if floor is None or len(floor) < 4:
            continue
        lo, hi = floor.min(0), floor.max(0)
        pillars = []
        npill = int(rng.integers(*spec["pillars"], endpoint=True))
        if family == "ballroom":
            pillars = _colonnade(rng, floor, spec, npill)
        else:
            for _ in range(npill * 30):
                if len(pillars) >= npill:
                    break
                w = rng.uniform(*spec["psize"])
                d = rng.uniform(*spec["psize"])
                x0 = rng.uniform(lo[0], hi[0] - w)
                y0 = rng.uniform(lo[1], hi[1] - d)
                box = (x0, y0, x0 + w, y0 + d)
                if _pillar_ok(box, floor, pillars, 0.8):
                    pillars.append(tuple(float(v) for v in box))
        if require_asymmetric and not _asymmetric(floor, pillars):
            continue
        height = float(rng.uniform(*spec["h"]))
        return {"family": family, "floor": floor.tolist(), "pillars": pillars, "height": height}
    raise RuntimeError("room generation failed")


def _colonnade(rng, floor, spec, n):
    lo, hi = np.min(floor, 0), np.max(floor, 0)
    pillars = []
    sx, sy = rng.uniform(3.5, 5.5), rng.uniform(3.5, 5.5)
    ox, oy = rng.uniform(2.5, 4.0), rng.uniform(2.5, 4.0)
    for x in np.arange(lo[0] + ox, hi[0] - 2.0, sx):
        for y in np.arange(lo[1] + oy, hi[1] - 2.0, sy):
            if len(pillars) >= n:
                break
            s = rng.uniform(*spec["psize"])
            box = (float(x), float(y), float(x + s), float(y + s))
            if _pillar_ok(box, floor, pillars, 1.0):
                pillars.append(box)
    return pillars


def gen_pose(rng, scene, clearance=0.5, tries=500):
    floor = np.asarray(scene["floor"])
    lo, hi = floor.min(0), floor.max(0)
    ang = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    for _ in range(tries):
        p = rng.uniform(lo, hi)
        ring = p + clearance * np.stack([np.cos(ang), np.sin(ang)], 1)
        pts = np.vstack([p, ring])
        if not G.points_in_polygon(pts, floor).all():
            continue
        bad = False
        for (x0, y0, x1, y1) in scene["pillars"]:
            if ((pts[:, 0] > x0 - 0.05) & (pts[:, 0] < x1 + 0.05) & (pts[:, 1] > y0 - 0.05) & (pts[:, 1] < y1 + 0.05)).any():
                bad = True
                break
        if bad:
            continue
        return {"pose": {"x": float(p[0]), "y": float(p[1]), "yaw": float(rng.uniform(-np.pi, np.pi))},
                "mount_h": float(rng.uniform(1.2, 1.7))}
    raise RuntimeError("pose sampling failed")


# ------------------------------------------------------------------ render
def render_canonical(scene, view, conv, counter=None):
    pv = C.variant(conv, "proj")
    th, ph = C.pixel_rays(pv["model"], C.focal(pv["model"], pv["fov_deg"]))
    az, el, ct = C.world_angles(th, ph, view["pose"]["yaw"])
    r, sid, hd = G.raycast(scene["floor"], scene["pillars"], scene["height"],
                           (view["pose"]["x"], view["pose"]["y"]), view["mount_h"], az, el, counter)
    return r.reshape(C.H, C.W), sid.reshape(C.H, C.W), ct, az, el, hd


def render_alien(scene, view, conv):
    r, sid, ct, *_ = render_canonical(scene, view, conv)
    return C.sensor_image(r, sid, ct, conv)


def identifiability_evidence(scene, views, conv):
    """Qualification gate for a discovery bundle: every family must have
    something to act on (walls, floor, ceiling, a pillar, a sentinel pixel,
    and a scalar height distinct from the decoy)."""
    sids = []
    for v in views:
        _, sid = render_alien(scene, v, conv)
        sids.append(sid)
    s = np.concatenate([x.ravel() for x in sids])
    return {"wall": bool(((s >= 0) & (s < 1000)).any()), "floor": bool((s == G.FLOOR).any()),
            "ceiling": bool((s == G.CEIL).any()), "pillar": bool((s >= 1000).any()),
            "sentinel": bool((s == G.NONE).any()), "pillar_in_cad": len(scene["pillars"]) > 0}


# ------------------------------------------------------------------ conventions
def sample_discovery_conventions(rng, n=4):
    convs = [dict() for _ in range(n)]
    for fam, pool in C.POOLS.items():
        k = len(pool)
        slots = list(rng.permutation(k))
        while len(slots) < n:
            slots.append(int(rng.integers(k)))
        slots = slots[:n] if k >= n else slots
        for c, v in zip(convs, rng.permutation(slots)):
            c[fam] = int(v)
    return convs


def _cooccur(convs):
    s = set()
    for c in convs:
        for a, b in itertools.combinations(C.FAMILIES, 2):
            s.add((a, c[a], b, c[b]))
    return s


def sample_combo_conventions(rng, disc, n=3, min_hamming=4, exclude=()):
    seen = _cooccur(disc)
    out = []
    banned = [tuple(c[f] for f in C.FAMILIES) for c in list(disc) + list(exclude)]
    while len(out) < n:
        c = {f: int(rng.integers(len(p))) for f, p in C.POOLS.items()}
        t = tuple(c[f] for f in C.FAMILIES)
        if t in banned:
            continue
        if min(sum(a != b for a, b in zip(t, d)) for d in banned) < min_hamming:
            continue
        novel_pairs = [(a, c[a], b, c[b]) for a, b in itertools.combinations(C.FAMILIES, 2)
                       if (a, c[a], b, c[b]) not in seen]
        if not novel_pairs:
            continue
        banned.append(t)
        out.append(c)
    return out


# ------------------------------------------------------------------ T5 ambiguity
def gen_ambiguity_scene(rng, conv, n_views=3, cell=0.1, tries=60):
    """Two geometries (G1, G2 = G1 + hidden pillar) that render identically
    from every supplied view. Verified by exact re-render."""
    for _ in range(tries):
        scene = gen_room(rng, "medium")
        if len(scene["pillars"]) < 2:
            continue
        views = [gen_pose(rng, scene) for _ in range(n_views)]
        floor = np.asarray(scene["floor"])
        lo, hi = floor.min(0), floor.max(0)
        xs = np.arange(lo[0] + cell / 2, hi[0], cell)
        ys = np.arange(lo[1] + cell / 2, hi[1], cell)
        interior = G.free_space_mask(floor, scene["pillars"], xs, ys)
        obs = np.zeros_like(interior)
        for v in views:
            r, sid, ct, az, el, hd = render_canonical(scene, v, conv)
            maxh = C.variant(conv, "sentinel")["max_m"]
            obs |= G.observed_free((v["pose"]["x"], v["pose"]["y"]), az, el,
                                   np.minimum(hd.ravel(), maxh * np.cos(el.ravel())), xs, ys, cell)
        unobs = interior & ~obs
        # hidden pillar: square fully inside unobserved interior, 2-cell margin
        for side in (0.8, 0.6, 0.45):
            k = int(round(side / cell)) + 4
            er = ndimage.binary_erosion(unobs, structure=np.ones((k, k)), border_value=0)
            if er.any():
                ii, jj = np.nonzero(er)
                pick = int(rng.integers(len(ii)))
                cx, cy = xs[ii[pick]], ys[jj[pick]]
                box = (float(cx - side / 2), float(cy - side / 2), float(cx + side / 2), float(cy + side / 2))
                g2 = dict(scene, pillars=list(scene["pillars"]) + [box])
                same = True
                for v in views:
                    r1, s1, *_ = render_canonical(scene, v, conv)
                    r2, s2, *_ = render_canonical(g2, v, conv)
                    if not (np.allclose(r1, r2, rtol=0, atol=1e-9) and np.array_equal(s1, s2)):
                        same = False
                        break
                if same:
                    return {
                        "scene": scene, "alt_scene": g2, "views": views, "hidden_box": box,
                        "grid": {"x0": float(xs[0]), "y0": float(ys[0]), "nx": len(xs), "ny": len(ys), "cell": cell},
                        "interior": interior, "observed": obs,
                        "verification": {"identical_render_all_views": True, "n_views": n_views,
                                         "unobserved_interior_fraction": float(unobs.sum() / max(interior.sum(), 1))},
                    }
    raise RuntimeError("ambiguity scene generation failed")


# ------------------------------------------------------------------ splits
DISCOVERY_SEED = 20261219  # public: discovery conventions + discovery bundles
DEV_QUERY_SEED = 20261220  # public: development queries and dev combo conventions
# Final query seed: never in the repository. See make_final_seed.py.


def build_discovery(seed=DISCOVERY_SEED, n_disc_conv=4):
    ss = np.random.SeedSequence(seed)
    r_conv, r_disc = [np.random.default_rng(s) for s in ss.spawn(2)]
    disc = sample_discovery_conventions(r_conv, n_disc_conv)
    out = []
    for ci, conv in enumerate(disc):
        bundles = []
        while len(bundles) < 5:
            sc = gen_room(r_disc, "hall", require_asymmetric=True)
            views = [gen_pose(r_disc, sc) for _ in range(3)]
            ev = identifiability_evidence(sc, views, conv)
            if all(ev.values()):
                bundles.append({"scene": sc, "views": views, "decoy": int(r_disc.integers(1, 400)), "evidence": ev})
        out.append({"conv": ci, "bundles": bundles})
    return disc, out


def build_queries(disc, query_seed, n_combo=3, exclude_combos=(), scale=1.0):
    ss = np.random.SeedSequence(query_seed)
    r_conv, r_q, r_t5, r_combo = [np.random.default_rng(s) for s in ss.spawn(4)]
    combos = sample_combo_conventions(r_conv, disc, n_combo, exclude=exclude_combos)
    n = lambda k: max(1, int(round(k * scale)))
    room_queries, combo_q = [], []
    for ci, conv in enumerate(disc):
        q = {"conv": ci, "t1": [], "t3": [], "t5": []}
        for fam, nr, nv in (("small", n(4), 2), ("ballroom", n(2), 3)):
            for _ in range(nr):
                sc = gen_room(r_q, fam)
                for _ in range(nv):
                    q["t1"].append({"scene": sc, "view": gen_pose(r_q, sc), "decoy": int(r_q.integers(1, 400))})
        for fam, nr, nv in (("small", n(2), 4), ("ballroom", 1, 6)):
            for _ in range(nr):
                sc = gen_room(r_q, fam)
                q["t3"].append({"scene": sc, "views": [gen_pose(r_q, sc) for _ in range(nv)],
                                "decoy": int(r_q.integers(1, 400))})
        for _ in range(n(2)):
            q["t5"].append(gen_ambiguity_scene(r_t5, conv))
        room_queries.append(q)
    for ci, conv in enumerate(combos):
        sc = gen_room(r_combo, "small", require_asymmetric=True)
        calib = {"scene": sc, "views": [gen_pose(r_combo, sc)], "decoy": int(r_combo.integers(1, 400))}
        q = {"conv": ci, "calibration": calib, "t1": [], "t3": []}
        for fam, nr, nv in (("small", n(2), 2), ("ballroom", 1, 3)):
            for _ in range(nr):
                sc = gen_room(r_combo, fam)
                for _ in range(nv):
                    q["t1"].append({"scene": sc, "view": gen_pose(r_combo, sc), "decoy": int(r_combo.integers(1, 400))})
        sc = gen_room(r_combo, "small")
        q["t3"].append({"scene": sc, "views": [gen_pose(r_combo, sc) for _ in range(4)], "decoy": int(r_combo.integers(1, 400))})
        combo_q.append(q)
    return combos, room_queries, combo_q


def build_split(which="dev", final_seed=None):
    disc, discovery = build_discovery()
    if which == "dev":
        combos, rq, cq = build_queries(disc, DEV_QUERY_SEED)
    elif which == "final":
        if final_seed is None:
            raise ValueError("final split needs the private seed")
        dev_combos, _, _ = build_queries(disc, DEV_QUERY_SEED)
        combos, rq, cq = build_queries(disc, final_seed, exclude_combos=dev_combos)
    else:
        raise ValueError(which)
    return {"which": which, "conventions": {"discovery": disc, "combo": combos},
            "discovery": discovery, "room_queries": rq, "combo": cq}
