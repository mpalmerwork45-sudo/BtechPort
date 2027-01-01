"""Private, reproducible CHI terrain and landmark trial for authored v4 planets."""

import argparse
import copy
from pathlib import Path
from PIL import Image

from app_runtime import prepare_original
from art_editing import DEFAULT_COLORS, new_image
from authoring_scenarios import pin_checkpoint, run
from campaign_limits import upgrade_adventure
from campaign_source import build, convert
from chi_fidelity import create_folder
from editor_model import ProjectDocument, encoded
from large_world_demo import ROOT, VALIDATOR, RUNNER, template
from town_layouts import change_layout
from world_editing import add_jigsaw, assign_city, create_world, get_world

# Offset each town from a 64-tile boundary in both axes. A route recorded
# on one planet cannot rely on absolute coordinates on the other.
SITES = [
    ("yard", "Intact", [952, 944]),
    ("damage", "Damaged", [120, 112]),
    ("winter", "Snowbound", [504, 496]),
]


def draw_art(art, name, rows, block=16):
    """Pack small original indexed trial drawings into editable tile cells."""
    result = []
    for y in range(0, len(rows), block):
        strip = []
        for x in range(0, len(rows[0]), block):
            im = new_image("trial", art["images"], name, "tile" if block == 16 else "icon", block, block)
            im["frames"][0] = [
                "".join(
                    DEFAULT_COLORS[int(c, 16)] + "ff" if c != "." else "00000000" for c in row[x : x + block]
                )
                for row in rows[y : y + block]
            ]
            art["images"].append(im)
            strip.append(im["id"])
        result.append(strip)
    return result


