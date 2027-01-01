"""Campaign receipts, finite waves and individual mission outcomes."""

import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import convoy_demo as demo
from authoring_contract import check
from authoring_inspect import query, summary
from authoring_scenarios import pin_checkpoint, run
from authoring_service import apply_batch, revision
from campaign_limits import schema
from editor_model import EditorError, ProjectDocument

C = demo.CONTRACT
GUN = demo.GUN
NORTH = demo.NORTH
SOUTH = demo.SOUTH
WAVE = demo.WAVE
PAGES = demo.PAGES
stat = demo.state
account = demo.account
observe = demo.observe
visit = demo.visit


class CampaignProgress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.output = Path(temporary.name)
        doc = demo.make_game(cls.output)
        cls.report = demo.verify(doc, cls.output)

    def setUp(self):
        self.doc = ProjectDocument(self.output / "game", demo.VALIDATOR)
        self.draft = copy.deepcopy(self.doc.adventure)

    def event(self, key):
        return next(e for e in self.draft["events"] if e["id"] == "copper:" + key)

    def play(self, steps, checkpoint=None):
        scenario = dict(format="btp-author-scenario-v1", steps=steps)
        if checkpoint:
            scenario["checkpoint"] = pin_checkpoint(checkpoint)
        out = Path(tempfile.mkdtemp(dir=self.output)) / "run"
        return run(self.doc, scenario, out, demo.RUNNER)

    def passes(self, steps):
        self.doc.replace_adventure(self.draft)
        result = self.play(steps)
        self.assertEqual(result["status"], "passed", result["diagnostics"])
        return result["result"]["state"]

    def test_schema_and_edit_transaction(self):
        check(self.draft, schema(4))
        self.assertEqual(summary(self.doc, demo.VALIDATOR)["capacity"]["tactical_units"]["used"], 3)
        self.assertEqual(query(self.doc, "object", "contracts", C)["pay"], 1800)
        request = dict(
            api_version=1,
            request_id="copper-pay",
            label="Change contract terms",
            project_id="copper-line",
            expected_revision=revision(self.doc),
            scope=["adventure.contracts"],
            operations=[dict(op="object.patch", collection="contracts", id=C, changes=dict(pay=1900))],
        )
        apply_batch(self.doc, request)
        self.assertEqual(self.doc.adventure["contracts"][0]["pay"], 1900)
        self.doc.undo()
        self.assertEqual(self.doc.adventure, self.draft)

    def test_all_waves_and_reloads(self):
        self.assertEqual(len(self.report["crossing"]["resumed"]), 6)
        self.assertEqual(self.report["rescue"]["resumed"], ["withdrew"])
        trace = [
            json.loads(line) for line in (self.output / "crossing/events.jsonl").read_text().splitlines()
        ]
        self.assertEqual(
            [e["living"]["stock"][WAVE] for e in trace if e["event"] == "copper:wave-arrival"],
            [10, 8, 6, 4, 2, 0],
        )
        self.assertEqual(
            [e["progress"]["units"][GUN]["state"] for e in trace if e["event"] == "copper:repair-started"],
            ["disabled", "disabled"],
        )
        self.assertEqual(
            [
                e["progress"]["units"][GUN]["repair_left"]
                for e in trace
                if e["event"] == "copper:repair-started"
            ],
            [3, 3],
        )
        transitions = [
            (e["combat_round"], e["progress"]["units"][GUN]["state"])
            for e in trace
            if e["event"] == "copper:battle-check"
        ]
        self.assertIn((3, "active"), transitions)
        self.assertIn((9, "disabled"), transitions)  # The wagon covers the restoration point.
        self.assertIn((10, "active"), transitions)

    def test_reject_malformed_receipts_and_unit_state(self):
        for checkpoint, offset, byte in [
            ("after-payment", 0, 255),  # Debt cannot exceed all charges.
            ("after-payment", 4, 255),  # Final charge exceeds 2,400 when paired with the next byte.
            ("after-payment", 132, 1),  # A paid contract cannot become active with no loan.
            ("after-payment", 164, 1),  # Nor keep a loan on return.
            ("after-payment", 196, 1),  # Active convoy outside its battle.
            ("repair", 230, 4),  # Invalid countdown for the three-round battery.
            ("repair", 231, 1),  # Undeclared unit.
        ]:
            with self.subTest(checkpoint=checkpoint, offset=offset):
                raw = bytearray((self.output / f"crossing/checkpoint-{checkpoint}.btp").read_bytes())
                self.assertEqual((len(raw), raw[160:165]), (27692, b"BTPu\x38"))
                raw[-1636 + offset] = byte
                if offset in (0, 4):
                    raw[-1636 + offset + 1] = 255
                raw[8:12] = zlib.crc32(raw[16:]).to_bytes(4, "little")
                dest = self.output / "invalid-receipt.btp"
                dest.write_bytes(raw)
                result = self.play([dict(op="capture")], dest)
                self.assertEqual(result["status"], "failed")
                self.assertIn("save", result["diagnostics"][0]["message"].lower())

    def test_debt_from_settlement_and_full_repayment(self):
        self.draft["contracts"][0].update(pay=5, deduction=501)
        self.draft["events"].append(
            dict(id="copper:stipend", op="reward", credits=300, next=demo.END, failure=demo.END)
        )
        route = demo.rescue()
        end = route.index(observe(flag="copper:manifest", value=1))
        steps = route[: end + 1] + [
            PAGES,
            *visit("office", "Hand in manifest"),
            account("paid", credits=0, debt=196, earnings=5, deductions=626),
            PAGES,
            *visit("office", "Crew and accounts"),
            dict(op="choose", label="Clear account"),
            account("paid", credits=0, debt=196, event="copper:refused"),
            PAGES,
        ]
        self.passes(steps)
        # Put a lump sum after settlement to exercise a valid payoff, then
        # walk back a second time. No balance or credits are consumed again.
        self.event("settled")["next"] = "copper:stipend"
        steps = route[: end + 1] + [
            PAGES,
            *visit("office", "Hand in manifest"),
            account("paid", credits=0, debt=196),
            PAGES,
            *visit("office", "Crew and accounts"),
            dict(op="choose", label="Review account"),
            observe(credits=300, debt=196, event="copper:debt-due"),
            PAGES,
            *visit("office", "Crew and accounts"),
            dict(op="choose", label="Clear account"),
            observe(credits=104, debt=0, event="copper:paid-debt"),
            PAGES,
            *visit("office", "Crew and accounts"),
            dict(op="choose", label="Clear account"),
            observe(credits=104, debt=0, event="copper:no-debt"),
            PAGES,
        ]
        self.passes(steps)

    def test_payoff_limit_can_cover_multiple_contracts(self):
        self.event("pay")["amount"] = 4294967295
        self.passes(
            [
                *visit("office", "Crew and accounts"),
                dict(op="choose", label="Clear account"),
                observe(credits=500, debt=0, event="copper:no-debt"),
            ]
        )

    def test_blocked_wave_is_atomic_and_retries_at_opening(self):
        self.event("first-wave").update(
            op="terrain",
            change="copper:siding-gate",
            value=1,
            next="copper:try-closed",
            failure="copper:refused",
        )
        del self.event("first-wave")["group"], self.event("first-wave")["radius"]
        self.draft["terrain_changes"][0]["rect"] = [16, 12, 1, 1]  # Second scout's spawn.
        self.draft["events"] += [
            dict(
                id="copper:try-closed",
                op="reinforce",
                group=WAVE,
                radius=0,
                next="copper:refused",
                failure="copper:start-repair",
            ),
            dict(
                id="copper:open",
                op="terrain",
                change="copper:siding-gate",
                value=0,
                next="copper:wave",
                failure=demo.END,
            ),
        ]
        self.draft["combat_hooks"][1]["event"] = "copper:open"
        self.draft["combat_hooks"][1]["repeat"] = "once"
        steps = demo.prefix() + [
            observe(stock=WAVE, value=14),
            observe(group=WAVE, measure="alive", value=0),
            dict(op="battle", control="hold", until_event="copper:wave-arrival"),
            observe(stock=WAVE, value=12),
            observe(group=WAVE, measure="alive", value=2),
        ]
        self.passes(steps)

    def test_retreat_and_reentry_preserve_stock_and_repairs(self):
        # Retreat before round one, then continue the same repair next battle.
        steps = demo.prefix() + [
            dict(op="battle", control="retreat"),
            PAGES,
            stat(GUN, "disabled", repair_left=GUN, value=3),
            *visit("field", "Engage at crossing"),
            demo.IDLE,
            observe(stock=WAVE, value=10),
            stat(GUN, "disabled", repair_left=GUN, value=3),
            dict(op="battle", control="computer", until_event="copper:repair-started"),
            stat(GUN, "disabled", repair_left=GUN, value=3),
        ]
        result = self.passes(steps)
        self.assertEqual(result["combat_round"], 6)  # Second repair cycle after re-entry.

    def test_returning_escorts_keep_positions_and_condition(self):
        hook = self.draft["combat_hooks"][-1]
        hook.update(event="copper:withdraw-test", when="round_end", round=2, every=0, repeat="once")
        self.draft["events"].extend(
            [
                {
                    "id": "copper:withdraw-test",
                    "op": "if",
                    "flag": "copper:withdrew",
                    "value": 0,
                    "then": "copper:withdraw-now",
                    "else": demo.END,
                },
                dict(
                    id="copper:withdraw-now", op="battle_end", result="flee", next=demo.END, failure=demo.END
                ),
            ]
        )
        self.doc.replace_adventure(self.draft)
        first = self.play(
            demo.prefix()
            + [
                dict(op="battle", control="hold"),
                observe(battle_outcome="retreat"),
                stat(NORTH, "withdrawn"),
                stat(SOUTH, "withdrawn"),
                PAGES,
            ]
        )
        self.assertEqual(first["status"], "passed", first["diagnostics"])
        units = first["result"]["state"]["progress"]["units"]
        self.assertNotEqual(units[NORTH]["at"], [12, 14])
        self.assertNotEqual(units[SOUTH]["at"], [10, 34])
        saved = Path(first["report"]).parent / first["result"]["save"]
        second = self.play(
            [*visit("field", "Engage at crossing"), demo.IDLE, stat(NORTH, "active"), stat(SOUTH, "active")],
            saved,
        )
        self.assertEqual(second["status"], "passed", second["diagnostics"])
        returned = second["result"]["state"]["progress"]["units"]
        for id in (NORTH, SOUTH):
            for key in ("at", "armor", "structure"):
                self.assertEqual(returned[id][key], units[id][key])

    def test_broker_sell_menu_excludes_the_loan(self):
        prefix = demo.prefix()
        stop = prefix.index(observe(owns=demo.MECH, value=0))

        def key(action, repeat=1):
            return dict(op="input", action=action, repeat=repeat)

        # The broker's sell page has only Back while the party has one
        # borrowed unit. Accept returns directly to the hub.
        result = self.passes(
            prefix[:stop]
            + [
                PAGES,
                *visit("shop"),
                observe(phase="shop"),
                key("down", 2),
                key("accept"),
                key("accept"),
                demo.checkpoint("broker"),
                key("down"),
                key("accept"),
                account("active", phase="exploration", owned_mechs=1, credits=375),
                observe(owns=demo.MECH, value=0),
            ]
        )
        self.assertEqual(result["progress"]["contracts"][C]["loan_bay"], 1)

    def test_one_convoy_destroyed_the_other_delivers(self):
        # A weak civilian replacement draws the hostile gun onto the south
        # road. North remains on its regular, independent route.
        self.draft["people"].append(
            dict(
                id="copper:runner",
                name="Runner",
                identity="actor:2",
                attributes=[2, 2, 2],
                skills=[0] * 7,
                weapon=0,
                armor=0,
            )
        )
        self.draft["combat_groups"][1]["units"][0].update(
            kind="person",
            definition="copper:runner",
            at=[11, 34],
            waypoints=[[23, 34], [39, 34]],
        )
        content = copy.deepcopy(self.doc.content)
        guard = next(m for m in content["mechs"] if m["id"] == "copper:carrier")
        guard["armor"] = dict.fromkeys(guard["armor"], 80)
        trap = copy.deepcopy(next(m for m in content["mechs"] if m["id"] == "copper:prowler"))
        trap.update(id="copper:ambusher", name="Ambusher", label="Ambusher")
        trap["loadout"] = [dict(weapon="copper:line-beam", location="turret", ammunition=0)]
        content["mechs"].append(trap)
        self.doc.replace_all(content, self.draft, self.doc.art, self.doc.manifest)
        self.draft["combat_groups"].append(
            dict(
                id="copper:ambush",
                name="Ambush",
                encounter="copper:defence",
                affiliation="hostile",
                reserve=0,
                units=[dict(kind="mech", definition="copper:ambusher", at=[15, 34])],
            )
        )
        steps = demo.prefix() + [
            dict(op="battle", control="computer"),
            stat(NORTH, "arrived"),
            stat(SOUTH, "destroyed"),
            observe(variable="copper:trust", value=1),
            observe(flag="copper:manifest", value=1),
            PAGES,
            *visit("office", "Hand in manifest"),
            account("paid", earnings=1800),
        ]
        self.passes(steps)

    def test_abandon_releases_loan_and_does_not_issue_a_second_loan(self):
        prefix = demo.prefix()
        stop = prefix.index(observe(owns=demo.MECH, value=0))
        self.passes(
            prefix[:stop]
            + [
                PAGES,
                *visit("office", "Accept escort job"),
                account("active", credits=375, event="copper:active"),
                PAGES,
                *visit("office", "Abandon contract"),
                account("abandoned", credits=375, owned_mechs=0, earnings=0),
                observe(objective="copper:manifest-job", status="failed"),
                PAGES,
                *visit("office", "Abandon contract"),
                account("abandoned", credits=375, owned_mechs=0),
                PAGES,
                *visit("office", "Accept escort job"),
                account("abandoned", credits=375, event="copper:refused"),
                PAGES,
                *visit("office", "Hand in manifest"),
                account("abandoned", credits=375, event="copper:missing"),
            ]
        )

    def test_reject_invalid_definitions_and_combat_transactions(self):
        original = copy.deepcopy(self.draft)
        cases = [
            ("contracts", 0, dict(license="copper:missing-license")),
            ("contracts", 0, dict(objective="copper:missing-objective")),
            ("contracts", 0, dict(damage_fee=1000000)),
            ("objectives", 0, dict(initial="active")),
            ("combat_groups", 0, dict(repeatable=1)),
            ("combat_hooks", 0, dict(event="copper:settle")),
            ("tactical_units", 2, dict(repair_rounds=0)),
        ]
        for collection, index, patch in cases:
            with self.subTest(collection=collection, patch=patch):
                data = copy.deepcopy(original)
                data[collection][index].update(patch)
                self.doc.replace_adventure(data)
                with self.assertRaises(EditorError):
                    self.doc.validate()


if __name__ == "__main__":
    unittest.main()
