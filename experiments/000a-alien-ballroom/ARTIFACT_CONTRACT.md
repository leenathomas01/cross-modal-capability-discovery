# Artifact contract (organizer notes)

> **The standardized contract for participants is [SUBMISSION_CONTRACT.md](SUBMISSION_CONTRACT.md) (000A-sub-1.0, frozen 2026-12-20)**, with [blind/manifest.schema.json](blind/manifest.schema.json) and [blind/check_submission.py](blind/check_submission.py). Where this page differs, the submission contract wins. This page keeps the original 2026-12-19 draft, preserved as history, and the organizer-side notes on the reference implementation and the transplant protocol.

A submission is a directory, frozen before evaluation (its SHA-256 is recorded):

```
artifact/
  manifest.json   required
  artifact.py     required: defines class Artifact with a no-argument constructor
  ...             any other files the artifact reads (relative paths)
```

## Executable interface

```python
class Artifact:
    def forward(self, cad: dict, pose: dict, mount_h: float):
        """T1/T2. Returns (obs, surface_ids): two 25x33 arrays in the alien
        image convention. obs uses the alien value encoding, including its
        invalid-value convention."""
    def reverse(self, views: list) -> dict:
        """T3. views: [{"pose", "mount_h", "obs"}]. Returns a CAD dict in the
        same schema and conventions as the example CAD."""
    def ambiguity(self, views: list, query_points: list) -> list:
        """T5. Returns one label per point: "free" | "unknown" | "occupied"."""
```

Exceptions are recorded and the item scores 0. Imported modules are recorded as dependencies.

## manifest.json

```json
{
  "artifact_id": "free text or hash",
  "producer": {"model": "...", "version": "...", "session": "...", "arm": "paired_k2 | shuffled_k2 | ..."},
  "operators": [
    {"name": "...", "maps": "source -> target", "domain": "where it is claimed valid",
     "parameters": {}, "evidence": "which examples/tests support it",
     "status": "measured | derived | hypothesized | unknown"}
  ],
  "intermediate_representations": ["what is passed between operators, with units/frames"],
  "assumptions": ["..."],
  "unresolved_alternatives": ["hypotheses the examples could not separate"],
  "failed_mappings": [{"hypothesis": "...", "why_rejected": "..."}],
  "dependencies": ["libraries, tools, external calls"],
  "budget": {"tokens": null, "tool_calls": null, "wall_s": null}
}
```

`failed_mappings` and `unresolved_alternatives` are as much a part of the result as the score. An artifact that hides them can't be compared or transplanted.

## Reference implementation

`alienballroom/artifact.py` implements this contract for the non-LLM arms. It decomposes into named operators (`parse_cad`, `decode_pose`, `units`, `ray_model`, `orient`, `raycast`, `depth_quantity`, `encode`, `range_limit`). Every call is traced (count, time, I/O summary, first-call intermediates), and it serialises to a manifest that executes with no access to the examples (transplant check B8).

## Transplant protocol (planned)

Producer × receiver matrix, following `comparative/reduction-and-transfer.md`. The receiver gets the frozen artifact plus the packet's query inputs, with no discovery pairs. It's scored as artifact-only, receiver-only, receiver + artifact, and receiver + wrong artifact (another convention's artifact).
