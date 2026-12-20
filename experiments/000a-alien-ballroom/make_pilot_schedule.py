#!/usr/bin/env python3
"""Feasibility pilot: 12 sessions, preselected by a public seed before any
model outcome exists (no participant session has run as of 2026-12-20).

Design (balanced): 2 discovery conventions x {paired, shuffled} at k = 2,
plus 1 combination x {paired, shuffled}; = 6 packets, each run once by each
of 2 model families. Order randomized within family, families interleaved.
"""
import csv
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT_SEED = 20261222


def main():
    key = json.load(open(os.path.join(HERE, "blind", "packet_key.json")))
    rng = random.Random(PILOT_SEED)
    discs = sorted(rng.sample([f"disc{i}" for i in range(4)], 2))
    combo = rng.choice([f"combo{i}" for i in range(3)])
    pick = []
    for g in discs:
        for shuf in (False, True):
            pick += [p for p, c in key.items() if c["group"] == g and c["k"] == 2 and c["shuffled"] == shuf]
    for shuf in (False, True):
        pick += [p for p, c in key.items() if c["group"] == combo and c["shuffled"] == shuf]
    assert len(pick) == 6
    fams = ["F1", "F2"]
    queues = {}
    for f in fams:
        q = pick[:]
        rng.shuffle(q)
        queues[f] = q
    rows = []
    for i in range(6):
        order = fams[:]
        rng.shuffle(order)
        for f in order:
            rows.append({"session": f"PILOT{len(rows) + 1:02d}", "family": f, "packet_id": queues[f][i],
                         "status": "pending", "submission_sha256": "", "check_passed": "",
                         "session_wall_minutes": "", "tool_calls": "", "isolation_incident": "",
                         "operator_minutes": "", "notes": ""})
    out = os.path.join(HERE, "blind", "pilot_schedule.csv")
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    sel = {"seed": PILOT_SEED, "discovery_groups": discs, "combination_group": combo, "k": 2, "packets": sorted(pick)}
    with open(os.path.join(HERE, "blind", "pilot_selection.json"), "w") as fh:
        json.dump(sel, fh, indent=1)
    print(json.dumps(sel))


if __name__ == "__main__":
    main()
