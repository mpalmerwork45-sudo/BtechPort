"""Range Six. Disposable campaign stress test, deliberately separate from the game."""

import argparse
import json
import subprocess
from copy import deepcopy
from pathlib import Path
from time import perf_counter

from app_runtime import binary, default_settings
from authoring_analysis import analyze
from authoring_contract import check, read_json
from campaign_limits import schema
from campaign_routes import FORMAT, run_routes
from campaign_source import build, canonical, convert
from campaign_terrain import brushes
from chi_import import output_path
from editor_model import ProjectDocument, create_project, encoded
from landmark_art import draw_art
from winter_capacity import capacity
from winter_maps import SILL
from winter_routes import PIC, READ, pick, press, see

ROOT = Path(__file__).resolve().parents[1]
UNITS = ROOT / "examples/authoring/winter-quarters/trial-units.json"


def key(name):
    return "trial:" + name


def landscape(art):
    b = brushes(art, key, "trial", "Range office", SILL)
    rows = b.field(40, 32)
    b.grove(rows, b.stone, 28, 6, 6, 3)
    b.grove(rows, b.trees, 5, 23, 4, 3)
    b.horizontal(rows, 14, 0, 39)
    b.shed(rows, 8, 10, 4, 3)
    b.shed(rows, 5, 16, 4, 3, b.silver)
    rows[11][13], rows[17][10] = b.dish, b.tank

    def part(name, lines, terrain="wall"):
        assert len(lines) == 16 and all(len(row) == 16 for row in lines)
        image = draw_art(art, name, lines)[0][0]
        b.tiles.append(
            dict(
                id=key(name),
                sheet="package:art",
                graphic=image,
                terrain=terrain,
                mini_color=8 if terrain == "wall" else 7,
            )
        )
        return key(name)

    sleeper = "8880f078870f0888"
    rail = part("track", [sleeper, "0660f066660f0660", "0000f000000f0000", sleeper] * 4, "clear")
    part(
        "wagon",
        [
            sleeper,
            "8800000000000088",
            "80eeeeeeeeeeee08",
            "80e0000000006008",
            "80e1119191116008",
            "80e0000000006008",
            "80e6666666666008",
        ]
        + ["80e7878787876008"] * 5
        + ["80e6666666666008", "80ccccccccccc008", "8800000000000088", sleeper],
    )
    slab = "2220f77777088022"
    wall = part(
        "wall",
        [slab] * 5
        + [
            "2220f88888088022",
            "2200000000000022",
            "220fffffff078022",
            "220eeee000078022",
            "220000eeee078022",
            "2200000000000022",
        ]
        + [slab] * 5,
    )
    for y in range(32):
        rows[y][16] = rail
        if 4 <= y <= 26:
            rows[y][20] = wall
    # A one-row shelf leaves a legal three-step landing across the wall.
    # The control pass substitutes a walkable rough lip for the wall.
    rows[11][24:30] = [wall] * 6
    return dict(
        tiles=b.tiles,
        maps=[
            dict(
                id=key("range"),
                name="Range Six",
                origin=[8, 8],
                rows=rows,
                overlays=[],
                entrances=[dict(id=key("office"), name="Duty desk", at=[20, 26], event=key("orders"))],
            )
        ],
        jigsaws=[dict(id=key("field"), name="Field", rows=b.field(8, 8))],
        worlds=[
            dict(
                id=key("planet"),
                name="Range",
                pieces=[[key("field")] * 8 for _ in range(8)],
                patches=[],
                cities=[key("range")],
            )
        ],
        world_actors=[
            dict(
                id=key("train"),
                name="Shunter",
                world=key("planet"),
                kind="train",
                period=1,
                tile=key("wagon"),
                stops=[[24, y + 8] for y in (12, 13, 14, 15, 16, 15, 14, 13)],
            )
        ],
        terrain_changes=[
            dict(id=key("gap"), name="East cut", map=key("range"), rect=[20, 13, 1, 4], tile=b.road[70])
        ],
    )


