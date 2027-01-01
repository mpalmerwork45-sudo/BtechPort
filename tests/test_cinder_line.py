"""Rebuild Dead Weight and exercise both actual and projected production loads."""

import copy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from app_runtime import binary, default_settings
from authoring_analysis import graph_checks
from authoring_contract import check, read_json, AuthoringError
from authoring_inspect import summary
from campaign_demo import dependencies
from campaign_limits import schema
from campaign_routes import run_routes
from cinder_recipe import RECIPE, DEFAULT
from cinder_verify import budget
from cinder_routes import BATTLE, PIC, READ, action, entrance, key, pick, see
from editor_model import ProjectDocument

TOOL = binary("btp-project")
SETTINGS = default_settings()
SETTINGS.pop("player")


def projected(base, counts):
    """Measure one dense structural draft. Extra nodes are not playable content."""
    a = copy.deepcopy(base)

    def fill(collection, make):
        items = a.setdefault(collection, [])
        while len(items) < counts[collection]:
            n = len(items)
            items.append(dict(id=f"cost:{collection.replace('_', '-')}-{n}", **make(n)))

    fill(
        "people",
        lambda i: dict(
            identity=f"actor:{i}",
            name=f"Crew {i}",
            attributes=[8] * 3,
            skills=[1] * 7,
            weapon=0,
            armor=0,
        ),
    )
    fill("shops", lambda i: dict(stock=["workshop:rook"]))
    fill(
        "maps",
        lambda i: dict(
            name=f"District {i}",
            origin=[0, 0],
            rows=[["cinder:grass-1"] * 64 for _ in range(64)],
            overlays=[],
            entrances=[],
        ),
    )
    for i, world in enumerate(a["worlds"]):
        world["cities"].append(a["maps"][4 + i]["id"])
    fill(
        "regions",
        lambda i: dict(
            name=f"Zone {i}",
            kind="road",
            map="cinder:scales",
            rect=[i, 4, 1, 1],
            repeat="always",
        ),
    )
    fill(
        "events",
        lambda i: dict(
            op="say", portrait="none", text="Hand in the papers.", next="cinder:end"
        ),
    )
    fill(
        "objectives",
        lambda i: dict(title=f"Job {i}", text="See the foreman.", initial="inactive"),
    )
    fill(
        "contracts",
        lambda i: dict(
            name=f"Contract {i}",
            fee=0,
            pay=2000,
            deduction=0,
            objective=a["objectives"][i]["id"],
        ),
    )
    fill(
        "encounters",
        lambda i: dict(map=a["maps"][12 + i]["id"], party_at=[50, 50], enemies=[]),
    )
    fill("tactical_units", lambda i: dict(name=f"Guard {i}", initial="ready"))
    fill(
        "combat_groups",
        lambda i: dict(
            name=f"Detail {i}",
            affiliation="hostile",
            reserve=0,
            encounter=a["encounters"][min(i, 11)]["id"],
            units=[
                dict(
                    kind="mech",
                    at=[34 + i, 32],
                    definition="workshop:rook",
                    unit=a["tactical_units"][i - 1]["id"],
                )
            ],
        ),
    )
    fill(
        "combat_hooks",
        lambda i: dict(
            encounter=a["encounters"][i % 12]["id"],
            when="round_start",
            event="cinder:end",
            repeat="always",
            round=i,
            every=0,
        ),
    )
    fill(
        "travel_links",
        lambda i: dict(
            name=f"Transfer {i}",
            minutes=5,
            map="cinder:lift",
            at=[20, 40],
            **{"from": "cinder:sleet"},
        ),
    )
    fill(
        "terrain_changes",
        lambda i: dict(
            name=f"Gate {i}",
            tile="cinder:road-69",
            map=a["maps"][6]["id"],
            rect=[i, 2, 1, 1],
        ),
    )
    a["flags"].extend(f"cost:fact-{i}" for i in range(len(a["flags"]), counts["flags"]))
    return a


