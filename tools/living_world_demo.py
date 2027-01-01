"""Build and exercise The Last Freight, a private two-planet v4 test campaign."""

import argparse
import copy
from pathlib import Path

from app_runtime import prepare_original
from authoring_scenarios import pin_checkpoint, run
from campaign_limits import upgrade_adventure
from campaign_source import build, convert
from chi_fidelity import create_folder
from editor_model import ProjectDocument, encoded
from large_world_demo import ROOT, VALIDATOR, RUNNER, ORIGIN, template, tile_id
from terrain_trial import draw_art
from world_editing import assign_city, create_world, get_world

YARD = "lab:yard"
DEPOT = "freight:depot"
HOME = "freight:world"
AWAY = "freight:world-1"

# Original indexed drawings on a grass or rail bed. The CHI ground sheets
# stay in the local installation and are resolved by the normal player.
ART = {
    "train": """
2228082222808222
2228082222808222
2000000000000002
20877fffffff7802
2087000000007802
20870bbb33307802
2087000000007802
2088444444444802
20888cc44cc44802
2088ee4444ee4802
2088000000008802
2008078787870802
2200000000000022
2228082002808222
2228082222808222
2228082222808222""",
    "post": """
2222222222222222
222222222222c022
22002222222c0222
220f022222e02222
220ff0222e022222
220ff702e0222222
2207ff7e02222222
222077ff77002222
2222077778022222
2222208800222222
2222207802222222
2222070780222222
2220777788022222
2208888888800222
2220000000000222
2222222222222222""",
    "truck": """
2222222222222222
2222222222222222
2222222222222222
2200000000000222
2077777770ee0222
2078888880e66022
2078888880bb3602
2078888880000002
2088888880666e02
2000000000000002
2208780220878022
2220002222000222
2222222222222222
2222222222222222
2222222222222222
2222222222222222""",
    "clerk": """
2222222222222222
2222220000222222
222220ffff022222
2222077777702222
2222206606022222
2222206666022222
2222000770002222
2220777ff7770222
2220707777070222
2220607777060222
2222020000202222
2222208808022222
2222208008022222
2222000200002222
2222222222222222
2222222222222222""",
}