def exercise(art, units):
    events, groups, hooks, encounters = [], [], [], []

    def event(name, op, **data):
        events.append(dict(id=key(name), op=op, **data))

    def menu(name, title, *options):
        event(
            name,
            "choice",
            text=title,
            portrait="none",
            cancel=key("end"),
            options=[dict(label=label, next=key(target)) for label, target in options],
        )

    def say(name, text, target="end"):
        event(name, "say", text=text, portrait="none", next=key(target))

    def hook(name, scene, when, target, **data):
        hooks.append(
            dict(id=key(name), encounter=key(scene), when=when, event=key(target), repeat="always", **data)
        )

    def group(scene, name, side, *members, stock=0):
        groups.append(
            dict(
                id=key(name),
                encounter=key(scene),
                name=name.title(),
                affiliation=side,
                reserve=int(bool(stock)),
                units=list(members),
                **(dict(stock=stock, repeatable=1) if stock else {}),
            )
        )

    def unit(x, y, actor=None, route=None, model="galleon"):
        item = dict(kind="mech", at=[x, y], definition="vehicles:" + model)
        if actor:
            item["unit"] = key(actor)
        if route:
            item.update(movement="run", waypoints=route)
        return item

    event("end", "end")
    menu(
        "orders",
        "Range Six. Pick a drill or walk the yard.",
        ("Watch the line", "lane"),
        ("Cut the wall", "cut"),
        ("Run the convoy", "escort"),
        ("Service bay", "gallery"),
        ("Motor pool", "loan"),
    )
    menu(
        "loan",
        "Motor pool. Each scout carries a damage bond.",
        ("Sign for a scout", "sign"),
        ("Return the scout", "on-loan"),
        ("Wait a minute", "wait"),
        ("Back", "orders"),
    )
    event(
        "on-loan",
        "check",
        match="all",
        conditions=[dict(kind="contract", id=key("issue"), value="active", compare="eq")],
        then=key("receipt"),
        **{"else": key("busy")},
    )
    event(
        "receipt",
        "objective",
        objective=key("paper"),
        state="complete",
        next=key("settle"),
        failure=key("busy"),
    )
    for name, task in (("sign", "accept"), ("settle", "settle")):
        event(
            name,
            "contract",
            contract=key("issue"),
            action=task,
            next=key("orders"),
            unchanged=key("busy"),
            failure=key("busy"),
        )
    say("busy", "Request refused. Check your roster.", "orders")
    event("wait", "wait", minutes=1, next=key("orders"), failure=key("busy"))
    event("cut", "terrain", change=key("gap"), value=1, next=key("cut-report"), failure=key("busy"))
    say("cut-report", "East wall open. Send the trucks down the road.", "orders")
    for scene, briefing in (
        ("lane", "Spotter on the ridge. A shunter crosses the road."),
        ("gallery", "Mechanics need two rounds. Watch the lifts."),
        ("escort", "Keep both trucks moving east."),
    ):
        encounters.append(
            dict(id=key(scene), map=key("range"), party_at=[20, 28], completion="scripted", enemies=[])
        )
        event(
            scene,
            "battle",
            encounter=key(scene),
            win=key("clear"),
            loss=key("out"),
            flee=key("out"),
            failure=key("busy"),
        )
        say(scene + "-start", briefing)
        hook(scene + "-alert", scene, "start", scene + "-start")
        hook(
            scene + "-timer",
            scene,
            "round_end",
            "withdraw" if scene == "gallery" else "finish",
            round=5,
            every=0,
        )
    event("withdraw", "battle_end", result="flee", next=key("end"), failure=key("end"))
    event("finish", "battle_end", result="win", next=key("end"), failure=key("end"))
    say("clear", "Time. Stand down.", "orders")
    say("out", "Off the line. Check the machines.", "orders")
    group("lane", "battery", "hostile", unit(50, 28, "gun"), unit(48, 20, "eye"))
    hook("blind", "lane", "round_start", "blind-eye", round=2, every=0)
    event(
        "blind-eye",
        "tactical_unit",
        unit=key("eye"),
        action="disable",
        next=key("end"),
        failure=key("end"),
        unchanged=key("end"),
    )
    group("escort", "scouts", "hostile", unit(62, 24))
    group(
        "escort",
        "trucks",
        "neutral",
        *(unit(26, y, name, [[36, y], [54, y]], "skulker") for name, y in (("one", 28), ("two", 30))),
    )
    group("escort", "lead", "friendly", unit(27, 32, "guide", [[36, 32], [54, 32]], "pegasus"))
    group("gallery", "sentry", "hostile", unit(60, 22))
    group("gallery", "bay", "friendly", unit(24, 20, "guest"))
    group("gallery", "pair", "hostile", unit(54, 26, model="pegasus"), unit(54, 29, model="pegasus"), stock=4)
    group("gallery", "lift", "hostile", unit(56, 32), stock=2)
    hook("service", "gallery", "round_start", "mend", round=1, every=0)
    event(
        "mend",
        "tactical_unit",
        unit=key("guest"),
        action="repair",
        next=key("end"),
        failure=key("end"),
        unchanged=key("end"),
    )
    hook("waves", "gallery", "round_start", "pair-up", round=2, every=2)
    for name, target in (("pair", "lift-up"), ("lift", "end")):
        event(name + "-up", "reinforce", group=key(name), radius=0, next=key(target), failure=key(target))
    people = [
        dict(
            id=key(f"pilot-{i}"),
            name=n,
            identity=f"actor:{i}",
            attributes=[9, 9, 10],
            skills=[1, 2, 2, 2, 3, 3, 1],
            weapon=4,
            armor=1,
        )
        for i, n in enumerate(("Kit", "Wen", "Ellis", "Liu", "Pat", "Dan", "Sana", "Lou"))
    ]
    return dict(
        format="btp-adventure-v5",
        schema_version=5,
        flags=[],
        people=people,
        shops=[],
        start=dict(
            map=key("range"),
            at=[20, 28],
            event=key("orders"),
            credits=5000,
            party=[dict(person=p["id"], mech=m["id"]) for p, m in zip(people, units)],
        ),
        objectives=[dict(id=key("paper"), title="Receipt", text="Return the scout.", initial="inactive")],
        contracts=[
            dict(
                id=key("issue"),
                name="Scout loan",
                objective=key("paper"),
                fee=25,
                pay=100,
                deduction=4,
                mech="vehicles:skulker",
                damage_fee=500,
            )
        ],
        tactical_units=[
            dict(id=key(n), name=n.title(), initial="disabled" if n == "guest" else "ready", repair_rounds=2)
            for n in ("gun", "eye", "guest", "one", "two", "guide")
        ],
        events=events,
        encounters=encounters,
        combat_groups=groups,
        combat_hooks=hooks,
        **landscape(art),
    )


