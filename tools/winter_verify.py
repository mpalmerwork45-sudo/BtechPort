"""Build Winter Quarters and verify its playable routes on both planets."""

import argparse
import copy
import subprocess
from pathlib import Path

from app_runtime import binary, default_settings, ROOT
from authoring_contract import read_json
from authoring_scenarios import run as scenario
from bell_verify import compare_sdl, compare_windows
from campaign_demo import run
from campaign_source import build as compile_source
from cinder_verify import budget
from editor_model import ProjectDocument, encoded
from town_layouts import change_layout
from winter_maps import key
from winter_recipe import DEFAULT
from winter_routes import PIC, READ, see, pick, press, turn_to_clinic


def winter_street(doc):
    """Isolate the camera on the real released street without changing the package."""
    data=copy.deepcopy(doc.adventure)
    data["start"].update(map=key("post-yard"),event=key("end"))
    doc.replace_adventure(data)
    change_layout(doc,key("post-yard"))
    return doc


def planetary_overviews(document, output):
    """Render the composed maps with the discovery-map colours and check the coast."""
    from PIL import Image, ImageDraw
    from art_editing import DEFAULT_COLORS
    from world_review import Surface

    tiles = {tile["id"]: tile for tile in document.adventure["tiles"]}
    colours = {name: tile["mini_color"] for name, tile in tiles.items()}
    # A snowy cliff and a frozen inlet used to share the same overhead ink.
    # Test all joining masks, including the centre of a large terrain patch.
    for mask in range(16):
        ids = [key(f"{kind}-{mask}") for kind in ("lead", "scree", "scarp")]
        assert len({colours[tile] for tile in ids}) == 3
    palette = bytes.fromhex("".join(DEFAULT_COLORS))
    sheet = Image.new("RGB", (1024, 544), "#101726")
    draw = ImageDraw.Draw(sheet)
    for index, name in enumerate(("antias", "leden")):
        planet = Surface(document, key(name))
        assert (planet.width, planet.height) == (1024, 1024)
        pixels = bytearray()
        for y in range(planet.height):
            row = planet.row(y)
            rim = row if y in (0, planet.height - 1) else (row[0], row[-1])
            assert all(tiles[tile]["terrain"] == "water" for tile in rim), (name, y)
            pixels.extend(colours[tile] for tile in row)
        image = Image.frombytes("P", (planet.width, planet.height), bytes(pixels))
        image.putpalette(palette)
        image.save(output / f"{name}-overhead.png")
        sheet.paste(image.resize((512, 512), Image.Resampling.NEAREST).convert("RGB"),
                    (index * 512, 32))
        draw.text((index * 512 + 12, 9), name.upper(), fill="white")
    sheet.save(output / "two-planets.png")


def trial(output, runner, settings):
    doc = winter_street(ProjectDocument(output / "game", binary("btp-project")))
    steps = [see(world=key("leden"), phase="exploration"), PIC, *turn_to_clinic(),
             see(event=key("winter-call"), variable=key("chit"), value=0), PIC]
    winter=scenario(doc,dict(format="btp-author-scenario-v1",steps=steps),
                    output/"winter-approach",runner,settings)
    if winter["status"]!="passed":
        return winter
    # Match the same half-tile camera at the approach, bend, turn and sill
    # from a real new summer game. Preserve both sets of native 320x200 frames.
    summer=ProjectDocument(output/"game",doc.validator)
    walk=[press("accept"),press("accept"),pick("New game"),press("cancel"),READ,PIC,
          *turn_to_clinic(),see(event=key("clinic")),PIC]
    result=scenario(summer,dict(format="btp-author-scenario-v1",steps=walk),output/"summer-approach",runner,settings)
    if result["status"]=="passed":
        import json
        from PIL import Image
        from winter_maps import ORIGIN
        from winter_leden import ORIGIN as ICE
        summer_paths=sorted((output/"summer-approach").glob("step-*.ppm"))
        winter_paths=sorted((output/"winter-approach").glob("step-*.ppm"))
        assert len(summer_paths)==len(winter_paths)==5
        sheet=Image.new("RGB",(640,1000))
        for column,(folder,paths,offset) in enumerate((("summer-approach",summer_paths,ORIGIN),
                                                      ("winter-approach",winter_paths,ICE))):
            records=[json.loads(line) for line in (output/folder/"steps.jsonl").read_text().splitlines()]
            states={r["step"]:r["state"] for r in records if "step" in r}
            locations=[]
            for i,path in enumerate(paths):
                state=states[int(path.stem.split("-")[1])]
                locations.append(tuple(v-2*o for v,o in zip(state["world_at"],offset)))
                with Image.open(path) as image:
                    sheet.paste(image,(320*column,200*i))
            # These are local half-tiles. The entry prompt interrupts the
            # fourth left step a half-tile before the marked clinic threshold.
            assert locations == [(40, 92), (26, 92), (26, 82), (23, 82), (23, 82)]
        sheet.save(output/"paired-streets.png")
    return result


