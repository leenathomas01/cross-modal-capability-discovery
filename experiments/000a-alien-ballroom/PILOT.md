# Feasibility pilot (12 sessions)

**Purpose:** find out whether the protocol can be run, *not* whether discovery happens. The pilot comes before the 204-session schedule.

## Selection (made before any model outcome existed)

`make_pilot_schedule.py`, public seed 20261222, run on 2026-12-20. No participant session had been run by then. The only outcomes in existence were the non-LLM DEV baselines, and they saturate identically on every convention, so they couldn't steer the draw.

| Drawn | Value |
|---|---|
| discovery conventions | 2 of 4, at random |
| combination | 1 of 3, at random |
| example count | k = 2 (the main schedule's tier-1 contrast) |
| packets | 6: each drawn discovery convention × {paired, shuffled}, plus the combination × {paired, shuffled} |
| sessions | 6 packets × 2 model families (F1, F2) = 12, randomized order, families interleaved |

The selected ids are in [blind/pilot_selection.json](blind/pilot_selection.json) and the order in [blind/pilot_schedule.csv](blind/pilot_schedule.csv). Both hold opaque ids only.

## How pilot sessions run

Exactly as main sessions: fresh session, no web, no repository, only the five permitted items (ASSIGNMENT_SCHEDULE.md, "Running a session"). Record `status`, `submission_sha256` and `operator_minutes`.

## Pilot results stay sealed

Evaluate every pilot submission with:

```
python evaluate_artifact.py --artifact <dir> --packet-id <id> --seal
```

`--seal` writes the scores to a file but prints only operational status: whether evaluation ran, artifact errors, sandbox report and timing, plus the SHA-256 of the sealed results file. Record that hash in the notes column. **Don't open the sealed files** until the main schedule is complete. Any change made after the pilot must rest on operational evidence only, never on scores.

Pilot sessions aren't pooled with the main schedule. They're reported separately, as pilot data.

## Go / no-go criteria (preregistered)

| # | Criterion | Go if |
|---|---|---|
| 1 | Sessions that end with a submission (not aborted for environment or operator reasons) | ≥ 10 / 12 |
| 2 | Submissions that pass `check_submission.py` | ≥ 9 / 12 |
| 3 | Submissions the sandboxed evaluator processes without a harness error (artifact exceptions are scored, not harness errors) | all submissions |
| 4 | Manifests valid against the schema, with a non-empty `failed_mappings` | ≥ 9 / 12 |
| 5 | Sessions within the computation allowance | ≥ 10 / 12 |
| 6 | Isolation incidents (a session that reached the web, the repository or another packet) | 0 |
| 7 | Operator time per session, recorded for budgeting the 204 | recorded for all 12 |

If a criterion fails, record why and amend only operational elements: instruction wording, allowance, tooling. Log the amendment in PROTOCOL.md, then rerun the pilot with new sessions on the same six packets. Never amend because of scores.

## Decision procedure (operational only)

`python pilot_decision.py --submissions <dir with one folder per session> --ops <dir with one --seal JSON per session>`

It reads only:
- the operator-filled columns of `blind/pilot_schedule.csv`;
- each submission's `manifest.json` and `check_report.json`;
- the operational JSON printed by `evaluate_artifact.py --seal` (whether evaluation ran, count of artifact exceptions, sandbox report, timing).

It refuses to open anything under a directory named `sealed`, and doesn't use the `sealed_results` path. It writes `pilot_decision.json` with GO or NO-GO and the per-criterion counts. No score enters the decision.

Criterion 3 counts only sessions that produced a submission. An aborted session is counted against criterion 1, not 3. (Clarified 2026-12-20, before any pilot session: the original wording said "12 / 12".)
