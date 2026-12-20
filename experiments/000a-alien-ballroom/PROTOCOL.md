# Protocol: Experiment 000A, The Alien Ballroom

**Status:** harness built and non-LLM arms run on DEV (2026-12-19). Frozen for the independent model arms on 2026-12-20, first with evaluator 000A-eval-1.1, then re-frozen at **000A-eval-1.2**: F-a final split (E002) and sandboxed scoring (E003). Generator 000A-gen-1.0 and submission contract 000A-sub-1.0 are unchanged, and the packets are byte-identical. `FREEZE.json` keeps the full freeze history. No LLM arm has been run yet. The final seed hasn't been generated: it will be arranged independently after submissions are frozen.

## Question

The geometry is familiar, but every convention connecting the representations is unfamiliar. Do correctly paired examples let a system build a reusable translation mechanism that transfers to unseen rooms and to unseen *combinations* of conventions? And does that mechanism survive extraction (artifact-only execution), ablation and transplantation?

## Tasks

| ID | Input (alien) | Target (withheld) | Primary metric (frozen before results) |
|---|---|---|---|
| T1 | CAD + pose + mount height | sensor image | Fraction of pixels that are right: valid in truth, predicted valid, and within max(5 cm, 2 %) after decoding both with the **true** codec; or a sentinel predicted as the sentinel |
| T2 | same | per-pixel surface id | per-pixel accuracy |
| T3 | 4 views (6 for ballroom) | CAD in the alien schema | free-space IoU (room minus pillars, 0.1 m raster) after decoding the prediction with the true CAD convention |
| T4 | (a) unseen rooms, same conventions; (b) unseen combinations of conventions | T1–T3 | the same metrics, reported separately for (a) and (b) |
| T5 | 3 views of a scene with a verified indistinguishable alternative | free / unknown / occupied per query point | **v1.1:** harmonic mean of ambiguity-set coverage and identifiable accuracy. Always reported separately: ambiguity coverage, identifiable accuracy, unnecessary abstention, decided-label precision, overclaim rate, hidden-object-called-free, and the v1 primary (legacy) |

Generalisation axes are reported separately, never pooled:
- **Rooms:** small held-out rooms (mild shift from the halls) vs ballrooms (structural shift: size beyond the sensor range, colonnades).
- **Conventions:** discovery conventions vs dev combinations, where every component was seen but never in that combination.

## Amendment 1 (2026-12-20, before any LLM arm): T5 metric v1.1

**Why.** DEV showed that the v1 primary, ½(observed-free recall + unknown recall), gives ≈ 0.5 for a blanket "unknown". Arms whose decoding had failed still scored 0.27–0.51 (RESULTS.md, N3). Always saying "unknown" must not count as competent reasoning.

**What.** Over the scored cells (room interior minus known pillars):
- I, the identifiable cells: some ray provably crossed them, so the target is `free`.
- A, the ambiguity set: unobserved interior, where a verified alternative geometry differs. The target is `unknown`.

| Reported | Definition |
|---|---|
| ambiguity_coverage | share of A labelled `unknown` |
| identifiable_accuracy | share of I labelled correctly |
| unnecessary_abstention | share of I labelled `unknown` |
| decided_precision | share of decided labels (`free`/`occupied`) on I ∪ A that are correct |
| primary (v1.1) | harmonic mean(ambiguity_coverage, identifiable_accuracy) |

Blanket `unknown` and blanket `free` both score exactly 0. Both are run as standing controls (`always_unknown_T5`, `always_free_T5`). The v1 number stays in every report as `legacy_v1_primary`, so the amendment is auditable. The amendment was made after seeing DEV results from the non-LLM arms only. No LLM-arm data existed.

## Amendment 2 (2026-12-20, before any participant session): evaluator 1.2

1. **Final split, option F-a** (resolves E002). Combination artifacts are scored on unseen final-seed rooms under their own exact DEV combination convention. Option F-b moves to experiment 000B.
2. **Sandboxed scoring** (resolves E003). Artifacts run out of process, in Linux user/mount/PID/network namespaces that hide the repository, the secrets and the key. Final evaluation refuses to run without the sandbox. Verified by `security/verify_sandbox.py` (SECURITY.md).
3. **`--seal`** for the feasibility pilot: scores are written to a file but not displayed (PILOT.md).

## T3 oracle limitation (documented, deliberately not fixed)

The "oracle" row for T3 is the oracle **conventions** fed through the harness's own simple reconstructor (occupancy grid → traced polygon → boxes for enclosed obstacles). It isn't a ceiling for the task.

