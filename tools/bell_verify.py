"""Optional extended checks of the shipped Bell Run recipe and its Windows replay."""

import argparse
from pathlib import Path

from app_runtime import binary, default_settings
from authoring_contract import read_json
from authoring_scenarios import DEFAULT_SEED, run_suite
from bell_recipe import DEFAULT
from bell_routes import GO, IDLE, RACKS, carry, complete_watch, funds, rescue, see, visit
from campaign_demo import run
from campaign_routes import run_routes
from editor_model import ProjectDocument, encoded


def sample(doc, params, output, runner, settings):
    # Use the same five seeds on each branch. Keep the loan and take two
    # consecutive watches without spending anything at the foundry.
    suite = dict(format="btp-author-suite-v1", cases=[])
    for name, fast in (("crew", True), ("steel", False)):
        steps = [
            *carry(params), *rescue(fast), GO, IDLE, *complete_watch(params),
            *visit("radio"), GO, *complete_watch(params, False),
            see(credits=funds(params), variable=RACKS, value=1 if fast else 2),
        ]
        scenario = dict(format="btp-author-scenario-v1", max_ticks=90000, steps=steps)
        path = output / (name + ".json")
        path.write_bytes(encoded(scenario))
        suite["cases"].append(dict(id=name, file=path.name, seeds=[DEFAULT_SEED, 2213581, 404657, 510506, 912345]))
    (output / "suite.json").write_bytes(encoded(suite))
    return run_suite(doc, suite, output, output / "samples", runner, settings)


def compare_windows(routes, output, validator, settings):
    from world_route_demo import windows_check

    output.mkdir()
    counts = {}
    for case in routes["cases"]:
        for mode in ("continuation", "uninterrupted"):
            key = case["id"] + "-" + mode
            path = Path(case[mode]["report"])
            linux, windows = path.parent, output / key
            staged = ProjectDocument(linux / "game", validator, recover=False)
            windows_check(staged, read_json(linux / "scenario.json"), windows,
                          dict(report=str(path)), settings, state_hashes=True)
            # Compare captures too. Matching state on its own would miss
            # rendering differences between the two frontends.
            frames = {p.name for p in linux.glob("*.ppm")}
            if "final.ppm" not in frames or frames != {p.name for p in windows.glob("*.ppm")}:
                raise RuntimeError(f"{key} capture list differs or is incomplete")
            for name in frames:
                if (linux / name).read_bytes() != (windows / name).read_bytes():
                    raise RuntimeError(f"{key} differs in {name}")
            counts[key] = len(frames)
            print(key, "matched", len(frames), "frames", flush=True)
    (output / "report.json").write_bytes(encoded(dict(status="passed", matched_frames=counts)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New private directory for builds and evidence")
    parser.add_argument("--windows", action="store_true", help="Also compare both route modes under Wine")
    args = parser.parse_args()
    settings = default_settings()
    settings.pop("player")
    params = read_json(DEFAULT)
    validator, runner = binary("btp-project"), binary("btp-author-playtest")
    result = run(params, args.output, validator, runner, binary("btp-author-analyze"), settings, checks=True)
    if result["status"] != "passed":
        raise SystemExit(f"Check failed. See {args.output}/demo-report.json")
    output = Path(result["source"]).parent
    doc = ProjectDocument(output / "source", validator)
    # Time the editor's focused mode separately from full replay comparison.
    focused = run_routes(doc, read_json(output / "routes.json"), output / "focused", runner,
                         settings, case_ids=["crew", "return"])
    print("Shared late checkpoint", focused["status"], focused["elapsed_seconds"], "seconds", flush=True)
    samples = sample(doc, params, output, runner, settings)
    print("Paired watches", samples["status"], samples["combat_samples"], flush=True)
    if args.windows:
        compare_windows(result["checks"]["routes"], output / "windows", validator, settings)
    return focused["status"] != "passed" or samples["status"] != "passed"


if __name__ == "__main__":
    raise SystemExit(main())
