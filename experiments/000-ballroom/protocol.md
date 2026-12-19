# Experiment 000: The Ballroom

**Status: proposed, not executed.** The term ballroom denotes a held-out larger or topologically different indoor scene; no physical ballroom dataset is yet qualified.

## Core design

Small room A and small room B: CAD/layout geometry, measured dimensions, aligned depth/point data (LiDAR where verifiably available), calibrated RGB sequence or walkthrough. The model may inspect these examples jointly, manipulate geometry, execute programs and receive dev feedback. It is asked to produce a reusable mapping, not merely recreate the two rooms.

Then supply the CAD/layout of a new larger scene C, together with a specified camera/sensor setup. Withhold the actual observations and their labels. Ask for predicted geometric observations and spatial relationships. For the reverse test, supply a designated partial observation set and withhold the CAD/layout target.

Use a family of held-out scenes; a single ballroom is an illustrative challenge, not a sufficient sample for a generalization claim.

## Phases and split

0. Lock tasks, primary metric, tolerances, evaluation code, splits, prompt skeletons, model versions and budgets before final evaluation. Choose matched scenes by building/site and geometry family, not merely different frames of the same room. Keep the held-out identities and files isolated.
1. **Discovery:** room A, then B; paired views, dimensions and geometry; optionally more diverse examples. Access only the discovery split and public tool documentation.
2. **Development:** independently propose and test artifacts on a separate dev set. Save unsuccessful artifacts and reasons. Freeze source, dependencies and config.
3. **Blind transfer test:** release source-only queries on test scenes. No retraining, hidden answers, adaptive feedback or scene-specific manual tuning.
4. **Reduction and transplantation:** use development scenes for changes; use a separate locked final set for reduced/transplanted artifacts. Do not repeatedly optimize on the final test.
5. **Report:** aggregate paired per-scene comparisons, uncertainty, compute, negative results and evidence limitations. No extrapolation beyond task domain.

## Tasks

| ID | Observable source | Withheld target | What it tests |
|---|---|---|---|
| T1 | CAD/layout + known pose/intrinsics | Valid measured depth on comparable static surfaces | Forward metric correspondence |
| T2 | CAD/layout + query points/views | Visible surface IDs, visibility and adjacency relations | Geometric/topological invariance |
| T3 | Partial RGB/depth + calibration | CAD shell and measurable layout | Reverse transfer; not full appearance recovery |
| T4 | Perturbed scale, axes or schema; unseen shape combinations | Reference geometry/relations | Robustness to representation changes |
| T5 | Deliberately ambiguous inputs | Feasible alternative set or known ambiguity labels | Unknown vs inferred; calibrated coverage |

CAD-to-RGB appearances are optional only when material, lighting and camera model are given or a conditional distribution is scored. Do not penalize a geometry-only input for failing to identify actual appearance, occluded clutter or precise sensor noise. T1 compares depth returns, not a claim to reconstruct the full physical LiDAR signal. If only RGB-D is available, call it RGB-D; do not relabel as LiDAR. Derived/synthetic targets are separate from physical measurements.

## Conditions (same target queries)

| Arm | Discovery inputs / allowed mechanism |
|---|---|
| B0 | Classical calibrated renderer / raycast or standard scan-to-layout pipeline, no model; report tool defaults |
| B1 | Frozen model direct task, same exposed data representation, no extra discovery examples |
| B2 | Frozen model + same tools/time budget; no paired examples |
| B3 | Frozen model + tools + unpaired or shuffled examples, equal exposure and token budget |
| B4 | Same model + tools + one correctly paired example |
| B5 | Same model + tools + two correctly paired examples |
| B6 | Same model + tools + larger diverse paired set |
| B7 | Human/reference hand-written translation operator + same execution substrate |
| B8 | Frozen artifact executed/transplanted with no original paired examples; remove artifact for matched control |

Control for time and tool-call allowances; also report actual measured cost, tokens, wall time, and CPU/GPU execution. B0/B7 test whether a model discovered more than ordinary geometry. Use equal-exposure versions of B3 for each paired-example count, and randomized discovery-room ordering. Separate improvements from direct in-context examples vs saved artifacts: test both with and without the artifact/examples in crossed arms. Log exposure to tool docs, prompt scaffolding and pretrained tools.

## Evaluation

Predeclare a primary endpoint for each direction. Suggested: T1 valid static-pixel depth MAE in meters at a known pose (also coverage and error quantiles); T3 surface F-score with fixed tolerances chosen from measurement noise and use-case needs. Report invalid rays, occluded regions, unmatched samples and failures instead of masking them as success.

Secondary metrics:
- Metric geometry: symmetric nearest-neighbor surface distances with uniform sampling, per-scene precision/recall at predeclared tolerances, dimensional error in meters; no unconstrained scaling alignment.
- Topology: precision/recall for room connectivity, openings and adjacency with a fixed correspondence rule.
- Projection: visibility-label precision/recall and correct depth ordering on overlapping surfaces.
- Uncertainty: coverage and interval width for numerical intervals; calibration or proper scoring when probabilities are provided; ambiguity-set coverage and abstention rate.
- Transfer: per-scene gain over strongest applicable control; leakage-resistant held-out performance by size, topology and representation category.
- Cost: median and distribution of wall time, model tokens, calls, tool runtime, stored artifact bytes and dependencies.

A candidate passes only if it improves the predeclared primary endpoint by a meaningful precommitted margin over matched controls without unacceptable degradation of coverage, topology, calibration or cost. Precommit margins and minimum sample size using pilot variability on DEV data. Report per-scene paired differences and bootstrap confidence intervals grouped by independent site; repeated frames are not independent replicates. Multiple tasks/comparisons are exploratory unless the analysis plan corrects for them.

## Failure modes

Style memorization; pretraining contamination; CAD vs as-built mismatch; registration/scale errors; depth sensor artifacts; impossible inference behind walls; hidden ground truth in adapter; common solver doing all the work; target-specific manual changes; compute imbalance. Report each as a possible alternative explanation, not as automatically ruled out.

## First practical milestone

Verify two paired small rooms and one suitable larger held-out indoor scene from licensed existing datasets. If no full bundle exists, run a strictly labeled geometry↔RGB-D pilot, then a separate LiDAR-grounded test. A synthetic smoke test is useful to validate the harness, but is not evidence for real-world capability.
