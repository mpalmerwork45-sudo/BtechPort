"""Checkpoint captures, real camera projection and editable visual findings."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from authoring_contract import AuthoringError, read_json
from authoring_service import revision
from editor_model import EditorError
from large_world_demo import RUNNER
from visual_geometry import Geometry
from visual_plan import SCHEMA
from visual_report import build, trace
from visual_trial import INPUT, prepare


class VisualInspection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="visual inspection ")
        cls.root = Path(cls.temporary.name)
        cls.doc = prepare(cls.root)
        cls.plan = read_json(INPUT / "plan.json")
        cls.scenario = read_json(INPUT / "scenario.json")
        cls.before = revision(cls.doc)
        cls.summary = build(
            cls.doc, cls.scenario, INPUT, cls.plan, cls.root / "report", RUNNER
        )
        cls.report = read_json(cls.root / "report/report.json")

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_checkpoint_capture_and_three_defects(self):
        self.assertEqual(self.summary["status"], "passed")
        self.assertEqual(self.summary["frames"], 9)
        self.assertEqual(self.summary["findings"], 3)
        issues = {item["kind"]: item for item in self.report["findings"]}
        self.assertEqual(issues["seam"]["location"]["at"], [12, 13])
        self.assertEqual(issues["seam"]["second"]["tile"], "visual:road")
        self.assertEqual(issues["sprite"]["object_id"], "visual:rook")
        self.assertEqual(
            [f["frame"] for f in issues["sprite"]["frames"] if f["status"] == "review"],
            [6],
        )
        self.assertGreater(issues["text"]["total_rows"], issues["text"]["maximum_rows"])
        self.assertIn("field length", issues["text"]["validator"]["message"])
        self.assertEqual(issues["text"]["object_id"], "spur:lamps-offer")
        self.assertEqual(issues["text"]["field_path"], "$.events[spur:lamps-offer].text")
        self.assertEqual(revision(self.doc), self.before)

    def test_real_map_color_animation_and_provenance(self):
        frames = [frame for frame in self.report["frames"] if frame["shot"] == "road"]
        self.assertEqual([f["tick"] for f in frames], [13, 15, 17, 19])
        self.assertEqual(len({tuple(f["camera"]["origin"]) for f in frames}), 1)
        cells = [
            next(c for c in f["view"]["cells"] if c["tile"] == "visual:road")
            for f in frames
        ]
        self.assertEqual([c["frame"] for c in cells], [0, 1, 0, 1])
        self.assertEqual(cells[0]["owner"]["id"], "spur:home")
        self.assertEqual(cells[0]["asset"]["image"], "visual:road-image")
        self.assertEqual(cells[0]["asset"]["origin"]["sheet"], "package:tiles")
        x, y, _, _ = cells[0]["screen"]
        first = trace(self.root / "report", frames[0]["id"], [x, y + 14])
        second = trace(self.root / "report", frames[1]["id"], [x, y + 14])
        self.assertTrue(first["matches_terrain"])
        self.assertTrue(second["matches_terrain"])
        self.assertNotEqual(first["rgb"], second["rgb"])
        self.assertEqual(first["terrain"]["at"], [45, 29])
        self.assertTrue(first["terrain"]["owner"]["location"]["file"])

    def test_sprite_frame_and_transparent_pixel_are_distinguished(self):
        frame = next(f for f in self.report["frames"] if f["id"] == "walking-2")
        unit = frame["view"]["units"][0]
        self.assertEqual((unit["image"], unit["frame"]), ("visual:rook", 6))
        self.assertTrue(unit["image_source"]["file"])
        self.assertIsNotNone(frame["motion"])
        mask = unit["alpha_mask"]
        x, y, w, h = unit["rect"]
        opaque = next(
            (xx, yy) for yy in range(h) for xx in range(w) if mask[yy][xx] == "1"
        )
        empty = next(
            (xx, yy) for yy in range(h) for xx in range(w) if mask[yy][xx] == "0"
        )
        for (xx, yy), expected in [(opaque, True), (empty, False)]:
            result = trace(self.root / "report", frame["id"], [x + xx, y + yy])
            self.assertEqual(result["unit_candidates"][0]["pixel_has_alpha"], expected)
            self.assertEqual(result["unit_candidates"][0]["image"], "visual:rook")

    def test_event_capture_is_not_mislabeled_as_terrain(self):
        result = trace(self.root / "report", "dispatch-1", [120, 32])
        self.assertEqual(result["plane"], "event")
        self.assertEqual(result["event"], "spur:lamps-offer")
        self.assertIn("file", result["source"])
        self.assertNotIn("terrain", result)
        self.assertTrue((self.root / "report/crop-walking-detail.png").is_file())
        self.assertTrue((self.root / "report/index.html").is_file())

    def test_offline_browser_click_resolves_the_same_map_tile(self):
        import shutil

        if not shutil.which("node"):
            self.skipTest("Node is not installed")
        frame = self.report["frames"][0]
        cell = next(
            item for item in frame["view"]["cells"] if item["tile"] == "visual:road"
        )
        x, y, w, h = cell["clip"]
        program = r"""
