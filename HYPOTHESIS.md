# Hypothesis: discover the bridge before training it

## Scope

Given observations A and B of the same underlying phenomenon, a frozen foundation model M, an executable substrate E, and a bounded verifier V, can M construct a reusable translation artifact G that improves performance on unseen A↔B tasks? Can G survive transfer to other models and reduction into smaller equivalent mechanisms? Can elements of G guide future training?

This is **system-level** capability expansion. A frozen model with additional tools and data is not the same system as the original model alone. Improved performance is not evidence of new weights or hidden neural features.

## Vocabulary

- **Modality / representation:** a way of encoding a phenomenon, e.g. video, calibrated depth points, CAD solids, a relation graph. CAD is a symbolic/geometry representation, not a sensory modality in the same sense as LiDAR.
- **Paired observation:** recordings or derived representations tied to the same physical instance and, when necessary, time, coordinate frame and sensor calibration.
- **Translation:** a directed mapping that predicts a target representation from a source under specified assumptions. It may be one-to-many or undefined.
- **Operator:** an executable mapping plus its valid domain, units, preconditions, postconditions, error behavior and verification tests.
- **Grammar:** a set of composable operators and constraints enabling unseen translations. A successful instance or an unstructured list of rules is insufficient.
- **Candidate invariant:** a quantity or relation preserved by an explicitly specified transformation, within a stated tolerance and domain; cross-model agreement alone does not establish it.
- **Capability:** a bounded distribution of tasks, input access, accuracy, calibration, resource and reliability requirements.
- **Feature candidate:** an observable structural target or inductive-bias proposal. Discovery does not identify a particular hidden unit or prove trainability.

## Hypothesis ladder

H1: Correctly paired examples provide measurable benefit beyond equal-budget model/tool baselines, and beyond unpaired or shuffled examples.

H2: The benefit transfers to held-out instances and at least one novel structural configuration, with a frozen artifact and no access to target answers.

H3: At least part of the benefit is attributable to an inspectable external artifact, demonstrated by removal, artifact-only execution where possible, and transplant into another model.

H4: Independent runs yield functionally equivalent operators or preserved quantities. A subset is empirically sufficient over a declared test distribution after ablation. Nonconvergence is informative.

H5: A subsequent controlled training experiment can internalize part of this capability more efficiently or reliably than matched alternatives. Not tested by H1–H4.

## Nulls and alternatives

- Existing projection, rendering or reconstruction algorithms already explain performance; the model only invokes them.
- Correct pairings have no benefit over mispaired data or additional compute.
- The artifact encodes particular rooms, filenames, known datasets or hidden tool outputs instead of a transferable relation.
- Apparent grammar is pretrained knowledge or model-family convention shared across systems.
- An artifact works only with its originating model's unstated assumptions.
- Compression replaces useful uncertainty with unjustified certainty.
- A future training objective yields no incremental benefit over conventional paired-data supervision.

Support each hypothesis independently. A null result on H5 does not erase a useful external operator; a result on H1 does not establish H2–H5.

## Non-goals

No theory of human memory, universal perception, unbounded autonomous exploration, or promise that additional model training is unnecessary. No requirement to start with native LiDAR tokens or a particular proprietary model. No assumption that every representation shares a lossless common latent space.

The starting point is the observable relationship between representations, not a theory of what a model privately thinks.
