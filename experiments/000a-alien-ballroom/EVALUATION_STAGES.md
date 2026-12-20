# Evaluation stages: discovery vs final

000A has two stages with different evidential status. Results from the two are never pooled.

## Stage D: discovery on the frozen packets

| | |
|---|---|
| Inputs | the 34 frozen packets (commit `8676922`, `FREEZE.json`), generated from the **public** seeds `DISCOVERY_SEED` and `DEV_QUERY_SEED` |
| Who sees what | Participants see only their packet. Answers are recomputed inside the evaluator and never shown. |
| How blindness is kept | Session isolation only. The repository is public, and anyone with it can regenerate every DEV answer. |
| Scoring | `evaluate_artifact.py --packet-id <id>` on the DEV queries contained in the packet |
| Status of results | **Development evidence.** Valid for paired-vs-shuffled and k contrasts *among blind sessions*. These queries are also the ones the non-LLM baselines were debugged on (RESULTS.md), so DEV numbers are not a clean comparison against those baselines. |
| Feedback | none to participants before their submission is frozen |

## Stage F: final evaluation on a secret seed

| | |
|---|---|
| Inputs | the **same frozen artifacts**, unchanged (same SHA-256), plus queries generated from a secret seed that doesn't exist yet |
| What is new | New query rooms (small, ballroom) and new T5 ambiguity scenes under the four discovery conventions. The discovery conventions and discovery examples are identical to Stage D: the artifact is tested on rooms it has never seen, under the conventions it was built for. |
| What is not new | The generator code, the families, the metrics (evaluator 000A-eval-1.1) |
| How blindness is kept | The seed is committed before it's used (FINAL_SEED_PROCEDURE.md), so it can't be chosen after seeing submissions. Its value is unknown to every participant, and to the assistant that built the generator. |
| Scoring | `evaluate_artifact.py --artifact <frozen dir> --packet-id <id> --split final`, run **once** per frozen artifact, inside the namespace sandbox (SECURITY.md) |
| Status of results | **The reportable result.** No re-tuning after Stage F scores. A new attempt needs a new seed, a new commitment and a new stage. |

## Order of operations

1. Run Stage D sessions (ASSIGNMENT_SCHEDULE.md). Each submission is frozen, and its hash recorded in `blind/assignment_schedule.csv`.
2. The seed commitment is published (FINAL_SEED_PROCEDURE.md). **Preferably before step 1 ends.**
3. All submissions are frozen. Their hashes are committed to the repository, the **submission ledger**.
4. The seed is revealed to the evaluator only. Stage F runs once per artifact.
5. The seed and the evaluation outputs are published. Anyone can check the seed against the commitment, and the commit timestamps against the submission ledger.

## Known issue E002: final evaluation of combination packets (found before any submission, not yet fixed)

`world.build_split("final")` draws **new** combinations of conventions, and `evaluate_artifact.py --split final` would score a combination-packet artifact against the final split's combination with the same index. But a combination-packet artifact was calibrated on one specific DEV combination, so it would be scored against a convention it has never seen. That doesn't measure what the combination condition is for.

**Proposed fix (needs a decision; it would bump the frozen evaluator to 000A-eval-1.2 without changing any packet):**
- **F-a:** score combination-packet artifacts on final-seed rooms under **their own** DEV combination convention. This is "unseen rooms" generalisation for combination packets.
- **F-b:** treat new final combinations as a separate later stage: fresh discovery sessions on new combination packets generated from the secret seed after Stage D closes. This is the real "unseen combination" test.

Until a decision is recorded, Stage F results for combination packets aren't valid. The 28 discovery-convention packets are unaffected. Logged as erratum E002 in `audit/errata.md`.

### Resolution (2026-12-20): option F-a adopted, evaluator 000A-eval-1.2

- Combination-packet artifacts are scored at Stage F on **final-seed rooms under their own DEV combination convention**: the exact convention dict the packet was generated from, with the same variants and the same parameters (`alienballroom/final_split.py`). No new convention is introduced. A test asserts equality of the convention dicts.
- Discovery-convention groups are generated exactly as in v1.1. A test asserts the rooms are identical for the same seed.
- F-a combination rooms come from an independent stream of the final seed, and a test asserts they don't coincide with any DEV room.
- **Option F-b is preserved** as a separate future experiment: [../000b-compositional-generalization/](../000b-compositional-generalization/README.md).
- All 34 packets are byte-identical; `freeze.py` checks this before freezing. The text of E002 above is kept as written.
