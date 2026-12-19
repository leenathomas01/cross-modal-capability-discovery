# Protocol: Experiment 000A, The Alien Ballroom

**Status:** harness built and non-LLM arms run on DEV (2026-12-19). No LLM arm has been run yet. The final split hasn't been generated.

## Question

The geometry is familiar, but every convention connecting the representations is unfamiliar. Do correctly paired examples let a system build a reusable translation mechanism that transfers to unseen rooms and to unseen *combinations* of conventions? And does that mechanism survive extraction (artifact-only execution), ablation and transplantation?

## Tasks

| ID | Input (alien) | Target (withheld) | Primary metric (frozen before results) |
|---|---|---|---|
| T1 | CAD + pose + mount height | sensor image | Fraction of pixels that are right: valid in truth, predicted valid, and within max(5 cm, 2 %) after decoding both with the **true** codec; or a sentinel predicted as the sentinel |
| T2 | same | per-pixel surface id | per-pixel accuracy |
| T3 | 4 views (6 for ballroom) | CAD in the alien schema | free-space IoU (room minus pillars, 0.1 m raster) after decoding the prediction with the true CAD convention |
| T4 | (a) unseen rooms, same conventions; (b) unseen combinations of conventions | T1–T3 | the same metrics, reported separately for (a) and (b) |
| T5 | 3 views of a scene with a verified indistinguishable alternative | free / unknown / occupied per query point | ½ (observed-free recall + justified-unknown recall). Also reports: overclaim rate (confident label where the evidence is ambiguous) and hidden-object-called-free (the concrete counterexample) |

Generalisation axes are reported separately, never pooled:
- **Rooms:** small held-out rooms (mild shift from the halls) vs ballrooms (structural shift: size beyond the sensor range, colonnades).
- **Conventions:** discovery conventions vs dev combinations, where every component was seen but never in that combination.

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

- Agents receive only an exported packet: examples and query inputs. Never this repository, which contains the generator and therefore the answer space.
- Answers are recomputed inside the evaluator and never written to the packet.
- The final seed is private, committed by hash only, and used once per frozen artifact.
- Anything already tuned on DEV must not be re-tuned after seeing final scores. A new attempt needs a new seed.

## Decision rules (precommitted for the LLM study)

- H1 (pairing matters): paired beats shuffled at equal k and budget on T1, with paired-bootstrap CIs over rooms excluding 0.
- H2 (transfer): the paired-arm gain survives on ballrooms and on combinations.
- H3 (mechanism): the gain survives artifact-only execution, and degrades under operator ablation in a way the manifest predicts.
- H4 (convergence): independent runs agree on behavioural equivalence classes (modulo the gauges above), not on literal parameters.
