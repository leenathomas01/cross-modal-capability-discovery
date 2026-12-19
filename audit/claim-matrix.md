# Claim matrix

All substantive claims are hypotheses; no runs have occurred. Status vocabulary: proposed / tested / provisionally supported / refuted / inconclusive / invalidated. A change in status requires an immutable evidence link and reviewer/date.

| ID | Claim | Required evidence | Disconfirmation/alternative | Status |
|---|---|---|---|---|
| C01 | Paired examples improve frozen-system translation | B4–B6 vs matched B2/B3 on blind tests, predeclared margin | No benefit, or same gain from shuffled examples/equal compute | proposed |
| C02 | Discovered grammar generalizes beyond examples | Multiple unseen sites/configurations and perturbed conventions, no test tuning | Works only on known families or exact input format | proposed |
| C03 | Artifact contributes causally | Removal/addition/transplant controls; measured gain | Model/tool prior alone produces equivalent score | proposed |
| C04 | Transfer across models is possible | Frozen producer artifact applied by independent receiver and/or executor; compare receiver-only | Hidden model-dependent context or adaptations account for gains | proposed |
| C05 | Candidate invariant survives independently verified translation | Define transform and domain/tolerance; independent outputs and external truth | Agreement without correctness, violations in held-out domain | proposed |
| C06 | Reduced artifact is empirically sufficient | Precommitted quality gates, repeated ablations and independent final evaluation | Compression removes essential information or costs more elsewhere | proposed |
| C07 | Candidate training signal adds value | Separate matched training study with final test and regression checks | More data/compute explains result; no gain or regressions | proposed |
| C08 | System distinguishes unidentifiable targets | Ambiguity suite with coverage/calibration and independent target constraints | Confident fabricated unique answer or excessive abstention | proposed |

Dependencies: C07 is evaluated separately and should be motivated by C01–C06 as applicable, not inferred from them. C05/C06 concern a bounded domain, not mathematical universality. Evidence may be negative. Use [audit register](audit-register.md) and [errata](errata.md) for reports and corrections.

## Evidence notes (status unchanged)

- 2026-12-19, 000A DEV, non-LLM baselines only (`experiments/000a-alien-ballroom/RESULTS.md`). The harness can measure C01 (paired vs shuffled at matched budget), C02 (unseen rooms and unseen convention combinations, kept separate), C03 (manifest-only execution, operator ablation) and C08 (verified indistinguishable T5 alternatives). A search baseline that is *given* the hypothesis space shows large pairing and compositional effects. That is evidence the environment is well-posed, not evidence of discovery, so no claim changes status.
