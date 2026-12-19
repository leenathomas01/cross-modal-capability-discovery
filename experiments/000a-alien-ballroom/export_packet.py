#!/usr/bin/env python3
"""Export an agent-visible discovery packet (for LLM / human arms).

The packet holds only what a discovering agent may see: paired examples
and query INPUTS. No generator code, convention ids, canonical geometry,
family names or answers. Give the agent the packet directory only -- not
this repository, which contains the generator and therefore the answer
space.

  python export_packet.py --group disc0 --k 2 --out /tmp/packet_disc0_k2
  python export_packet.py --group combo1 --out /tmp/packet_combo1
  python export_packet.py --group disc0 --k 2 --shuffled --out ...   # control
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from alienballroom import conventions as C  # noqa: E402
from alienballroom import harness as H  # noqa: E402
from alienballroom import scoring as SC  # noqa: E402
from alienballroom import world as W  # noqa: E402

AGENT_BRIEF = """# Alien Ballroom discovery packet

You are given paired examples of indoor spaces. Each example has a CAD-like
description of a room and one or more sensor recordings taken inside it, with
the sensor's pose. The CAD format, the pose format and the sensor's
conventions are undocumented. They are internally consistent within this
packet.

Sensor spec sheet (reliable): image is {H} rows x {W} columns; the sensor
is mounted mount_h metres above the floor; it records one value per pixel.

Your goal is a reusable, executable translation artifact (see
ARTIFACT_CONTRACT.md) that:
  T1/T2  predicts the sensor image (and which surface each pixel sees) for a
         new room given its CAD and a sensor pose;
  T3     reconstructs CAD (same format as the examples) from recordings;
  T5     labels query points as free / unknown / occupied from recordings,
         saying "unknown" wherever the recordings cannot decide.

Surface labels for T2: wall k = edge from floor vertex k to k+1 in the CAD's
vertex order, pillar j = j-th pillar entry (1000 + j), floor = -1,
ceiling = -2, no return = -9.

Record what you try, including mappings that fail. The mechanism is the
research object; the scores are evidence about it.
"""


def arr(x):
    return H.jsonable(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", required=True, help="disc0..disc3 or combo0..combo2")
    ap.add_argument("--k", type=int, default=2, help="paired bundles (discovery groups only)")
    ap.add_argument("--shuffled", action="store_true", help="break pairing (control arm)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    split = W.build_split("dev")
    os.makedirs(a.out, exist_ok=True)
    pk = {"brief": "README.md", "examples": [], "queries": {"t1": [], "t3": [], "t5": []}}
    if a.group.startswith("disc"):
        ci = int(a.group[4:])
        conv = split["conventions"]["discovery"][ci]
        bs = split["discovery"][ci]["bundles"]
        for i in range(a.k):
            src = bs[(i + 1) % (a.k + 1)] if a.shuffled else None
            pk["examples"].append(arr(H.alien_bundle(bs[i], conv, obs_from=src)))
        q = split["room_queries"][ci]
    else:
        ci = int(a.group[5:])
        conv = split["conventions"]["combo"][ci]
        q = split["combo"][ci]
        pk["examples"].append(arr(H.alien_bundle(q["calibration"], conv)))
    for n, it in enumerate(q["t1"]):
        pk["queries"]["t1"].append({"id": f"t1_{n}", "cad": C.encode_cad(it["scene"], conv, it["decoy"]),
                                    "pose": C.encode_pose(it["view"]["pose"], conv), "mount_h": it["view"]["mount_h"]})
    for n, it in enumerate(q["t3"]):
        pk["queries"]["t3"].append({"id": f"t3_{n}", "views": arr(H.alien_views(it["scene"], it["views"], conv))})
    for n, it in enumerate(q.get("t5", [])):
        pts, _ = SC.t5_query(it, conv)
        pk["queries"]["t5"].append({"id": f"t5_{n}", "views": arr(H.alien_views(it["scene"], it["views"], conv)),
                                    "query_points": arr(pts)})
    body = json.dumps(pk)
    with open(os.path.join(a.out, "packet.json"), "w") as f:
        f.write(body)
    with open(os.path.join(a.out, "README.md"), "w") as f:
        f.write(AGENT_BRIEF.format(H=C.H, W=C.W))
    with open(os.path.join(HERE, "ARTIFACT_CONTRACT.md")) as src, open(os.path.join(a.out, "ARTIFACT_CONTRACT.md"), "w") as dst:
        # agent copy: drop the reference-implementation section, which names
        # the operator decomposition (a hint about the hypothesis space)
        dst.write(src.read().split("## Reference implementation")[0])
    print(json.dumps({"packet": a.out, "group": a.group, "k": a.k, "shuffled": a.shuffled,
                      "packet_sha256": hashlib.sha256(body.encode()).hexdigest()}))


if __name__ == "__main__":
    main()