class CinderLine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.output = cls.root / "recipe"
        cls.doc, cls.evidence = RECIPE.build(read_json(DEFAULT), cls.output, TOOL)
        cls.scope = read_json(DEFAULT.with_name("scope.json"))

    def test_editable_game_and_stocks(self):
        a = self.doc.adventure
        check(a, schema(5))
        self.assertEqual(
            self.doc.files(), ProjectDocument(self.output / "game", TOOL).files()
        )
        self.assertEqual(graph_checks(self.doc)["diagnostics"], [])
        self.assertEqual(self.doc.manifest["requires"], "chi-original-dos-1.03")
        self.assertEqual([w["name"] for w in a["worlds"]], ["Calder", "Sleet"])
        self.assertEqual(len(a["people"]), 17)
        self.assertEqual(len({p["identity"] for p in a["people"]}), 17)
        self.assertEqual(
            {p["id"] for p in a["people"][1:]},
            {e["person"] for m in a["maps"] for e in m["entrances"] if "person" in e},
        )
        self.assertEqual(
            {shop["id"] for shop in a["shops"]},
            {e["shop"] for e in a["events"] if e["op"] == "shop"},
        )
        self.assertEqual(len({frozenset(s["stock"]) for s in a["shops"]}), 12)
        self.assertFalse(self.evidence["dependencies"]["original_assets_included"])
        self.assertIn("CC BY-NC-SA", (self.output / "game/CREDITS.md").read_text())

    def test_full_budget_compiles_together(self):
        self.assertEqual(budget(self.doc, self.scope)["status"], "passed")
        doc = ProjectDocument(self.output / "game", TOOL)
        doc.replace_adventure(projected(doc.adventure, self.scope["planned_total"]))
        doc.validate()
        live = summary(doc, TOOL)["capacity"]
        for k, v in self.scope["planned_total"].items():
            self.assertEqual(live[k]["used"], v, k)
        for field, total in (("combat_hooks", 33), ("people", 16)):
            over = copy.deepcopy(self.scope)
            over["planned_total"][field] = total
            self.assertEqual(budget(self.doc, over)["status"], "failed")

    def test_copy_preserves_author_edits(self):
        root = RECIPE.launcher_project(self.root / "profile", TOOL)
        doc = ProjectDocument(root, TOOL)
        a = copy.deepcopy(doc.adventure)
        a["people"][-1]["name"] = "Quinn"
        doc.replace_adventure(a)
        doc.save()
        self.assertEqual(
            ProjectDocument(
                RECIPE.launcher_project(self.root / "profile", TOOL), TOOL
            ).adventure,
            a,
        )
        with self.assertRaises(AuthoringError):
            RECIPE.expand(read_json(DEFAULT), self.output, TOOL)

    @unittest.skipIf(
        dependencies(SETTINGS), "Local CHI 1.03 and prepared caches required"
    )
    def test_second_pilot_reloads_during_fight(self):
        # The rail guards may target Kit (actor 16). Preserve both her slot
        # and queued combat report names across a save during the battle.
        plan = read_json(self.output / "routes.json")
        plan["checkpoints"].append(
            dict(
                id="fighting",
                after="pair",
                steps=[
                    *entrance("bunk"),
                    pick("Cover the train"),
                    action("battle", control="computer", until_round=4),
                    PIC,
                ],
            )
        )
        plan["cases"] = [
            dict(
                id="fighting",
                checkpoint="fighting",
                steps=[
                    BATTLE,
                    see(battle_outcome="win"),
                    READ,
                    see(recruited=key("kit"), value=1),
                    PIC,
                ],
            )
        ]
        result = run_routes(
            self.doc,
            plan,
            self.root / "two-pilots",
            binary("btp-author-playtest"),
            SETTINGS,
            compare=True,
        )
        case = result["cases"][0]
        self.assertEqual(case["status"], "passed", case["diagnostics"])
        self.assertTrue(case["comparison"]["exact_final_save"])

    @unittest.skipIf(
        dependencies(SETTINGS), "Local CHI 1.03 and prepared caches required"
    )
    def test_returns_replay_and_party(self):
        folder = self.root / "play"
        result = run_routes(
            self.doc,
            read_json(self.output / "routes.json"),
            folder,
            binary("btp-author-playtest"),
            SETTINGS,
            compare=True,
        )
        self.assertEqual(
            result["status"], "passed", [c["diagnostics"] for c in result["cases"]]
        )
        self.assertEqual(
            {c["id"] for c in result["cases"]},
            {
                "early",
                "delay",
                "kit",
                "markets",
                "people",
                "wire",
                "sealed",
                "retreat",
                "pair",
            },
        )
        self.assertTrue(
            all(c["comparison"]["exact_final_save"] for c in result["cases"])
        )
        self.assertEqual(len(result["checkpoints"]), 9)

        def state(name):
            return read_json(folder / f"case-{name}" / "from-start" / "report.json")[
                "result"
            ]["state"]

        pair = state("pair")
        self.assertTrue(all(not p["on_foot"] for p in pair["party"]))
        self.assertEqual(
            [p["world_at"] for p in pair["party"]],
            [u["world_at"] for u in pair["units"]],
        )
        self.assertEqual(
            [state(case)["credits"] for case in ("wire", "sealed", "pair")],
            [6450, 6950, 5250],
        )
        for checkpoint in ("wire", "roll", "siding", "pair"):
            saved = (
                folder / f"setup-{checkpoint}" / f"checkpoint-{checkpoint}.btp"
            ).read_bytes()
            self.assertEqual(saved[164], 56)


if __name__ == "__main__":
    unittest.main()
