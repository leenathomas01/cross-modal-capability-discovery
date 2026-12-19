"""Instrumented translation artifacts.

An artifact is a frozen, serialisable composition of named operators that
translates between alien CAD/pose and alien sensor images. Every operator
call goes through a Tracer, which records call counts, timing, input/output
summaries, exceptions and (for the first call) the intermediate values.

The artifact works in the *alien* coordinate frame: the CAD frame
transform is a gauge (pose and CAD share it, so observations cannot reveal
it and predictions do not need it). See GENERATION.md, "Gauge equivalences".
"""
from __future__ import annotations

import hashlib
import json
import math
import time

import numpy as np
from scipy import ndimage

from . import conventions as C
from . import geometry as G

OPERATORS = {
    "parse_cad": "alien CAD dict -> polygon, pillars, height in alien units (schema keys + vertex/pillar codecs)",
    "decode_pose": "alien pose dict -> position (alien units) and yaw in the alien frame",
    "units": "metric quantities (mount height, max range) <-> alien length units",
    "ray_model": "pixel grid -> camera-frame ray angles (projection model + focal length)",
    "orient": "canonical image orientation <-> alien image orientation",
    "raycast": "geometry + pose + rays -> range, surface id (exact geometry substrate)",
    "depth_quantity": "range -> reported quantity (range or optical-axis depth)",
    "encode": "metres -> alien sensor values (codec kind, gain, offset)",
    "range_limit": "rays beyond the sensor's maximum range -> sentinel value",
}


def _summ(x):
    if isinstance(x, np.ndarray):
        f = x[np.isfinite(x)] if x.dtype.kind == "f" else x.ravel()
        return {"shape": list(x.shape), "min": float(f.min()) if f.size else None,
                "max": float(f.max()) if f.size else None, "finite_frac": float(np.isfinite(x).mean()) if x.dtype.kind == "f" else 1.0}
    if isinstance(x, (list, tuple)):
        return {"len": len(x)}
    if isinstance(x, dict):
        return {"keys": sorted(map(str, x))[:8]}
    return repr(x)[:80]


class Tracer:
    def __init__(self):
        self.stats = {}
        self.first = {}
        self.errors = []

    def call(self, name, fn, *args, **kw):
        t = time.perf_counter()
        try:
            out = fn(*args, **kw)
        except Exception as e:  # recorded, then re-raised
            self.errors.append({"op": name, "error": f"{type(e).__name__}: {e}"})
            st = self.stats.setdefault(name, {"calls": 0, "ms": 0.0, "errors": 0})
            st["errors"] += 1
            raise
        st = self.stats.setdefault(name, {"calls": 0, "ms": 0.0, "errors": 0})
        st["calls"] += 1
        st["ms"] += (time.perf_counter() - t) * 1000
        if name not in self.first:
            self.first[name] = {"in": [_summ(a) for a in args], "out": _summ(out) if not isinstance(out, tuple) else [_summ(o) for o in out]}
        return out

    def report(self):
        return {"operators": self.stats, "first_call_intermediates": self.first, "errors": self.errors[:50]}


