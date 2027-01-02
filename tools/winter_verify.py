"""Build The Long Walk, compare saves and walk the first corner in winter."""

import argparse
import copy
import subprocess
from pathlib import Path

from app_runtime import binary, default_settings, ROOT
from authoring_contract import read_json
from authoring_scenarios import run as scenario
from bell_verify import compare_sdl, compare_windows
from campaign_demo import run
from cinder_verify import budget
from editor_model import ProjectDocument, encoded
from landmark_art import draw_art
from town_layouts import change_layout, layout_for
from winter_maps import key
from winter_recipe import DEFAULT
from winter_routes import PIC, see, turn_to_clinic


def winter_street(doc):
    """Change only a disposable document. No winter passage in the public package."""
    data = copy.deepcopy(doc.adventure)
    art = copy.deepcopy(doc.art)
    home = data["worlds"][0]
    other = key("leden")
    variant = key("old-yard")
    # Only one jigsaw beyond the yard for now. Use full-size planets so the
    # test will catch a discovery limit or sector collision at the outset.
    snow = key("drift")
    rows = ["7777f77777777777", "7fffffff777ff777", "7777777777777777",
            "7777777777ff7777", "77777777777777f7", "7777fff777777777",
            "7777777777777777", "7777788777777777"] * 2
    data["tiles"].append(dict(id=snow, sheet="package:art", mini_color=7,
                              graphic=draw_art(art, "Drift", rows, prefix="wq")[0][0],
                              terrain="clear"))
    data["jigsaws"].append(dict(id=key("snow"), name="Snow",
                                 rows=[[snow] * 8 for _ in range(8)]))
    data["worlds"].append(dict(id=other, name="Leden", cities=[], patches=[],
                               pieces=[[key("snow")] * len(row) for row in home["pieces"]]))
    doc.replace_art(art, data)
    change_layout(doc, variant, source_id=key("dry-creek"), name="Old workshops",
                  world=other, at=[704, 688], tiles={key(f"grass-{n}"): snow for n in range(4)})
    data = copy.deepcopy(doc.adventure)
    local = data["maps"][-1]
    door = next(row["entrance"] for row in layout_for(doc, variant)["anchors"]
                if row["source"] == key("clinic"))
    # Door positions are shared, but staff and events must be local.
    local["entrances"] = [d for d in local["entrances"] if d["id"] == door]
    local["entrances"][0].update(name="aid station", event=key("winter-call"))
    data["events"].append(dict(id=key("winter-call"), op="say", portrait="none",
                               text="An old fitter reaches for the badge on the desk.",
                               next=key("end")))
    data["start"].update(map=variant, event=key("end"))
    doc.replace_adventure(data)
    change_layout(doc, variant)  # A refresh must preserve the local doorway.
    return doc


def trial(output, runner, settings):
    doc = winter_street(ProjectDocument(output / "game", binary("btp-project")))
    steps = [see(world=key("leden"), phase="exploration"), PIC, *turn_to_clinic(),
             see(event=key("winter-call"), variable=key("chit"), value=0), PIC]
    return scenario(doc, dict(format="btp-author-scenario-v1", steps=steps),
                    output / "private-street", runner, settings)


def shoreline(output, settings, windows=False):
    """Check shoreline movement and a reloadable warning on the actual planet."""
    from windows_check import WINE, arguments, environment
    folder = output / ("shore-windows" if windows else "shore-linux")
    folder.mkdir()
    paths = [settings[k] for k in ("data", "dialogue-data", "combat-data", "world-data")]
    args = [*paths, output / "game", "--v6-water"]
    command = ([WINE, *arguments([ROOT / "build-windows/btp-winter-probe.exe", *args])]
               if windows else [binary("btp-winter-probe"), *args])
    env = environment()
    env.pop("DISPLAY", None)
    env.pop("WAYLAND_DISPLAY", None)
    subprocess.run(command, cwd=folder, env=env, check=True, timeout=60)
    if windows:
        assert (folder / "water-warning.btp").read_bytes() == (output / "shore-linux/water-warning.btp").read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New private directory")
    parser.add_argument("--sdl", action="store_true", help="Replay recorded keys through SDL")
    parser.add_argument("--windows", action="store_true", help="Compare both route modes in Wine")
    parser.add_argument("--shoreline", action="store_true", help="Exercise shallow and deep water with btp-winter-probe")
    parser.add_argument("--local-joins", action="store_true", help="Test the private launcher landscape")
    args = parser.parse_args()
    validator = binary("btp-project")
    runner = binary("btp-author-playtest")
    settings = default_settings()
    settings.pop("player")
    analyzer = binary("btp-author-analyze")
    if args.local_joins:
        from winter_recipe import local_recipe
        recipe = local_recipe(settings["data"])
        source, _ = recipe.build(read_json(DEFAULT), args.output, validator)
        checked = recipe.verify(source, args.output, runner, analyzer, settings)
        result = dict(status=checked["status"], checks=checked, source=str(source.root))
        (args.output / "demo-report.json").write_bytes(encoded(result))
    else:
        result = run(read_json(DEFAULT), args.output, validator, runner,
                     analyzer, settings, checks=True)
    if result["status"] != "passed":
        raise SystemExit(f"Check failed. See {args.output}/demo-report.json")
    output = Path(result["source"]).parent
    routes = result["checks"]["routes"]
    print(len(routes["cases"]), "routes and", len(routes["checkpoints"]), "checkpoints passed", flush=True)
    source = ProjectDocument(output / "source", validator)
    # The full design deliberately exceeds v5. Report the measurements
    # independently of whether the current shift passed its acceptance run.
    costs = budget(source, read_json(ROOT / "docs/winter-quarters-budget.json"))
    (output / "projected-budget.json").write_bytes(encoded(costs))
    proof = trial(output, runner, settings)
    if proof["status"] != "passed":
        raise SystemExit(f"Winter street failed. See {proof['report']}")
    print("Winter turn and independent doorway passed", flush=True)
    if args.shoreline:
        shoreline(output, settings)
        if args.windows:
            shoreline(output, settings, windows=True)
    if args.sdl:
        compare_sdl(routes, output / "sdl", settings)
    if args.windows:
        compare_windows(routes, output / "windows", validator, settings)


if __name__ == "__main__":
    main()
