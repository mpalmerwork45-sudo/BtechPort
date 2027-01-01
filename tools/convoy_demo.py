"""Build Copper Line, an original campaign that exercises contracts and convoys."""

import argparse
import copy
import json
from pathlib import Path

from authoring_scenarios import pin_checkpoint, run
from art_editing import DEFAULT_COLORS, new_image
from campaign_limits import upgrade_adventure
from campaign_source import build, convert
from editor_model import ProjectDocument, create_project, encoded
from large_world_demo import ROOT, RUNNER, VALIDATOR
from terrain_trial import draw_art
from world_editing import add_jigsaw, assign_city, create_world

TITLE = "Copper Line"
YARD = "copper:crossing"
CONTRACT = "copper:convoy"
NORTH = "copper:mica"
SOUTH = "copper:sable"
GUN = "copper:gun"
WAVE = "copper:reserve"
MECH = "copper:mallet"
MECHANIC = "copper:ivo"
END = "copper:end"
CAPTURE = dict(op="capture")
PAID_CREDITS = 2050
ABOUT = """# Copper Line

Mile 72 lost its bridge during the spring floods. Mica and Sable must
deliver bridge sections along separate roads. Lark Crossing hires you
to cover the crossing. An old battery can still fire if repairs hold.

Head north to the dispatch shed and request a road license. Accept the
escort contract and take the loaned Mallet. The field radio is to the
east. Fight manually or choose computer control. Read the dispatches
between rounds. Return to the shed with a surviving vehicle's report.
If the convoy failed, visit the tow camp farther east for another way
to recover the manifest. Check Journal in the Space menu for the account.
"""
CREDITS = """# Copper Line credits

Copper Line is an original, AI-assisted campaign fixture by the
BattleTech Construction Kit project. It uses the original code and
independent assets of the Last Beacon example, with new artwork,
characters, dialogue and tactical layouts for this campaign.
The example is distributed under GPL-3.0-only.
"""


def build_roster(doc, art):
    content = copy.deepcopy(doc.content)
    mallet = copy.deepcopy(content["mechs"][0])
    beam = dict(
        content["weapons"][0],
        id="copper:line-beam",
        name="Line beam",
        label="Line Beam",
        damage=14,
        heat=1,
        ranges=dict(short=16, medium=25, long=34),
    )
    sting = dict(
        content["weapons"][1],
        id="copper:cut-beam",
        name="Cutter beam",
        label="Cutter",
        damage=2,
        ranges=dict(short=12, medium=22, long=28),
    )
    mallet.update(id=MECH, name="Mallet line guard", label="Mallet", engine_heat_sinks=12)
    mallet["loadout"] = [
        dict(weapon=beam["id"], location=loc, ammunition=0)
        for loc in ("left_arm", "right_arm", "center_torso")
    ]
    mallet["structure"] = dict.fromkeys(mallet["structure"], 12)
    mallet["armor"] = dict.fromkeys(mallet["armor"], 16)
    for rear in ("left_rear", "center_rear", "right_rear"):
        mallet["armor"][rear] = 6

    def vehicle(key, name, mass, armor, frame, weapon, speed=4):
        parts = ("front", "left", "right", "rear", "turret")
        return dict(
            id="copper:" + key,
            name=name,
            label=name.split()[0],
            kind="vehicle",
            mass_tons=mass,
            price=500,
            presentation="beacon:biped",
            movement=dict(type="tracked", walk=speed, jump=0),
            engine_heat_sinks=0,
            armor=dict.fromkeys(parts, armor),
            structure=dict.fromkeys(parts, frame),
            loadout=[dict(weapon=weapon, location="turret", ammunition=0)],
        )

    carrier = vehicle("carrier", "Span carrier", 22, 12, 6, sting["id"], 6)
    prowler = vehicle("prowler", "Prowler scout", 10, 1, 1, sting["id"])
    battery = vehicle("battery", "Spur battery", 40, 18, 6, beam["id"], 1)
    # Original vehicle silhouettes with a broadside in either direction.
    bodies = (
        (
            carrier,
            [
                "........................",
                "........................",
                "....8888888888888888....",
                "...8cccccccccccccccc8...",
                "..8c8888888888888888c8..",
                "..8c8ee8ee8ee8ee8e8c8..",
                "..8c8888888888888888c8..",
                "...8cccccccccccccccc8...",
                "....0000000000000000....",
                ".....88888888888888.....",
                "........................",
                "........................",
            ],
        ),
        (
            prowler,
            [
                "........................",
                "........................",
                "...........c............",
                "........88888...........",
                "......884444488........",
                ".....84ccccccc488.......",
                "....84cccccc444488......",
                "...8888888888888888.....",
                "....00000000000000......",
                ".....888888888888.......",
                "........................",
                "........................",
            ],
        ),
        (
            battery,
            [
                "........................",
                "........88888...........",
                "........8ee88888888.....",
                ".......888eeeeeee888....",
                ".....88866888888888.....",
                "....8666666666666668....",
                "....8686688888666868....",
                "...88888888888888888....",
                "....000000000000000.....",
                ".....8888888888888......",
                "........................",
                "........................",
            ],
        ),
    )
    for item, drawing in bodies:
        image = new_image("copper", art["images"], item["name"], "sprite", 24, len(drawing), 2)
        rgba = [
            "".join(DEFAULT_COLORS[int(c, 16)] + "ff" if c != "." else "00000000" for c in row.ljust(24, "."))
            for row in drawing
        ]
        mirrored = ["".join(reversed([row[i : i + 8] for i in range(0, len(row), 8)])) for row in rgba]
        image["frames"] = [rgba] * 20 + [mirrored] * 12
        art["images"].append(image)
        presentation = item["id"] + "-sprite"
        content["presentations"].append(dict(id=presentation, source="package:art", image=image["id"]))
        item["presentation"] = presentation
    content["weapons"] = [beam, sting]
    content["mechs"] = [mallet, carrier, prowler, battery]
    return content


