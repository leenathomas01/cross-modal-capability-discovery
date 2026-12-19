# Errata and invalidation log

## E001 · 2026-12-19 · run 000a-dev-nonllm-1

- **Affected:** 000A grammar-transfer arm (`alienballroom/search.py::fit_grammar`), and latent in the other rankings.
- **Original output:** compositional transfer appeared to fail on combo1 (T1 0.057) and combo2 (T1 0.011).
- **Evidence:** the true combination scored ~1e-5 when evaluated alone, but widening one family's inventory made the "best" score worse, which is impossible for a minimum. Cause: non-finite scores (log/division at zero range) used as Python sort keys give an arbitrary order.
- **Correction:** non-finite scores map to the worst value in every ranking. Rerun as 000a-dev-nonllm-2: combo T1 small 1.000 / 1.000 / 0.923.
- **Impact:** the conclusion about compositional transfer reversed. The first run's directory was overwritten; its numbers are preserved here and in `experiments/000a-alien-ballroom/RESULTS.md`.

Do not silently rewrite a supported claim because an experiment was inconvenient. Record: erratum ID, date, affected claim/run/commit, original assertion, new evidence, correction, impact on downstream results, action, reviewer. Append a new entry to reverse a prior correction; retain the old entry.

## Initial caution register (not empirical findings)

- Complete CAD rendering is not evidence that an agent acquired a translation grammar.
- A CAD shell annotated from a scan is not independent architectural truth.
- RGB-D depth, LiDAR-derived depth, raw LiDAR returns and synthetic rays are distinct representations.
- Cross-model agreement is not proof of a physical invariant or neural feature.
- A successful external artifact does not establish that training can internalize it.
- Two small rooms and one larger room are a pilot, not proof of generalization.
- No dataset has yet been qualified for a genuine physical ballroom.
