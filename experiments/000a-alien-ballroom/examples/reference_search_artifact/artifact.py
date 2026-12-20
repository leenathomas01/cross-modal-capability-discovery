"""Contract + sandbox regression artifact (organizer-made, NOT a participant
submission). Self-contained: vendors copies of three reference modules
(vendor_ab/) so it runs inside the evaluator's namespace sandbox, where the
repository is invisible. It was fitted with the privileged operator library,
so its scores say nothing about discovery."""
import json
import os

from vendor_ab.artifact import Artifact as _A

HERE = os.path.dirname(os.path.abspath(__file__))


class Artifact:
    def __init__(self):
        self._a = _A.from_manifest(json.load(open(os.path.join(HERE, "frozen_components.json"))))

    def forward(self, cad, pose, mount_h):
        return self._a.forward(cad, pose, mount_h)

    def reverse(self, views):
        return self._a.reverse(views)

    def ambiguity(self, views, query_points):
        return list(self._a.ambiguity(views, query_points))