def make_game(output):
    doc = create_project(ROOT / "examples/beacon-demo", output / "draft", "copper-line", TITLE, VALIDATOR)
    a, art = copy.deepcopy(doc.adventure), copy.deepcopy(doc.art)
    content = build_roster(doc, art)
    upgrade_adventure(a, VALIDATOR, 4)
    grass, road, wall = ("beacon:" + k for k in ("grass", "road", "wall"))
    # A green utility wagon covers one tile, with deliberate clear space
    # between its track and the two independently routed carriers.
    wagon = draw_art(
        art,
        "Maintenance wagon",
        [
            "3333333333333333",
            "3333333333333333",
            "3000000000000033",
            "3088888888888033",
            "3086666666668033",
            "3086666666668033",
            "30e6f6f6f6668033",
            "30e6f6f6f6668033",
            "30e6666666668033",
            "3088888888888033",
            "3000000000000033",
            "3300333330033333",
            "3333333333333333",
            "3333333333333333",
            "3333333333333333",
            "3333333333333333",
        ],
    )[0][0]
    a["tiles"].append(
        dict(id="copper:wagon", graphic=wagon, terrain="wall", sheet="package:art", mini_color=14)
    )
    icon = draw_art(
        art,
        "Radio post",
        [
            "...e....",
            "..eee...",
            "...e....",
            "...e....",
            "..7e7...",
            "..7e7...",
            "..777...",
            "...7....",
        ],
        8,
    )[0][0]
    rows = [[grass] * 44 for _ in range(32)]
    for y in (7, 11, 17, 22, 24):
        rows[y] = [road] * 44
    rows[22][17:21] = [wall] * 4
    for x, y, width in ((5, 18, 5), (19, 20, 4), (33, 19, 6)):
        for j in range(y, y + 2):
            rows[j][x : x + width] = [wall] * width
    rows[24][9:13] = [road] * 4
    doors = [
        dict(id="copper:office", name="Dispatch shed", at=[14, 44], event="copper:desk", icon=icon),
        dict(id="copper:field", name="Field radio", at=[30, 46], event="copper:check-launch", icon=icon),
        dict(id="copper:tow-camp", name="Tow camp", at=[72, 42], event="copper:check-rescue", icon=icon),
        dict(id="copper:shop", name="Service yard", at=[43, 46], event="copper:yard-shop", icon=icon),
    ]
    a["maps"] = [dict(id=YARD, name="Lark Crossing", origin=[8, 8], rows=rows, overlays=[], entrances=doors)]
    a["jigsaws"] = []
    add_jigsaw(a, "copper", [[grass] * 8 for _ in range(8)], "Floodplain")
    planet = create_world(a, "copper", 8, 8, "Fen")
    assign_city(a, YARD, at=[8, 8], world_id=planet)
    a["start"] = dict(
        map=YARD, at=[14, 48], event=END, credits=500, party=[dict(person="copper:pilot", mech="none")]
    )
    a["people"] = [
        dict(
            id="copper:pilot",
            name="Neri",
            identity="actor:0",
            attributes=[9, 10, 8],
            skills=[2, 2, 2, 4, 4, 0, 0],
            weapon=0,
            armor=0,
        ),
        dict(
            id=MECHANIC,
            name="Ivo",
            identity="actor:1",
            attributes=[7, 9, 10],
            skills=[1, 2, 1, 1, 1, 3, 1],
            weapon=0,
            armor=0,
        ),
    ]
    a["flags"] = ["copper:licensed", "copper:manifest", "copper:withdrew"]
    a["variables"] = [dict(id="copper:trust", name="Crossing trust", type="counter", initial=0, maximum=10)]
    a["objectives"] = [
        dict(
            id="copper:manifest-job",
            title="Escort the span carriers",
            text="Bring the freight manifest to Lark Crossing. The tow crew may have a copy.",
            initial="inactive",
        )
    ]
    a["contracts"] = [
        dict(
            id=CONTRACT,
            name="Crossing escort",
            objective="copper:manifest-job",
            fee=125,
            pay=1800,
            deduction=85,
            license="copper:licensed",
            evidence="copper:manifest",
            mech=MECH,
            damage_fee=2400,
        )
    ]
    a["shops"] = [dict(id="copper:supply", stock=["copper:carrier"])]
    a["world_actors"] = [
        dict(
            id="copper:work-train",
            name="Maintenance wagon",
            kind="train",
            world=planet,
            tile="copper:wagon",
            period=1,
            stops=[[26, 18], [26, 19], [26, 20], [26, 19]],
        )
    ]
    a["terrain_changes"] = [
        dict(id="copper:siding-gate", name="Siding access", map=YARD, rect=[13, 11, 1, 1], tile=wall),
    ]
    a["tactical_units"] = [
        dict(id=NORTH, name="Mica", initial="ready"),
        dict(id=SOUTH, name="Sable", initial="ready"),
        dict(id=GUN, name="Spur battery", initial="disabled", repair_rounds=3),
    ]
    a["encounters"] = [
        dict(id="copper:defence", map=YARD, party_at=[20, 24], completion="scripted", enemies=[])
    ]

    def group(id, name, side, units, **kw):
        return dict(
            id=id,
            name=name,
            encounter="copper:defence",
            affiliation=side,
            reserve=int(id == WAVE),
            units=units,
            **kw,
        )

    def unit(key, at, **kw):
        return dict(kind="mech", definition="copper:" + key, at=at, **kw)

    a["combat_groups"] = [
        group(
            NORTH + "-route",
            "North road",
            "neutral",
            [unit("carrier", [12, 14], unit=NORTH, movement="run", waypoints=[[18, 14], [32, 14]])],
        ),
        group(
            SOUTH + "-route",
            "South road",
            "neutral",
            [unit("carrier", [10, 34], unit=SOUTH, movement="walk", waypoints=[[23, 34], [39, 34]])],
        ),
        group("copper:spur", "Spur battery", "friendly", [unit("battery", [36, 24], unit=GUN)]),
        group(
            WAVE,
            "Prowler scouts",
            "hostile",
            [unit("prowler", [28, 22]), unit("prowler", [32, 25])],
            stock=14,
            repeatable=1,
        ),
    ]

    def hook(key, kind, event, **kw):
        return dict(
            id="copper:" + key,
            encounter="copper:defence",
            when=kind,
            event="copper:" + event,
            repeat=kw.pop("repeat", "once"),
            **kw,
        )

    a["combat_hooks"] = [
        hook("start-waves", "start", "first-wave"),
        hook("round-waves", "round_start", "wave-check", round=2, every=1, repeat="always"),
        hook("trip", "round_start", "trip-breaker", round=6, every=0),
        hook("north-arrival", "arrival", "north-report", group=NORTH + "-route"),
        hook("south-arrival", "arrival", "south-report", group=SOUTH + "-route"),
        hook("finish-check", "round_end", "battle-check", round=1, every=1, repeat="always"),
    ]
    a["events"] = event_graph()
    manifest = dict(doc.manifest)
    # Keep Lua in the example to show how a scene can use the same read-only
    # receipt and account queries as the event graph.
    manifest["scripts"] = [dict(id="copper:accounts", file="contract.lua")]
    manifest["graphics"] = "graphics.json"
    manifest["gameplay"] = dict(
        format="btp-gameplay-v1", combat_default="enhanced", movement_steps=1, combat_speed=1, outtakes=0
    )
    metadata = dict(doc.metadata)
    metadata["contract.lua"] = b"""
local state, damage = game.contract('copper:convoy')
local debt = game.account()
if debt > 0 then return game.command('copper:debt-due') end
if state == 'paid' then return game.command('copper:closed') end
return game.command('copper:no-debt')
"""
    metadata["EDITOR.json"] = encoded(
        dict(
            event_descriptions={
                "copper:wave-check": "Release the next wave once both previous scouts are down.",
                "copper:any-arrival": "A surviving carrier delivers usable evidence for hand-in.",
                "copper:settle": "Verify evidence, return the loan, deduct charges and post a receipt once.",
                "copper:trip-breaker": "A feed fault disables the repaired battery. Start a new repair.",
            }
        )
    )
    doc.replace_all(content, a, art, manifest, metadata)
    doc.save()
    (doc.root / "README.md").write_text(ABOUT)
    (doc.root / "CREDITS.md").write_text(CREDITS)
    source = convert(doc, output / "source")
    build(source, output / "game")
    return ProjectDocument(output / "game", VALIDATOR)