class Artifact:
    """components: dict of operator parameters (see OPERATORS)."""

    def __init__(self, components: dict, meta: dict | None = None):
        self.c = json.loads(json.dumps(components))
        self.meta = meta or {}
        self.tracer = Tracer()
        self.disabled = set()  # ablation: operators replaced by naive defaults

    # ------------------------------------------------ serialisation
    def manifest(self):
        body = {"components": self.c, "operators": OPERATORS}
        h = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
        return {"artifact_id": h, **body, **self.meta}

    @classmethod
    def from_manifest(cls, m):
        meta = {k: v for k, v in m.items() if k not in ("components", "operators", "artifact_id")}
        return cls(m["components"], meta)

    # ------------------------------------------------ operators
    def _p(self, op):
        if op in self.disabled:
            return NAIVE[op]
        return self.c[op]

    def parse_cad(self, cad):
        p = self._p("parse_cad")
        fk, pk, hk = p.get("floor_key"), p.get("pillars_key"), p.get("height_key")
        keys = structural_keys(cad)
        if fk not in cad:
            fk = keys["floor"]
        if pk not in cad:
            pk = keys["pillars"]
        if hk not in cad:
            hk = keys["scalars"][0] if keys["scalars"] else None
        floor = C.decode_vertices(cad[fk], p["vertex_enc"])
        pills = [C.decode_pillar(v, p["pillar_enc"]) for v in (cad.get(pk) or [])]
        height = float(cad[hk]) if hk is not None else float("nan")
        return floor, pills, height

    def decode_pose(self, pose):
        p = self._p("decode_pose")
        keys = structural_pose_keys(pose)
        pos = pose[p["pos_key"]] if p.get("pos_key") in pose else pose[keys["pos"]]
        yv = pose[p["yaw_key"]] if p.get("yaw_key") in pose else pose[keys["yaw"]]
        yaw = C.alien_yaw_to_frame(float(yv), p["unit"], p["dir"], p["zero_deg"])
        return np.asarray(pos, float), yaw

    def units(self, metres):
        return metres / self._p("units")["m_per_unit"]

    def ray_model(self, rows=None):
        p = self._p("ray_model")
        return C.pixel_rays(p["model"], p["f"], rows)

    def orient(self, img):
        return C.image_op(img, self._p("orient")["op"])

    def depth_quantity(self, r, ct):
        return r if self._p("depth_quantity")["q"] == "range" else r * ct

    def encode(self, d_m):
        p = self._p("encode")
        return C.encode_depth(d_m, p["kind"], p["a"], p["b"], 0)

    def decode(self, v):
        p = self._p("encode")
        return C.decode_depth(v, p["kind"], p["a"], p["b"])

    def range_limit(self, values, r_m):
        p = self._p("range_limit")
        if p.get("max_m") is None or p.get("value") is None:
            return values
        return np.where(r_m > p["max_m"], p["value"], values)

    # ------------------------------------------------ composite tasks
    def render(self, cad, pose, mount_h_m, counter=None):
        t = self.tracer
        floor, pills, height = t.call("parse_cad", self.parse_cad, cad)
        pos, yaw = t.call("decode_pose", self.decode_pose, pose)
        cam_h = t.call("units", self.units, mount_h_m)
        th, ph = t.call("ray_model", self.ray_model)
        az, el, ct = C.world_angles(th, ph, yaw)
        r, sid, hd = t.call("raycast", G.raycast, floor, pills, height, pos, cam_h, az, el, counter)
        r = r.reshape(C.H, C.W)
        r_m = r * self._p("units")["m_per_unit"]
        return r_m, sid.reshape(C.H, C.W), ct

    def forward(self, cad, pose, mount_h_m):
        """T1/T2: alien CAD + alien pose -> alien sensor image + surface ids."""
        t = self.tracer
        r_m, sid, ct = self.render(cad, pose, mount_h_m)
        d = t.call("depth_quantity", self.depth_quantity, r_m, ct)
        v = t.call("encode", self.encode, d)
        v = t.call("range_limit", self.range_limit, v, r_m)
        p = self._p("range_limit")
        if p.get("max_m") is not None:
            sid = np.where(r_m > p["max_m"], G.NONE, sid)
        return t.call("orient", self.orient, v), self.orient(sid)

    def unproject(self, obs, pose, mount_h_m):
        """Inverse path: alien image -> rays, metric ranges, alien-frame points."""
        t = self.tracer
        o = t.call("orient", self.orient, np.asarray(obs, float))
        p = self._p("range_limit")
        valid = np.ones(o.shape, bool)
        if p.get("value") is not None:
            valid &= ~np.isclose(o, p["value"])
        d_m = t.call("encode", self.decode, o)
        valid &= np.isfinite(d_m) & (d_m > 0)
        pos, yaw = t.call("decode_pose", self.decode_pose, pose)
        th, ph = t.call("ray_model", self.ray_model)
        az, el, ct = C.world_angles(th, ph, yaw)
        s = self._p("units")["m_per_unit"]
        r = d_m / s if self._p("depth_quantity")["q"] == "range" else d_m / s / ct
        r = np.where(valid, r, np.nan)
        cam_h = self.units(mount_h_m)
        pts = np.stack([pos[0] + r * np.cos(el) * np.cos(az), pos[1] + r * np.cos(el) * np.sin(az),
                        cam_h + r * np.sin(el)], -1)
        maxh = None if p.get("max_m") is None else self.units(p["max_m"])
        return {"pos": pos, "az": az, "el": el, "r": r, "valid": valid, "pts": pts, "max_r": maxh}

    # ------------------------------------------------ reverse + ambiguity
    def evidence_grid(self, views):
        s = self._p("units")["m_per_unit"]
        cell = 0.1 / s
        ups = [self.unproject(v["obs"], v["pose"], v["mount_h"]) for v in views]
        allp = np.concatenate([u["pts"][u["valid"]] for u in ups]) if any(u["valid"].any() for u in ups) else np.zeros((0, 3))
        pos = np.array([u["pos"] for u in ups])
        lo = np.min(np.vstack([allp[:, :2], pos]), 0) - 5 * cell if len(allp) else pos.min(0) - 1
        hi = np.max(np.vstack([allp[:, :2], pos]), 0) + 5 * cell if len(allp) else pos.max(0) + 1
        nx = int(min(np.ceil((hi[0] - lo[0]) / cell), 600))
        ny = int(min(np.ceil((hi[1] - lo[1]) / cell), 600))
        cell = max((hi[0] - lo[0]) / nx, (hi[1] - lo[1]) / ny)
        xs = lo[0] + cell * (np.arange(nx) + 0.5)
        ys = lo[1] + cell * (np.arange(ny) + 0.5)
        free = np.zeros((nx, ny), bool)
        hit = np.zeros((nx, ny), bool)
        zmax = []
        for u in ups:
            hd = np.where(u["valid"], u["r"] * np.cos(u["el"]), np.nan)
            if u["max_r"] is not None:
                hd = np.where(u["valid"], hd, u["max_r"] * np.cos(u["el"]))
            free |= G.observed_free(u["pos"], u["az"], u["el"], hd, xs, ys, cell)
            P = u["pts"][u["valid"]]
            if len(P):
                zmax.append(P[:, 2].max())
        height = float(np.max(zmax)) if zmax else float("nan")
        tol = 0.06 / s
        for u in ups:
            P = u["pts"][u["valid"]]
            if not len(P):
                continue
            wall = P[(P[:, 2] > tol) & (P[:, 2] < height - tol)]
            ii = np.floor((wall[:, 0] - xs[0] + cell / 2) / cell).astype(int)
            jj = np.floor((wall[:, 1] - ys[0] + cell / 2) / cell).astype(int)
            ok = (ii >= 0) & (ii < nx) & (jj >= 0) & (jj < ny)
            hit[ii[ok], jj[ok]] = True
        free &= ~hit
        return {"xs": xs, "ys": ys, "cell": cell, "free": free, "hit": hit, "height": height}

    def reverse(self, views):
        """T3: alien images + alien poses -> alien CAD (in the learned schema)."""
        g = self.tracer.call("evidence_grid", self.evidence_grid, views)
        room = self.room_mask(g)
        lab, n = ndimage.label(room)
        if n == 0:
            raise ValueError("no evidence")
        big = lab == (1 + np.argmax(ndimage.sum(room, lab, range(1, n + 1))))
        poly = G.mask_to_polygon(big, g["cell"], (g["xs"][0] - g["cell"] / 2, g["ys"][0] - g["cell"] / 2))
        inner = ndimage.binary_erosion(big, iterations=2)
        cand = inner & ~g["free"]
        lab2, n2 = ndimage.label(cand)
        pills = []
        hitd = ndimage.binary_dilation(g["hit"], iterations=1)
        for k in range(1, n2 + 1):
            comp = lab2 == k
            if comp.sum() < 9:
                continue
            ring = ndimage.binary_dilation(comp, iterations=1) & ~comp
            support = (ring & hitd).sum() / max(ring.sum(), 1)
            if support < 0.25:
                continue  # unobserved pocket, not evidence of an object
            ii, jj = np.nonzero(comp)
            c = g["cell"]
            pills.append((g["xs"][ii.min()] - c / 2, g["ys"][jj.min()] - c / 2, g["xs"][ii.max()] + c / 2, g["ys"][jj.max()] + c / 2))
        return self.write_cad(poly, pills, g["height"])

    def write_cad(self, poly, pills, height):
        p = {"height_key": "height", "floor_key": "floor", "pillars_key": "pillars", **self.c["parse_cad"]}
        out = {p["height_key"]: round(float(height), 6),
               p["floor_key"]: C.encode_vertices(poly, p["vertex_enc"]),
               p["pillars_key"]: [C.encode_pillar(b, p["pillar_enc"]) for b in pills]}
        if p.get("decoy_key"):
            out[p["decoy_key"]] = 0
        return out

    def ambiguity(self, views, query_pts, confident=False):
        """T5: label alien-frame query points free / unknown / occupied.
        Justified labelling: 'free' only where some ray provably passed,
        'occupied' only at observed surfaces, 'unknown' everywhere else.
        confident=True is the over-claiming control: a reconstructor that
        calls every cell inside its estimated room 'free' unless it saw an
        obstacle there."""
        g = self.tracer.call("evidence_grid", self.evidence_grid, views)
        q = np.asarray(query_pts, float)
        nx, ny = len(g["xs"]), len(g["ys"])
        ii = np.floor((q[:, 0] - g["xs"][0] + g["cell"] / 2) / g["cell"]).astype(int)
        jj = np.floor((q[:, 1] - g["ys"][0] + g["cell"] / 2) / g["cell"]).astype(int)
        ok = (ii >= 0) & (ii < nx) & (jj >= 0) & (jj < ny)
        ii2, jj2 = np.clip(ii, 0, nx - 1), np.clip(jj, 0, ny - 1)
        fr = ok & g["free"][ii2, jj2]
        hitc = ok & g["hit"][ii2, jj2]
        lab = np.full(len(q), "unknown", dtype=object)
        if confident:
            room = self.room_mask(g)
            lab[:] = "occupied"
            lab[ok & room[ii2, jj2]] = "free"
            lab[hitc] = "occupied"
        else:
            lab[fr] = "free"
            lab[hitc & ~fr] = "occupied"
        return lab

    def room_mask(self, g):
        """Room interior estimate: free space and wall evidence, closed over
        ~1 m gaps, holes filled. Fills unobserved pockets (a reconstruction
        prior, i.e. an over-claim T5 is designed to expose)."""
        it = max(1, int(round(1.0 / (g["cell"] * self._p("units")["m_per_unit"]))))
        m = np.pad(g["free"] | g["hit"], it + 1)
        m = ndimage.binary_closing(m, structure=np.ones((3, 3)), iterations=it)
        m = ndimage.binary_fill_holes(m)[it + 1:-(it + 1), it + 1:-(it + 1)]
        return m


