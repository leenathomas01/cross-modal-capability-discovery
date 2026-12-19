"""Contract smoke test: wraps a frozen search_k4 manifest as an external
artifact. NOT a legitimate discovery submission -- it imports the generator
package, which an agent must never see. It exists to prove that
evaluate_artifact.py and the contract work end to end."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
from alienballroom.artifact import Artifact as _A  # noqa: E402


class Artifact:
    def __init__(self):
        self._a = _A.from_manifest(json.load(open(os.path.join(HERE, "frozen_components.json"))))

    def forward(self, cad, pose, mount_h):
        return self._a.forward(cad, pose, mount_h)

    def reverse(self, views):
        return self._a.reverse(views)

    def ambiguity(self, views, query_points):
        return list(self._a.ambiguity(views, query_points))
