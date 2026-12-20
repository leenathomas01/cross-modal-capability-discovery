# Final seed: offline generation and commitment

**Who:** Zee (or someone Zee designates), never a participating session and never an AI assistant. The assistant that built 000A hasn't generated, seen or stored this seed. Its only test of the tool used a throwaway seed, which was deleted and never used.

**What it guarantees:** afterwards, anyone can verify that the seed used for final evaluation is the one fixed **before** it could be influenced by submissions.

## What you need

- A computer that no AI session, shared drive or sync service can read.
- Python 3 (standard library only).
- `tools/final_seed_offline.py`, copied from this repository. It's about 50 lines: read it first.

## Step 1: generate (once, offline)

```
python final_seed_offline.py generate --out final_seed.txt
```

This writes a 128-bit random seed to `final_seed.txt` (readable only by you) and prints:

```
COMMITMENT (publish this): 3f9a…   (64 hex characters)
```

The tool refuses to overwrite an existing seed file. Don't generate twice: if you do, the procedure is void and has to restart, and that restart must be recorded.

Keep `final_seed.txt` offline: a USB stick, a printout, or both. Never paste it into a chat, a repository, an email or a cloud note.

## Step 2: publish the commitment (before submissions are frozen)

1. Put the 64-character commitment in `experiments/000a-alien-ballroom/FINAL_SEED_COMMITMENT.txt` and push it to main. The GitHub commit time is your timestamp.
2. Recommended: also put it somewhere you don't control, so the timestamp doesn't rest on your own repository alone. For example, a post, a message to a collaborator, or an email to yourself and one other person.

Publishing the commitment reveals nothing about the seed: a 128-bit seed can't be recovered from its SHA-256.

**Timing matters.** The commitment only proves the seed wasn't changed *after it was published*. If you publish it after seeing submissions, someone could suspect you generated many seeds and kept a convenient one. Publish while sessions are running, or before they start. Either way, it has to be before the submission ledger (step 3) is committed.

## Step 3: freeze submissions

Commit the submission ledger: every frozen submission's SHA-256 (`blind/assignment_schedule.csv`, `submission_sha256` column) pushed to main. From here on, no artifact can change.

## Step 4: final evaluation (once)

On the evaluation machine:

```
mkdir -p experiments/000a-alien-ballroom/secrets
cp final_seed.txt experiments/000a-alien-ballroom/secrets/final_seed.txt   # git-ignored
python evaluate_artifact.py --artifact <frozen dir> --packet-id <id> --split final
```

`evaluate_artifact.py` refuses to run if the seed doesn't match `FINAL_SEED_COMMITMENT.txt`, or if the frozen sources have changed. Run each artifact once. Check E002 (EVALUATION_STAGES.md) before evaluating combination packets.

## Step 5: reveal and verify

Publish the seed after all final evaluations are done. Anyone can check it:

```
python final_seed_offline.py verify --seed-file final_seed.txt --commitment <published hex>
```

The tool prints MATCH or MISMATCH. Then compare commit times: the commitment must predate the submission ledger.

## If something goes wrong

- **Seed lost before final evaluation:** record it in `audit/errata.md`, then generate and commit a new seed under the same procedure. Results from the lost seed don't exist, so nothing is invalidated.
- **Seed exposed** (pasted, synced, read by an AI session): record it, treat the seed as burned, and generate a new one. Any evaluation already run on the burned seed stays in the record, marked as compromised.