def make(out):
    doc = create_project(
        ROOT / "examples/cairn-passage", out / "draft", "winter-trial", "Range Six", binary("btp-project")
    )
    records = read_json(UNITS)
    content, art = deepcopy(doc.content), deepcopy(doc.art)
    for name in ("weapons", "ammunition", "mechs"):
        content[name].extend(records[name])
    art["images"] = [im for im in art["images"] if im["kind"] == "sprite"]
    adventure = exercise(art, records["mechs"])
    check(adventure, schema(5))
    manifest = dict(
        doc.manifest,
        assets=[],
        graphics="graphics.json",
        gameplay=dict(
            format="btp-gameplay-v1", combat_default="enhanced", movement_steps=1, combat_speed=1, outtakes=0
        ),
    )
    metadata = dict(doc.metadata)
    metadata.pop("AUTHORING.json", None)
    metadata["EDITOR.json"] = encoded(dict(event_descriptions={key("orders"): "Select a drill"}))
    credits = (
        "# Range Six\n\n"
        + records["credit"]
        + " "
        + records["terms"]
        + "\n\n"
        + "\n".join(x["url"] for x in records["sources"])
        + "\n"
    ).encode()
    (out / "CREDITS.md").write_bytes(credits)
    doc.replace_all(*json.loads(canonical([content, adventure, art, manifest])), metadata)
    doc.save()
    (doc.root / "README.md").write_text(
        "# Range Six\n\nPrivate WQ02 technical exercise. Open the desk to pick a five-round drill. "
        "Cut the wall before running the convoy. Escape leaves the desk. "
        "Return to the office below the northern shed for new orders.\n\n"
        "The loan desk deliberately refuses a fifth machine. "
        "The battle timers test scripted outcomes, independent of casualties. "
        "See CREDITS.md for data terms.\n",
        encoding="ascii",
    )
    (doc.root / "CREDITS.md").write_bytes(credits)
    (doc.root / "sources.json").write_bytes(
        encoded({k: records[k] for k in ("credit", "license", "terms", "sources")})
    )
    source = convert(doc, out / "source")
    first = build(source, out / "game")
    modified = deepcopy(source.adventure)
    modified["maps"][0]["name"] = "Temporary label"
    source.replace_adventure(modified)
    source.save()
    reopened = ProjectDocument(source.root, binary("btp-project"))
    assert reopened.adventure["maps"][0]["name"] == "Temporary label"
    source.undo()
    source.save()
    source = ProjectDocument(source.root, binary("btp-project"))
    second = build(source, out / "repeat")
    assert first["fingerprint"] == second["fingerprint"]
    (out / "build-report.json").write_bytes(encoded(dict(first=first, second=second)))
    print(source.validate(), first["fingerprint"])
    return source


