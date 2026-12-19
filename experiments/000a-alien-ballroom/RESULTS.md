# DEV results: non-LLM arms (2026-12-19)

**Scope.** Public DEV split only: 4 discovery conventions and 3 unseen combinations. 14 T1 views, 3 T3 rooms and 2 T5 scenes per discovery convention. 7 T1 views and 1 T3 room per combination. Small samples, no confidence intervals: every number here is indicative. The generator, solvers and metrics were debugged against this split, so DEV is no longer clean for these baselines. Their unbiased numbers have to come from the private final split.

Full tables: `runs/dev/summary.md`. Every per-item score: `runs/dev/results.json`.

## What held

1. **Pairing is what carries the information.** Given the operator library, one correctly paired hall bundle (3 views) identifies every family of every discovery convention, modulo the known gauges. T1 = 1.000 on small rooms and 0.996–1.000 on ballrooms. Shuffled pairs with the same budget give T1 ≈ 0.02–0.05. Zero examples (naive) give 0.001.
2. **The mechanism transplants.** Every search_k4 artifact, rebuilt from its frozen manifest alone (no examples, no fit objects), reproduces its predictions exactly (check B8).
3. **Composition beats both alternatives on unseen combinations.** With **one calibration view** of a convention whose components were all seen but never together:

   | arm | combo0 T1 small / ball | combo1 | combo2 | T3 small (mean) |
   |---|---|---|---|---|
   | grammar (reuse recovered components) | 1.000 / 0.905 | 1.000 / 0.901 | 0.923 / 0.438 | 0.678 |
   | scratch (full search, same view) | 0.803 / 0.315 | 0.671 / 0.662 | 0.500 / 0.002 | 0.608 |
   | monolithic (best whole discovery artifact) | 0.008 / 0.013 | 0.079 / 0.008 | 0.079 / 0.218 | 0.000 |
   | grammar, mispaired view | 0.147 / 0.174 | 0.062 / 0.025 | 0.024 / 0.007 | 0.225 |

   Picking whole artifacts fails, including undecodable T3 output, because the schema doesn't match. Re-fitting from scratch on one view under-determines several families. Choosing among recovered components succeeds wherever the view carries evidence.
4. **The grammar arm knows what it doesn't know.** From one view it flags the families it couldn't identify (`unidentified_families_from_calibration`): the range limit and the pillar codec for every combination (the calibration room shows no sentinel and has no pillar), plus the codec for combo1 and orientation + height key for combo2. Its remaining errors are exactly in those families. Its ballroom losses come from the range limit, and combo2's small-room loss from orientation. The scratch arm guessed the same families silently.
5. **Range limits come out as intervals that narrow with data**, and they always contain the truth. disc1: 13.19–14.23 m at k=1 → 13.76–14.09 m at k=4. True value 14.0.
6. **T5 rewards justified uncertainty.** Correct decoding plus justified labelling: 0.927, with overclaim 0.04, and it never calls the hidden object free. The same decoding with a confident reconstructor: 0.470, overclaim 1.00. Every T5 alternative geometry was verified to render bit-identically from all views.

## What broke: negative results register

| # | Finding | Consequence |
|---|---|---|
| N1 | **The search baseline saturates at k=1.** With the library known, the k-sweep is flat (k=1 = k=2 = k=4 on T1). | The k-curve carries no information for this baseline. It's informative only for arms that lack the library (LLM arms), or for a harder generator (continuous frames, lens distortion, unknown pitch, nonlinear codecs). |
| N2 | **T3 is limited by reconstruction, not decoding.** The oracle gets only 0.736 IoU on small rooms and 0.538 on ballrooms. Unobserved regions are missed, and unobserved pockets in ballrooms become phantom pillars. | T3 doesn't separate good decoders from perfect ones. It needs either a better reconstructor or a metric restricted to the observable region. |
| N3 | **T5 primary has a floor near 0.5.** A decoder that fails defaults most cells to `unknown`, so shuffled arms still score 0.27–0.51. | Read T5 together with observed-free recall, and against an explicit all-unknown control (≈ 0.5). The primary alone doesn't measure decoding. |
| N4 | **The T5 over-claim control is weaker than intended.** Its room estimate didn't extend into the occluded pockets, so it over-claimed "occupied" rather than "free" (hidden-object-called-free = 0). | Add a control that fills the reconstructed room with "free". |
| N5 | **One calibration view leaves families unidentifiable** (range limit, pillar codec, sometimes orientation / height-vs-decoy). This is a property of the combo design, not a solver bug. | Report combination results per family-identifiability. Consider 2-view calibration as a second condition. |
| N6 | **Ablation is blind where the truth equals the naive default** (disc0 projection, disc1 yaw, disc3 depth quantity). | Ablation measures contribution relative to a default, not necessity. Substitute *another variant*, not the default. |
| N7 | **Literal comparison of mechanisms is wrong under gauge.** disc3 (mirrored frame) is fitted perfectly but with a "different" orientation than the generator's. | Mechanism equivalence (H4, cross-model comparison) must be judged modulo the gauges in GENERATION.md, or correct artifacts will be scored as disagreeing. |
| N8 | **Monolithic transfer fails** (T1 0.01–0.22, T3 undecodable). | Expected. Recorded as the non-compositional control. |

## Errata from development (kept, not hidden)

- **NaN scores corrupted the ranking in the grammar solver (first full DEV run).** Python's `sort` with NaN keys gave an arbitrary order. Compositional transfer looked like it **failed** on two of three combinations (combo1 T1 0.057, combo2 0.011). The fix maps non-finite scores to the worst value, in every ranking. The corrected run is the one reported. The first run's `runs/dev` was overwritten. Its numbers are kept here because a numerical bug nearly produced the opposite conclusion.
- Found in trial runs on DEV before the first full run, and fixed:
  - sentinel detection by "most frequent value" mistook quantised values for the sentinel;
  - the scanline stage depended on the pillar codec;
  - the T5 labeller called unobserved space "occupied" (oracle justified-unknown recall was 0.04).

## What this does and doesn't show

- It shows the environment is well-posed. Conventions are identifiable from the paired examples by construction. Pairing is causal. Mechanisms serialise and transplant. Compositional reuse is measurable and separable from monolithic reuse and from re-learning.
- It does **not** show discovery. The search baseline was handed the hypothesis space. The grammar arm's inventory came from that same privileged search. The open question is whether a model given only the packet (`export_packet.py`) recovers a comparably decomposed, transplantable mechanism, and whether independent models converge on the same equivalence classes.

## Next

1. LLM arms: k ∈ {0, 1, 2, 4}, paired vs shuffled, matched budgets, ≥ 2 model families, packet only.
2. Harder generator variant so that the classical baseline no longer saturates (N1).
3. T5 controls (N3, N4), T3 observable-region metric (N2), substitution-based ablation (N6).
4. Generate the final seed offline (someone other than the discovering agents) and evaluate each frozen artifact once.
