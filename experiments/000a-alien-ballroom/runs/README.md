# Run outputs

| Folder / file | What it is |
|---|---|
| `dev_2026-12-19_eval-1.0/` | The original DEV run of the non-LLM arms (run 000a-dev-nonllm-2, after the E001 fix), exactly as produced on 2026-12-19. Its T5 fields use the v1 metric. |
| `dev/` | DEV rerun under evaluator 1.1 (2026-12-20, run 000a-dev-nonllm-3). T1–T3 and artifact ids are identical to the folder above; T5 is reported with the v1.1 metric. |
| `regression_eval-1.2.json` | Regression controls for evaluator 1.2 (2026-12-20) |

The first full run (000a-dev-nonllm-1, invalidated by E001) was overwritten before these folders were committed. Its numbers survive only in `audit/errata.md` and RESULTS.md.

These folders weren't on GitHub before 2026-12-20, because the root `.gitignore` excludes `runs/` and `artifacts/` (E004).
