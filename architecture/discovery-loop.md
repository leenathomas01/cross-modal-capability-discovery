# External discovery architecture

The model is a search process over representational bridges. The tools are executable substrates, not evidence of understanding by themselves.

## Interfaces

| Layer | Responsibility |
|---|---|
| Data adapter | Make allowed input bytes or lossy views available; log every transformation and schema |
| Model runner | Fixed model/version, prompts, budget, allowed tools and seed where supported |
| Workspace | Version candidate graphs, programs, manifests, intermediate results and public explanations |
| Executor | Isolated, bounded execution with pinned dependencies and no hidden test access |
| Discovery verifier | Evaluate on authorized example/development data, return measured feedback |
| Blind evaluator | Separate process with withheld truth; no feedback until submission freezes |
| Artifact registry | Content hashes, provenance, preconditions, reference implementations, test domains |
| Reduction/transfer lab | Independently compare, remove, substitute and transplant artifacts |

Flow: qualify paired data → run independent discovery → test on authorized dev examples → freeze artifact → blind evaluate → reduce using development set → freeze again → final blind transfer evaluation → optionally propose training candidate.

The acquisition environment must not quietly solve the target. E.g., a CAD parser may provide a public geometry API, but a built-in renderer's projection rules count as prior tool functionality. The baseline gets the identical tool. Document adapters that expose coordinates, mesh conversion, depth visualizations or text summaries; they may leak useful structure.

## Candidate artifact contract

A candidate G must specify:

- Input/output schemas, modality and physical units, coordinate conventions; missing-data masks.
- Dependencies, external calls, resource requirements, deterministic or stochastic behavior.
- Operator inventory or a callable equivalent; domain/assumptions and expected equivariances.
- Provenance: paired examples used, source code and imported libraries, derivation record and versions.
- Evidence: observable intermediate results, executable tests, dev scores and failure cases; do not record or demand private chain-of-thought.
- Uncertainty: validity mask, intervals, multiple feasible candidates or explicit abstention where the target is unidentifiable.
- Stable artifact ID (hash of code/config/test spec) and an immutable submission bundle.

Allow models to choose their own representation. The contract describes observable behavior and exportability, not a prescribed latent format. Text-only descriptions are admissible for transfer comparisons but should be separated from directly executable artifacts.

## Epistemic separation

Each represented assertion is tagged measured / derived / hypothesized / unknown. Preserve calibration and error bounds. Unknown material, geometry behind occlusions, and inaccessible sensor responses must not be relabeled as observations. Store generated candidates separately from data.

Example: a CAD opening may constrain where a return is absent on a depth ray; it does not uniquely specify a door's material, current pose or sensor reflectivity. Two physical worlds can produce the same partial observation. A translator must permit both if evidence cannot distinguish them.

## Run controls

Use least-privilege data access, time/compute/token ceilings, isolated workspaces, no internet during blinded runs (or explicitly equivalent recorded retrieval for every group), and no access to other models' solutions during discovery. Record failures, retries and partial submissions, not just successful outputs. Do not quietly change model versions mid-run. Access to persistent modes is optional; compare fixed-budget and extended-budget conditions if available.

Publish only allowed metadata and generated artifacts; never commit private recordings, restricted assets, credentials or withheld labels to the repo.