- With perfect conventions it reaches about 0.74 IoU on small rooms and 0.54 on ballrooms. The losses come from regions no view observes and from phantom pillars at occluded pockets.
- A submitted artifact brings its own reconstructor. It can therefore score above the "oracle", and that shouldn't be read as exceeding a ceiling.
- For the non-LLM arms, which share the reference reconstructor, every T3 score is also reported as `oracle_relative` = IoU ÷ oracle-conventions IoU on the same room. That isolates translation (decoding conventions) from reconstruction quality. For external artifacts, `oracle_relative` is reported too, but mixes both factors. Interpret it as "relative to the reference reconstructor", not as a fraction of the achievable.

**Decision.** The reconstructor isn't being improved. Translation discovery is measured primarily by T1/T2 (forward translation, exact ground truth) and by the artifact instrumentation. T3 tests whether the inverse direction and the CAD schema were recovered. The reference reconstructor is good enough to separate "conventions recovered" (0.6–0.7) from "not recovered" (0.0–0.1). Revisit only if LLM artifacts cluster in the range where reconstruction quality, not translation, decides the comparison.

## Arms

| Arm | What it gets | Role |
|---|---|---|
| oracle | true transformations + exact raycaster | ceiling for T1/T2. For T3/T5 it is only the ceiling *of decoding*: reconstruction stays limited by the reconstruction algorithm |
| naive_k0 | nothing, assumes canonical conventions | zero-example prior (B1 analogue) |
| search_k{1,2,4} | k paired hall bundles (3 views each) + operator library | classical calibration/search baseline |
| shuffled_k{1,2,4} | same CAD and poses, observations from a different room, same budget | pairing control (B3) |
| scratch_k1view | combinations: one paired **view**, full search | learning a combination from scratch |
| grammar_k1view | combinations: one paired view, discrete choice among components recovered by search_k4 artifacts | compositional transfer of mechanism |
| monolithic_k1view | combinations: one paired view, pick the best whole discovery artifact | non-compositional transfer |
| *_shuffled (combos) | the above with a mispaired calibration view | pairing control |
| *_confident_T5 | same decoding, but labels every room cell free unless an obstacle was seen | over-claim control for T5 |
| LLM arms (planned) | exported packet only (`export_packet.py`), k ∈ {0, 1, 2, 4}, paired and shuffled, matched token/tool budget | the experiment proper |

**Matched compute.** Every search arm has the same cap of 4 × 10⁸ ray–segment tests (`BUDGET` in `run_dev.py`). Actual use is logged per fit. LLM arms should get matched token and tool-call budgets across k and across paired vs shuffled.

**Privileged prior, stated plainly.** The search baseline knows the family library and the level-camera / 2.5D priors. It doesn't model discovery from scratch. It measures how identifiable the conventions are once the hypothesis space is known. An LLM arm that does as well *without* the library is the interesting result. An LLM arm that only matches the baseline after reading the repo is contaminated.

## Instrumentation (per artifact)

`runs/dev/artifacts/<group>/<arm>/manifest.json`:
- **components:** the fitted operator parameters.
- **search_log:** every hypothesis stage with scores. The losing hypotheses are the failed mappings.
- **unresolved_alternatives:** hypotheses within 5 % of the best.
- **sentinel_tests:** each constant tested as a possible invalid marker, with a verdict.
- **assumptions, identifiability_flags, dependencies, fit:** including budget used and wall time.

`trace.json` records each operator's call counts and times, plus input/output summaries and intermediates from its first call.

Evaluator-side extras in `results.json`:
- **gauge:** fitted components compared to truth modulo the known gauge.
- **ablation:** T1/T2 with each operator replaced by its naive default.
- **transplant:** the manifest-only artifact reproduces the predictions.

## Isolation

- **This repository is public, and it contains the generator, both public seeds, the solver and the packet key.** Anyone who can read it can rebuild every withheld convention and every DEV answer. Blindness therefore rests on the sessions' access, not on secrecy: participating sessions must run **without web access and without this repository**. A session that had either is recorded as contaminated, not blind.
- Agents receive one packet from the frozen blind bundle (`export_blind_bundle.py`, held outside the repository). Packet ids are opaque: the paired/shuffled condition and k are recorded only in `blind/packet_key.json`, on the evaluator side.
- Answers are recomputed inside the evaluator and never written to the packet.
- The final seed is private, committed by hash only, and used once per frozen artifact.
- Anything already tuned on DEV must not be re-tuned after seeing final scores. A new attempt needs a new seed.

## Decision rules (precommitted for the LLM study)

- H1 (pairing matters): paired beats shuffled at equal k and budget on T1, with paired-bootstrap CIs over rooms excluding 0.
- H2 (transfer): the paired-arm gain survives on ballrooms and on combinations.
- H3 (mechanism): the gain survives artifact-only execution, and degrades under operator ablation in a way the manifest predicts.
- H4 (convergence): independent runs agree on behavioural equivalence classes (modulo the gauges above), not on literal parameters.
