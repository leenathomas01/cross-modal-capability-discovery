# Experiment 000B (proposed): compositional generalization to unseen combinations

**Status:** proposal only. It preserves option F-b from erratum E002 (2026-12-20). Nothing has been built or run.

## Question

Can a discovering system that has met each component of a convention (in 000A's discovery conventions) identify a **new combination** of those components from minimal calibration? And does a decomposed artifact do this better than learning from scratch? The 000A DEV baselines suggest the effect can be measured: grammar reuse 1.00 / 1.00 / 0.92 vs scratch 0.80 / 0.67 / 0.50 on T1 from one view. But those baselines had privileged access to the operator library.

## Why it's separate from 000A

000A's final evaluation (evaluator 1.2, option F-a) freezes each combination artifact *with* the convention it was calibrated on, and tests only unseen rooms. Testing unseen combinations needs fresh calibration on conventions that don't exist yet. That means **new discovery sessions**, not re-scoring frozen artifacts.

## Sketch (to be designed and preregistered before any run)

- **Conventions:** new combinations drawn from the 000A families under a secret seed, after 000A Stage D closes. Each must contain at least one never-co-occurring pair of variants and differ from every 000A convention in at least 4 families.
- **Arms:**
  - receiver given its own frozen 000A artifact(s) plus one calibration view;
  - receiver given one calibration view only;
  - receiver given another model's artifact;
  - a shuffled calibration view.
- **Metric:** 000A T1–T3 on new rooms, plus whether the receiver reuses named operators from the artifact (instrumented).
- **Isolation:** the same sandboxed evaluator, and the same commitment procedure for its own seed.
