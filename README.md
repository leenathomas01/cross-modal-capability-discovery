# cross-modal-capability-discovery

Discovering transferable computational representations through grounded cross-modal experimentation with existing foundation models.

**Research seed · 2026-12-19 · No experimental results yet**

## The idea

There may be capabilities we can uncover without immediately changing a foundation model's weights. Existing datasets often describe overlapping realities in different representational systems. Instead of training on all those data first, let frozen models investigate the relationships, construct executable translations, test them against observations, and extract the compact structures that transfer.

The eventual objective is not necessarily to keep the external machinery. It is to discover **what is worth encoding in a future model**.

The unit of discovery is a reusable cross-modal mechanism, not a successful answer or attractive reconstruction.

```mermaid
flowchart LR
 A[Existing aligned data] --> D[Independent frozen-model discovery]
 B[Executable tools] --> D
 D --> E[Candidate translation artifacts]
 E --> V[Blind evaluation]
 V --> R[Ablation and cross-model transfer]
 R --> F[Candidate training signal]
 V --> N[Failure / uncertainty register]
 R --> N
 F --> T[Separate controlled training experiment]
```

## Experiment 000 — The Ballroom

Give models two small indoor spaces expressed as CAD geometry, dimensions, depth/point measurements and walkthrough imagery. Let each independently discover a way of moving between these representations. Then provide CAD for an unseen, geometrically different ballroom-like space and ask it to predict observations, relations and views that are not supplied. Reverse the direction using partial observations to generate structured geometry.

A renderer can already turn complete geometry into images. This is the baseline, not the discovery. The experiment asks whether grounded examples enable **reusable, measurable transfer** beyond the same tools and model's existing capability without those examples.

The ballroom is the first unseen sentence; the grammar is the object of study.

## Research map

| File | Purpose |
|---|---|
| [HYPOTHESIS.md](HYPOTHESIS.md) | Claims, definitions, scope and null hypotheses |
| [architecture/discovery-loop.md](architecture/discovery-loop.md) | External discovery, artifact contract and evidence boundaries |
| [experiments/000-ballroom/protocol.md](experiments/000-ballroom/protocol.md) | Discovery, blind test and scoring design |
| [experiments/000-ballroom/datasets.md](experiments/000-ballroom/datasets.md) | Existing-data candidates, pairing and qualification gates |
| [experiments/000a-alien-ballroom/](experiments/000a-alien-ballroom/README.md) | Synthetic Alien Ballroom: unfamiliar composable conventions, harness, non-LLM DEV baselines |
| [comparative/reduction-and-transfer.md](comparative/reduction-and-transfer.md) | Independent models, invariants, minimality and transplantation |
| [architecture/training-bridge.md](architecture/training-bridge.md) | Candidate internalization, controls and feature promotion |
| [research/adjacent-work.md](research/adjacent-work.md) | Established foundations and research boundary |
| [research/next-experiments.md](research/next-experiments.md) | Possible extensions beyond geometry |
| [audit/claim-matrix.md](audit/claim-matrix.md) | Falsifiable claims and evidence gates |
| [audit/audit-register.md](audit/audit-register.md) | Run record and leakage checks |
| [audit/errata.md](audit/errata.md) | Corrections and invalidation |
| [schemas/run-manifest.example.json](schemas/run-manifest.example.json) | Illustrative run provenance contract |

## Boundaries

- Freeze model parameters during discovery; external state and generated code may change.
- Use lawful, pre-existing datasets where suitable; retain provenance and terms.
- Require calibrated evidence; keep unknowns unknown.
- Compare against conventional geometry tools, direct prompting, and equal-budget controls.
- Preserve independently discovered artifacts before cross-model exchange.
- No claim of neural feature discovery or model-level improvement until a separate training study supports it.
- No claims of novelty, performance, or particular commercial model internals are established here.

This is an exploratory research program, not a released benchmark, trained system, or demonstration of biological spatial cognition.
