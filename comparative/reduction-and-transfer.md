# Independent discovery, invariants and minimality

The purpose of multiple runs is to explore the search space of representational bridges, then distinguish mechanisms from incidental implementation choices.

## 1. Independent discovery

Select several models, preferably different families/providers where permitted, and multiple seeds or fresh sessions per model. Each receives the same qualified examples, query formats, tools, budgets, verification interface and allowed outputs. Log model identifiers and any differences in modality access; a model that only sees text summaries is a distinct condition. No artifact or conversation sharing until independent submissions are frozen.

Treat model agreement as a hypothesis generator. Shared pretraining data, tools and conventions can yield agreement without any independent discovery. Compare against a no-example run from each identical model and against classical/reference programs.

## 2. Behavioral equivalence

Normalize only observable I/O conventions; don't force identical internal representations. Define semantic tests on equivalence classes of inputs:
- Rigid transforms: coordinate-dependent results transform consistently, while distances/adjacency should remain invariant where applicable.
- Scale and unit changes: dimensionless relations invariant; metric distances should scale or convert appropriately (equivariance, not invariance).
- Viewpoint and occlusion: predicted projections change with camera pose; stable world relations remain consistent.
- Refactoring: two different CAD decompositions of identical solids should produce equivalent geometry-level observations.
- Ambiguity: different scenes may have indistinguishable partial measurements; equivalence classes must not be spuriously collapsed.

Independent implementations that pass the same tests are candidates for functional equivalence on that domain only. Verify against measured data and known geometry, not majority voting.

## 3. Reduction

For artifact G, define performance vector P(G) = (accuracy, coverage, topology, calibration, cost, portability). Choose tolerances before reduction. Attempt:
1. Drop example pairs or units of detail.
2. Remove operators, constraints, metadata, intermediate fields or dependencies one at a time.
3. Replace implementation with equivalent simpler operator (and test combinations; single ablations miss interactions).
4. Limit code length, memory, tool calls, time, or examples while holding quality gates.
5. Restore any component whose removal breaks a gate on development cases.
6. Freeze reduced variants and evaluate once on independent final split.

A smaller artifact is not necessarily better: storage may trade against compute; fewer examples may trade against coverage. Report Pareto-nondominated candidates, resource accounting (including libraries, external services and implicit model priors), and empirical sufficiency. Do not claim proof of global minimality.

## 4. Transplant matrix

Rows = artifact producer (including reference human operator). Columns = receiver model or standalone executor. Each cell evaluates fresh receiver context with the frozen artifact but no original discovery pairs. Provide identical interface docs and permitted substrate. Record:
- Artifact-only, receiver-only, receiver + artifact, receiver + original pairs, and receiver + wrong/irrelevant artifact controls.
- Receiver access to tools and unchanged prompt budget; any adaptation explicitly separated.
- Deviations, fallback behavior, execution failures, runtime and confidence.

Ask whether transfer preserves original quality, improves receiver baseline, and survives removal of the producing model. If not, audit hidden prerequisites or model-specific conventions; a failed transplant is informative.

## 5. Round-trip and drift

A→B→A' and B→A→B' across model boundaries expose lost and hallucinated information. Test external truth at each step. A round-trip may be internally consistent but inaccurate, or lossy by construction: CAD layout cannot determine texture. Score only identifiable quantities and report cumulative drift; do not infer true semantic preservation from cycle consistency alone.

## 6. Candidate extraction

Output a registry of operator behavior, domains, invariant/equivariant quantities, minimal sufficient inputs, equivalence tests, negative examples and dependency assumptions. Disagreements should be preserved when not empirically resolved. Candidate training targets require stronger evidence than common vocabulary: independent transfer performance and causal removal/substitution results.
