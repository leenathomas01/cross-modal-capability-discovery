# Experiment 000A: The Alien Ballroom

**Status (2026-12-20):** frozen for the independent model arms at evaluator 000A-eval-1.2 (`FREEZE.json`, with its freeze history). **Construction phase complete.** The next step is the 12-session feasibility pilot (PILOT_RUN_SHEET.md). Results will arrive as frozen submissions. Synthetic environment, evaluation harness and all non-LLM arms built and run on the public DEV split. No LLM arm has been run yet. The final seed hasn't been generated: it will be arranged independently after submissions are frozen.

The geometry is familiar; the conventions are alien. Every link between CAD, pose and sensor goes through unfamiliar but internally consistent transformations drawn from 11 composable families. Projection-geometry knowledge alone can't solve the tasks. A system has to identify the mapping from paired examples. The reconstruction score is evidence. The translation mechanism is the research object.

Start here:

| File | What it holds |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | tasks T1–T5, arms, frozen metrics, isolation, decision rules |
| [GENERATION.md](GENERATION.md) | every generator assumption, transformation families, gauge equivalences, identifiability gate, T5 construction, seeds |
| [PARTICIPANT_INSTRUCTIONS.md](PARTICIPANT_INSTRUCTIONS.md) | **neutral sheet given to every participant session** |
| [ASSIGNMENT_SCHEDULE.md](ASSIGNMENT_SCHEDULE.md) | randomized packet × family × replicate schedule, priority tiers |
| [EVALUATION_STAGES.md](EVALUATION_STAGES.md) | Stage D (discovery on frozen packets) vs Stage F (final, secret seed); known issue E002 |
| [PILOT_RUN_SHEET.md](PILOT_RUN_SHEET.md) | **organizer run sheet for the 12 pilot sessions** (`export_pilot_bundles.py`, `pilot_decision.py`) |
| [PILOT.md](PILOT.md) | 12-session feasibility pilot: preselected packets, sealed scores, go/no-go criteria |
| [SECURITY.md](SECURITY.md) | scoring isolation: sandbox design and adversarial verification (E003) |
| [FINAL_SEED_PROCEDURE.md](FINAL_SEED_PROCEDURE.md) | offline seed generation + commitment, for Zee (`tools/final_seed_offline.py`) |
| [SUBMISSION_CONTRACT.md](SUBMISSION_CONTRACT.md) | **standardized participant contract** (000A-sub-1.0) + [blind/](blind/) schema and self-check |
| [ARTIFACT_CONTRACT.md](ARTIFACT_CONTRACT.md) | organizer notes, original draft, transplant protocol |
| [FREEZE.json](FREEZE.json) | frozen versions, source-file hashes, bundle-manifest hash |
| [blind/packet_key.json](blind/packet_key.json) | evaluator-side map from opaque packet id to condition |
| [RESULTS.md](RESULTS.md) | DEV findings and the negative-results register |
| `runs/dev/summary.md` | auto-generated tables |
| `runs/dev/results.json` | every per-item score |
| `runs/dev/artifacts/<group>/<arm>/` | frozen manifest (operators, parameters, search log, failed mappings, alternatives, assumptions, dependencies) + call trace |

## Layout

```
alienballroom/
  geometry.py     2.5D rooms, exact raycaster, free-space visibility, grid -> polygon
  conventions.py  the 11 transformation families (codecs, projections, frames, schemas)
  world.py        procedural rooms, identifiability gate, T5 ambiguity families, splits
  artifact.py     instrumented operator-composition artifact, oracle and naive arms
  search.py       calibration/search solver, grammar-transfer and monolithic-transfer solvers
  harness.py      agent-visible episode construction and evaluation loops
  scoring.py      blind evaluator (truth-side only)
run_dev.py            run every non-LLM arm on DEV
summarize_results.py  results.json -> summary.md
export_packet.py      agent-visible packet builder (examples + query inputs only)
export_blind_bundle.py  freeze + write the blind participant bundle outside the repo
evaluate_artifact.py  blind evaluation of a submitted artifact (dev or final)
make_final_seed.py    create the private final seed + public commitment (run offline)
tests/                generator invariants (codec round-trips, oracle = truth, T5 renders identical, ...)
examples/reference_search_artifact/  contract smoke test (not a legitimate submission)
```

## Reproduce

```bash
pip install numpy scipy pytest
python -m pytest tests -q
python run_dev.py            # ~6 min on 2 CPU cores
python summarize_results.py
```

## Running an independent model arm

1. Take one packet from the frozen blind bundle. Its id is opaque, and its condition lives only in `blind/packet_key.json`.
2. Start a fresh session **with no web access and no access to this repository**. The repo is public and contains the full answer space. Give it the packet directory, `SUBMISSION_CONTRACT.md`, `manifest.schema.json` and `check_submission.py`. Nothing else.
3. The session submits a directory per the contract and runs `check_submission.py`. The printed SHA-256 is the frozen submission.
4. In a process the session can't reach: `python evaluate_artifact.py --artifact <dir> --packet-id <id>`. This refuses to run if the frozen sources changed, or if the generator no longer reproduces the packet.
5. Final numbers: after submissions are frozen, the final seed is arranged independently (`make_final_seed.py`, offline), and `--split final` runs once per frozen artifact.
