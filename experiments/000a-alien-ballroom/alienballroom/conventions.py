"""Composable transformation families ("alien conventions").

A convention is one variant chosen from every family. The generator uses
these operators to produce alien CAD, alien poses and alien sensor images.
The non-LLM search baseline is given the same operator *library* (but not
the chosen variants or their parameters): that is privileged prior knowledge
and is documented as such in GENERATION.md.

Families (11):
  CAD side:     cad_unit, cad_frame, cad_vertex, cad_pillar, cad_schema
  Pose side:    pose_yaw
  Sensor side:  proj, image, depth_q, depth_enc, sentinel
"""
from __future__ import annotations

import math
import zlib

import numpy as np

# Image size is part of the declared sensor spec (given to every arm).
W, H = 33, 25

POOLS = {
    "cad_unit": [{"m_per_unit": 0.37}, {"m_per_unit": 2.5}, {"m_per_unit": 0.0254}],
    "cad_frame": [
        {"mirror": 0, "rot90": 0, "offset": [0.0, 0.0]},
        {"mirror": 1, "rot90": 1, "offset": [40.0, -12.0]},
        {"mirror": 0, "rot90": 3, "offset": [-25.0, 61.0]},
    ],
    "cad_vertex": [{"enc": "absolute"}, {"enc": "delta"}, {"enc": "polar"}],
    "cad_pillar": [{"enc": "corners"}, {"enc": "center_size"}, {"enc": "corner_size"}],
    "cad_schema": [
        {"height": "qel", "floor": "vorn", "pillars": "tiska", "decoy": "rev", "pos": "lum", "yaw": "ankh"},
        {"height": "zh", "floor": "mur", "pillars": "kolo", "decoy": "id9", "pos": "p", "yaw": "w"},
        {"height": "an", "floor": "sigil", "pillars": "orra", "decoy": "batch", "pos": "loc", "yaw": "spin"},
    ],
    "pose_yaw": [
        {"unit": "rad", "dir": 1, "zero_deg": 0.0},
        {"unit": "deg", "dir": -1, "zero_deg": 90.0},
        {"unit": "turn", "dir": 1, "zero_deg": 180.0},
    ],
    "proj": [
        {"model": "pinhole", "fov_deg": 70.0},
        {"model": "equidistant", "fov_deg": 100.0},
        {"model": "stereographic", "fov_deg": 120.0},
    ],
    "image": [{"op": "id"}, {"op": "uflip"}, {"op": "vflip"}, {"op": "rot180"}],
    "depth_q": [{"q": "range"}, {"q": "z"}],
    "depth_enc": [
        {"kind": "linear", "a": 1000.0, "b": 0.0, "step": 1.0},
        {"kind": "disparity", "a": 50.0, "b": 2.0, "step": 0.01},
        {"kind": "log", "a": -3.0, "b": 20.0, "step": 0.001},
    ],
    "sentinel": [
        {"value": -1.0, "max_m": 11.0},
        {"value": 0.0, "max_m": 14.0},
        {"value": 9999.0, "max_m": 9.0},
    ],
}
FAMILIES = list(POOLS)
YAW_UNITS = {"rad": 1.0, "deg": math.pi / 180.0, "turn": 2 * math.pi}


def variant(conv: dict, fam: str) -> dict:
    return POOLS[fam][conv[fam]]


# ------------------------------------------------------------ projection
def focal(model: str, fov_deg: float) -> float:
    half = (W - 1) / 2.0
    t = math.radians(fov_deg) / 2.0
    if model == "pinhole":
        return half / math.tan(t)
    if model == "equidistant":
        return half / t
    if model == "stereographic":
        return half / (2 * math.tan(t / 2))
    raise ValueError(model)


def pixel_rays(model: str, f: float, rows=None):
    """Camera-frame ray angles for the un-flipped image.
    Returns theta (off-axis angle) and phi (angle in image plane, from +u
    toward up), each (H', W)."""
    v = np.arange(H) if rows is None else np.asarray(rows)
    u = np.arange(W)
    U, V = np.meshgrid(u, v)
    x = U - (W - 1) / 2.0
    y = (H - 1) / 2.0 - V
    rho = np.hypot(x, y)
    if model == "pinhole":
        th = np.arctan(rho / f)
    elif model == "equidistant":
        th = np.minimum(rho / f, math.radians(89.0))
    elif model == "stereographic":
        th = 2 * np.arctan(rho / (2 * f))
    else:
        raise ValueError(model)
    return th, np.arctan2(y, x)


