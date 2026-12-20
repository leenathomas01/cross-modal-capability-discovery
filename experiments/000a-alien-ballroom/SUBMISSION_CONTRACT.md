# Submission contract (participant copy, version 000A-sub-1.0)

This is the complete specification for one submission. One packet = one session = one submission.

## Rules

1. **Use only your packet.** No web access, no repositories, no other packets, no earlier sessions on this task. If your session had any other source of information about this task, say so in `session_log.md`. That doesn't disqualify you, but it changes which arm the run counts as.
2. **Work in a fresh session for each packet.**
3. **Freeze before scoring.** You'll get no scores, feedback or answers until your submission directory is frozen and its hash recorded.
4. **Report your budget honestly** (tokens, tool calls, wall time), even if it was large.

## What to submit

One directory:

```
submission/
  artifact.py        required. Defines class Artifact (see interface)
  manifest.json      required. Must validate against manifest.schema.json
  session_log.md     required. What you tried, in order, including dead ends
  ...                any other files artifact.py reads, by relative path
```

**Runtime:** Python 3.10+ with the standard library, `numpy` and `scipy` only. No network access during evaluation. Soft time limits per call: `forward` 10 s, `reverse` 60 s, `ambiguity` 60 s.

## Interface

```python
class Artifact:
    def __init__(self):
        """No arguments. Load anything you need from files next to artifact.py."""

    def forward(self, cad: dict, pose: dict, mount_h: float):
        """T1 + T2. Returns (recording, surface_ids): two arrays (or nested
        lists) of 25 rows x 33 columns. `recording` must use the packet's
        own value convention, including however it marks pixels with no
        return. `surface_ids` uses the labels in README.md."""

    def reverse(self, views: list) -> dict:
        """T3. views = [{"pose": dict, "mount_h": float, "obs": 25x33 list}].
        Returns a CAD dict in the same format and conventions as the
        packet's example CAD."""

    def ambiguity(self, views: list, query_points: list) -> list:
        """T5. query_points = [[a, b], ...] in the CAD/pose coordinate system.
        Returns one label per point: "free", "unknown" or "occupied"."""
```

Data arrives exactly as it appears in `packet.json`. If a method raises, that item scores zero and the error is recorded. A packet with zero examples is a valid condition. Submit your best artifact anyway.

## Scoring (stated in advance)

- **T1:** share of pixels whose value is right (within 5 cm or 2 % of the true depth after decoding, or correctly marked as no-return).
- **T2:** share of pixels with the right surface label.
- **T3:** overlap (IoU) between the floor area of your CAD (minus pillars) and the true one.
- **T5** reports four numbers separately:
  - coverage of the truly undecidable points (labelled `unknown`);
  - accuracy on decidable points;
  - unnecessary abstention (`unknown` where the recordings do decide);
  - precision of your decided labels.

  The headline combines coverage and accuracy, so labelling everything `unknown`, or everything `free`, scores zero.
- **Generalisation:** queries include rooms unlike the examples. Results are reported per condition, never pooled.

Scores are evidence. Your manifest and session log, including failures, are equally part of the result.

## manifest.json

The required fields are below. `manifest.schema.json` is normative.

| Field | Content |
|---|---|
| `packet_id` | the id in your packet's README.md |
| `producer` | model name and version (if known), interface/tool used, date |
| `operators` | a list of the steps your artifact composes. Each has `name`, `maps` (from → to), `parameters`, `evidence` (which examples support it) and `status` (`measured`, `derived`, `hypothesized` or `unknown`) |
| `intermediate_representations` | what passes between operators, with units and frames |
| `assumptions` | everything assumed rather than shown by the examples |
| `unresolved_alternatives` | hypotheses the examples could not separate, and which one you chose |
| `failed_mappings` | hypotheses you tried and rejected, and why |
| `dependencies` | libraries and files used |
| `budget` | `tokens`, `tool_calls`, `wall_s` (null if unknown) |
| `self_assessment` | where you expect the artifact to fail |

## Before you hand in

```bash
python check_submission.py --artifact submission/ --packet packets/<id>/
```

It runs every interface method once on real packet inputs, checks shapes, types and labels, and validates the manifest. It doesn't score anything (it has no answers). It prints the SHA-256 of the directory: that hash is your frozen submission.
