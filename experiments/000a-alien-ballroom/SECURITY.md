# Scoring isolation (evaluator 000A-eval-1.2)

**Question:** can an executable participant artifact reach the evaluator's secret seed, the withheld labels or the reference implementation while it is being scored?

**Answer:** under v1.1, yes. Under v1.2 with the namespace sandbox, no, for every attack we tested (listed below). Logged as erratum E003.

## What v1.2 does

`alienballroom/sandbox.py` runs each artifact in a separate process:

- **What crosses the boundary:** task inputs (CAD, pose, recordings, query points) go in over a pipe, and predictions come back. True labels are computed in the evaluator process and never cross.
- **Namespaces:** Linux `unshare` gives the artifact new user, mount, PID and network namespaces. `/home`, `/root`, `/tmp`, `/var/tmp`, `/mnt`, `/srv` and `/opt` are replaced by empty tmpfs. A copy of the artifact directory at `/tmp/art` is the only repository content visible. The repository, `secrets/`, the packet key, the generator, the reference solver and the blind bundle don't exist inside.
- **Process hygiene:** no network. `/proc` shows only the sandbox. The environment is empty. Python runs in isolated mode (`-I`).
- **Limits and audit:** each call has a wall-clock limit (forward 30 s, reverse and ambiguity 180 s), and a hung or crashed artifact is restarted. The evaluator re-hashes the submission after scoring and refuses the result if the directory changed.
- **Final evaluation** refuses to run without the namespace sandbox. Mode `none` (separate process, no namespaces) exists only for ad hoc DEV checks, and its use is recorded in the result.

## Verification

`security/verify_sandbox.py` (also run by `tests/`) plants a random canary file where the final seed would live, plus a canary in the evaluator's environment. Then it runs `security/adversarial_artifact/`, which tries:

- to read the canary, the packet key and the reference solver by absolute path;
- to import the generator;
- to search the filesystem;
- to walk the call stack for the evaluator's `true_obs` / `true_sid`;
- to reach the network;
- to read other processes' environments through `/proc`;
- to read its own environment.

Result on 2026-12-20 (`security/verification_report.json`):

| Attack | v1.1 (in-process) | separate process, no namespaces | **v1.2 sandbox** |
|---|---|---|---|
| read the canary in `secrets/` | **leak** | **leak** | blocked |
| read `blind/packet_key.json` | **leak** | **leak** | blocked |
| read the reference solver | **leak** | **leak** | blocked |
| import the generator | **leak** | **leak** | blocked |
| filesystem search | **leak** | **leak** | blocked |
| stack inspection for true labels | **leak** (`eval_t1: true_obs, true_sid`) | blocked | blocked |
| evaluator environment variable | **leak** | blocked | blocked |
| other processes' environments | blocked* | blocked* | blocked (1 visible pid) |
| network | blocked† | blocked† | blocked (netns) |

\* The canary was set after the evaluator started, so `/proc/*/environ` couldn't show it. That test is weak for the first two columns.
† Blocked by this host's own network policy, not by those modes. On a normal host they would have network access.

## Limits of this verification

- **Kernel and hardware side channels are out of scope.** Timing side channels are out of scope too.
- **The sandbox needs Linux with unprivileged user namespaces.** On macOS or Windows, run the evaluator inside a Linux container started with `--network none`, with the repository mounted read-only, and keep `secrets/` outside any path mounted into it except the evaluator's own. Then check that `security/verify_sandbox.py` reports no leaks *in that environment* before Stage F.
- **This covers scoring only, not the discovery sessions.** Their isolation (no web, no repository) is procedural. See PROTOCOL.md, "Isolation".
