# From external discoveries to candidate training features

The original motivation is to expose *how translation can be made to work* and use verified parts to propose what future training might encode. Discovery artifacts are observable computational structures, not neural activations, private reasoning or evidence of representation localization.

## Promotion pipeline

1. Verify artifact yield on held-out data relative to meaningful controls.
2. Show causal contribution (artifact removal, substitution, transplant) and reduce redundancy.
3. Extract candidate supervision. For each, specify input information, ground-truth target, negatives, ambiguity, invariance/equivariance, domain assumptions and expected downstream benefit.
4. Generate lawful, diverse, provenance-linked training examples. Include disconfirmed mappings, missing modalities and unidentifiable targets, not just success.
5. Separate discovery / training / validation / final test splits by source phenomenon. Keep near-duplicates and synthetic derivatives in the same split.
6. Test an internalization intervention separately. Reopen the audit if it fails.

## Candidate forms

| Artifact evidence | Training proposal | Potential measurement |
|---|---|---|
| Verified cross-modal correspondence | Matched/mismatched supervision or representation alignment | Held-out retrieval and transfer of metric relations |
| Intermediate geometric primitives or relations | Auxiliary structured prediction targets | Relation, scale and topology error |
| Validated transformation/equivariance tests | Consistency loss or structured architecture constraints | Behavior under pose, scale and schema shift |
| Executable operator plus known correctness | Distill verified input/output pairs or observable execution traces | Transfer quality vs artifact-assisted inference cost |
| Known ambiguity / missing information | Calibration, mask or multi-hypothesis prediction targets | Coverage, abstention, proper scoring |
| Shared structural representation | Predict a target representation rather than raw pixels/points | Cross-modal generalization; feature probes, intervention, downstream utility |

These are proposals, not proven features. A learned representation may not map one-to-one onto an operator. Discrete relations, encoders, auxiliary heads, adapter training or structured tokenization are all possible mechanisms; choose only after evidence. Avoid prematurely specifying model architecture.

## Separate training study

Use a small trainable surrogate or accessible model before considering a foundation-model run. Compare:
- Matched conventional supervision on original paired data.
- Same-volume generated answer-only distillation.
- Validated operator-derived structural targets / intermediate-state supervision.
- Randomized or nonvalidated structural targets as negative control.
- External artifact as reference ceiling, not a trained comparator.

Match model initialization, data, compute as far as practicable, training recipes and evaluation; report extra generated data and total discovery plus training cost. Cross multiple seeds. Compare transfer, robustness, calibration, data efficiency, and inference latency without access to external artifact; record regressions on unrelated tasks. Test whether any improvement is specific to the structural signal rather than extra data or compute. If proposing a particular latent representation, design probes and causal interventions where model access allows, and avoid declaring mechanism from decodability alone.

A finding that conventional supervised training is better, or that an external tool remains indispensable, is valid. The objective is evidence about useful capability expansion, not replacement of all tools by larger models.