const fs=require('fs'),vm=require('vm');
const body=fs.readFileSync(process.argv[1],'utf8'), source=body.match(/<script>([\s\S]*)<\/script>/)[1];
let click,result='';
const img={dataset:{frame:process.argv[2]},addEventListener:(type,fn)=>click=fn,
  getBoundingClientRect:()=>({left:0,top:0,width:640,height:400})};
const document={querySelectorAll:()=>[img],getElementById:()=>({set textContent(s){result=s;}})};
vm.runInNewContext(source,{document});
click({clientX:Number(process.argv[3])*2,clientY:Number(process.argv[4])*2});
console.log(result);
"""
        result = subprocess.run(
            [
                "node",
                "-e",
                program,
                str(self.root / "report/index.html"),
                frame["id"],
                str(x + w // 2),
                str(y + h // 2),
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        data = json.loads(result.stdout)
        self.assertEqual(data["terrain"]["tile"], "visual:road")
        self.assertEqual(data["terrain"]["owner"]["at"], [13, 13])

    def test_world_sector_camera_coordinates(self):
        scenario = dict(
            format="btp-author-scenario-v1",
            steps=[
                dict(op="pages"),
                dict(op="walk", world="spur:world", at=[130, 58]),
                dict(op="checkpoint", name="crossed"),
            ],
        )
        plan = dict(
            format="btp-visual-plan-v1", shots=[dict(id="across", checkpoint="crossed")]
        )
        result = build(self.doc, scenario, INPUT, plan, self.root / "sector", RUNNER)
        self.assertEqual(result["status"], "passed")
        frame = read_json(self.root / "sector/report.json")["frames"][0]
        self.assertEqual(frame["state"]["world_at"], [130, 58])
        self.assertEqual(frame["camera"]["coordinates"], "world_pixels")
        self.assertEqual(frame["camera"]["origin"][0], 130 * 8 - 108)
        sample = trace(self.root / "sector", "across-1", [15, 80])
        self.assertEqual(
            sample["terrain"]["at"][0], (frame["camera"]["origin"][0] + 15) // 16
        )
        self.assertIn(
            sample["terrain"]["owner"]["collection"], ("maps", "jigsaws", "worlds")
        )

    def test_active_terrain_and_actor_precedence(self):
        doc = copy.copy(self.doc)
        doc.adventure = copy.deepcopy(self.doc.adventure)
        doc.adventure["terrain_changes"] = [
            dict(
                id="visual:gate",
                name="Gate",
                world="spur:world",
                rect=[45, 29, 1, 1],
                tile="beacon:wall",
            )
        ]
        doc.adventure["world_actors"] = [
            dict(
                id="visual:actor",
                name="Actor",
                world="spur:world",
                tile="beacon:road",
                period=1,
                stops=[[45, 29]],
                kind="train",
            )
        ]
        state = dict(
            living=dict(
                changes={"visual:gate": 1},
                actors={
                    "visual:actor": dict(enabled=1, world="spur:world", at=[45, 29])
                },
            )
        )
        geometry = Geometry(doc)
        cell = geometry.tile_at("worlds", "spur:world", 45, 29, state)
        self.assertEqual(
            (cell["tile"], cell["owner"]["id"]), ("beacon:wall", "visual:gate")
        )
        state["living"]["changes"]["visual:gate"] = 0
        cell = geometry.tile_at("worlds", "spur:world", 45, 29, state)
        self.assertEqual(
            (cell["tile"], cell["owner"]["id"]), ("beacon:road", "visual:actor")
        )

    def test_transparent_tile_uses_runtime_background(self):
        candidate = self.doc.worker_copy()
        art = copy.deepcopy(candidate.art)
        image = next(
            image for image in art["images"] if image["id"] == "visual:road-image"
        )
        row = image["frames"][0][15]
        image["frames"][0][15] = row[: 8 * 8] + "00000000" + row[9 * 8 :]
        candidate.replace_art(art)
        plan = dict(
            format="btp-visual-plan-v1", shots=[dict(id="alpha", checkpoint="road")]
        )
        result = build(
            candidate, self.scenario, INPUT, plan, self.root / "alpha", RUNNER
        )
        self.assertEqual(result["status"], "passed")
        frame = read_json(self.root / "alpha/report.json")["frames"][0]
        cell = next(
            cell for cell in frame["view"]["cells"] if cell["tile"] == "visual:road"
        )
        x, y, _, _ = cell["screen"]
        pixel = trace(self.root / "alpha", "alpha-1", [x + 8, y + 15])
        self.assertTrue(pixel["matches_terrain"])
        presentation = json.loads(candidate.files()[candidate.manifest["presentation"]])
        self.assertEqual(
            pixel["terrain_rgb"], list(bytes.fromhex(presentation["palette"][0]))
        )

    def test_unsaved_new_image_resolves_its_staged_source(self):
        candidate = self.doc.worker_copy()
        art = copy.deepcopy(candidate.art)
        image = copy.deepcopy(
            next(image for image in art["images"] if image["id"] == "visual:rook")
        )
        image["id"] = "visual:unsaved"
        art["images"].append(image)
        candidate.replace_art(art)
        self.assertFalse(
            any(item["id"] == "visual:unsaved" for item in candidate.source.locations)
        )
        geometry = Geometry(candidate)
        location = geometry.location("art", "images", "visual:unsaved")
        expected = next(
            item for item in geometry.source.locations if item["id"] == "visual:unsaved"
        )
        self.assertEqual(
            location, dict(file=expected["file"], field_path=expected["field_path"])
        )
        self.assertEqual(revision(self.doc), self.before)

    @unittest.skipUnless(
        (ROOT / "Original DOS/BTECH.EXE").is_file(), "Original resources not supplied"
    )
    def test_private_original_sprite_provenance_is_preserved(self):
        from asset_provenance import derived_images

        settings = {"data": str(ROOT / "Original DOS")}
        doc = prepare(self.root / "chi-provenance", True, settings)
        identified = {item["id"] for item in derived_images(doc.files())}
        self.assertIn("visual:road-image", identified)
        self.assertIn("visual:rook", identified)
        origin = Geometry(doc, settings).origins["visual:rook"]
        self.assertEqual(origin["sheet"], "chi:red-stinger")

    @unittest.skipUnless(
        (ROOT / "Original DOS/BTECH.EXE").is_file(), "Original resources not supplied"
    )
    def test_missing_resources_produce_incomplete_report(self):
        doc = prepare(
            self.root / "missing-resources", True, {"data": str(ROOT / "Original DOS")}
        )
        command = [
            sys.executable,
            str(ROOT / "tools/author.py"),
            "visual",
            "report",
            str(doc.root),
            "--scenario",
            str(INPUT / "scenario.json"),
            "--plan",
            str(INPUT / "plan.json"),
            "--output",
            str(self.root / "incomplete"),
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 1, result.stdout)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "incomplete")
        self.assertTrue(data["warnings"])
        self.assertTrue((self.root / "incomplete/index.html").is_file())

    def test_bounds_stale_and_existing_output(self):
        for position in ([-1, 0], [320, 0], [0, 200]):
            with self.assertRaises(AuthoringError):
                trace(self.root / "report", "road-1", position)
        with self.assertRaises(AuthoringError):
            trace(self.root / "report", "missing", [0, 0])
        bad = copy.deepcopy(self.plan)
        bad["shots"][0]["checkpoint"] = "missing"
        with self.assertRaises(AuthoringError):
            build(self.doc, self.scenario, INPUT, bad, self.root / "invalid", RUNNER)
        self.assertFalse((self.root / "invalid").exists())
        bad = copy.deepcopy(self.plan)
        bad["crops"][0]["rect"] = [319, 199, 2, 2]
        with self.assertRaises(AuthoringError):
            build(self.doc, self.scenario, INPUT, bad, self.root / "bad-crop", RUNNER)
        with self.assertRaises(EditorError):
            build(
                self.doc,
                self.scenario,
                INPUT,
                self.plan,
                self.doc.root / "inside",
                RUNNER,
            )
        with self.assertRaises(AuthoringError):
            build(
                self.doc, self.scenario, INPUT, self.plan, self.root / "report", RUNNER
            )

    def test_cli_revision_and_schema(self):
        schema = read_json(ROOT / "schemas/visual-plan-v1.schema.json")
        self.assertEqual({k: v for k, v in schema.items() if k != "$schema"}, SCHEMA)
        command = [
            sys.executable,
            str(ROOT / "tools/author.py"),
            "visual",
            "report",
            str(self.doc.root),
            "--scenario",
            str(INPUT / "scenario.json"),
            "--plan",
            str(INPUT / "plan.json"),
            "--output",
            str(self.root / "stale"),
            "--expected-revision",
            "0" * 64,
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            json.loads(result.stdout)["diagnostics"][0]["code"], "revision.conflict"
        )
        self.assertFalse((self.root / "stale").exists())


if __name__ == "__main__":
    unittest.main()