def event_graph():
    def event(key, kind, **kw):
        return dict(id="copper:" + key, op=kind, **kw)

    def say(key, text, next=END):
        return event(key, "say", text=text, next=next)

    def choice(key, text, options):
        return event(
            key,
            "choice",
            text=text,
            cancel=END,
            options=[dict(label=label, next="copper:" + target) for label, target in options],
        )

    def change(key, kind, next=END, failure="copper:refused", **kw):
        return event(key, kind, next=next, failure=failure, **kw)

    def test(kind, id, value, compare="eq"):
        return dict(kind=kind, id=id, compare=compare, value=value)

    def check(key, yes, no, *conditions, match="all"):
        return event(
            key, "check", **{"match": match, "conditions": list(conditions), "then": yes, "else": no}
        )

    events = [
        event("end", "end"),
        choice(
            "desk",
            "Lark Crossing dispatch. We need a pilot for the span carriers. The loan returns at hand-in.",
            [
                ("Get road license", "license"),
                ("Accept escort job", "accept"),
                ("Hand in manifest", "settle"),
                ("Abandon contract", "abandon"),
                ("Crew and accounts", "other"),
            ],
        ),
        choice(
            "other",
            "Ivo knows the old tow road. His callout is 75 C-bills. The clerk can clear a debt here.",
            [
                ("Hire Ivo", "hire"),
                ("Clear account", "pay"),
                ("Review account", "review"),
            ],
        ),
        event("license", "flag", flag="copper:licensed", value=1, next="copper:license-done"),
        say("license-done", "Your license covers the two service roads and the floodplain crossing."),
        change(
            "accept",
            "contract",
            next="copper:accepted",
            unchanged="copper:active",
            contract=CONTRACT,
            action="accept",
        ),
        say(
            "accepted",
            "The Mallet is yours for the job. A 125 C-bill entry fee is paid. Take the field radio east of here.",
        ),
        say("active", "The Mallet is already signed out to you."),
        change(
            "settle",
            "contract",
            next="copper:settled",
            unchanged="copper:closed",
            failure="copper:missing",
            contract=CONTRACT,
            action="settle",
        ),
        say(
            "settled",
            "Manifest verified. The Mallet is returned and the payment posted. Your journal has the account.",
        ),
        say("closed", "This contract is already paid. The receipt is in your journal."),
        say("missing", "I need the freight manifest and a completed report before I can pay."),
        change(
            "abandon",
            "contract",
            next="copper:abandoned",
            unchanged="copper:abandoned",
            contract=CONTRACT,
            action="abandon",
        ),
        say("abandoned", "Contract withdrawn. We took back the loan and posted the final damage charge."),
        change("hire", "recruit", next="copper:hired", person=MECHANIC, cost=75),
        say("hired", "Ivo has the tow road marked. He'll join you and open the backup route if needed."),
        change("pay", "pay_debt", next="copper:paid-debt", unchanged="copper:no-debt", amount=999999),
        say("paid-debt", "The clerk clears your debt and files the receipt."),
        say("no-debt", "There is no open debt on this account."),
        event(
            "review",
            "lua",
            script="copper:accounts",
            routes=["copper:debt-due", "copper:closed", "copper:no-debt"],
            failure="copper:refused",
        ),
        say("debt-due", "There is a balance due. Check your journal before clearing the account."),
        say(
            "refused",
            "Dispatch can't complete that order. Check your license, available crew, funds and job status.",
        ),
        event("yard-shop", "shop", shop="copper:supply", next=END),
        check("check-launch", "copper:radio", "copper:refused", test("contract", CONTRACT, "active")),
        choice(
            "radio",
            "Field radio. The two carriers use separate roads. Keep the prowlers off them. The battery crew needs three rounds.",
            [
                ("Engage at crossing", "fight"),
                ("Inspect tow road", "tow-directions"),
            ],
        ),
        say(
            "tow-directions",
            "The tow camp is east along the service road. Ivo can recover the manifest there if the crossing fails.",
        ),
        event(
            "fight",
            "battle",
            failure="copper:refused",
            encounter="copper:defence",
            win="copper:report-north",
            loss="copper:report-north",
            flee="copper:retreat",
        ),
        event("retreat", "flag", flag="copper:withdrew", value=1, next="copper:report-north"),
        change(
            "first-wave",
            "reinforce",
            next="copper:start-repair",
            failure="copper:start-repair",
            group=WAVE,
            radius=0,
        ),
        change(
            "start-repair",
            "tactical_unit",
            next="copper:repair-started",
            failure=END,
            unchanged=END,
            unit=GUN,
            action="repair",
        ),
        say("repair-started", "Spur battery reports a jammed feed. The crew is fitting the spare now."),
        check("wave-check", "copper:wave", END, test("group_alive", WAVE, 0), test("stock", WAVE, 2, "ge")),
        change(
            "wave",
            "reinforce",
            next="copper:wave-arrival",
            failure="copper:blocked-wave",
            group=WAVE,
            radius=0,
        ),
        say("wave-arrival", "Two more scouts approach from the rail spur."),
        say("blocked-wave", "The rail spur is obstructed. The relief wave will wait."),
        change(
            "trip-breaker",
            "tactical_unit",
            next="copper:start-repair",
            failure=END,
            unchanged="copper:start-repair",
            unit=GUN,
            action="disable",
        ),
        say("north-report", "Mica reached the north bridge site. Keep Sable covered on the other road."),
        say("south-report", "Sable reached the south bridge site. The tow crew has a clear road."),
        check(
            "battle-check",
            "copper:win",
            "copper:time-limit",
            test("stock", WAVE, 0),
            test("group_alive", WAVE, 0),
        ),
        event(
            "time-limit",
            "check",
            match="all",
            conditions=[dict(kind="combat_round", compare="ge", value=26)],
            then="copper:win",
            **{"else": END},
        ),
        change("win", "battle_end", failure=END, result="win"),
        check(
            "report-north", "copper:credit-north", "copper:report-south", test("unit_state", NORTH, "arrived")
        ),
        change(
            "credit-north",
            "variable",
            next="copper:report-south",
            variable="copper:trust",
            action="add",
            value=1,
            once=1,
        ),
        check(
            "report-south", "copper:credit-south", "copper:any-arrival", test("unit_state", SOUTH, "arrived")
        ),
        change(
            "credit-south",
            "variable",
            next="copper:any-arrival",
            variable="copper:trust",
            action="add",
            value=2,
            once=1,
        ),
        check(
            "any-arrival",
            "copper:evidence",
            "copper:no-report",
            test("unit_state", NORTH, "arrived"),
            test("unit_state", SOUTH, "arrived"),
            match="any",
        ),
        say(
            "no-report",
            "None of the freight reached its site. Ask Ivo about the tow camp, or return to the field radio.",
        ),
        check(
            "check-rescue",
            "copper:rescue",
            "copper:tow-denied",
            test("contract", CONTRACT, "active"),
            test("recruited", MECHANIC, 1),
            test("flag", "copper:withdrew", 1),
        ),
        say(
            "tow-denied",
            "The tow crew will search for the duplicate after a withdrawal, with Ivo to guide them.",
        ),
        choice(
            "rescue",
            "Ivo can walk the dry culvert and recover the duplicate manifest for dispatch.",
            [("Search the culvert", "evidence")],
        ),
        event("evidence", "flag", flag="copper:manifest", value=1, next="copper:objective"),
        change(
            "objective",
            "objective",
            next="copper:report-ready",
            objective="copper:manifest-job",
            state="complete",
        ),
        say("report-ready", "You have a signed freight manifest. Return to dispatch for settlement."),
    ]
    return events


