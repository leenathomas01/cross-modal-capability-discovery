"""Final-split construction, evaluator 000A-eval-1.2 (E002 resolution, option F-a).

Discovery-convention groups: identical to v1.1 (world.build_split("final")).
Combination groups: final-seed rooms under each group's OWN dev combination
convention -- the exact convention dict (same variants, same parameters) the
combination packet was generated with. No new convention is introduced.
New combinations of conventions (option F-b) are a separate future experiment
(experiments/000b-compositional-generalization/).
"""
from __future__ import annotations

import numpy as np

from . import world as W

FINAL_SPLIT_VERSION = "F-a/1.2"
_COMBO_STREAM = 0xFA  # independent random stream for F-a combination rooms


def build_final(final_seed: int, scale: float = 1.0):
    disc, discovery = W.build_discovery()
    dev_combos, _, dev_cq = W.build_queries(disc, W.DEV_QUERY_SEED)
    # Discovery-convention queries exactly as in v1.1 (the re-drawn combinations
    # from this call are discarded: that was the E002 defect).
    _, rq, _ = W.build_queries(disc, final_seed, exclude_combos=dev_combos)
    rng = np.random.default_rng(np.random.SeedSequence([int(final_seed) % (2 ** 128), _COMBO_STREAM]))
    n = lambda k: max(1, int(round(k * scale)))
    cq = []
    for ci, conv in enumerate(dev_combos):
        q = {"conv": ci, "t1": [], "t3": [], "convention_source": "dev combination (exact)"}
        for fam, nr, nv in (("small", n(2), 2), ("ballroom", 1, 3)):
            for _ in range(nr):
                sc = W.gen_room(rng, fam)
                for _ in range(nv):
                    q["t1"].append({"scene": sc, "view": W.gen_pose(rng, sc), "decoy": int(rng.integers(1, 400))})
        sc = W.gen_room(rng, "small")
        q["t3"].append({"scene": sc, "views": [W.gen_pose(rng, sc) for _ in range(4)], "decoy": int(rng.integers(1, 400))})
        cq.append(q)
    return {"which": "final", "final_split_version": FINAL_SPLIT_VERSION,
            "conventions": {"discovery": disc, "combo": dev_combos},
            "discovery": discovery, "room_queries": rq, "combo": cq}