def linked_edit(output,validator):
    """Save and rebuild a linked street edit, undo both steps, then walk both original routes."""
    from authoring_service import revision
    folder=output/"layout-edit"
    doc=ProjectDocument(output/"source",validator)
    folder.mkdir()
    # Use the normal source editor. Keep the verified source pristine while this
    # private copy exercises durable Save, cross-session refresh and Undo.
    import shutil
    shutil.copytree(doc.root,folder/"source")
    doc=ProjectDocument(folder/"source",validator)
    baseline=doc.files();old=revision(doc)
    town=key("post-yard")
    data=copy.deepcopy(doc.adventure)
    home=next(m for m in data["maps"] if m["id"]==key("dry-creek"))
    winter=lambda:next(m for m in doc.adventure["maps"] if m["id"]==town)
    prior=copy.deepcopy(winter())
    x,y=18,44
    assert home["rows"][y][x].startswith(key("grass-"))
    home["rows"][y][x]=key("grass-2") if home["rows"][y][x]!=key("grass-2") else key("grass-1")
    doc.replace_adventure(data)
    assert winter()==prior
    change_layout(doc,town)
    assert winter()["rows"][y][x]!=prior["rows"][y][x]
    assert all(winter()[k]==prior[k] for k in ("overlays","entrances","origin"))
    doc.save()
    edited=ProjectDocument(folder/"source",validator)
    assert edited.adventure==doc.adventure and revision(edited)!=old
    first=compile_source(edited,folder/"changed")
    doc.undo();doc.undo();doc.save()
    restored=ProjectDocument(folder/"source",validator)
    assert restored.files()==baseline and revision(restored)==old
    final=compile_source(restored,folder/"restored")
    assert final["fingerprint"]==read_json(output/"build-report.json")["package_fingerprint"]
    assert first["fingerprint"]!=final["fingerprint"]
    (folder/"report.json").write_bytes(encoded(dict(status="passed",changed=first["fingerprint"],restored=final["fingerprint"])))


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
        for name in ("water-warning","field-equipment","shed-damage","leden-water"):
            assert (folder/f"{name}.btp").read_bytes()==(output/"shore-linux"/f"{name}.btp").read_bytes()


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
    if costs["status"]!="passed":
        raise SystemExit(f"Projected costs exceed the campaign allowance. See {output}/projected-budget.json")
    planetary_overviews(source, output)
    proof = trial(output, runner, settings)
    if proof["status"] != "passed":
        raise SystemExit(f"Winter street failed. See {proof['report']}")
    linked_edit(output,validator)
    print("Paired street approaches, local entrances and a saved city refresh/undo passed", flush=True)
    if args.shoreline:
        shoreline(output, settings)
        if args.windows:
            shoreline(output, settings, windows=True)
    if args.sdl:
        compare_sdl(routes, output / "sdl", settings)
    if args.windows:
        compare_windows(routes, output / "windows", validator, settings)
    # Keep the early chapter's save/replay coverage as the main story grows.
    from campaign_routes import run_routes
    from winter_routes import plan as first_shift
    regression = run_routes(source, first_shift(read_json(output/"recipe.json")),
                            output/"first-shift", runner, settings, compare=True)
    if regression["status"]!="passed":
        raise SystemExit(f"First shift or postal route failed. See {output}/first-shift/report.json")
    print(len(regression["cases"]), "first-shift and postal routes passed", flush=True)


if __name__ == "__main__":
    main()