def visit(door, label=None):
    steps = [dict(op="walk", entrance="copper:" + door), dict(op="enter")]
    if label:
        steps.append(dict(op="choose", label=label))
    return steps


def observe(**fields):
    return dict(op="assert", **fields)


def state(unit, status, **kw):
    return observe(tactical_unit=unit, unit_state=status, **kw)


def account(status, **kw):
    return observe(contract=CONTRACT, contract_status=status, **kw)


def checkpoint(name):
    return dict(op="checkpoint", name=name)


PAGES = dict(op="pages")
IDLE = dict(op="input", action="idle")
ACCEPT = dict(op="input", action="accept")


def show_account():
    return [
        dict(op="input", action="menu"),
        dict(op="input", action="up", repeat=2),
        ACCEPT,
        dict(op="input", action="up"),
        CAPTURE,
        ACCEPT,
    ]


def prefix():
    return [
        *visit("office", "Accept escort job"),
        account("offered", credits=500, event="copper:refused"),
        PAGES,
        *visit("office", "Get road license"),
        PAGES,
        *visit("office", "Accept escort job"),
        account("active", credits=375, deductions=125, owned_mechs=1),
        observe(owns=MECH, value=0),
        PAGES,
        *visit("office", "Hand in manifest"),
        account("active", credits=375, event="copper:missing"),
        PAGES,
        *visit("field", "Engage at crossing"),
        IDLE,
        state(GUN, "disabled", repair_left=GUN, value=3),
    ]