def make_game(output, chi=True):
    doc = template(output / "draft", chi=chi, package_id="last-freight", title="The Last Freight")
    a, art = copy.deepcopy(doc.adventure), copy.deepcopy(doc.art)
    upgrade_adventure(a, VALIDATOR, 4)
    a["start"].update(at=[12, 28], party=a["start"]["party"][:1])
    grass, road, wall = (tile_id(key, chi) for key in ("grass", "road", "wall"))
    if chi:
        wall = "freight:fence"
        a["tiles"].append(dict(id=wall, graphic=87, terrain="wall", sheet="chi:land", mini_color=4))
    for name, rows in ART.items():
        image = draw_art(art, name, rows.strip().splitlines())[0][0]
        a["tiles"].append(
            dict(id="freight:" + name, graphic=image, terrain="wall", sheet="package:art", mini_color=14)
        )
    sign = draw_art(
        art,
        "Signal",
        ["00000000", "0eeeeee0", "0e0000e0", "0e00e0e0", "0eeeeee0", "00000000", "...08...", "...08..."],
        8,
    )[0][0]
    rail = draw_art(
        art, "Sleepers", ["2228082222808222", "2228072222708222", "2808078888708082", "2008080000808002"] * 4
    )[0][0]
    a["tiles"].append(
        dict(id="freight:rail", graphic=rail, terrain="clear", sheet="package:art", mini_color=6)
    )
    if chi:
        for index in (179, 180, 181, 182, 183, 184, 121, 237, 238, 240, 239, 244):
            a["tiles"].append(
                dict(
                    id=f"freight:roof-{index}", graphic=index, terrain="wall", sheet="chi:land", mini_color=3
                )
            )
    home = create_world(a, "freight", 128, 128, "Aster")
    away = create_world(a, "freight", 128, 128, "Boreal")
    assert (home, away) == (HOME, AWAY)

    def door(key, name, at, event):
        return dict(id="freight:" + key, name=name, at=at, event="freight:" + event, icon=sign)

    def town(key, name, doors):
        rows = [[grass] * 24 for _ in range(24)]
        rows[13] = [road] * 24
        for y in range(4, 20):
            rows[y][10] = wall
        # Two distinct shed profiles frame the signal boxes. Keep the rail
        # clear through the tactical firing lane and both door approaches.
        if key == YARD:
            for y in range(1, 10):
                rows[y][15] = "freight:rail"

        def shed(left, top, width, red):
            center, tr, right, br, bottom, bl = (
                (121, 237, 238, 240, 239, 244) if red else (182, 179, 180, 181, 183, 184)
            )
            for dy, line in enumerate(
                (
                    [center] * (width - 1) + [tr],
                    [center] * (width - 1) + [right],
                    [bl] + [bottom] * (width - 2) + [br],
                )
            ):
                rows[top + dy][left : left + width] = [f"freight:roof-{v}" if chi else wall for v in line]

        shed(4 if key == YARD else 6, 9, 4, key == DEPOT)
        if key == YARD:
            shed(13, 9, 4, False)
            shed(18, 10, 5, True)
        return dict(id=key, name=name, origin=ORIGIN, rows=rows, overlays=[], entrances=doors)

    yard = town(
        YARD,
        "Mile End",
        [
            door("west", "West signal box", [12, 24], "orders"),
            door("east", "East signal box", [30, 24], "orders"),
            door("port", "Freight terminal", [36, 26], "outbound"),
        ],
    )
    depot = town(DEPOT, "North Quay", [door("quay", "Return to Aster", [12, 24], "homeward")])
    a["maps"] = [yard, depot]
    for world, scene in ((home, YARD), (away, DEPOT)):
        assign_city(a, scene, world_id=world)
        w = get_world(a, world)
        w["patches"].append(dict(at=[ORIGIN[0] - 8, ORIGIN[1] + 13], rows=[[road] * 40]))

    def event(key, op, **fields):
        return dict(id="freight:" + key, op=op, **fields)

    end = "lab:end"

    def say(key, text):
        return event(key, "say", text=text, next=end)

    def effect(key, op, target=end, **fields):
        return event(key, op, next=target, failure="freight:busy", **fields)

    def check(key, kind, id, value, yes, no):
        return event(
            key,
            "check",
            match="all",
            conditions=[dict(kind=kind, id=id, value=value, compare="eq")],
            then=yes,
            **{"else": no},
        )

    reserve = "freight:reinforcements"
    a["events"] = [
        dict(id=end, op="end"),
        event(
            "orders",
            "choice",
            text="Mile End freight control. The east terminal serves Boreal. A scout is watching the line. Orders?",
            options=[
                dict(label=label, next="freight:" + key)
                for key, label in [
                    ("wall", "Toggle breach"),
                    ("road", "Switch west road"),
                    ("silence", "Silence the post"),
                    ("battle", "Intercept the lift"),
                    ("rest", "Wait eight hours"),
                ]
            ],
            cancel=end,
        ),
        check("wall", "changed", "freight:gap", 0, "freight:breach", "freight:seal"),
        effect("seal", "terrain", change="freight:gap", value=0),
        effect("breach", "terrain", change="freight:gap", value=1),
        check("road", "changed", "freight:cutting", 0, "freight:cut", "freight:restore"),
        effect("cut", "terrain", change="freight:cutting", value=1),
        effect("restore", "terrain", change="freight:cutting", value=0),
        effect("silence", "actor", actor="freight:lookout", value=0),
        effect("rest", "wait", minutes=480),
        effect("outbound", "travel", link="freight:to-quay"),
        effect("homeward", "travel", link="freight:to-yard"),
        say("busy", "The site is occupied or the order cannot be completed."),
        say("dispatch", "Freight dispatch. Our last relief crew left for Aster."),
        say("receipt", "North Quay confirms that the relief train has departed."),
        say("clerk", "The terminal takes you back to Aster. Keep your ticket."),
        say("sighted", "A searchlight on the west tower picks out your machine."),
        check("watch", "enabled", "freight:lookout", 1, "freight:sighted", end),
        check("battle", "stock", reserve, 0, "freight:empty", "freight:fight"),
        say("empty", "The lift rises from the cutting. Its deck is empty."),
        event(
            "fight", "battle", encounter="freight:lane", win=end, loss=end, flee=end, failure="freight:busy"
        ),
        effect("reinforce", "reinforce", group=reserve, radius=0),
        effect("clear", "battle_end", result="win"),
    ]
    x, y = ORIGIN
    a["terrain_changes"] = [
        dict(id="freight:gap", name="East breach", map=YARD, rect=[10, 12, 1, 3], tile=road),
        dict(id="freight:cutting", name="West cutting", world=home, rect=[x + 4, y + 12, 1, 3], tile=wall),
    ]

    def region(key, name, kind, rect, **kwargs):
        return dict(id="freight:" + key, name=name, kind=kind, rect=rect, repeat="always", **kwargs)

    a["regions"] = [
        region(
            "west-road",
            "West Road",
            "road",
            [x - 8, y + 12, 13, 3],
            world=home,
            change="freight:cutting",
            active=0,
        ),
        region("siding", "Signal district", "district", [5, 11, 5, 5], map=YARD),
        region(
            "watch-zone",
            "Observation lane",
            "encounter",
            [11, 12, 2, 3],
            map=YARD,
            change="freight:gap",
            active=1,
            enter="freight:watch",
        ),
        region("town", "Mile End", "settlement", [0, 0, 24, 24], map=YARD),
        region("plain", "Salt plain", "terrain", [x - 32, y - 32, 24, 48], world=home),
    ]

    def actor(key, name, kind, world, tile, period, stops, **kw):
        return dict(
            id="freight:" + key,
            name=name,
            kind=kind,
            world=world,
            tile="freight:" + tile,
            period=period,
            stops=[[x + i, y + j] for i, j in stops],
            **kw,
        )

    a["world_actors"] = [
        actor("freighter", "Night freight", "train", home, "train", 1, [(15, 6), (15, 7), (15, 8), (15, 7)]),
        actor("lookout", "Observation post", "post", home, "post", 1, [(8, 10)], event="freight:silence"),
        actor("driver", "Relief truck", "vehicle", away, "truck", 7, [(8, 14), (9, 14), (9, 15)]),
        actor("porter", "Quay clerk", "npc", away, "clerk", 15, [(4, 11), (5, 11)], event="freight:clerk"),
    ]
    a["world_events"] = [
        dict(id="freight:second", minute=601, event="freight:receipt"),
        dict(id="freight:first", minute=600, event="freight:dispatch"),
    ]
    a["travel_links"] = [
        {"id": "freight:" + key, "name": name, "from": source, "map": target, "at": at, "minutes": 720}
        for key, name, source, target, at in [
            ("to-quay", "Northbound", home, DEPOT, [12, 28]),
            ("to-yard", "Southbound", away, YARD, [30, 28]),
        ]
    ]
    a["encounters"] = [
        dict(
            id="freight:lane",
            map=YARD,
            party_at=[24, 16],
            completion="scripted",
            enemies=[dict(kind="mech", definition="workshop:rook", at=[38, 14])],
        )
    ]
    a["combat_groups"] = [
        dict(
            id=reserve,
            name="Last lift",
            encounter="freight:lane",
            affiliation="hostile",
            reserve=1,
            stock=1,
            units=[dict(kind="mech", definition="workshop:rook", at=[40, 6])],
        )
    ]
    a["combat_hooks"] = [
        dict(
            id="freight:call",
            encounter="freight:lane",
            when="start",
            event="freight:reinforce",
            repeat="once",
        ),
        dict(
            id="freight:depart",
            encounter="freight:lane",
            when="round_end",
            event="freight:clear",
            repeat="once",
            round=2,
            every=0,
        ),
    ]
    doc.replace_art(art, a, doc.metadata)
    doc.save()
    (doc.root / "README.md").write_text(
        "# The Last Freight\n\nHead north to the west signal box. Breach the wall, disable the observation post and intercept the last lift. Cross the railway and head east to the terminal. The return terminal on Boreal is directly north of your landing point.\n"
    )
    source = convert(doc, output / "source")
    build(source, output / "game")
    return ProjectDocument(output / "game", VALIDATOR)


