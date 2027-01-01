"""Compare retained Linux checkpoint captures with the Windows player under Wine."""

import argparse
import json
from pathlib import Path

from authoring_contract import read_json
from chi_import import output_path
from editor_model import ProjectDocument, encoded
from large_world_demo import VALIDATOR
from world_route_demo import windows_check


def compare(folder, output, settings=None):
    folder = Path(folder).resolve()
    report = read_json(folder / "report.json")
    output = output_path(output, folder)
    if output.exists():
        raise ValueError("Choose a fresh Windows comparison directory.")
    output.mkdir(parents=True, mode=0o700)
    doc = ProjectDocument(folder / "route/game", VALIDATOR)
    results = []
    for shot in dict.fromkeys(frame["shot"] for frame in report["frames"]):
        original = folder / ("sample-" + shot)
        scenario = read_json(original / "scenario.json")
        result = windows_check(
            doc,
            scenario,
            output / shot,
            dict(report=original / "report.json"),
            settings or {},
        )
        linux = [
            json.loads(line)
            for line in (original / "steps.jsonl").read_text().splitlines()
        ]
        windows = [
            json.loads(line)
            for line in (output / shot / "steps.jsonl").read_text().splitlines()
        ]
        left = [item for item in linux if "visual" in item]
        right = [item for item in windows if "visual" in item]
        if len(left) != len(right) or not left:
            raise RuntimeError("Capture count differs for " + shot)
        for before, after in zip(left, right):
            name = "step-%03d.ppm" % before["step"]
            if (
                before["visual"] != after["visual"]
                or (original / name).read_bytes() != (output / shot / name).read_bytes()
            ):
                raise RuntimeError(
                    "Camera metadata or pixels differ for " + shot + " " + name
                )
        results.append(
            dict(
                shot=shot,
                frames=len(left),
                ticks=result["ticks"],
                state_and_save="identical",
                camera_and_pixels="identical",
            )
        )
    summary = dict(status="passed", revision=report["revision"], shots=results)
    (output / "report.json").write_bytes(encoded(summary))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    for key in ("data", "dialogue-data", "combat-data", "world-data"):
        parser.add_argument("--" + key, type=Path)
    args = parser.parse_args()
    settings = {
        key: str(getattr(args, key.replace("-", "_")))
        for key in ("data", "dialogue-data", "combat-data", "world-data")
        if getattr(args, key.replace("-", "_"))
    }
    print(json.dumps(compare(args.report, args.output, settings), indent=2))


if __name__ == "__main__":
    main()