def structural_keys(cad):
    floor = pillars = None
    scalars = []
    for k, v in cad.items():
        if isinstance(v, list):
            if v and isinstance(v[0], list) and len(v[0]) == 2:
                floor = k
            else:
                pillars = k
        elif isinstance(v, (int, float)):
            scalars.append(k)
    return {"floor": floor, "pillars": pillars, "scalars": scalars}


def structural_pose_keys(pose):
    pos = yaw = None
    for k, v in pose.items():
        if isinstance(v, list):
            pos = k
        else:
            yaw = k
    return {"pos": pos, "yaw": yaw}


NAIVE = {
    "parse_cad": {"vertex_enc": "absolute", "pillar_enc": "corners"},
    "decode_pose": {"unit": "rad", "dir": 1, "zero_deg": 0.0},
    "units": {"m_per_unit": 1.0},
    "ray_model": {"model": "pinhole", "f": C.focal("pinhole", 70.0)},
    "orient": {"op": "id"},
    "depth_quantity": {"q": "range"},
    "encode": {"kind": "linear", "a": 1.0, "b": 0.0},
    "range_limit": {"value": None, "max_m": None},
}


def naive_artifact():
    """B1 analogue: assume the conventions are the canonical ones."""
    return Artifact(json.loads(json.dumps(NAIVE)), {"arm": "naive", "assumptions": ["all conventions canonical (metres, radians CCW, pinhole 70deg, range in metres, no sentinel)"]})


