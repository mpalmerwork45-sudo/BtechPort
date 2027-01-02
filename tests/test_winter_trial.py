"""Fast, DOS-independent checks of the disposable WQ02 fixture."""

# ruff: noqa: E402
# Tests use the same standalone tools path as the editor.
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from app_runtime import binary
from authoring_analysis import graph_checks
from authoring_contract import check, read_json
from campaign_limits import schema
from campaign_routes import validate
from editor_model import ProjectDocument
from winter_capacity import RISK, SCOPE, boundary_cases, projection
from winter_trial import make, routes
from world_editing import discovery_cells


class RangeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        cls.doc = make(cls.root)
        cls.rules = schema(5)
        cls.budget = read_json(SCOPE)["planned_total"]

    def test_independent_editable_project(self):
        self.assertEqual(self.doc.manifest["package_id"], "winter-trial")
        self.assertEqual(self.doc.files(), ProjectDocument(self.root / "game", binary("btp-project")).files())
        self.assertEqual(len(read_json(self.root / "game/sources.json")["sources"]), 4)
        builds = read_json(self.root / "build-report.json")
        self.assertEqual(builds["first"]["fingerprint"], builds["second"]["fingerprint"])
        graph = graph_checks(self.doc)
        self.assertEqual(graph["events"], graph["reachable_from_declared_roots"])
        checkpoints, chains = validate(routes())
        self.assertEqual(set(checkpoints), {name for chain in chains.values() for name in chain})

    def test_all_four_mount_lists(self):
        party = self.doc.adventure["start"]["party"]
        roster = {u["id"]: u for u in self.doc.content["mechs"]}
        weapons = {w["id"] for w in self.doc.content["weapons"]}
        specs = []
        for seat in party:
            unit = roster[seat["mech"]]
            self.assertTrue(all(w["weapon"] in weapons for w in unit["loadout"]))
            specs.append(
                (
                    unit["mass_tons"],
                    sum(unit["armor"].values()),
                    len(unit["loadout"]),
                    sum(w["ammunition"] for w in unit["loadout"]),
                )
            )
        self.assertEqual(specs, [(75, 208, 8, 0), (90, 277, 5, 58), (100, 286, 4, 18), (95, 293, 6, 56)])

    def test_counts_and_boundary_inputs(self):
        a = projection(self.doc, self.budget)
        self.assertEqual(discovery_cells(a), self.budget["discovery_cells"])
        for name, total in self.budget.items():
            if name in a:
                self.assertEqual(len(a[name]), total, name)
        limits = {k: v["maxItems"] for k, v in self.rules["properties"].items() if k in self.budget}
        self.assertEqual({k for k, v in limits.items() if self.budget[k] > v}, set(RISK))
        for name, data, _ in boundary_cases(self.doc, a, limits):
            if name in limits:
                self.assertEqual(len(data[name]), limits[name] + 1)
        # No artificial scene IDs or synthetic stress data leak into the playable drill.
        check(self.doc.adventure, self.rules)
        self.assertNotIn("load:", json.dumps(self.doc.adventure))


if __name__ == "__main__":
    unittest.main()
