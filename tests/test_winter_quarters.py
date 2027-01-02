"""First-shift acceptance. Use private profiles and both authored planets."""

import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from app_runtime import binary, default_settings
from authoring_analysis import graph_checks
from authoring_contract import AuthoringError, check, read_json
from authoring_scenarios import pin_checkpoint, run
from campaign_demo import dependencies
from campaign_limits import schema
from campaign_routes import run_routes
from editor_model import EditorError, ProjectDocument
from town_layouts import layout_for
from winter_atlas import atlas
from winter_maps import ORIGIN, key, maps
from world_review import Surface
from winter_recipe import DEFAULT, RECIPE
from winter_routes import ENTER, PIC, READ, here, pick, press, see
from winter_story import HAWK
from winter_payday_story import ROSTER, SCENES
from winter_routes import plan as first_shift
from winter_verify import trial, winter_street

TOOL = binary("btp-project")
RUNNER = binary("btp-author-playtest")
SETTINGS = default_settings()
SETTINGS.pop("player")


class FirstShift(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        private = tempfile.TemporaryDirectory()
        cls.addClassCleanup(private.cleanup)
        cls.root = Path(private.name)
        cls.output = cls.root / "release"
        cls.doc, cls.evidence = RECIPE.build(read_json(DEFAULT), cls.output, TOOL)

    def test_source_and_public_street(self):
        a = self.doc.adventure
        check(a, schema(6))
        self.assertEqual(self.doc.files(), ProjectDocument(self.output / "game", TOOL).files())
        self.assertEqual(self.doc.manifest["package_id"], "winter-quarters")
        self.assertEqual(self.doc.manifest["requires"], "chi-original-dos-1.03")
        self.assertEqual(self.doc.manifest["gameplay"], dict(format="btp-gameplay-v1",
                         combat_default="enhanced", movement_steps=1, combat_speed=1, outtakes=1))
        self.assertEqual([w["id"] for w in a["worlds"]], [key("antias"),key("leden")])
        self.assertEqual([m["id"] for m in a["maps"]], [key(n) for n in (
            "dry-creek","pipe-end","chain-nine","freight-yard","salt-pan","limekiln","survey-bore",
            "switch-house","wind-post","limekiln-ring","post-yard")])
        self.assertEqual([m["id"] for m in self.doc.content["mechs"]], list(ROSTER))
        self.assertFalse(self.evidence["dependencies"]["original_assets_included"])
        graph = graph_checks(self.doc)
        self.assertEqual(graph["diagnostics"], [])
        self.assertEqual(graph["reachable_from_declared_roots"], len(a["events"]))
        screens = {i["id"]: (i["width"], i["height"]) for i in self.doc.art["images"]
                   if i["kind"] == "screen"}
        for name in ("maker","opening", "form", "mara", "bryan", "pike", "teo", *SCENES):
            self.assertEqual(screens[key(name)], (320, 200) if name in ("maker","opening") else (88, 88))
            self.assertIn(f"examples/authoring/winter-quarters/{name}.png", self.evidence["inputs"])

        for name in ("orbit", "flats", "licence"):
            self.assertEqual(screens[key(name)], (320, 128))
            self.assertIn(f"examples/authoring/winter-quarters/{name}.png", self.evidence["inputs"])

    def test_terrain_seeds_keep_the_job_and_both_approaches(self):
        a = self.doc.adventure
        # Omitting the optional field from a pre-terrain recipe is deterministic.
        original = maps({"images": []})
        for field in ("worlds", "jigsaws"):
            if field=="worlds":
                self.assertEqual(original[field][0],a[field][0])
                self.assertEqual(original[field][1]["pieces"],a[field][1]["pieces"])
            else:
                self.assertEqual(original[field], a[field])
        other = maps({"images": []}, terrain_seed=810)
        self.assertNotEqual(other["worlds"], original["worlds"])
        self.check_layouts(original["maps"], other["maps"])
        self.assertGreater(len(original["jigsaws"]), 100)
        for terrain in (original, other):
            doc = self.doc.worker_copy()
            doc.adventure.update(terrain)
            planet = Surface(doc, key("antias"))
            x, y = ORIGIN
            for offset in (-1, 0):
                self.assertRegex(planet.row(y + offset, x + 24, 1)[0], r"^wq:(salt|crust)-")
            for offset in (63, 64):
                self.assertEqual(planet.row(y + offset, x + 24, 1), [key("road-69")])

    def test_native_banks_match_across_the_composed_world(self):
        self.check_banks(self.doc)

    @unittest.skipIf(dependencies(SETTINGS), "Needs local DOS evidence")
    def test_local_country_preserves_authentic_joins_and_stays_private(self):
        from winter_recipe import local_recipe
        from release_guard import directory
        recipe = local_recipe(SETTINGS["data"])
        draft, evidence = recipe.build(read_json(DEFAULT), self.root/"private", TOOL)
        self.assertTrue(evidence["dependencies"]["original_assets_included"])
        with self.assertRaisesRegex(EditorError, "original-derived"):
            directory(self.root/"private/game", inventory=False)
        self.assertNotEqual(draft.adventure["worlds"], self.doc.adventure["worlds"])
        self.check_layouts(self.doc.adventure["maps"], draft.adventure["maps"])
        for name in ("CHI Wood", "CHI Sea", "CHI Ridge", "CHI Plain", "Sand", "Salt"):
            self.assertTrue(any(p["name"].startswith(name) for p in draft.adventure["jigsaws"]))
        self.check_banks(draft)

    def check_layouts(self, expected, actual):
        self.assertEqual([m["id"] for m in expected], [m["id"] for m in actual])
        districts = {key(n) for n in ("freight-yard", "salt-pan", "limekiln", "survey-bore")}
        for first, second in zip(expected, actual):
            if first["id"] not in districts:
                self.assertEqual(first, second)
                continue
            # These town overlays inherit their terrain from the same
            # site on the planet. Doors and fixtures are hand placed.
            self.assertEqual({k: v for k, v in first.items() if k != "rows"},
                             {k: v for k, v in second.items() if k != "rows"})
            for y, row in enumerate(first["rows"]):
                for x, tile in enumerate(row):
                    if tile.startswith(("wq:land-", "wq:roof-", "wq:road-", "wq:grade-")):
                        self.assertEqual(second["rows"][y][x], tile, (first["id"], x, y))

    def check_banks(self, doc):
        surface = Surface(doc, key("antias"))
        # Each native family has 16 N/E/S/W connection masks. Check
        # west and north once each, including both ends of each join.
        bank = {t["id"]: t["graphic"] for t in doc.adventure["tiles"]
                if t["sheet"] == "chi:land" and t["graphic"] < 64}
        above = [-1] * 1024
        breaks = []
        for y in range(1024):
            row = [bank.get(tile, -1) for tile in surface.row(y)]
            # At the literal limit open water uses the full-sea drawing.
            # Supply the in-bounds connection mask for this adjacency check.
            if y in (0,1023):
                outward=1 if y==0 else 4
                row=[n & ~outward if n==15 else n for n in row]
            for x,outward in ((0,8),(1023,2)):
                if row[x]>=0 and row[x]//16==0:row[x] &= ~outward
            for x, current in enumerate(row):
                for adjacent, outgoing, incoming in ((row[x-1] if x else -1, 8, 2),
                                                       (above[x], 1, 4)):
                    same = current >= 0 and current // 16 == adjacent // 16
                    if (bool(current >= 0 and current & outgoing) != same or
                            bool(adjacent >= 0 and adjacent & incoming) != same):
                        breaks.append((x, y, outgoing))
            above = row
        # The drawn deck covers five river edges on each side.
        ox, oy = ORIGIN
        self.assertEqual(breaks, [(ox + x, oy + y, 8)
                                  for y in range(23, 28) for x in (23, 26)])

    def test_atlas_recipe_is_independent(self):
        folder = self.root / "atlas"
        atlas([42], folder)
        recipe = read_json(folder / "42/recipe.json")
        check(recipe, RECIPE.schema)
        self.assertEqual(recipe["terrain_seed"], 42)
        self.assertNotEqual(recipe["package_id"], self.doc.manifest["package_id"])
        self.assertTrue((folder / "atlas.png").is_file())
        with self.assertRaises(FileExistsError):
            atlas([810], folder)
        with self.assertRaises(ValueError):
            atlas([-1], folder / "bad")

    def test_controls_stay_out_of_the_fiction(self):
        # Flag explicit directions to operate the interface. The physical
        # keys to the Hawk are a perfectly reasonable subject of conversation.
        for field in ("events", "objectives", "contracts"):
            for record in self.doc.adventure[field]:
                self.assertNotRegex(json.dumps(record).lower(),
                    r"\b(press|hit|tap|use) (the )?(space(bar)?|enter|esc|arrow|keypad|keys?)\b"
                    r"|\b(select|choose|click|hit) yes\b|objective journal")

    def test_caption_bounds_and_optional_skip(self):
        draft = self.doc.worker_copy()
        for change in (dict(text="word " * 29), dict(heading="a" * 39),
                       dict(image=key("opening")), dict(cancel=key("unknown")), dict(text="   ")):
            with self.subTest(change=change):
                a = copy.deepcopy(self.doc.adventure)
                next(e for e in a["events"] if e["id"] == key("orbit")).update(change)
                draft.replace_adventure(a)
                with self.assertRaises(EditorError):
                    draft.validate()

    def test_span_banks_gate_and_workshop_frontage(self):
        a = self.doc.adventure
        yard = a["maps"][0]
        grid = yard["rows"]
        tiles = {t["id"]: t for t in a["tiles"]}
        self.assertIn("tools/winter_span.py", self.evidence["inputs"])
        for y in range(22, 29):
            for x in range(23, 26):
                tile = tiles[grid[y][x]]
                self.assertEqual((tile["sheet"], tile["terrain"]), ("package:art", "clear"))
        self.assertEqual(grid[24][24], key("lip"))
        for x in (21, 26):
            self.assertEqual(tiles[grid[27][x]]["terrain"], "water")
            self.assertEqual(tiles[grid[35][x]]["terrain"], "wall")
        self.assertEqual(grid[35][24], key("road-69"))
        for door in yard["entrances"]:
            expected = {"shop":115, "three":115, "clinic":235, "mess":235}.get(door["id"][3:])
            if expected is not None:
                x, y = (v//2 for v in door["at"])
                self.assertEqual(grid[y-1][x], key(f"land-{expected}"))
                self.assertEqual(tiles[grid[y][x]]["terrain"], "clear")

    @unittest.skipUnless((ROOT/"Original DOS/BTECH.EXE").is_file(), "Needs local DOS evidence")
    def test_join_evidence_in_town_and_world(self):
        from chi_tile_review import catalogue, review
        from winter_maps import ORIGIN
        book, _ = catalogue(ROOT/"Original DOS")
        town = review(self.doc, book, map_id=key("dry-creek"))
        planet = review(self.doc, book, world_id=key("antias"), rect=[*ORIGIN,48,64])
        for result in (town, planet):
            self.assertGreater(result["compared_edges"], 0)
            self.assertEqual(result["diagnostics"], [])
            self.assertIn(key("lip"), [item["tile"] for item in result["manual_samples"]])

    def test_opening_again_preserves_edited_source(self):
        root = RECIPE.launcher_project(self.root / "profile", TOOL)
        doc = ProjectDocument(root, TOOL)
        a = copy.deepcopy(doc.adventure)
        a["people"][0]["name"] = "Dale"
        doc.replace_adventure(a)
        doc.save()
        reopened = RECIPE.launcher_project(self.root / "profile", TOOL)
        self.assertEqual(ProjectDocument(reopened, TOOL).adventure, a)
        self.assertNotEqual(self.doc.adventure, a)
        with self.assertRaises(AuthoringError):
            RECIPE.expand(read_json(DEFAULT), self.output, TOOL)

    def test_linked_variant_preserves_only_local_behaviour(self):
        doc = winter_street(ProjectDocument(self.output / "game", TOOL))
        home, other = (next(m for m in doc.adventure["maps"] if m["id"]==key(n))
                       for n in ("dry-creek","post-yard"))
        link = layout_for(doc, other["id"])
        self.assertEqual(link["source"], home["id"])
        expected = [[link["tiles"].get(cell, cell) for cell in row] for row in home["rows"]]
        self.assertNotEqual(expected, home["rows"])
        self.assertEqual(expected, other["rows"])
        clinic = next(d for d in home["entrances"] if d["id"] == key("clinic"))
        self.assertEqual([d["at"] for d in other["entrances"]], [clinic["at"],[38,106]])
        self.assertEqual(other["entrances"][1]["event"],key("viewer-desk"))
        self.assertEqual(other["origin"],[704,688])
        self.assertTrue(other["overlays"])
        self.assertEqual(other["entrances"][0]["event"], key("winter-call"))
        self.assertEqual(self.doc.files(), ProjectDocument(self.output / "game", TOOL).files())

    @unittest.skipIf(dependencies(SETTINGS), "Supply CHI and prepare the local caches")
    def test_winter_turn(self):
        result = trial(self.output, RUNNER, SETTINGS)
        self.assertEqual(result["status"], "passed", result["diagnostics"])

    @unittest.skipIf(dependencies(SETTINGS), "Supply CHI and prepare the local caches")
    def test_opening_waits_and_consumes_the_key(self):
        steps = [PIC, press("accept"), see(event=key("opening")), PIC,
                 press("idle",90), PIC, press("accept"),see(event=key("begin")),pick("New game"),
                 see(event=key("orbit")), PIC, press("idle", 120), PIC,
                 dict(op="checkpoint", name="orbit"), press("accept"), see(event=key("flats")),
                 PIC, press("accept"), see(event=key("licence")), PIC,
                 press("accept"), see(event=key("summer")), READ, here(20, 46)]
        dest = self.root / "intro"
        result = run(self.doc, dict(format="btp-author-scenario-v1", steps=steps), dest, RUNNER, SETTINGS)
        self.assertEqual(result["status"], "passed", result["diagnostics"])
        self.assertEqual((dest / "step-006.ppm").read_bytes(), (dest / "step-004.ppm").read_bytes())
        self.assertEqual((dest / "step-011.ppm").read_bytes(), (dest / "step-013.ppm").read_bytes())
        from PIL import Image
        for number, page in [(11, "orbit"), (17, "flats"), (20, "licence")]:
            image = next(im for im in self.doc.art["images"] if im["id"] == key(page))
            expected = Image.frombytes("RGBA", (320, 128), bytes.fromhex("".join(image["frames"][0])))
            with Image.open(dest / f"step-{number:03}.ppm") as frame:
                self.assertEqual(frame.crop((0, 0, 320, 128)).tobytes(), expected.convert("RGB").tobytes())
                # Check heading, body and prompt separately, excluding borders.
                for top, bottom in ((136,144), (148,180), (184,192)):
                    self.assertIsNotNone(frame.crop((8, top, 312, bottom)).getbbox())
        resume = dict(format="btp-author-scenario-v1", checkpoint=pin_checkpoint(dest/"checkpoint-orbit.btp"),
                      steps=[see(event=key("orbit")), PIC, press("cancel"), see(event=key("summer")),
                             press("accept"), see(event=key("chit")), READ, here(20, 46)])
        resumed = self.root / "resume-orbit"
        result = run(self.doc, resume, resumed, RUNNER, SETTINGS)
        self.assertEqual(result["status"], "passed", result["diagnostics"])
        self.assertEqual((dest/"step-011.ppm").read_bytes(), (resumed/"step-002.ppm").read_bytes())

    @unittest.skipIf(dependencies(SETTINGS), "Supply CHI and prepare the local caches")
    def test_tractor_faces_both_ways_in_the_player_and_inspector(self):
        from PIL import Image
        from visual_geometry import Geometry

        # Watch one full cycle from the lane immediately south of the tractor.
        steps = [press("accept"),press("accept"),pick("New game"), press("cancel"), see(event=key("summer")), press("accept"), PIC, READ, here(20, 46),
                 press("right", 18), PIC]
        for i in range(6):
            steps.extend([press("right" if i % 2 == 0 else "left", 2), PIC])
        dest = self.root / "tractor"
        result = run(self.doc, dict(format="btp-author-scenario-v1", steps=steps), dest, RUNNER, SETTINGS)
        self.assertEqual(result["status"], "passed", result["diagnostics"])
        geometry = Geometry(self.doc, SETTINGS)
        records = [json.loads(line) for line in (dest / "steps.jsonl").read_text().splitlines()]
        states = {r["step"]: r["state"] for r in records if "step" in r}
        for step, stop in zip(range(11, 24, 2), (3, 4, 5, 0, 1, 2, 3)):
            state = states[step]
            actor = state["living"]["actors"][key("yard-tug")]
            self.assertEqual(actor["stop"], stop)
            cell = geometry.tile_at("worlds", key("antias"), *actor["at"], state)
            self.assertEqual(cell["tile"], key("tug-east" if stop in (4, 5, 0) else "tug"))
            pixels = bytes.fromhex("".join(geometry.images[cell["graphic"]]["frames"][0]))
            expected = Image.frombytes("RGBA", (16, 16), pixels).convert("RGB")
            # The player camera moves in half tiles, the actor in whole tiles.
            x = 200 + 16 * actor["at"][0] - 8 * state["world_at"][0]
            y = 96 + 16 * actor["at"][1] - 8 * state["world_at"][1]
            with Image.open(dest / f"step-{step:03}.ppm") as capture:
                self.assertEqual(capture.crop((x, y, x+16, y+16)).tobytes(), expected.tobytes(), stop)

    @unittest.skipIf(dependencies(SETTINGS), "Supply CHI and prepare the local caches")
    def test_walks_and_mutually_exclusive_payroll(self):
        routes = self.root / "routes"
        result = run_routes(self.doc, first_shift(read_json(DEFAULT)), routes,
                            RUNNER, SETTINGS, compare=True)
        self.assertEqual(result["status"], "passed", [c["diagnostics"] for c in result["cases"]])
        cases = {c["id"]: c for c in result["cases"]}
        self.assertTrue({"steps-1", "steps-2", "steps-4", "camp", "town", "yard",
                         "refuse", "back"}.issubset(cases))
        self.assertTrue(all(c["comparison"]["exact_final_save"] for c in cases.values()))
        # A late tow or a reprinted slip must never pay a second wage.
        for name in ("haul", "clean", "tow", "damage", "damaged-tow", "repeat", "ticket", "retry"):
            state = read_json(Path(cases[name]["continuation"]["report"]))["result"]["state"]
            damage = name in ("damage", "damaged-tow")
            bill = 20 + 35 * damage + 100 * (name == "ticket")
            self.assertEqual(state["credits"], 500 - bill, name)
            self.assertEqual(state["progress"]["deductions"], bill)
            self.assertEqual(state["progress"]["earnings"], 500)
            self.assertTrue(state["party"][0]["on_foot"])
            self.assertEqual(state["owned_mechs"], 0)
            for job, paid in (("loan", True),
                              ("ticket", name == "ticket")):
                status = state["progress"]["contracts"][key(job)]["status"]
                self.assertEqual(status, "paid" if paid else "offered", (name, job))
        for checkpoint, credits, owned in (("keys", 0, 1), ("counterfoil", 480, 0), ("paid", 480, 0)):
            snapshot = read_json(routes / f"setup-{checkpoint}" / "report.json")["result"]["state"]
            self.assertEqual((snapshot["credits"], snapshot["owned_mechs"]), (credits, owned))

        # Repeat the diagonal doorway check in the much larger Hawk.
        # A full stride can be interrupted at the joint, gate and door.
        fork = pin_checkpoint(routes / "setup-fork/checkpoint-fork.btp")
        for index, stride in enumerate((1, 2, 4)):
            with self.subTest(stride=stride):
                steps = [pick("Brace the foot"), READ, press("menu"), press("down"),
                         press("accept"), press("accept")]
                if index:
                    steps.append(press("down", index))
                steps.append(press("accept"))
                for distance, event in ((10, "boot"), (8, "creak"), (22, "return")):
                    steps.extend([press("down", (distance+stride-1)//stride),
                                  see(event=key(event)), READ])
                steps.extend([press("down", 20//stride), here(24, 45), press("right", 8//stride),
                              press("up-right", 4//stride), see(phase="entry"), ENTER,
                              see(event=key("hand-in"), owned_mechs=1)])
                case = dict(format="btp-author-scenario-v1", checkpoint=fork, steps=steps)
                result = run(self.doc, case, self.root / f"stride-{stride}", RUNNER, SETTINGS)
                self.assertEqual(result["status"], "passed", result["diagnostics"])


if __name__ == "__main__":
    unittest.main()
