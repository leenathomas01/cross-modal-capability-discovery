#!/usr/bin/env python3
"""Randomized assignment of the 34 frozen packets to model families.

Organizer side. The schedule lists opaque packet ids only. Conditions stay in
blind/packet_key.json. The schedule seed is public: the order is not secret,
and anyone can regenerate it.

  python make_assignment_schedule.py --families F1 F2 F3 --replicates 2
"""
import argparse
import csv
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEDULE_SEED = 20261221

# Priority tiers: stopping at any tier boundary leaves complete, matched
# contrasts. Tier membership is decided from the key, never shown to participants.
TIERS = [
    ("T1", lambda c: (c["group"].startswith("disc") and c["k"] == 2) or c["group"].startswith("combo")),
    ("T2", lambda c: c["group"].startswith("disc") and c["k"] in (1, 4)),
    ("T3", lambda c: c["group"].startswith("disc") and c["k"] == 0),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", nargs="+", default=["F1", "F2", "F3"])
    ap.add_argument("--replicates", type=int, default=2)
    ap.add_argument("--out", default=os.path.join(HERE, "blind", "assignment_schedule.csv"))
    a = ap.parse_args()
    key = json.load(open(os.path.join(HERE, "blind", "packet_key.json")))
    rng = random.Random(SCHEDULE_SEED)
    rows, n = [], 0
    for rep in range(1, a.replicates + 1):
        for tier, pred in TIERS:
            ids = sorted(p for p, c in key.items() if pred(c))
            queues = {}
            for fam in a.families:
                q = ids[:]
                rng.shuffle(q)
                queues[fam] = q
            fam_order = a.families[:]
            for i in range(len(ids)):
                rng.shuffle(fam_order)  # interleave families so they progress together
                for fam in fam_order:
                    n += 1
                    rows.append({"session": f"S{n:04d}", "replicate": rep, "tier": tier, "family": fam,
                                 "packet_id": queues[fam][i], "status": "pending", "submission_sha256": "",
                                 "notes": ""})
    assert all(sum(1 for r in rows if r["family"] == f and r["replicate"] == rep) == len(key)
               for f in a.families for rep in range(1, a.replicates + 1))
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({"out": a.out, "sessions": len(rows), "families": a.families, "replicates": a.replicates,
                      "seed": SCHEDULE_SEED}))


if __name__ == "__main__":
    main()
