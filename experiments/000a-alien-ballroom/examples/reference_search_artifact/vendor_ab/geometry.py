"""Canonical geometry: 2.5D rooms (rectilinear floor polygon extruded to a
flat ceiling, full-height rectangular pillars), exact raycasting and
free-space visibility.

Canonical frame: metres, right-handed, z up, floor at z=0.
Surface ids: walls 0..n-1 (edge i = floor[i] -> floor[i+1]),
pillars 1000+j, floor -1, ceiling -2, beyond range -9.
"""
from __future__ import annotations

import numpy as np

FLOOR, CEIL, NONE = -1, -2, -9
PILLAR_BASE = 1000


# ---------------------------------------------------------------- polygons
def mask_to_polygon(mask: np.ndarray, cell: float, origin=(0.0, 0.0)):
    """Trace the outer boundary of a binary grid mask (mask[i, j]: i = x
    index, j = y index) into a CCW rectilinear polygon. Returns None if the
    boundary cannot be traced as one simple loop."""
    m = np.pad(mask.astype(bool), 1)
    nx, ny = m.shape
    edges = {}
    ii, jj = np.nonzero(m)
    for i, j in zip(ii, jj):
        if not m[i, j - 1]:
            edges.setdefault((i, j), []).append((i + 1, j))
        if not m[i + 1, j]:
            edges.setdefault((i + 1, j), []).append((i + 1, j + 1))
        if not m[i, j + 1]:
            edges.setdefault((i + 1, j + 1), []).append((i, j + 1))
        if not m[i - 1, j]:
            edges.setdefault((i, j + 1), []).append((i, j))
    loops = []
    while edges:
        start = next(iter(edges))
        loop = [start]
        cur = start
        while True:
            nxts = edges.get(cur)
            if not nxts:
                break
            nxt = nxts.pop()
            if not nxts:
                del edges[cur]
            cur = nxt
            if cur == start:
                break
            loop.append(cur)
            if len(loop) > 100000:
                return None
        loops.append(loop)
    best, best_a = None, 0.0
    for loop in loops:
        p = np.array(loop, float)
        a = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
        if a > best_a:
            best, best_a = p, a
    if best is None:
        return None
    # merge collinear vertices
    keep = []
    n = len(best)
    for k in range(n):
        a, b, c = best[k - 1], best[k], best[(k + 1) % n]
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cross) > 1e-9:
            keep.append(b)
    poly = np.array(keep) - 1.0  # undo pad
    return poly * cell + np.asarray(origin, float)


def polygon_area(poly) -> float:
    p = np.asarray(poly, float)
    return 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


def points_in_polygon(pts, poly) -> np.ndarray:
    pts = np.asarray(pts, float)
    poly = np.asarray(poly, float)
    x, y = pts[:, 0], pts[:, 1]
    inside = np.zeros(len(pts), bool)
    n = len(poly)
    for k in range(n):
        x0, y0 = poly[k]
        x1, y1 = poly[(k + 1) % n]
        cond = (y0 > y) != (y1 > y)
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
        inside ^= cond & (x < xint)
    return inside


def free_space_mask(floor, pillars, xs, ys) -> np.ndarray:
    """Rasterise room-minus-pillars at grid centres xs (nx,), ys (ny,)."""
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    pts = np.stack([X.ravel(), Y.ravel()], 1)
    inside = points_in_polygon(pts, floor)
    for (x0, y0, x1, y1) in pillars:
        inside &= ~((pts[:, 0] >= x0) & (pts[:, 0] <= x1) & (pts[:, 1] >= y0) & (pts[:, 1] <= y1))
    return inside.reshape(X.shape)


# ---------------------------------------------------------------- raycast
def room_segments(floor, pillars):
    segs, ids = [], []
    floor = np.asarray(floor, float)
    n = len(floor)
    for i in range(n):
        segs.append((*floor[i], *floor[(i + 1) % n]))
        ids.append(i)
    for j, (x0, y0, x1, y1) in enumerate(pillars):
        c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for k in range(4):
            segs.append((*c[k], *c[(k + 1) % 4]))
            ids.append(PILLAR_BASE + j)
    return np.array(segs, float).reshape(-1, 4), np.array(ids, int)


class RayCounter:
    """Counts ray-segment tests; the matched compute budget for solver arms."""

    def __init__(self):
        self.tests = 0


GLOBAL_COUNTER = RayCounter()


def raycast(floor, pillars, height, origin, cam_h, az, el, counter: RayCounter | None = None):
    """Exact raycast. az, el: arrays of ray azimuth/elevation (radians).
    Returns range r (same units as geometry), surface id array, and the
    horizontal distance travelled to the hit."""
    segs, ids = room_segments(floor, pillars)
    az = np.asarray(az, float).ravel()
    el = np.asarray(el, float).ravel()
    (counter or GLOBAL_COUNTER).tests += az.size * len(segs)
    dx, dy = np.cos(az)[:, None], np.sin(az)[:, None]
    p = segs[None, :, :2]
    e = segs[None, :, 2:] - segs[None, :, :2]
    w = p - np.asarray(origin, float)[None, None, :]
    den = dx * e[..., 1] - dy * e[..., 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (w[..., 0] * e[..., 1] - w[..., 1] * e[..., 0]) / den
        u = (w[..., 0] * dy - w[..., 1] * dx) / den
    ok = (np.abs(den) > 1e-12) & (t > 1e-9) & (u >= -1e-9) & (u <= 1 + 1e-9)
    t = np.where(ok, t, np.inf)
    k = np.argmin(t, axis=1)
    s = t[np.arange(len(az)), k]
    sid = ids[k].copy()
    ce, se = np.cos(el), np.sin(el)
    r_wall = s / ce
    z = cam_h + r_wall * se
    r = r_wall.copy()
    floor_hit = (z < 0) & (se < 0)
    ceil_hit = (z > height) & (se > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(floor_hit, cam_h / -se, r)
        r = np.where(ceil_hit, (height - cam_h) / se, r)
    sid = np.where(floor_hit, FLOOR, sid)
    sid = np.where(ceil_hit, CEIL, sid)
    sid = np.where(np.isfinite(s), sid, NONE)
    return r, sid, r * ce


def observed_free(origin, az, el, hdist, xs, ys, cell, max_h=None):
    """Grid cells (centres xs, ys) crossed horizontally by any ray before its
    hit. Pillars are full height, so any such cell provably holds no pillar."""
    nx, ny = len(xs), len(ys)
    free = np.zeros((nx, ny), bool)
    az = np.asarray(az).ravel()
    hdist = np.asarray(hdist).ravel()
    if max_h is not None:
        hdist = np.minimum(hdist, max_h)
    step = cell * 0.25
    x0, y0 = xs[0] - cell / 2, ys[0] - cell / 2
    for a, d in zip(az, hdist):
        if not np.isfinite(d) or d <= 0:
            continue
        ts = np.arange(0.0, max(d - cell * 0.75, 0.0), step)
        px = origin[0] + ts * np.cos(a)
        py = origin[1] + ts * np.sin(a)
        ii = np.floor((px - x0) / cell).astype(int)
        jj = np.floor((py - y0) / cell).astype(int)
        good = (ii >= 0) & (ii < nx) & (jj >= 0) & (jj < ny)
        free[ii[good], jj[good]] = True
    return free
