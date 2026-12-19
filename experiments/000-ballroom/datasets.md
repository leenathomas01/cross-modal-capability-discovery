# Dataset qualification (initial survey)

These candidates were identified from public project documentation on 2026-12-19. No dataset has been downloaded, inspected, combined, or approved for this project. Check current terms, attribution, access requirements and sample-level overlap before use.

| Source | Stated relevant assets | Role / limitation |
|---|---|---|
| [ScanNet](https://github.com/ScanNet/ScanNet) | RGB-D sequences, camera poses, reconstructed surfaces and semantic annotations | Registered observations; access agreement required. Not automatically raw LiDAR or original architectural CAD. |
| [SceneCAD](https://github.com/skanti/SceneCAD) | CAD shells and wireframes annotated on ScanNet scenes | Strong starting candidate for room-scale layout pairing; annotations derived from scans, not independent as-designed CAD. |
| [Scan2CAD](https://github.com/skanti/Scan2CAD) | Object CAD correspondences/alignment annotations linked to ScanNet | Useful for object-level tests; proxy CAD shapes may differ from actual objects. |
| [ARKitScenes](https://github.com/apple-aiml-research/ARKitScenes/blob/main/DATA.md) | Indoor RGB/depth data and documented raw, 3D detection and depth-upsample subsets | Candidate for real depth/LiDAR-grounding extension; verify capture device, poses, high-resolution references and per-scene asset availability. No established architectural CAD pairing here. |
| [Structured3D](https://structured3d-dataset.org/) | Design-derived 3D structure annotations and synthetic photorealistic views | Controlled geometry and synthetic observation experiments; terms apply. Do not call synthetic depths physical measurements. |

## Important distinction

A single project may provide different representations, while a second project may cover similar *types* of rooms rather than the same physical rooms. Never combine two datasets as if they were paired solely because they share semantics (e.g., both contain bedrooms). Pair by verified physical-instance ID, coordinate registration and capture time where meaningful.

SceneCAD + ScanNet is the most concrete candidate for an existing CAD-layout/RGB-D pilot, subject to actual access and scene-level checks. ARKitScenes does not automatically close the full CAD-to-LiDAR loop. The initial plan intentionally permits partial-modality pilots rather than requiring expensive new data capture.

## Required scene manifest

- Dataset names/versions, terms, authorized access location, asset hashes and physical-instance IDs.
- CAD type: measured/annotated shell, as-designed CAD, object proxy or synthetic geometry. Explicit completeness and known deviations.
- Sensor type/source, raw vs derived depth, calibration, coordinate frames, units, accuracy, pose timestamps, capture date, filtering and valid masks.
- RGB sequence and sync, associated pose/intrinsics, coverage and privacy/redaction status.
- Dimensions: independently measured or derived; source and error estimates.
- Pairing evidence: transform, matched identifiers/landmarks and registration residuals, actual vs simulated.
- Split assignment by independent site and geometry family; all repeats of a physical scene in one split.
- Visibility and eval-label provenance: independent evidence vs derived from the same input representation.
- Leakage audit: no hidden truth in filenames, metadata, ground-truth camera transformations beyond supplied task setup, default tool assets or retrieved answers.

## Qualification gate

A scene enters a phase only if it has suitable rights, verified identity alignment, declared units/calibration, usable coverage, a declared independent or derived target and no split overlap. For real-world metric testing, distinguish sensor error, as-built mismatch and annotation error from system error. Exclude or separately score missing/inconsistent surfaces.

Public benchmark data might already be in pretraining. Prefer authorized withheld or newly generated parametric layouts with unknown randomized conventions for contamination-resistant tests; report synthetic evidence separately. New data collection is a fallback, not a requirement of the project.

No raw data, restricted examples or withheld labels should be committed. Keep access-controlled assets outside this repository.