def crossing():
    return prefix() + [
        observe(stock=WAVE, value=12),
        checkpoint("repair"),
        CAPTURE,
        dict(op="battle", control="computer", until_event="copper:wave-arrival"),
        observe(stock=WAVE, value=10),
        state(GUN, "disabled", repair_left=GUN, value=1),
        checkpoint("next-wave"),
        ACCEPT,
        CAPTURE,
        dict(op="battle", control="computer", until_event="copper:north-report"),
        state(NORTH, "arrived"),
        state(SOUTH, "active"),
        checkpoint("north-arrival"),
        ACCEPT,
        CAPTURE,
        dict(op="battle", control="computer", until_event="copper:repair-started"),
        state(GUN, "disabled", repair_left=GUN, value=3),
        checkpoint("repair-again"),
        dict(op="battle", control="computer", until_event="copper:south-report"),
        state(SOUTH, "arrived"),
        ACCEPT,
        CAPTURE,
        dict(op="battle", control="computer"),
        account("active", battle_outcome="win"),
        observe(stock=WAVE, value=0),
        observe(group=WAVE, measure="destroyed", value=2),
        observe(variable="copper:trust", value=3),
        observe(loan_charge=CONTRACT, value=40),
        PAGES,
        checkpoint("before-payment"),
        *visit("office", "Hand in manifest"),
        account("paid", credits=PAID_CREDITS, deductions=250, earnings=1800, owned_mechs=0),
        checkpoint("after-payment"),
        PAGES,
        *visit("office", "Hand in manifest"),
        account("paid", credits=PAID_CREDITS, event="copper:closed", earnings=1800, owned_mechs=0),
        PAGES,
        *show_account(),
    ]