def route(chi=True):
    steps = []

    def add(op, **kw):
        steps.append(dict(op=op, **kw))

    def key(action, repeat=1):
        add("input", action=action, repeat=repeat)

    def order(label, side="west"):
        add("walk", entrance="freight:" + side)
        add("enter")
        add("choose", label=label)

    def pos(x, y, **kw):
        add("assert", world_at=[2 * ORIGIN[0] + x, 2 * ORIGIN[1] + y], formation="compact", **kw)

    def los(x, tx, y, clear):
        add("assert", los={"map": YARD, "from": [x, y], "to": [tx, y], "clear": clear})

    def state(kind, id, value):
        add("assert", **{kind: "freight:" + id}, value=value)

    def save(name):
        add("checkpoint", name=name)

    def overhead():
        key("menu")
        key("up")
        key("accept")
        add("capture")
        key("accept")

    def walk(x, y):
        add("walk", map=YARD, at=[x, y])

    pos(12, 28, minutes=0)
    state("region", "town", 1)
    los(14, 26, 26, 0)
    add("capture")
    overhead()
    add("assert", minutes=0)
    key("right", 10)
    pos(17, 28, minutes=5)
    add("walk", world=HOME, at=[2 * ORIGIN[0] - 4, 2 * ORIGIN[1] + 28])
    state("region", "town", 0)
    state("region", "west-road", 1)
    save("outside")
    walk(12, 28)
    state("region", "town", 1)
    save("inside")
    order("Switch west road")
    state("changed", "cutting", 1)
    los(2, 14, 26, 0)
    walk(12, 28)
    key("left", 6)
    pos(10, 28)
    state("region", "west-road", 0)
    order("Toggle breach")
    state("changed", "gap", 1)
    los(14, 26, 26, 1)
    los(26, 14, 26, 1)
    walk(14, 28)
    add("capture")
    overhead()
    key("right", 8)
    add("assert", event="freight:sighted", phase="text")
    add("pages")
    walk(30, 28)
    save("east")
    order("Silence the post", "east")
    state("enabled", "lookout", 0)
    order("Toggle breach", "east")
    state("changed", "gap", 0)
    los(26, 14, 26, 0)
    walk(28, 28)
    key("left", 10)
    pos(22, 28)
    order("Toggle breach", "east")
    state("changed", "gap", 1)
    los(26, 14, 26, 1)
    walk(14, 28)
    save("west")
    order("Intercept the lift")
    add("assert", phase="battle")
    key("idle")
    state("stock", "reinforcements", 0)
    save("deployed")
    add("battle", control="retreat")
    add("assert", battle_outcome="retreat")
    state("stock", "reinforcements", 0)
    order("Intercept the lift")
    add("assert", event="freight:empty")
    add("capture")
    add("pages")
    add("walk", entrance="freight:port")
    add("enter")
    add("assert", phase="text", event="freight:dispatch", world=AWAY)
    add("assert", minutes=837)
    state("stop", "driver", 2)
    state("stop", "porter", 1)
    state("fired", "first", 1)
    state("fired", "second", 0)
    save("pending")
    key("accept")
    add("assert", event="freight:receipt")
    add("pages")
    add("assert", tile=dict(map=DEPOT, at=[10, 13], id="freight:fence" if chi else tile_id("wall", False)))
    save("boreal")
    add("capture")
    add("walk", entrance="freight:quay")
    add("enter")
    add("assert", world=HOME, phase="exploration")
    state("stock", "reinforcements", 0)
    state("enabled", "lookout", 0)
    state("changed", "cutting", 1)
    state("changed", "gap", 1)
    order("Intercept the lift", "east")
    add("assert", event="freight:empty")
    add("pages")
    order("Wait eight hours", "east")
    state("stock", "reinforcements", 0)
    add("assert", minutes=2039)
    state("stop", "freighter", 3)
    state("stop", "driver", 0)
    save("returned")
    return dict(format="btp-author-scenario-v1", steps=steps)


