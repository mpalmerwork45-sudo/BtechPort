"""Build a private inspection trial with three deliberate visual defects."""

import argparse
import copy
import json
from pathlib import Path

from app_runtime import prepare_original
from art_editing import pixels, transform, write_pixels
from authoring_contract import read_json
from authoring_service import apply_batch
from chi_fidelity import create_folder
from district_demo import base_world
from district_recipe import EXAMPLE, compile_recipe
from editor_model import encoded
from editor_tiles import load_tiles
from editor_units import unit_sprite
from large_world_demo import ROOT, RUNNER
from tile_editing import copy_graphic
from visual_report import build, trace

INPUT = ROOT / "examples/authoring/visual"


def prepare(output, chi=False, settings=None):
    settings = settings or {}
    doc = base_world(output, chi)
    apply_batch(doc, compile_recipe(doc, read_json(ROOT / EXAMPLE)))
    content, adventure, art = (
        copy.deepcopy(doc.content),
        copy.deepcopy(doc.adventure),
        copy.deepcopy(doc.art),
    )
    source = next(
        t
        for t in adventure["tiles"]
        if t["id"] == ("frontier:road" if chi else "beacon:road")
    )
    road = copy_graphic(
        art,
        "visual",
        load_tiles(doc, settings),
        source["sheet"],
        source["graphic"],
        "Damaged road join",
    )
    road["id"] = "visual:road-image"
    # One opaque stripe deliberately breaks the road edge. The second frame
    # changes the stripe so checkpoint samples exercise actual animation.
    rows = pixels(road)
    for row in rows:
        row[0] = "ff00ffff"
    write_pixels(road, 0, rows)
    alternate = copy.deepcopy(rows)
    for row in alternate:
        row[0] = "ffff00ff"
    road["frames"].append(["".join(row) for row in alternate])
    road["frame_ticks"] = 2
    adventure["tiles"].append(
        dict(
            id="visual:road",
            sheet="package:art",
            graphic=road["id"],
            terrain="clear",
            mini_color=8,
        )
    )
    home = next(m for m in adventure["maps"] if m["id"] == "spur:home")
    home["rows"][13][13] = "visual:road"
    unit = next(m for m in content["mechs"] if m["id"] == "workshop:rook")
    image = unit_sprite(doc, settings, unit)
    image.update(
        id="visual:rook",
        name=("Original sprite Rook gait" if chi else "Rook gait")
        + " with a shifted frame",
    )
    if len(image["frames"]) == 4:
        image["frames"] = [copy.deepcopy(image["frames"][i % 4]) for i in range(16)]
    for _ in range(5):
        transform(image, "Nudge right", frame=6)
    art["images"].append(image)
    presentation = next(
        p for p in content["presentations"] if p["id"] == unit["presentation"]
    )
    presentation.update(source="package:art", image=image["id"])
    notes = json.loads(doc.metadata.get("EDITOR.json", b"{}"))
    notes.setdefault("tile_sources", {})[road["id"]] = dict(
        sheet=source["sheet"], graphic=source["graphic"]
    )
    if chi:
        notes["tile_sources"][image["id"]] = dict(sheet="chi:red-stinger", graphic=146)
    metadata = dict(doc.metadata)
    metadata["EDITOR.json"] = encoded(notes)
    manifest = dict(doc.manifest, graphics="graphics.json")
    doc.replace_all(content, adventure, art, manifest, metadata)
    doc.save()
    return doc


def verify(output, chi=False, settings=None, runner=RUNNER):
    settings = settings or {}
    doc = prepare(output, chi, settings)
    plan = read_json(INPUT / "plan.json")
    scenario = read_json(INPUT / "scenario.json")
    (Path(output) / "plan.json").write_bytes(encoded(plan))
    (Path(output) / "scenario.json").write_bytes(encoded(scenario))
    result = build(
        doc, scenario, INPUT, plan, Path(output) / "report", runner, settings
    )
    report = read_json(Path(result["report"]))
    if result["status"] != "passed":
        raise RuntimeError(str(result["warnings"]))
    problems = {finding["kind"]: finding for finding in report["findings"]}
    if any(problems[key]["status"] != "review" for key in ("seam", "sprite", "text")):
        raise RuntimeError("The report did not identify all three deliberate defects.")
    if not problems["text"]["validator"]:
        raise RuntimeError("The shared validator must refuse the overflowing draft.")
    if not any(frame["camera"]["plane"] == "event" for frame in report["frames"]):
        raise RuntimeError("The dialogue checkpoint was not captured.")
    # Confirm that runtime animation changes while the camera remains fixed.
    road = [frame for frame in report["frames"] if frame["shot"] == "road"]
    if (
        len(
            {
                (frame["camera"]["origin"][0], frame["camera"]["origin"][1])
                for frame in road
            }
        )
        != 1
    ):
        raise RuntimeError("The road sample unexpectedly moved its camera.")
    if len({frame["runtime_sha256"] for frame in road}) < 2:
        raise RuntimeError("The animated road did not change across captures.")
    walking = [frame for frame in report["frames"] if frame["shot"] == "walking"]
    if not any(frame["motion"] for frame in walking):
        raise RuntimeError("The walking overlay did not record movement.")
    if not any(
        any(
            unit["image"] == "visual:rook" and unit["frame"] == 6
            for unit in frame["camera"].get("units", [])
        )
        for frame in walking
    ):
        raise RuntimeError("The altered gait frame was not displayed during the walk.")
    first = road[0]
    cell = next(c for c in first["view"]["cells"] if c["tile"] == "visual:road")
    x, y, w, h = cell["clip"]
    sample = trace(Path(output) / "report", first["id"], [x + w // 2, y + h // 2])
    if sample["terrain"]["tile"] != "visual:road":
        raise RuntimeError("The pixel trace did not resolve the altered road tile.")
    report_summary = dict(
        status="passed",
        revision=result["revision"],
        frames=result["frames"],
        seam=problems["seam"],
        sprite=problems["sprite"],
        text=problems["text"],
        trace=sample,
        report=result["browser"],
    )
    (Path(output) / "summary.json").write_bytes(encoded(report_summary))
    return report_summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "Original DOS")
    parser.add_argument("--independent", action="store_true")
    args = parser.parse_args()
    output = create_folder(args.output, args.data)
    settings = {}
    if not args.independent:
        settings = dict(
            data=str(args.data.resolve()),
            **{
                k + "-data": str(output / (k + "-data.bin"))
                for k in ("dialogue", "combat", "world")
            },
        )
        prepare_original(settings)
    print(json.dumps(verify(output, not args.independent, settings), indent=2))


if __name__ == "__main__":
    main()