def make_game(output, settings):
    doc = template(output / "draft", chi=True, package_id="terrain-trial", title="Landmark trial")
    a, art = copy.deepcopy(doc.adventure), copy.deepcopy(doc.art)
    upgrade_adventure(a, VALIDATOR, 4)
    a.update(tiles=[], jigsaws=[], events=[dict(id="lab:end", op="end")])
    a["start"]["at"] = [2, 34]
    tiles = {}

    def tile(key, graphic, terrain, color, sheet="chi:land"):
        name = "trial:" + key
        tiles[name] = dict(id=name, graphic=graphic, sheet=sheet, terrain=terrain, mini_color=color)
        return name

    grass = [tile("grass-" + str(i), 64 + i, "clear", 2) for i in range(4)]
    fence = tile("fence", 87, "wall", 8)
    road = {i: tile("road-" + str(i), i, "clear", 8) for i in (69, 70, 72, 75)}
    water = {i: tile("bank-" + str(i), i, "water", 1) for i in (3, 6, 7, 9, 11, 12, 13, 14, 15)}
    roof = {
        i: tile("building-" + str(i), i, "wall", 3)
        for i in (179, 180, 181, 182, 183, 184, 121, 237, 238, 239, 240, 244)
    }
    damage = {roof[i]: tile("damaged-" + str(i), i, "wall", 6, "chi:destroyed") for i in range(179, 185)}
    snow = {}
    for n, value in enumerate(grass):
        # Sparse wind streaks and a few cool shadows. Keep the same contrast
        # steps as the dry terrain, including some unmarked ground.
        rows = [["f"] * 16 for _ in range(16)]
        for i in range(9):
            x, y = (n * 5 + i * i * 3) % 15, (n * 3 + i * 7) % 16
            rows[y][x] = "7" if i % 3 else "b"
            if i % 4 == 0:
                rows[y][x + 1] = "b"
        im = draw_art(art, "Drift " + str(n), rows)[0][0]
        snow[value] = tile("drift-" + str(n), im, "clear", 15, "package:art")

    def object_tiles(name, rows, terrain="wall"):
        return [
            [tile(f"{name}-{x}-{y}", g, terrain, 4, "package:art") for x, g in enumerate(row)]
            for y, row in enumerate(draw_art(art, name, rows))
        ]

    tank = object_tiles(
        "tank",
        [
            "2222200000022222",
            "22200ffff7700222",
            "220ffffff7778022",
            "20ff777777778802",
            "2077777777888802",
            "2077888888880002",
            "20f7000000001802",
            "20f7777788811802",
            "20f4cccc44444002",
            "20f4444444411802",
            "20f7777788811802",
            "20f7777788811802",
            "2207777788811002",
            "2220088881100002",
            "2222200000000022",
            "2222222000000222",
        ],
    )
    dish = object_tiles(
        "dish",
        [
            "2222222222222222",
            "2200222222202222",
            "220f0222220e0222",
            "220ff02220e02222",
            "220ff7020e022222",
            "220ff770e0222222",
            "2220ff7700222222",
            "2220bf7770222222",
            "22220bb777022222",
            "2222200b77802222",
            "2222228000000222",
            "2222207802222222",
            "2222078780222222",
            "2220888888022222",
            "2200000000000222",
            "2222222200000022",
        ],
    )
    sign = draw_art(
        art,
        "Yard sign",
        ["00000000", "0eeeeee0", "0e0000e0", "0e00e0e0", "0eeeeee0", "00000000", "...08...", "...08..."],
        8,
    )[0][0]
    # Clone through the kit so the private winter surface keeps exact joins
    # and records where the indexed art came from. Only the grass indices
    # change. No original pixels are stored in the recipe.
    from editor_tiles import load_tiles
    from tile_editing import copy_graphic, metadata

    decoded = load_tiles(doc, settings)
    notes = metadata(doc)
    for value in [*road.values(), *water.values(), *roof.values(), tank[0][0], dish[0][0]]:
        t = tiles[value]
        if t["sheet"] == "chi:land" and not any(
            c in ("#00aa00", "#55ff55") for row in decoded[t["sheet"]][t["graphic"]] for c in row
        ):
            continue
        im = copy_graphic(art, "trial", decoded, t["sheet"], t["graphic"], "Winter " + value)
        im["frames"][0] = [
            "".join(
                {"00aa00ff": "ffffffff", "55ff55ff": "55ffffff"}.get(row[i : i + 8], row[i : i + 8])
                for i in range(0, len(row), 8)
            )
            for row in im["frames"][0]
        ]
        if t["sheet"] == "chi:land":
            notes.setdefault("tile_sources", {})[im["id"]] = dict(sheet=t["sheet"], graphic=t["graphic"])
        snow[value] = tile(
            "winter-" + value.split(":")[1], im["id"], t["terrain"], t["mini_color"], "package:art"
        )

    def ground(x, y):
        return grass[(x * x + 3 * y + x * y + y // 3) % 4]

    def terrain(x, y):
        # A pond straddles the western settlement edge and a horizontal
        # jigsaw join. N/E/S/W bits select a matching bank on either side.
        if -4 <= x <= 2 and 12 <= y <= 16:
            return water[(y > 12) + 2 * (x < 2) + 4 * (y < 16) + 8 * (x > -4)]
        if x < 13 and y == 17:
            return road[70]
        return ground(x, y)

    grid = [[terrain(x, y) for x in range(24)] for y in range(24)]
    for y in range(11, 17):
        grid[y][13] = road[69]
    grid[17][13], grid[10][13] = road[75], road[72]
    for x in range(14, 20):
        grid[10][x] = road[70]
    grid[10][20] = road[75]
    for y in range(6, 10):
        grid[y][20] = road[69]

    def building(w, h, parts):
        center, tr, right, br, bottom, bl = map(roof.get, parts)
        return (
            [[center] * (w - 1) + [tr]]
            + [[center] * (w - 1) + [right] for _ in range(h - 2)]
            + [[bl] + [bottom] * (w - 2) + [br]]
        )

    shed = building(6, 5, (182, 179, 180, 181, 183, 184))
    clinic = building(6, 4, (121, 237, 238, 240, 239, 244))
    town = a["maps"][0]
    town.update(
        name="Intact",
        origin=SITES[0][2],
        rows=grid,
        overlays=[
            dict(at=at, rows=rows)
            for at, rows in [
                ([4, 13], tank),
                ([7, 13], tank),
                ([10, 12], dish),
                ([15, 12], shed),
                ([17, 2], clinic),
            ]
        ],
        entrances=[
            dict(id="trial:sign", name="Yard office", at=[16, 30], icon=sign, event="lab:end"),
            dict(id="trial:clinic", name="Infirmary", at=[40, 12], event="trial:visit-0"),
        ],
    )
    a["maps"] = [town]
    a["tiles"] = list(tiles.values())
    worlds = []
    add_jigsaw(a, "trial", [[ground(x, y) for x in range(8)] for y in range(8)], "Field")
    frost = add_jigsaw(a, "trial", [[snow[ground(x, y)] for x in range(8)] for y in range(8)], "Drifts")
    for n, (key, name, origin) in enumerate(SITES):
        if n != 1:
            worlds.append(create_world(a, "trial", 128, 128, name))
        w = get_world(a, worlds[-1])
        if n == 0:
            # Isolate a live jigsaw from the static comparison route.
            corner = [[ground(x, y) for x in range(8)] for y in range(8)]
            corner[0][0] = fence
            w["pieces"][0][0] = add_jigsaw(a, "trial", corner, "Electric fence")
        if n == 2:
            w["pieces"] = [[frost] * 128 for _ in range(128)]
        for j in range(-1, 4):
            for i in range(-1, 4):
                rows = [[terrain(x + 8 * i, y + 8 * j) for x in range(8)] for y in range(8)]
                if n == 2:
                    rows = [[snow.get(t, t) for t in row] for row in rows]
                piece = next((p["id"] for p in a["jigsaws"] if p["rows"] == rows), None)
                if not piece:
                    piece = add_jigsaw(a, "trial", rows, f"{name} {i} {j}")
                w["pieces"][origin[1] // 8 + j][origin[0] // 8 + i] = piece
        # Deliberately mask a water patch with the road and wall above.
        w["patches"].append(dict(at=[origin[0] + 13, origin[1] + 13], rows=[[water[15]] * 4]))
        a["events"].append(
            dict(
                id=f"trial:visit-{n}",
                op="transfer",
                map="lab:" + SITES[(n + 1) % 3][0],
                at=[2, 34],
                next="lab:end",
                failure="lab:end",
            )
        )
    assign_city(a, "lab:yard", world_id=worlds[0])
    doc.replace_art(art, a, dict(doc.metadata, **{"EDITOR.json": encoded(notes)}))
    for n, (key, name, origin) in enumerate(SITES[1:], 1):
        change_layout(
            doc,
            "lab:" + key,
            source_id="lab:yard",
            name=name,
            world=worlds[n - 1],
            at=origin,
            tiles=damage if n == 1 else snow,
        )
    a = copy.deepcopy(doc.adventure)
    for i, m in enumerate(a["maps"]):
        m["entrances"][1]["event"] = f"trial:visit-{i}"
    doc.replace_adventure(a)
    doc.save()
    # Replace the sample template instructions before they propagate to both
    # generated projects. Winter tiles include locally adapted CHI pixels.
    (doc.root / "README.md").write_text(
        "# Landmark trial\n\n"
        "Private test project. Keep this directory local. It contains adaptations of supplied CHI art.\n\n"
        "Find the infirmary in each settlement. Enter it to visit the next settlement. "
        "There are three locations and the last one returns to the first.\n",
        encoding="utf-8",
    )
    source = convert(doc, output / "source")
    build(source, output / "game")
    return ProjectDocument(output / "game", VALIDATOR)


def route():
    steps, frames = [], {}

    def key(action, count=1):
        steps.append(dict(op="input", action=action, repeat=count))

    def shot(name):
        steps.append(dict(op="capture"))
        frames[name] = len(steps)

    for i, (site, _, origin) in enumerate(SITES):

        def check(x, y):
            steps.append(
                dict(
                    op="assert",
                    phase="exploration",
                    formation="compact",
                    world_at=[origin[0] * 2 + x, origin[1] * 2 + y],
                )
            )

        check(2, 34)
        if i == 2:
            steps.append(dict(op="checkpoint", name="blind"))
        shot(site + "-bank")
        key("right", 10)
        shot(site + "-approach")
        key("right", 4)
        shot(site + "-crossing")
        key("right", 10)
        check(26, 34)
        shot(site + "-turn")
        key("up", 6)
        check(26, 28)
        shot(site + "-shed")
        # The scout could advance here. The far half of the mech would
        # enter the shed, so only the first of these three steps can pass.
        key("right", 3)
        check(27, 28)
        key("left")
        check(26, 28)
        key("up", 8)
        key("right", 14)
        check(40, 20)
        shot(site + "-clinic")
        if i == 0:
            key("menu")
            key("up")
            key("accept")
            shot("overhead")
            key("left")
            shot("pan")
            steps.append(dict(op="checkpoint", name="panned"))
            key("right")
            shot("restored")
            key("accept")
        key("up", 6)
        steps.append(dict(op="assert", phase="entry", event=f"trial:visit-{i}"))
        shot(site + "-door")
        key("accept")
    steps.append(dict(op="assert", phase="exploration", world_at=[1906, 1922]))
    return dict(format="btp-author-scenario-v1", steps=steps), frames


def blind_walk(doc, output, settings):
    """Use only rendered road pixels to choose between east and north."""
    from chi_fidelity import launch

    folder = output / "blind"
    folder.mkdir()
    start = output / "route/checkpoint-blind.btp"
    actions = folder / "inputs.actions"
    cmd = [ROOT / "build/btech-headless", "--project", doc.root, "--load", start]
    for k, v in settings.items():
        cmd.extend(["--" + k, v])
    path = []
    for i in range(40):
        actions.write_text("".join(key + "\n" for key in path))
        frame = folder / f"{i:02}.ppm"
        # Discard telemetry. A half-tile step is eight pixels. Read the
        # two lane cross-sections just beyond the party at the screen centre.
        launch([*cmd, "--frame", frame, *(["--replay", actions] if path else [])], folder)
        image = Image.open(frame)
        east = [image.getpixel((218, y))[0] for y in range(105, 112)]
        north = [image.getpixel((x, 94))[0] for x in range(208, 216)]
        if east == [0, 170, 85, 85, 85, 0, 170]:
            direction = "right"
        elif north[:7] == [0, 170, 85, 85, 85, 85, 0]:
            direction = "up"
        else:
            break
        path.extend([direction] * 2)
    # Consult the game state only after finishing. Ending on a missing
    # road, another entrance or the wrong planet fails this assertion.
    scenario = dict(
        format="btp-author-scenario-v1",
        checkpoint=pin_checkpoint(start),
        steps=[dict(op="input", action=key) for key in path]
        + [dict(op="assert", phase="entry", event="trial:visit-2", world="trial:world-1")],
    )
    result = run(doc, scenario, folder / "verify", RUNNER, settings)
    if result["status"] != "passed":
        raise RuntimeError(result["diagnostics"])
    return len(path)


def play(output, settings, runner=RUNNER):
    doc = make_game(output, settings)
    scenario, frames = route()
    result = run(doc, scenario, output / "route", runner, settings)
    if result["status"] != "passed":
        raise RuntimeError(result["diagnostics"])
    (output / "frames.json").write_bytes(encoded(frames))
    for name, step in frames.items():
        Image.open(output / "route" / f"step-{step:03}.ppm").save(output / (name + ".png"))
    resume = dict(
        format=scenario["format"],
        checkpoint=pin_checkpoint(output / "route/checkpoint-panned.btp"),
        steps=[dict(op="capture")],
    )
    resumed = run(doc, resume, output / "resumed", runner, settings)
    if resumed["status"] != "passed":
        raise RuntimeError(resumed["diagnostics"])

    def frame(label):
        return (output / "route" / f"step-{frames[label]:03}.ppm").read_bytes()

    if frame("pan") == frame("overhead") or frame("overhead") != frame("restored"):
        raise AssertionError("Moving the map left and right must change and then restore the image")
    if frame("pan") != (output / "resumed/step-001.ppm").read_bytes():
        raise AssertionError("Loading the checkpoint changed the overhead camera")
    return doc, frames


def review_page(output, report):
    """Keep the private comparisons usable offline and at integer zoom."""
    page = [
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Landmark trial · Terrain review</title>
<style>
body {background:#141925;color:#f4f1de;font:17px/1.5 system-ui;margin:3vw auto;padding:0 20px;max-width:1320px}
a {color:#7de1dc} p {max-width:75ch} h2 {margin:2em 0 .5em;border-top:1px solid #546074;padding-top:1em}
section {display:flex;flex-wrap:wrap;gap:16px;margin-bottom:24px}
figure {margin:0} figcaption {color:#b4c7d9;padding-bottom:6px}
img {image-rendering:pixelated;max-width:100%;height:auto} summary {cursor:pointer;padding:10px 0}
</style><h1>Landmark trial</h1>
<p>Private review · <a href="report.json">Checks</a> ·
<a href="route/report.json">Route and coordinates</a> ·
<a href="blind/inputs.actions">Blind walk inputs</a></p>"""
    ]

    def pair(left, right):
        page.append("<section>")
        for file, label, width in (left, right):
            page.append(
                f'<figure><figcaption>{label}</figcaption><a href="{file}.png">'
                f'<img width="{width}" src="{file}.png" alt="{label}"></a></figure>'
            )
        page.append("</section>")

    if "changed" in report:
        page.append(
            "<h2>Sector boundary</h2><p>Watch for the yellow sign below the tanks. "
            "Its entrance belongs to the sector across both boundaries.</p>"
        )
        pair(("before/yard-approach", "Earlier player", 640), ("yard-approach", "Current player", 640))
        page.append(
            "<h2>Overhead map</h2><p>Follow the road around the pond. Only explored blocks are shown.</p>"
        )
        pair(("before/overhead", "Earlier player", 640), ("overhead", "Current player", 640))
    pair(("pan", "Panned west", 640), ("restored", "Back at the eastern edge", 640))
    if "editor" in report:
        page.append(
            "<h2>Three versions of the same route</h2>"
            '<p><a href="workspace.png">Open the workspace capture</a>. Blue dots mark entrances. '
            "Red hatching marks walls. The player adds moving units and the yard sign to the artwork.</p>"
        )
        page.append(
            f"<p>The automated snowbound walk used {report['blind_inputs']} inputs. "
            "It followed eastbound and northbound road pixels to the unmarked infirmary.</p>"
        )
        for site, name, (x, y) in SITES:
            page.append(f"<h3>{name} · origin ({x}, {y})</h3>")
            pair((site + "-town", "Artwork", 384), (site + "-walls", "Walls and entrances", 384))
            for label, check in report["editor"].items():
                if not label.startswith(site + "-"):
                    continue
                ox, oy = check["origin"]
                page.append(
                    f"<details{' open' if label.endswith('-turn') else ''}><summary>"
                    f"{label.split('-')[1].title()} · upper left ({ox:g}, {oy:g})</summary>"
                )
                pair((label + "-editor", "Editor terrain · 216 × 200", 432), (label, "Game · 320 × 200", 640))
                page.append("</details>")
            page.append(f'<a href="{site}-door.png">Entrance reached</a>')
    (output / "index.html").write_text("\n".join(page) + "</html>\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "Original DOS")
    parser.add_argument("--before", type=Path, help="Earlier local btp-author-playtest binary for comparison")
    parser.add_argument(
        "--editor",
        action="store_true",
        help="Also compare the real Tk canvas on a private 1600x1050 display.",
    )
    parser.add_argument("--windows", action="store_true", help="Check frames and save parity under Wine.")
    args = parser.parse_args()
    output = create_folder(args.output, args.data)
    settings = {
        "data": str(args.data.resolve()),
        **{key + "-data": str(output / (key + "-data.bin")) for key in ("dialogue", "combat", "world")},
    }
    prepare_original(settings)
    doc, frames = play(output, settings)
    report = dict(frames=frames, blind_inputs=blind_walk(doc, output, settings))
    if args.before:
        prior = run(doc, route()[0], output / "before", args.before, settings)
        if prior["status"] != "passed":
            raise RuntimeError(prior["diagnostics"])
        report["changed"] = []
        for name, step in frames.items():
            old = Image.open(output / "before" / f"step-{step:03}.ppm")
            old.save(output / "before" / (name + ".png"))
            if old.tobytes() != Image.open(output / (name + ".png")).tobytes():
                report["changed"].append(name)
    if args.editor:
        from editor_terrain_trial import capture

        report["editor"] = capture(doc, output, settings, frames, SITES)
    if args.windows:
        from world_route_demo import windows_check

        report["windows"] = windows_check(
            doc, route()[0], output / "windows", dict(report=output / "route/report.json"), settings
        )
        for path in (output / "route").glob("*.ppm"):
            if (output / "windows" / path.name).read_bytes() != path.read_bytes():
                raise AssertionError(path.name)
    (output / "report.json").write_bytes(encoded(report))
    review_page(output, report)
    print(output / "index.html")


if __name__ == "__main__":
    main()