def rescue():
    return prefix() + [
        PAGES,
        dict(op="battle", control="retreat"),
        state(NORTH, "withdrawn"),
        state(SOUTH, "withdrawn"),
        state(GUN, "disabled", repair_left=GUN, value=3),
        observe(stock=WAVE, value=12),
        PAGES,
        checkpoint("withdrew"),
        *visit("office", "Crew and accounts"),
        dict(op="choose", label="Hire Ivo"),
        observe(recruited=MECHANIC, value=1, credits=300),
        PAGES,
        *visit("tow-camp", "Search the culvert"),
        observe(flag="copper:manifest", value=1),
        PAGES,
        *visit("office", "Hand in manifest"),
        account("paid", credits=2015, deductions=210, debt=0),
        PAGES,
    ]


def verify(doc, out, windows=False):
    from PIL import Image

    report = {}
    for name, recipe in (("crossing", crossing), ("rescue", rescue)):
        folder = out / name
        scenario = dict(format="btp-author-scenario-v1", steps=recipe())

        def play(request, dest):
            result = run(doc, request, dest, RUNNER)
            if result["status"] != "passed":
                raise RuntimeError(f"{dest}: {result['diagnostics']}")
            return result["result"]

        final = play(scenario, folder)
        ref_save = (folder / final["save"]).read_bytes()
        report[name] = dict(steps=final["steps"], ticks=final["ticks"], resumed=[])
        for step, action in enumerate(scenario["steps"], 1):
            if action["op"] == "capture":
                frame = folder / f"step-{step:03}.ppm"
                with Image.open(frame) as image:
                    image.save(frame.with_suffix(".png"))
            if action["op"] != "checkpoint" or step == len(scenario["steps"]):
                continue
            tag = action["name"]
            replay = folder / ("resume-" + tag)
            suffix = dict(
                format=scenario["format"],
                steps=scenario["steps"][step:],
                checkpoint=pin_checkpoint(folder / f"checkpoint-{tag}.btp"),
            )
            resumed = play(suffix, replay)
            if (replay / resumed["save"]).read_bytes() != ref_save:
                raise RuntimeError("Save diverged after " + tag)
            report[name]["resumed"].append(tag)
        if windows:
            from world_route_demo import windows_check

            report[name]["windows"] = windows_check(
                doc, scenario, folder / "windows", dict(report=folder / "report.json")
            )
            for frame in folder.glob("*.ppm"):
                if frame.read_bytes() != (folder / "windows" / frame.name).read_bytes():
                    raise RuntimeError("Windows frame differs at " + frame.name)
    (out / "results.json").write_bytes(encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--windows", action="store_true")
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True)
    print(json.dumps(verify(make_game(out), out, args.windows), indent=2))


if __name__ == "__main__":
    main()
