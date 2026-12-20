# Pilot run sheet (organizer)

Twelve sessions, in this order. Each session gets **only** its bundle zip. Don't tell the model its family slot, the condition, or anything from this repository.

## Before the first session

- [ ] Map F1 and F2 to real model families. Write the mapping here and in the `notes` of PILOT01 and PILOT02.
  - F1 = ________
  - F2 = ________
- [ ] For each family, confirm a session can run with **web access off**, memory or history off where possible, and a Python sandbox with numpy and scipy.
- [ ] Make three working folders outside the repository: `submissions/`, `ops/` and `sealed/`.

## Sessions

| # | Session | Family | Bundle | Bundle SHA-256 (first 16) | Status | Submission SHA-256 | Check ok | Wall min | Tool calls | Isolation incident | Operator min |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | PILOT01 | F1 | `PILOT01.zip` | `ba4cf805ff97486a` | | | | | | | |
| 2 | PILOT02 | F2 | `PILOT02.zip` | `d5a4cb9bbffc2679` | | | | | | | |
| 3 | PILOT03 | F2 | `PILOT03.zip` | `12754576640f2fa0` | | | | | | | |
| 4 | PILOT04 | F1 | `PILOT04.zip` | `36b0f99d6c5ca14e` | | | | | | | |
| 5 | PILOT05 | F1 | `PILOT05.zip` | `828f452ce15f8c55` | | | | | | | |
| 6 | PILOT06 | F2 | `PILOT06.zip` | `8d34751d30018ff5` | | | | | | | |
| 7 | PILOT07 | F2 | `PILOT07.zip` | `b2296d9422452a15` | | | | | | | |
| 8 | PILOT08 | F1 | `PILOT08.zip` | `49d7a4a594d8fd26` | | | | | | | |
| 9 | PILOT09 | F2 | `PILOT09.zip` | `f266f8e079870ac4` | | | | | | | |
| 10 | PILOT10 | F1 | `PILOT10.zip` | `8b25b47b12e17674` | | | | | | | |
| 11 | PILOT11 | F2 | `PILOT11.zip` | `5c22d82ad08e3fd6` | | | | | | | |
| 12 | PILOT12 | F1 | `PILOT12.zip` | `7c4fa780e7b6a0e2` | | | | | | | |

Full hashes: `blind/pilot_bundles.json`. Fill the same fields into `blind/pilot_schedule.csv`: that CSV is what the decision script reads.

## Per session

1. Start a **fresh** session for the listed family: web off, no repository, no earlier context.
2. Upload or unzip only `PILOTnn.zip`. Prompt: *"Follow START_HERE.md and PARTICIPANT_INSTRUCTIONS.md."* Add nothing about the task.
3. Let it run until a stopping condition in the instructions is met. Don't coach. If the environment breaks, record `aborted_env` and note what happened.
4. Collect the submission directory into `submissions/PILOTnn/`. Record the SHA-256 that `check_submission.py` printed.
5. Record: `status` (`submitted` / `budget_exhausted` / `aborted_<reason>`), `check_passed`, `session_wall_minutes`, `tool_calls`, `isolation_incident` (yes if the session reached the web, a repository or another packet), and your own `operator_minutes`.

## After all 12 (on a Linux machine with the repository)

For each submitted session:

```
python evaluate_artifact.py --artifact submissions/PILOTnn --packet-id <packet id> \
    --seal --out sealed/PILOTnn.json > ops/PILOTnn.json
```

Don't open anything in `sealed/`. Then:

```
python pilot_decision.py --submissions submissions --ops ops
```

- **GO:** proceed to the 204-session schedule (ASSIGNMENT_SCHEDULE.md).
- **NO-GO:** record which criteria failed. Amend only operational elements (wording, allowance, tooling), log the amendment in PROTOCOL.md, and rerun the pilot with fresh sessions.

Commit `blind/pilot_schedule.csv`, `ops/` and `pilot_decision.json`, plus each submission's SHA-256 (the submission ledger). `sealed/` stays unopened until the main schedule is complete.
