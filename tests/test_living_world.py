"""Exercise both sides of the freight yard with the real C player and no DOS data."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from authoring_analysis import graph_checks
from authoring_contract import check
from authoring_inspect import summary
from authoring_protection import edit_rule
from authoring_scenarios import pin_checkpoint, run
from authoring_service import apply_batch, revision
from campaign_limits import schema
from editor_model import EditorError, ProjectDocument
from living_world_demo import ROOT, HOME, ORIGIN, YARD, RUNNER, VALIDATOR, make_game, verify, train_route


class LivingWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        doc = make_game(cls.root, False)
        cls.report = verify(doc, cls.root, False)
        cls.base = doc.adventure

    def setUp(self):
        self.doc = ProjectDocument(self.root / "game", VALIDATOR)

    def play(self, steps, checkpoint=None):
        scenario = dict(format="btp-author-scenario-v1", steps=steps)
        if checkpoint:
            scenario["checkpoint"] = pin_checkpoint(checkpoint)
        dest = Path(tempfile.mkdtemp(dir=self.root)) / "play"
        return run(self.doc, scenario, dest, RUNNER)

    def test_replay_and_timetable(self):
        check(self.base, schema(4))
        self.assertEqual(len(self.report["crossing"]["resumed"]), 7)
        self.assertEqual(self.report["train"]["resumed"], ["moving"])
        raw = (self.root / "crossing/checkpoint-pending.btp").read_bytes()
        self.assertEqual((len(raw), raw[160:165]), (26056, b"BTPt\x37"))
        self.assertEqual(summary(self.doc, VALIDATOR)["capacity"]["world_actors"]["remaining"], 28)
        self.assertFalse(graph_checks(self.doc)["diagnostics"])

    def test_travel_arrivals_and_minute_zero_preview(self):
        crop = json.loads(
            subprocess.check_output(
                [
                    VALIDATOR,
                    "preview-world",
                    self.doc.root,
                    HOME,
                    *map(str, ORIGIN),
                    "24",
                    "24",
                ]
            )
        )
        self.assertEqual(crop["minute"], 0)
        self.assertEqual(crop["rows"][6][15], "freight:train")
        self.assertEqual(crop["rows"][10][8], "freight:post")
        report = json.loads(
            subprocess.check_output(
                [
                    ROOT / "build/btp-author-analyze",
                    "--project",
                    self.doc.root,
                ]
            )
        )
        self.assertEqual([item["arrivals"] for item in report["worlds"]], [2, 1])

    def test_post_contact_and_walk(self):
        # Moving into an interactive post fires its event instead of taking
        # the step. Its disable event leaves the original road accessible.
        a = copy.deepcopy(self.base)
        a["world_actors"][1]["stops"] = [[ORIGIN[0] + 8, ORIGIN[1] + 13]]
        self.doc.replace_adventure(a)
        result = self.play(
            [
                dict(op="input", action="right", repeat=2),
                dict(op="assert", minutes=1, enabled="freight:lookout", value=0),
                dict(op="input", action="right"),
                dict(op="assert", minutes=2, world_at=[2 * ORIGIN[0] + 14, 2 * ORIGIN[1] + 28]),
            ]
        )
        self.assertEqual(result["status"], "passed", result["diagnostics"])

    def test_graph_and_lua_read_the_same_clock_and_actor(self):
        a = copy.deepcopy(self.base)
        a["start"]["event"] = "freight:rest"
        next(e for e in a["events"] if e["op"] == "wait").update(minutes=1, next="test:check")
        a["events"].extend(
            [
                {
                    "id": "test:check",
                    "op": "check",
                    "match": "all",
                    "then": "test:lua",
                    "else": "freight:busy",
                    "conditions": [
                        dict(kind="minutes", compare="eq", value=1),
                        dict(kind="stop", id="freight:freighter", compare="eq", value=1),
                    ],
                },
                dict(
                    id="test:lua",
                    op="lua",
                    script="test:query",
                    routes=["freight:clerk"],
                    failure="freight:busy",
                ),
            ]
        )
        query = b"""
            local active, stop = game.actor('freight:freighter')
            if active and stop == 1 and game.minutes() == 1 and not game.changed('freight:gap')
              and game.stock('freight:reinforcements') == 1 then
                return game.command('freight:clerk')
            end
        """
        manifest = dict(self.doc.manifest, scripts=[dict(id="test:query", file="query.lua")])
        self.doc.replace_all(
            self.doc.content, a, self.doc.art, manifest, {**self.doc.metadata, "query.lua": query}
        )
        result = self.play([dict(op="assert", minutes=1, event="freight:clerk")])
        self.assertEqual(result["status"], "passed", result["diagnostics"])

    def test_occupied_change_and_equal_deadlines(self):
        a = copy.deepcopy(self.base)
        a["terrain_changes"][0]["rect"] = [7, 13, 1, 1]  # Under the second foot.
        a["start"]["event"] = "freight:breach"
        for deadline in a["world_events"]:
            deadline["minute"] = 1
        self.doc.replace_adventure(a)
        result = self.play(
            [
                dict(op="assert", event="freight:busy", changed="freight:gap", value=0),
                dict(op="pages"),
                dict(op="input", action="right"),
                dict(op="assert", minutes=1, event="freight:receipt", fired="freight:first", value=0),
                dict(op="input", action="accept"),
                dict(op="assert", minutes=1, event="freight:dispatch", fired="freight:first", value=1),
            ]
        )
        self.assertEqual(result["status"], "passed", result["diagnostics"])

    def test_corrupt_state_even_with_correct_crc(self):
        cases = [("inside", offset, 255) for offset in (3, 4, 8, 136, 168, 264)]
        # A future dispatch cannot already have fired. An active lift
        # cannot still have its full stock, even inside the nominal limit.
        cases.extend([("inside", 200, 1), ("deployed", 264, 1)])
        for save, offset, value in cases:
            with self.subTest(save=save, offset=offset):
                data = bytearray((self.root / f"crossing/checkpoint-{save}.btp").read_bytes())
                data[-296 + offset] = value
                data[8:12] = zlib.crc32(data[16:]).to_bytes(4, "little")
                path = self.root / "bad.btp"
                path.write_bytes(data)
                result = self.play([dict(op="capture")], path)
                self.assertEqual(result["status"], "failed")
                self.assertIn("save", result["diagnostics"][0]["message"].lower())

    def test_invalid_or_ambiguous_sites(self):
        for collection, index, patch in [
            ("world_actors", 0, dict(stops=[])),
            ("world_actors", 0, dict(period=0)),
            ("world_actors", 0, dict(stop_tiles=[])),
            ("world_actors", 0, dict(stop_tiles=["freight:train"] * 3)),
            ("world_actors", 0, dict(stop_tiles=["freight:train"] * 5)),
            ("world_actors", 0, dict(stop_tiles=["freight:missing"] * 4)),
            ("world_actors", 0, dict(stop_tiles=["beacon:road"] * 4)),
            ("world_actors", 0, dict(stops=[[1024, 0]])),
            ("world_actors", 0, dict(stops=[[0, 0]] * 65)),
            ("world_actors", 0, dict(stops=self.base["world_actors"][1]["stops"])),
            ("terrain_changes", 1, dict(rect=[ORIGIN[0] + 10, ORIGIN[1] + 13, 1, 1])),
            ("terrain_changes", 0, dict(rect=[6, 12, 1, 1])),
            ("terrain_changes", 0, dict(rect=[23, 1, 2, 1])),
            ("regions", 1, dict(world=HOME)),
            ("regions", 1, dict(change="freight:gap")),
            ("regions", 0, dict(rect=[1, 1, 0, 1])),
            ("travel_links", 0, dict(map=YARD)),
            ("travel_links", 0, dict(minutes=0)),
            ("world_events", 0, dict(minute=0)),
            ("combat_groups", 0, dict(reserve=0)),
            ("combat_hooks", 0, dict(event="freight:rest")),
            ("combat_hooks", 0, dict(event="freight:outbound")),
        ]:
            with self.subTest(collection=collection, patch=patch):
                a = copy.deepcopy(self.base)
                a[collection][index].update(patch)
                self.doc.replace_adventure(a)
                with self.assertRaises(EditorError):
                    self.doc.validate()

    def test_revisioned_edits_undo_and_protected_area(self):
        def request():
            return dict(
                api_version=1,
                request_id="freight",
                label="Adjust road and timetable",
                project_id="last-freight",
                expected_revision=revision(self.doc),
                scope=["adventure.world_actors", "adventure.terrain_changes"],
                operations=[
                    dict(op="object.patch", collection=key, id=self.base[key][idx]["id"], changes=change)
                    for key, idx, change in [
                        ("world_actors", 0, dict(period=2)),
                        ("terrain_changes", 1, dict(name="South cut")),
                    ]
                ],
            )

        apply_batch(self.doc, request())
        self.assertEqual(self.doc.adventure["world_actors"][0]["period"], 2)
        self.doc.undo()
        self.assertEqual(self.doc.adventure, self.base)
        edit_rule(self.doc, dict(id="cut", label="Road", kind="map_region", map=YARD, rect=[4, 13, 1, 1]))
        with self.assertRaisesRegex(EditorError, "Road|cut|protect"):
            apply_batch(self.doc, dict(request(), request_id="protected-freight"))
        self.assertEqual(self.doc.adventure, self.base)

    def test_guarded_deployment_and_arrival(self):
        # Block the second member of the wave. No partial deployment, no charge.
        a = copy.deepcopy(self.base)
        a["combat_groups"][0].update(stock=2)
        a["combat_groups"][0]["units"].append(dict(kind="mech", definition="workshop:rook", at=[38, 14]))
        self.doc.replace_adventure(a)
        result = self.play(
            train_route()["steps"][:4]
            + [
                dict(op="assert", stock="freight:reinforcements", value=2),
                dict(op="assert", group="freight:reinforcements", measure="deployed", value=0),
            ]
        )
        self.assertEqual(result["status"], "passed", result["diagnostics"])
        a = copy.deepcopy(self.base)
        a["start"]["event"] = "freight:outbound"
        a["world_actors"][2]["stops"] = [[ORIGIN[0] + 6, ORIGIN[1] + 13]]
        self.doc.replace_adventure(a)
        result = self.play([dict(op="assert", world=HOME, event="freight:busy", minutes=0)])
        self.assertEqual(result["status"], "passed", result["diagnostics"])

    def test_fast_forward_and_blocked_stop(self):
        a = copy.deepcopy(self.base)
        a["start"]["event"] = "freight:rest"
        next(e for e in a["events"] if e["op"] == "wait")["minutes"] = 1000000
        a["world_actors"][0]["stops"] = [[0, 0], [ORIGIN[0] + 6, ORIGIN[1] + 13], [2, 2]]
        self.doc.replace_adventure(a)
        result = self.play(
            [
                dict(
                    op="assert", minutes=1000000, stop="freight:freighter", value=0, event="freight:dispatch"
                ),
                dict(op="pages"),
                dict(op="input", action="right"),
                dict(op="assert", minutes=1000001, stop="freight:freighter", value=2),
            ]
        )
        self.assertEqual(result["status"], "passed", result["diagnostics"])


if __name__ == "__main__":
    unittest.main()
