"""Exercise the shipping recipe, retained editable copy and actual player frames."""

import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from app_runtime import binary, default_settings
from art_editing import DEFAULT_COLORS
from authoring_analysis import graph_checks
from authoring_contract import AuthoringError, read_json
from authoring_service import revision
from bell_recipe import DEFAULT, build, launcher_project, verify
from bell_story import HAWK, JENNER
from campaign_demo import dependencies
from campaign_routes import run_routes
from chi_import import output_path
from editor_model import EditorError, ProjectDocument
from landmark_art import DISH, TANK
from release_guard import directory
import save_migration

VALIDATOR = binary("btp-project")
RUNNER = binary("btp-author-playtest")
SETTINGS = default_settings()
SETTINGS.pop("player")


class BellRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name).resolve()
        cls.params = read_json(DEFAULT)
        cls.output = cls.root / "fresh"
        cls.doc, cls.report = build(cls.params, cls.output, VALIDATOR)

    def test_editable_source_and_package(self):
        a = self.doc.adventure
        self.assertEqual([w["name"] for w in a["worlds"]], ["Vesper", "Morrow"])
        self.assertTrue(all(len(w["pieces"]) == 128 and all(len(row) == 128 for row in w["pieces"])
                            for w in a["worlds"]))
        self.assertTrue(all(len(p["rows"]) == 8 and all(len(row) == 8 for row in p["rows"])
                            for p in a["jigsaws"]))
        self.assertEqual({m["id"] for m in a["maps"]}, {city for w in a["worlds"] for city in w["cities"]})
        self.assertEqual(sum(len(m["entrances"]) for m in a["maps"]), 6)
        self.assertEqual(graph_checks(self.doc)["diagnostics"], [])
        game = self.output / "game"
        self.assertEqual(directory(game, inventory=False)["status"], "passed")
        self.assertEqual({r["entry_id"] for r in read_json(game / "LIBRARY-SOURCES.json")}, {HAWK, JENNER})
        self.assertIn("CC BY-NC-SA", (game / "CREDITS.md").read_text())
        self.assertEqual(self.doc.manifest["requires"], "chi-original-dos-1.03")
        self.assertEqual(self.doc.files(), ProjectDocument(game, VALIDATOR).files())

    def test_launcher_keeps_user_changes(self):
        state = self.root / "profile"

        def reopen():
            return ProjectDocument(launcher_project(state, VALIDATOR), VALIDATOR)

        doc = reopen()
        self.assertEqual(revision(doc), self.report["revision"])
        edit = copy.deepcopy(doc.adventure)
        branch = next(e for e in edit["events"] if e["id"] == "bell:rescue")
        branch["options"][0]["next"] = "bell:slow"
        doc.replace_adventure(edit)
        doc.save()
        self.assertEqual(reopen().adventure, edit)
        doc.undo()
        doc.save()
        self.assertEqual(revision(reopen()), self.report["revision"])

    def test_existing_or_incomplete_directory_is_preserved(self):
        with self.assertRaises(AuthoringError):
            build(self.params, self.output, VALIDATOR)
        state = self.root / "interrupted"
        path = state / "campaigns/bell-run/source"
        path.mkdir(parents=True)
        marker = path / "draft"
        marker.write_bytes(b"owner")
        with self.assertRaisesRegex(EditorError, "preserved"):
            launcher_project(state, VALIDATOR)
        self.assertEqual(list(path.iterdir()), [marker])
        self.assertEqual(marker.read_bytes(), b"owner")
        with self.assertRaises(EditorError):
            launcher_project(self.root / "unbuilt", self.root / "missing-validator")
        self.assertFalse((self.root / "unbuilt/campaigns/bell-run").exists())

    @unittest.skipIf(dependencies(SETTINGS), "Supply the local CHI data and prepared caches for gameplay")
    def test_migrate_between_editable_projects_without_rewriting_progress(self):
        # Run an ordinary opening, then use the actual launcher source format
        # for both sides of a presentation-only revision.
        root = self.root / "migration"
        revised = ProjectDocument(launcher_project(root, VALIDATOR), VALIDATOR)
        source, target = root / "original.btp", root / "copy.btp"
        player = binary("btech-headless")
        settings = dict(SETTINGS, player=str(player))
        replay = root / "walk.actions"
        replay.write_text("accept\nup\nup\n")
        command = [player, "--project", self.output / "game", "--replay", replay, "--save", source]
        for key, value in SETTINGS.items():
            command.extend(["--" + key, value])
        before = json.loads(subprocess.check_output(command))
        original = source.read_bytes()
        self.assertEqual(original[164], 56)
        self.assertGreater(before["tick"], 0)
        revised.adventure["objectives"][0]["title"] = "Carry the bell"
        with self.assertRaisesRegex(EditorError, "Save project edits"):
            save_migration.migrate(self.doc, revised, source, target, settings)
        revised.save()
        self.assertFalse(target.exists())
        report = save_migration.migrate(self.doc, revised, source, target, settings)
        self.assertEqual(report["tick"], before["tick"])
        self.assertEqual(report["source_sha256"], hashlib.sha256(original).hexdigest())
        self.assertEqual(source.read_bytes(), original)
        self.assertNotEqual(target.read_bytes()[80:112], original[80:112])
        self.assertEqual(target.read_bytes()[160:], original[160:])
        self.assertFalse((revised.root / "project.json").exists())
        destination = root / "refused.btp"
        with self.assertRaisesRegex(EditorError, "old project"):
            save_migration.migrate(revised, self.doc, source, destination, settings)
        revised.adventure["events"][1]["text"] = "Second revision."
        revised.save()
        other = ProjectDocument(revised.root, VALIDATOR)
        other.adventure["events"][1]["text"] = "External edit."
        check = save_migration.check_save

        def edit_during_read(doc, *args):
            result = check(doc, *args)
            if doc is self.doc:
                other.save()
            return result

        with patch.object(save_migration, "check_save", edit_during_read):
            with self.assertRaisesRegex(EditorError, "changed outside"):
                save_migration.migrate(self.doc, revised, source, destination, settings)
        self.assertFalse(destination.exists())
        self.assertEqual(source.read_bytes(), original)

    def test_migration_cannot_silently_drop_a_new_active_objective(self):
        revised = ProjectDocument(self.output / "game", VALIDATOR)
        objective = dict(revised.adventure["objectives"][0], id="bell:extra", initial="active")
        revised.adventure["objectives"].append(objective)
        with self.assertRaisesRegex(EditorError, "start inactive"):
            save_migration.compatible(self.doc, revised)
        objective["initial"] = "inactive"
        save_migration.compatible(self.doc, revised)

    def check_rescue_save(self, checkpoint):
        # This is a real v56 slot with a hired machine, explored terrain and
        # an open contract. Give malformed payloads a *valid* outer checksum
        # so the player also has to check the version, size and rule binding.
        original = checkpoint.read_bytes()
        self.assertEqual((len(original), original[160:165]), (27692, b"BTPu\x38"))

        def envelope(data):
            data = bytearray(data)
            data[4:8] = (len(data) - 16).to_bytes(4, "little")
            data[8:12] = zlib.crc32(data[16:]).to_bytes(4, "little")
            return data

        invalid = {
            "empty": b"", "short header": original[:159],
            "short payload": envelope(original[:-1]), "extra byte": envelope(original + bytes(1)),
            "oversize": envelope(original + bytes(1300)),
            "bad checksum": original[:8] + bytes([original[8] ^ 1]) + original[9:],
        }
        for tag, version, size in ((b"BTPq", 52, 20480), (b"BTPs", 54, 25600),
                                   (b"BTPt", 55, 25896), (b"BTPv", 57, 27532)):
            invalid[f"version {version}"] = envelope(original[:160] + tag + bytes([version]) + original[165:160+size])
        for offset in (0, 12, 16, 48, 80, 112, 116, 120, 159, 160, 164):
            data = bytearray(original)
            data[offset] ^= 1
            invalid[f"offset {offset}"] = envelope(data)

        seed = self.root / "rescue.btp"
        command = [binary("btech-headless"), "--project", self.output / "game", "--load", seed,
                   "--save-file", self.root / "slot.btp"]
        for key, value in SETTINGS.items():
            command.extend(["--" + key, value])
        copy_path = self.root / "rescue-copy.btp"
        seed.write_bytes(original)
        subprocess.run([*command, "--save", copy_path], capture_output=True, check=True, timeout=20)
        self.assertEqual(original, copy_path.read_bytes())
        refused = self.root / "refused-rescue.btp"
        for label, data in invalid.items():
            with self.subTest(save=label):
                seed.write_bytes(data)
                result = subprocess.run([*command, "--save", refused], capture_output=True, timeout=20)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertFalse(refused.exists())
                self.assertEqual(seed.read_bytes(), data)

    def test_protected_output(self):
        for name in ("Original DOS", "UnBattletech"):
            with self.assertRaises(EditorError):
                output_path(ROOT / name / "new-project")
        alias = self.root / "alias"
        alias.symlink_to(self.output, target_is_directory=True)
        with self.assertRaises(EditorError):
            build(self.params, alias / "build", VALIDATOR)
        self.assertFalse((self.output / "build").exists())

    def test_bad_economy_or_unrecognised_input_fails_before_creation(self):
        path = self.root / "bad"
        for field, value in (("starting_credits", 99), ("delivery_pay", -1), ("repair_cost", 0),
                             ("hold_rounds", 10), ("hold_rounds", True), ("package_id", "../demo"),
                             ("custom_data", "ignored")):
            with self.subTest(field=field, value=value), self.assertRaises(AuthoringError):
                build(dict(self.params, **{field: value}), path, VALIDATOR)
            self.assertFalse(path.exists())

    def test_missing_data_reported_before_play(self):
        result = verify(self.doc, self.output, RUNNER, None, {})
        self.assertEqual(result["status"], "failed")
        self.assertEqual({d["field_path"] for d in result["diagnostics"]}, {"settings." + k for k in SETTINGS})
        self.assertFalse((self.output / "reproduction").exists())

    @unittest.skipIf(dependencies(SETTINGS), "Supply the local CHI data and prepared caches for gameplay")
    def test_manual_detour_and_presentation(self):
        from PIL import Image

        # The detour misses the packet office to the west, then corrects
        # east. No scene setup, state writes or battle policy helpers.
        groups = read_json(ROOT / "tests/fixtures/bell-manual.json")
        actions = [key for key, count in groups for _ in range(count)]
        replay = self.root / "manual.actions"
        frame = self.root / "manual.ppm"
        cmd = [binary("btech-headless"), "--project", self.output / "game", "--replay", replay,
               "--frame", frame, "--save-file", self.root / "manual.btp"]
        for key, value in SETTINGS.items():
            cmd.extend(["--" + key, value])

        def capture(length, *extra):
            replay.write_text("\n".join(actions[:length] + list(extra)) + "\n")
            subprocess.run(cmd, capture_output=True, check=True, timeout=20)
            with Image.open(frame) as image:
                return image.copy()

        yes = capture(142)
        no = capture(142, "right")
        self.assertGreater(len(yes.crop((104, 0, 320, 72)).getcolors()), 6)
        self.assertEqual(yes.crop((104, 128, 320, 200)).tobytes(), no.crop((104, 128, 320, 200)).tobytes())
        yellow = (255, 255, 85)
        self.assertEqual(yes.getpixel((135, 103)), yellow)
        self.assertEqual(no.getpixel((159, 103)), yellow)
        self.assertNotEqual(no.getpixel((135, 103)), yellow)
        # The first visible objective is complete, the third is active.
        # Read the 3 in "3/5" using the 3 from the earlier "1/3" as a
        # font sample, so a journal that always opens at page one fails.
        early = capture(8, "menu", "up", "up", "accept")
        journal = capture(479)
        first = capture(479, "left", "left")
        self.assertEqual(journal.crop((112, 8, 120, 16)).tobytes(), early.crop((128, 8, 136, 16)).tobytes())
        self.assertEqual(first.crop((112, 8, 120, 16)).tobytes(), early.crop((112, 8, 120, 16)).tobytes())

        replay.write_text("\n".join(actions) + "\n")
        result = subprocess.run(cmd + ["--trace"], capture_output=True, check=True, timeout=30)
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(len(rows), 2611)
        self.assertEqual(rows[140]["mode"], "local-exploration")
        self.assertEqual(rows[142]["authored_event"]["phase"], 1)
        self.assertEqual(rows[500]["combat"]["goal"], [1, 0, 41, 27])
        self.assertFalse(any(r["combat"]["automatic"] for r in rows))
        self.assertEqual(max(r["combat"]["round"] for r in rows), 7)
        self.assertEqual(max(r["audio"]["effects"] for r in rows), 1)
        self.assertEqual([rows[n]["audio"]["effect"] for n in (510, 540)], [2, 4])
        self.assertFalse(any(r["audio"]["effects"] for r in rows[2574:]))
        self.assertEqual(rows[-1]["mode"], "local-exploration")
        self.assertEqual(rows[-1]["credits"], 3200)
        self.assertEqual(rows[-1]["authored_event"]["objectives"]["bell:defend"], "complete")

    @unittest.skipIf(dependencies(SETTINGS), "Supply the local CHI data and prepared caches for gameplay")
    def test_player_routes_and_return_landmarks(self):
        from PIL import Image

        evidence = self.root / "evidence"
        result = run_routes(self.doc, read_json(self.output / "routes.json"), evidence,
                            RUNNER, SETTINGS, compare=True)
        self.assertEqual(result["status"], "passed", [c["diagnostics"] for c in result["cases"]])
        self.assertEqual({c["id"] for c in result["cases"]},
                         {"early", "crew", "steel", "retreat", "reserve", "return", "decline"})
        self.assertEqual(len(result["checkpoints"]), 9)
        self.check_rescue_save(evidence / "setup-rescue/checkpoint-rescue.btp")
        for case in result["cases"]:
            comparison = case["comparison"]
            self.assertTrue(comparison["exact_final_save"])
            self.assertEqual(comparison["status"], "matched")
            self.assertGreater(comparison["compared_steps"], 0)

        folder = evidence / "case-crew/from-start"
        crew = read_json(folder / "report.json")["steps"]
        steel = read_json(evidence / "case-steel/from-start/report.json")["steps"]
        self.assertFalse(crew[-1]["state"]["party"][0]["on_foot"])

        def visits(steps, at):
            return [r for r in steps if r.get("visual", {}).get("plane") == "exploration"
                    and r["state"]["world_at"] == at]

        def frame(row):
            with Image.open(folder / f"step-{row['step']:03}.ppm") as capture:
                return capture.convert("RGB")

        def tile(row, x, y):
            # Project the tile using the real camera, independently of the
            # map model. A different camera on the way back is legitimate.
            ox, oy = row["visual"]["origin"]
            left = row["visual"]["viewport"][0] + x * 16 - ox
            top = y * 16 - oy
            return frame(row).crop((left, top, left + 16, top + 16)).tobytes()

        for at, art, coords in (([1020, 1024], TANK, [(510, 509), (512, 509)]),
                                ([1466, 412], DISH, [(731, 205), (732, 205)])):
            outward, home = visits(crew, at)
            expected = bytes.fromhex("".join(DEFAULT_COLORS[int(c, 16)] for row in art for c in row))
            for point in coords:
                self.assertEqual(tile(outward, *point), expected)
                self.assertEqual(tile(home, *point), expected)
        before, after = visits(crew, [978, 1024])[:2]
        self.assertNotEqual(tile(before, 486, 513), tile(after, 486, 513))
        self.assertEqual(after["state"]["living"]["changes"]["bell:mill-0"], 1)
        later = visits(steel, [978, 1024])[1]
        self.assertEqual(later["state"]["living"]["minutes"] - after["state"]["living"]["minutes"], 360)
        # A short authored pilot label must fully replace the native name.
        start = frame(visits(crew, [958, 1024])[0])
        self.assertIsNotNone(start.crop((8, 112, 32, 120)).getbbox())
        self.assertIsNone(start.crop((32, 112, 48, 120)).getbbox())


if __name__ == "__main__":
    unittest.main()
