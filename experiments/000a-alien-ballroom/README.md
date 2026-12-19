# Experiment 000A: The Alien Ballroom

**Status (2026-12-19):** synthetic environment, evaluation harness and all non-LLM arms built and run on the public DEV split. No LLM arm has been run yet. The final split hasn't been generated, and its seed doesn't exist yet.

The geometry is familiar; the conventions are alien. Every link between CAD, pose and sensor goes through unfamiliar but internally consistent transformations drawn from 11 composable families. Projection-geometry knowledge alone can't solve the tasks. A system has to identify the mapping from paired examples. The reconstruction score is evidence. The translation mechanism is the research object.

Start here:

| File | What it holds |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | tasks T1–T5, arms, frozen metrics, isolation, decision rules |
| [GENERATION.md](GENERATION.md) | every generator assumption, transformation families, gauge equivalences, identifiability gate, T5 construction, seeds |
| [ARTIFACT_CONTRACT.md](ARTIFACT_CONTRACT.md) | what a submitted translation artifact must expose and record |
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
export_packet.py      agent-visible packet for an LLM arm (examples + query inputs only)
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

## Running an LLM arm

1. `python export_packet.py --group disc0 --k 2 --out /somewhere/packet` (add `--shuffled` for the control).
2. Give the agent **only** the packet directory. This repository contains the generator and the full answer space.
3. The agent writes an artifact directory per ARTIFACT_CONTRACT.md. Freeze it.
4. `python evaluate_artifact.py --artifact /somewhere/artifact --group disc0` in a process the agent can't reach.
5. For final numbers, someone other than the discovering agent runs `make_final_seed.py` offline, commits only `FINAL_SEED_COMMITMENT.txt`, and runs `--split final` once per frozen artifact.
