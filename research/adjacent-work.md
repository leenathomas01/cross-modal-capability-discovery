# Adjacent research and claim boundary

Initial orientation, not a systematic literature review or a novelty claim.

- [Scan2CAD (Avetisyan et al., 2019)](https://arxiv.org/abs/1811.11187): aligning CAD shapes with physical RGB-D scans. Relevant baseline and source of correspondence concepts.
- [SceneCAD (Avetisyan et al., 2020)](https://github.com/skanti/SceneCAD): CAD-layout annotation and joint scene/object layout estimation. Candidate data and geometry baseline.
- [CLIP (Radford et al., 2021)](https://arxiv.org/abs/2103.00020): learned image-text alignment through large-scale paired training. Establishes prior work on cross-modal learning; contrasts with a frozen-model discovery phase.
- [Code as Policies (Liang et al., 2022)](https://arxiv.org/abs/2209.07753): models compose executable policies from examples and APIs. Relevant program synthesis precedent.
- [Voyager (Wang et al., 2023)](https://arxiv.org/abs/2305.16291): external executable skill library and iterative environment feedback without fine-tuning the black-box model. Particularly relevant precedent for persistent system-level capability.
- [I-JEPA (Assran et al., 2023)](https://arxiv.org/abs/2301.08243): predictive learning in representation space, rather than pixel reconstruction. Inspiration for possible later training targets, not evidence for the proposed cross-modal discovery method.

Also examine inductive program synthesis, symbolic regression, system identification, multimodal contrastive learning, cross-view geometry, knowledge distillation, representation probing, domain adaptation and active learning before making any originality claim.

The proposed research emphasis is the *joint protocol*: grounded paired data, frozen-model independent discovery of externally inspectable translation artifacts, blind transfer, competing non-model baselines, cross-model transplantation, ablation/minimality, and only then a candidate feature-training study. Each individual element has established relatives. Whether this particular protocol yields practical or scientific incremental value is open.

The project is model-agnostic. No commercial-model benchmark figures, undocumented internal architecture or claims about native raw sensor support are required.