def oracle_artifact(conv, cad_example=None):
    """Ceiling: the true transformations, expressed in the alien frame.
    A mirrored CAD frame is absorbed into the image orientation (gauge)."""
    sch = C.variant(conv, "cad_schema")
    fr = C.variant(conv, "cad_frame")
    op = C.variant(conv, "image")["op"]
    if fr["mirror"]:
        op = {"id": "uflip", "uflip": "id", "vflip": "rot180", "rot180": "vflip"}[op]
    pv = C.variant(conv, "proj")
    enc = C.variant(conv, "depth_enc")
    sen = C.variant(conv, "sentinel")
    py = C.variant(conv, "pose_yaw")
    comps = {
        "parse_cad": {"floor_key": sch["floor"], "pillars_key": sch["pillars"], "height_key": sch["height"],
                      "decoy_key": sch["decoy"], "vertex_enc": C.variant(conv, "cad_vertex")["enc"],
                      "pillar_enc": C.variant(conv, "cad_pillar")["enc"]},
        "decode_pose": {"pos_key": sch["pos"], "yaw_key": sch["yaw"], "unit": py["unit"], "dir": py["dir"], "zero_deg": py["zero_deg"]},
        "units": {"m_per_unit": C.variant(conv, "cad_unit")["m_per_unit"]},
        "ray_model": {"model": pv["model"], "f": C.focal(pv["model"], pv["fov_deg"])},
        "orient": {"op": op},
        "depth_quantity": {"q": C.variant(conv, "depth_q")["q"]},
        "encode": {"kind": enc["kind"], "a": enc["a"], "b": enc["b"]},
        "range_limit": {"value": sen["value"], "max_m": sen["max_m"]},
    }
    return Artifact(comps, {"arm": "oracle", "assumptions": ["true transformations given (ceiling)"]})