def routes():
    def los(clear, reverse=False):
        start, end = [22, 28], [50, 28]
        if reverse:
            start, end = end, start
        return see(los={"map": key("range"), "from": start, "to": end, "clear": clear})

    def battle(control="computer", **options):
        return dict(op="battle", control=control, **options)

    desk = see(event=key("orders"))
    clock = [pick("Motor pool"), pick("Wait a minute"), desk]
    checkpoints = [dict(id="desk", steps=[desk, see(owned_mechs=4), los(0), PIC])]

    def save(name, after, *steps):
        checkpoints.append(dict(id=name, after=after, steps=list(steps)))

    save(
        "gap",
        "desk",
        pick("Cut the wall"),
        see(event=key("cut-report")),
        PIC,
        READ,
        desk,
        see(changed=key("gap"), value=1),
        los(1),
        los(1, True),
    )
    save("train", "gap", *clock, *clock, see(stop=key("train"), value=2), los(0))
    save("service", "gap", pick("Service bay"), press("idle"), see(event=key("gallery-start")), PIC)
    save(
        "first",
        "service",
        battle("hold", until_round=3),
        see(stock=key("pair"), value=2),
        see(stock=key("lift"), value=1),
        PIC,
    )
    save("withdraw", "first", battle("hold"), READ, desk, see(battle_outcome="retreat"), PIC)
    save("lane", "gap", pick("Watch the line"), press("idle"), see(event=key("lane-start")), PIC)
    save("convoy", "gap", pick("Run the convoy"), press("idle"), see(event=key("escort-start")), PIC)
    cases = []

    def case(name, checkpoint, *steps):
        cases.append(dict(id=name, checkpoint=checkpoint, steps=list(steps) + [PIC]))

    # The overhead and return trip are real keyboard actions in the
    # composed world sector, independent of the combat projection.
    case(
        "road",
        "gap",
        press("cancel"),
        see(phase="exploration"),
        dict(op="walk", world=key("planet"), at=[62, 44]),
        PIC,
        press("menu"),
        press("down", 8),
        press("accept"),
        PIC,
        press("cancel"),
        see(phase="exploration"),
        press("left", 10),
        see(changed=key("gap"), value=1),
        see(world_at=[52, 44]),
        see(tile=dict(map=key("range"), at=[20, 14], id=key("road-70"))),
    )
    case(
        "full",
        "desk",
        pick("Motor pool"),
        pick("Sign for a scout"),
        see(event=key("busy"), credits=5000, owned_mechs=4),
        READ,
        desk,
    )
    case("cross", "train", *clock, los(1), los(1, True))
    case(
        "manual",
        "lane",
        battle("hold", until_round=3),
        see(stop=key("train"), value=3),
        see(tactical_unit=key("eye"), unit_state="disabled"),
        PIC,
        battle("hold"),
        READ,
        desk,
    )
    case("auto", "lane", battle(), READ, desk)
    case(
        "release",
        "first",
        battle("hold", until_round=4),
        see(tactical_unit=key("guest"), unit_state="active"),
        PIC,
        battle("hold"),
        READ,
        desk,
    )
    case(
        "return",
        "withdraw",
        pick("Service bay"),
        battle("hold", until_round=3),
        see(stock=key("pair"), value=0),
        see(stock=key("lift"), value=0),
        PIC,
        battle("hold"),
        READ,
        desk,
    )
    case(
        "escort",
        "convoy",
        battle("hold", until_round=4),
        PIC,
        battle("hold"),
        READ,
        desk,
        *(see(tactical_unit=key(n), unit_state="arrived") for n in ("one", "two", "guide")),
    )
    return dict(format=FORMAT, max_ticks=90000, checkpoints=checkpoints, cases=cases)


