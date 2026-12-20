#!/usr/bin/env python3
"""Agent-visible discovery packets (organizer side).

A packet holds only what a discovering session may see: paired examples (or
none) and query INPUTS. No generator code, convention ids, canonical
geometry, room-family names, arm condition (paired/shuffled) or answers.
Participants get packets via the frozen blind bundle (export_blind_bundle.py),
never this repository.

  python export_packet.py --group disc0 --k 2 --out /tmp/p        # ad hoc
  python export_packet.py --group combo1 --shuffled --out /tmp/p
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

AGENT_BRIEF = """# Discovery packet {pid}

`packet.json` contains {n_ex} example(s) of indoor spaces. Each example has a
CAD-like description of one room and one or more sensor recordings taken
inside it, each with the sensor's pose. The CAD format, the pose format and
the sensor's conventions are undocumented. They are internally consistent
within this packet.

Sensor spec sheet (reliable): each recording is {H} rows x {W} columns, one
value per pixel; the sensor is mounted `mount_h` metres above the floor.

Build a reusable, executable translation artifact, as specified in
SUBMISSION_CONTRACT.md, that:

- T1/T2: given a new room's CAD and a sensor pose, predicts the recording,
  and which surface each pixel sees;
- T3: given recordings and poses, reconstructs the room's CAD, in the same
  format as the examples;
- T5: given recordings and poses, labels query points `free`, `unknown` or
  `occupied`. It is scored both for deciding what the recordings decide and
  for abstaining exactly where they cannot.

Surface labels (T2): wall k = the edge from floor vertex k to vertex k+1 in
the CAD's own vertex order; pillar j = 1000 + j for the j-th pillar entry;
floor = -1; ceiling = -2; no return = -9.

Use only this packet. Record what you try, including mappings that fail and
hypotheses you could not separate. The mechanism is the research object; the
scores are evidence about it.
"""


def arr(x):
    return H.jsonable(x)


def make_packet(split, group, k=2, shuffled=False):
    pk = {"examples": [], "queries": {"t1": [], "t3": [], "t5": []}}
    if group.startswith("disc"):
        ci = int(group[4:])
        conv = split["conventions"]["discovery"][ci]
        bs = split["discovery"][ci]["bundles"]
        for i in range(k):
            src = bs[(i + 1) % (k + 1)] if shuffled else None
            pk["examples"].append(arr(H.alien_bundle(bs[i], conv, obs_from=src)))
        q = split["room_queries"][ci]
    else:
        ci = int(group[5:])
        conv = split["conventions"]["combo"][ci]
        q = split["combo"][ci]
        other = split["combo"][(ci + 1) % len(split["combo"])]["calibration"] if shuffled else None
        pk["examples"].append(arr(H.alien_bundle(q["calibration"], conv, obs_from=other)))
    for n, it in enumerate(q["t1"]):
        pk["queries"]["t1"].append({"id": f"t1_{n}", "cad": C.encode_cad(it["scene"], conv, it["decoy"]),
                                    "pose": C.encode_pose(it["view"]["pose"], conv), "mount_h": it["view"]["mount_h"]})
    for n, it in enumerate(q["t3"]):
        pk["queries"]["t3"].append({"id": f"t3_{n}", "views": arr(H.alien_views(it["scene"], it["views"], conv))})
    for n, it in enumerate(q.get("t5", [])):
        pts, _ = SC.t5_query(it, conv)
        pk["queries"]["t5"].append({"id": f"t5_{n}", "views": arr(H.alien_views(it["scene"], it["views"], conv)),
                                    "query_points": arr(pts)})
    body = json.dumps(pk, sort_keys=True)
    return pk, body, hashlib.sha256(body.encode()).hexdigest()


def write_packet(out, pid, body, n_examples):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "packet.json"), "w") as f:
        f.write(body)
    with open(os.path.join(out, "README.md"), "w") as f:
        f.write(AGENT_BRIEF.format(pid=pid, n_ex=n_examples, H=C.H, W=C.W))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", required=True, help="disc0..disc3 or combo0..combo2")
    ap.add_argument("--k", type=int, default=2, help="paired bundles (discovery groups only)")
    ap.add_argument("--shuffled", action="store_true", help="break pairing (control arm)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pk, body, h = make_packet(W.build_split("dev"), a.group, a.k, a.shuffled)
    write_packet(a.out, "adhoc", body, len(pk["examples"]))
    print(json.dumps({"packet": a.out, "group": a.group, "k": a.k, "shuffled": a.shuffled, "packet_sha256": h}))


if __name__ == "__main__":
    main()
