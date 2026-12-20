# Participant instructions

You have been given one task packet. These instructions are the same for every participant and every packet.

## Task

The packet contains data about indoor spaces, as described in its `README.md`. Build an executable translation artifact that does the tasks listed there. `SUBMISSION_CONTRACT.md` specifies the interface and what to submit.

## Permitted inputs

You may use only:

- the packet directory you were given (`packet.json`, `README.md`);
- `SUBMISSION_CONTRACT.md`, `manifest.schema.json` and `check_submission.py`;
- your own general knowledge;
- a code-execution environment with Python 3, the standard library, `numpy` and `scipy`.

You may not use:

- web access or search;
- any code repository or other files about this task;
- other packets, other participants' work, or earlier sessions on this task;
- help from people during the session.

If you notice you have access to anything outside the permitted inputs, don't use it. Say so in `session_log.md`.

## Computation allowance

The organizer sets these limits. The same limits apply to every packet and every participant.

| Resource | Allowance |
|---|---|
| Wall-clock time | 4 hours per session |
| Tool calls / code executions | 400 per session |
| Context and tokens | whatever the session provides; report what you used |

Record your actual usage in `manifest.json` under `budget`, even if approximate.

## Submission requirements

Submit one directory, exactly as specified in `SUBMISSION_CONTRACT.md`:

- `artifact.py`, which defines the `Artifact` class with `forward`, `reverse` and `ambiguity`;
- `manifest.json`, which must validate against `manifest.schema.json`;
- `session_log.md`: what you did, in order, including approaches that failed and questions you couldn't resolve;
- any files that `artifact.py` reads.

Before submitting, run:

```
python check_submission.py --artifact <your submission dir> --packet <your packet dir>
```

Report the SHA-256 it prints. That hash identifies your frozen submission. Don't change the directory after reporting it.

You won't receive scores, answers or feedback during the session.

## Stopping conditions

Stop and submit when the first of these happens:

1. Your artifact passes `check_submission.py`, and you judge that further work is unlikely to improve it.
2. The computation allowance is used up. Submit your best current artifact, even if incomplete, and note in `session_log.md` what you would have tried next.
3. You conclude you can't make further progress. Submit what you have, with an explanation.

Stop immediately and report, without submitting an artifact, if:

4. You discover you've used an input that isn't permitted.
5. The session can't continue (for example, the environment fails). The organizer will record this and decide whether to rerun in a fresh session.

A submission that doesn't work, or works only partly, is a valid and useful result. Submit it with an honest log rather than stopping silently.
