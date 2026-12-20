# Audit register

Created 2026-12-19. One synthetic DEV run of non-LLM baselines (000A) is recorded. No LLM discovery runs, data acquisitions, model training or final-split evaluations.

## Run ledger

| Run ID | Date | Experiment and condition | Frozen artifact / manifest | Evidence | Outcome |
|---|---|---|---|---|---|
| 000a-dev-nonllm-1 | 2026-12-19 | 000A Alien Ballroom, DEV, all non-LLM arms (first full run) | overwritten | errata E001 | Invalidated: NaN ranking bug in grammar solver |
| 000a-dev-nonllm-2 | 2026-12-19 | 000A Alien Ballroom, DEV, all non-LLM arms | `experiments/000a-alien-ballroom/runs/dev/artifacts/*/*/manifest.json` (content-hashed IDs) | `runs/dev/results.json`, `RESULTS.md` | Reported; DEV used for debugging, so not clean for these baselines |
| 000a-dev-nonllm-3 | 2026-12-20 | 000A DEV rerun under evaluator 000A-eval-1.1 (T5 Amendment 1, T3 oracle-relative) | same content-hashed manifests as -2 | `runs/dev/results.json`, `RESULTS.md` (update box) | Reported; T1-T3 reproduced exactly |
| 000a-freeze-1 | 2026-12-20 | Freeze for independent model arms: 000A-gen-1.0 / 000A-eval-1.1 / 000A-sub-1.0, 34 blind packets | `experiments/000a-alien-ballroom/FREEZE.json`, commit `8676922` (tag `000a-freeze-1` exists locally only: the session proxy did not accept tag pushes) | `blind/packet_key.json` (evaluator side) | Frozen; final seed not generated |
| 000a-freeze-2 | 2026-12-20 | Re-freeze at 000A-eval-1.2 (F-a final split, sandboxed scoring, --seal); packets byte-identical | `experiments/000a-alien-ballroom/FREEZE.json` (history keeps freeze-1) | `runs/regression_eval-1.2.json`, `security/verification_report.json` | Frozen; final seed not generated |
| 000a-construction-complete | 2026-12-20 | 12 self-contained pilot bundles, organizer run sheet, operational-only go/no-go script; construction phase closed | `blind/pilot_bundles.json` (bundle hashes) | `PILOT_RUN_SHEET.md`, `pilot_decision.py` | Awaiting pilot sessions; final seed not generated |

Use one immutable manifest per attempted run, including failures. Start from [example run manifest](../schemas/run-manifest.example.json); it is intentionally not a populated result. Store restricted references outside public Git; use non-sensitive hashes and authorized evidence pointers.

## Pre-run audit

- [ ] Data rights, scene identity, calibration, target independence reviewed.
- [ ] Physical vs synthetic/derived assets labeled.
- [ ] Discovery/dev/final split grouped by phenomenon and frozen; duplicate and pretraining contamination risks documented.
- [ ] Task definitions, margins, metrics, masks and sample-size plan frozen.
- [ ] Model versions, context, adapters, prompts, seed policy, tools, compute and access limits logged.
- [ ] Classical/reference, no-example and shuffled-pair controls specified.
- [ ] Blind evaluator isolated from all discovery agents; no answer leakage.
- [ ] Independent model runs isolated from each other.
- [ ] Budget stop, failures, missing data and abstentions scored/reported.

## Post-run audit

- [ ] Verify hashes and match submitted artifact to run.
- [ ] Test actual removal/substitution and resource accounting.
- [ ] Confirm no post-test manual fixes or repeated final-set optimization.
- [ ] Inspect score distributions, outliers, calibration and independent-site uncertainty.
- [ ] Record negative and null cases, not only successes.
- [ ] Separate what the model added from what the conventional tool already provided.
- [ ] Update each supported/refuted/inconclusive claim with evidence link and scope.
- [ ] Review rights before sharing outputs; never publish raw restricted assets.