def train_route():
    def lane(minute, clear):
        return dict(
            op="assert",
            minutes=minute,
            stop="freight:freighter",
            value=minute,
            los={"map": YARD, "from": [24, 14], "to": [38, 14], "clear": clear},
        )

    return dict(
        format="btp-author-scenario-v1",
        steps=[
            dict(op="walk", entrance="freight:west"),
            dict(op="enter"),
            dict(op="choose", label="Intercept the lift"),
            dict(op="input", action="idle"),
            lane(1, 0),
            dict(op="capture"),
            dict(op="battle", control="hold", until_round=1),
            lane(2, 1),
            dict(op="capture"),
            dict(op="checkpoint", name="moving"),
            dict(op="battle", control="hold", until_round=2),
            lane(3, 0),
            dict(op="capture"),
            dict(op="battle", control="hold"),
            dict(op="assert", battle_outcome="win"),
        ],
    )


def verify(doc, output, chi=True, settings=None, windows=False):
    from PIL import Image

    report = {}
    for name, scenario in (("crossing", route(chi)), ("train", train_route())):
        folder = output / name

        def play(request, dest):
            result = run(doc, request, dest, RUNNER, settings)
            if result["status"] != "passed":
                raise RuntimeError(f"{dest} step {result['result'].get('steps')}: {result['diagnostics']}")
            return result["result"]

        final = play(scenario, folder)
        summary = report[name] = dict(steps=final["steps"], ticks=final["ticks"], resumed=[])
        for step, action in enumerate(scenario["steps"], 1):
            if action["op"] == "capture":
                frame = f"step-{step:03}"
                Image.open(folder / (frame + ".ppm")).save(folder / (frame + ".png"))
            if action["op"] != "checkpoint" or step == len(scenario["steps"]):
                continue
            # A fresh player, no reinitialization of mission state. Compare
            # the whole save including discovery, actors and pending work.
            checkpoint = action["name"]
            suffix = dict(
                format=scenario["format"],
                steps=scenario["steps"][step:],
                checkpoint=pin_checkpoint(folder / f"checkpoint-{checkpoint}.btp"),
            )
            replay = folder / ("resume-" + checkpoint)
            resumed = play(suffix, replay)
            if (replay / resumed["save"]).read_bytes() != (folder / final["save"]).read_bytes():
                raise RuntimeError("Save diverged after " + checkpoint)
            summary["resumed"].append(checkpoint)
        if chi and name == "crossing":
            # The overhead view is pinned against the southeast corner.
            # Sample the discovered wall outside the blinking player marker.
            pixel = (ORIGIN[0] + 10 - (1024 - 320), ORIGIN[1] + 13 - (1024 - 168) + 16)
            for frame, expected in [("008", (170, 0, 0)), ("040", (85, 85, 85))]:
                with Image.open(folder / f"step-{frame}.png") as atlas:
                    if atlas.convert("RGB").getpixel(pixel) != expected:
                        raise RuntimeError(f"Breach absent from overhead view at step {frame}")
        if windows:
            from world_route_demo import windows_check

            win = folder / "windows"
            summary["windows"] = windows_check(
                doc, scenario, win, dict(report=folder / "report.json"), settings
            )
            for frame in folder.glob("step-*.ppm"):
                if frame.read_bytes() != (win / frame.name).read_bytes():
                    raise RuntimeError("Windows frame differs " + frame.name)
    (output / "results.json").write_bytes(encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "Original DOS")
    parser.add_argument("--windows", action="store_true")
    args = parser.parse_args()
    output = create_folder(args.output, args.data)
    settings = {
        "data": str(args.data.resolve()),
        **{k + "-data": str(output / (k + "-data.bin")) for k in ("dialogue", "combat", "world")},
    }
    prepare_original(settings)
    doc = make_game(output)
    print(verify(doc, output, settings=settings, windows=args.windows))
    print("Open", doc.root)


if __name__ == "__main__":
    main()