def world_angles(theta, phi, yaw):
    """Camera looks horizontally along yaw. Returns world az, el and the
    cosine of the off-axis angle (for z-depth)."""
    ct, st = np.cos(theta), np.sin(theta)
    fwd = ct
    right = st * np.cos(phi)
    up = st * np.sin(phi)
    dx = fwd * math.cos(yaw) + right * math.sin(yaw)
    dy = fwd * math.sin(yaw) - right * math.cos(yaw)
    az = np.arctan2(dy, dx)
    el = np.arcsin(np.clip(up, -1, 1))
    return az, el, ct


# ------------------------------------------------------------ image ops
def image_op(arr: np.ndarray, op: str) -> np.ndarray:
    if op == "id":
        return arr
    if op == "uflip":
        return arr[:, ::-1]
    if op == "vflip":
        return arr[::-1, :]
    if op == "rot180":
        return arr[::-1, ::-1]
    raise ValueError(op)  # all ops are involutions: inverse == forward


# ------------------------------------------------------------ depth codec
def encode_depth(d_m, kind, a, b, step):
    d = np.asarray(d_m, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        if kind == "linear":
            v = a * d + b
        elif kind == "disparity":
            v = a / d + b
        elif kind == "log":
            v = a * np.log(d) + b
        else:
            raise ValueError(kind)
    if step:
        v = np.round(v / step) * step
    return v


def decode_depth(v, kind, a, b):
    v = np.asarray(v, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        if kind == "linear":
            return (v - b) / a
        if kind == "disparity":
            return a / (v - b)
        if kind == "log":
            return np.exp((v - b) / a)
    raise ValueError(kind)


def depth_feature(d, kind):
    with np.errstate(divide="ignore", invalid="ignore"):
        return {"linear": d, "disparity": 1.0 / d, "log": np.log(d)}[kind]


# ------------------------------------------------------------ CAD codec
def _frame_fwd(pts, fr):
    p = np.array(pts, float).reshape(-1, 2).copy()
    if fr["mirror"]:
        p[:, 0] = -p[:, 0]
    for _ in range(fr["rot90"] % 4):
        p = np.stack([-p[:, 1], p[:, 0]], 1)
    return p + np.asarray(fr["offset"], float)


def _frame_inv(pts, fr):
    p = np.array(pts, float).reshape(-1, 2) - np.asarray(fr["offset"], float)
    for _ in range(fr["rot90"] % 4):
        p = np.stack([p[:, 1], -p[:, 0]], 1)
    if fr["mirror"]:
        p[:, 0] = -p[:, 0]
    return p


def frame_yaw_fwd(yaw, fr):
    if fr["mirror"]:
        yaw = math.pi - yaw
    return yaw + fr["rot90"] * math.pi / 2


def frame_yaw_inv(yaw, fr):
    yaw = yaw - fr["rot90"] * math.pi / 2
    if fr["mirror"]:
        yaw = math.pi - yaw
    return yaw


def encode_vertices(poly, enc):
    p = np.asarray(poly, float)
    if enc == "absolute":
        out = p
    elif enc == "delta":
        out = np.vstack([p[:1], np.diff(p, axis=0)])
    elif enc == "polar":
        out = np.stack([np.hypot(p[:, 0], p[:, 1]), np.degrees(np.arctan2(p[:, 1], p[:, 0]))], 1)
    else:
        raise ValueError(enc)
    return [[round(float(a), 6), round(float(b), 6)] for a, b in out]


def decode_vertices(lst, enc):
    p = np.asarray(lst, float).reshape(-1, 2)
    if enc == "absolute":
        return p
    if enc == "delta":
        return np.cumsum(p, axis=0)
    if enc == "polar":
        return np.stack([p[:, 0] * np.cos(np.radians(p[:, 1])), p[:, 0] * np.sin(np.radians(p[:, 1]))], 1)
    raise ValueError(enc)


def encode_pillar(box, enc):
    x0, y0, x1, y1 = box
    if enc == "corners":
        v = [x0, y0, x1, y1]
    elif enc == "center_size":
        v = [(x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0]
    elif enc == "corner_size":
        v = [x0, y0, x1 - x0, y1 - y0]
    else:
        raise ValueError(enc)
    return [round(float(a), 6) for a in v]


def decode_pillar(v, enc):
    a, b, c, d = [float(x) for x in v]
    if enc == "corners":
        return (min(a, c), min(b, d), max(a, c), max(b, d))
    if enc == "center_size":
        return (a - abs(c) / 2, b - abs(d) / 2, a + abs(c) / 2, b + abs(d) / 2)
    if enc == "corner_size":
        x1, y1 = a + c, b + d
        return (min(a, x1), min(b, y1), max(a, x1), max(b, y1))
    raise ValueError(enc)


def encode_cad(scene: dict, conv: dict, decoy: int) -> dict:
    """scene: canonical {'floor', 'pillars', 'height'} in metres."""
    s = variant(conv, "cad_unit")["m_per_unit"]
    fr = variant(conv, "cad_frame")
    sch = variant(conv, "cad_schema")
    floor = _frame_fwd(np.asarray(scene["floor"]) / s, fr)
    pills = []
    for (x0, y0, x1, y1) in scene["pillars"]:
        c = _frame_fwd(np.array([[x0, y0], [x1, y1]]) / s, fr)
        pills.append(encode_pillar((c[:, 0].min(), c[:, 1].min(), c[:, 0].max(), c[:, 1].max()),
                                   variant(conv, "cad_pillar")["enc"]))
    body = {
        sch["height"]: round(scene["height"] / s, 6),
        sch["floor"]: encode_vertices(floor, variant(conv, "cad_vertex")["enc"]),
        sch["pillars"]: pills,
        sch["decoy"]: int(decoy),
    }
    order = sorted(body, key=lambda k: zlib.crc32((k + str(conv["cad_schema"])).encode()))
    return {k: body[k] for k in order}


def decode_cad(cad: dict, conv: dict) -> dict:
    """Ground-truth decoder (evaluator only)."""
    s = variant(conv, "cad_unit")["m_per_unit"]
    fr = variant(conv, "cad_frame")
    sch = variant(conv, "cad_schema")
    floor = _frame_inv(decode_vertices(cad[sch["floor"]], variant(conv, "cad_vertex")["enc"]), fr) * s
    pills = []
    for v in cad.get(sch["pillars"], []):
        x0, y0, x1, y1 = decode_pillar(v, variant(conv, "cad_pillar")["enc"])
        c = _frame_inv(np.array([[x0, y0], [x1, y1]]), fr) * s
        pills.append((c[:, 0].min(), c[:, 1].min(), c[:, 0].max(), c[:, 1].max()))
    return {"floor": floor, "pillars": pills, "height": float(cad[sch["height"]]) * s}


def encode_pose(pose: dict, conv: dict) -> dict:
    """pose: canonical {'x','y','yaw'} (metres, radians)."""
    s = variant(conv, "cad_unit")["m_per_unit"]
    fr = variant(conv, "cad_frame")
    sch = variant(conv, "cad_schema")
    py = variant(conv, "pose_yaw")
    p = _frame_fwd(np.array([[pose["x"], pose["y"]]]) / s, fr)[0]
    ya = frame_yaw_fwd(pose["yaw"], fr)
    val = py["dir"] * (ya - math.radians(py["zero_deg"]))
    val = (val + math.pi) % (2 * math.pi) - math.pi
    return {sch["pos"]: [round(float(p[0]), 6), round(float(p[1]), 6)],
            sch["yaw"]: round(val / YAW_UNITS[py["unit"]], 8)}


def alien_yaw_to_frame(val, unit, direction, zero_deg):
    return math.radians(zero_deg) + direction * val * YAW_UNITS[unit]


# ------------------------------------------------------------ sensor
def sensor_image(r_m, sid, cos_theta, conv):
    """From canonical per-pixel range (metres), surface ids and cos(theta)
    (all (H, W), un-flipped) to the alien observation image and the alien
    surface-id image."""
    dq = variant(conv, "depth_q")["q"]
    enc = variant(conv, "depth_enc")
    sen = variant(conv, "sentinel")
    d = r_m if dq == "range" else r_m * cos_theta
    obs = encode_depth(d, enc["kind"], enc["a"], enc["b"], enc["step"])
    invalid = r_m > sen["max_m"]
    obs = np.where(invalid, sen["value"], obs)
    sid = np.where(invalid, -9, sid)
    op = variant(conv, "image")["op"]
    return image_op(obs, op), image_op(sid, op)