def verify(source, out, sdl):
    settings = default_settings()
    settings.pop("player")
    analysis = analyze(source, binary("btp-author-analyze"), settings, output=out / "analysis.json")
    if analysis["status"] != "checked" or not analysis["navigation"]:
        raise RuntimeError("See analysis.json")
    plan = routes()
    (out / "routes.json").write_bytes(encoded(plan))
    report = run_routes(
        source, plan, out / "verification", binary("btp-author-playtest"), settings, compare=True
    )
    for case in report["cases"]:
        if case["status"] != "passed":
            print(case["id"], case.get("failed_checkpoint"), case["diagnostics"][:1])
    if report["status"] != "passed":
        raise RuntimeError("See verification/report.json")
    capacity(source, out)
    native(out, settings)
    if sdl:
        from bell_verify import compare_sdl

        compare_sdl(report, out / "sdl", settings)


def native(out, settings, windows=False):
    """Reuse Linux checkpoints on Windows. Each probe owns its working directory."""
    folder = out / ("probe-wine" if windows else "probe")
    folder.mkdir()
    env = None
    if windows:
        from windows_check import WINE, arguments, environment

        env = environment()
        env.pop("DISPLAY", None)
        env.pop("WAYLAND_DISPLAY", None)

    def run(name, args):
        cmd = (
            [WINE, *arguments([ROOT / "build-windows" / (name + ".exe"), *args])]
            if windows
            else [binary(name), *args]
        )
        t = perf_counter()
        p = subprocess.run(cmd, cwd=folder, env=env, capture_output=True, text=True, timeout=120)
        if p.returncode:
            raise RuntimeError(f"{name} failed {p.returncode}\n{p.stdout[-1200:]}\n{p.stderr[-1200:]}")
        return p.stdout, round(1000 * (perf_counter() - t), 2)

    # Include process startup, validation, local resource loading and the
    # first complete framebuffer. Record all timings, never gate on latency.
    times = []
    opts = [item for k, v in settings.items() for item in ("--" + k, v)]
    for i in range(3):
        _, ms = run(
            "btech-headless",
            [
                "--project",
                out / "capacity/bounded",
                "--play-here",
                "trial:range",
                "20",
                "28",
                "--frame",
                f"preview-{i}.ppm",
                *opts,
            ],
        )
        times.append(ms)
    trace, _ = run(
        "btp-winter-probe",
        [*(settings[k] for k in ("data", "dialogue-data", "combat-data", "world-data")), out / "game"],
    )
    (folder / "trace.txt").write_text(trace, encoding="ascii")
    files = {p.name: p for p in folder.iterdir() if p.suffix in (".ppm", ".btp")}
    assert len({p.read_bytes() for p in folder.glob("preview-*.ppm")}) == 1
    assert (folder / "preview-0.ppm").stat().st_size >= 320 * 200 * 3
    if windows:
        reference = out / "probe"
        expected = {p.name: p for p in reference.iterdir() if p.suffix in (".ppm", ".btp")}
        if set(expected) != set(files) or trace != (reference / "trace.txt").read_text():
            raise RuntimeError("Wine and Linux observation logs or file lists differ")
        for name, p in files.items():
            if p.read_bytes() != expected[name].read_bytes():
                raise RuntimeError("Wine and Linux disagree on " + name)
    saves = {
        k: p.stat().st_size for k, p in files.items() if p.suffix == ".btp" and not k.startswith("copy-")
    }
    report = dict(status="passed", preview_ms=times, save_bytes=saves, compared_with_linux=windows)
    (folder / "report.json").write_bytes(encoded(report))
    print(folder.name, len(saves), "saved states, previews (ms)", times, flush=True)


def windows_replay(out):
    from bell_verify import compare_windows

    settings = default_settings()
    settings.pop("player")
    native(out, settings, windows=True)
    compare_windows(
        read_json(out / "verification/report.json"), out / "windows", binary("btp-project"), settings
    )


def main():
    if not __debug__:
        raise SystemExit("Run without -O to retain the verification checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sdl", action="store_true")
    parser.add_argument("--windows", action="store_true", help="Also compare Windows executables under Wine")
    args = parser.parse_args()
    out = output_path(args.output)
    out.mkdir(parents=True, exist_ok=False)
    verify(make(out), out, args.sdl)
    if args.windows:
        windows_replay(out)


if __name__ == "__main__":
    main()
