"""Build the chapter twice, cost its scope and compare full play with resumptions."""

import argparse
from pathlib import Path

from app_runtime import binary, default_settings
from authoring_contract import read_json
from authoring_inspect import summary
from bell_verify import compare_sdl, compare_windows
from campaign_demo import run
from cinder_recipe import DEFAULT
from editor_model import ProjectDocument, encoded


def budget(doc, scope):
    """Compare whole-game totals, including this chapter, to the selected runtime."""
    if scope.get("format") != "btp-campaign-budget-v1":
        raise ValueError("Expected a btp-campaign-budget-v1 document")
    live = summary(doc, doc.validator)["capacity"]
    rows = {}
    for name, total in scope["planned_total"].items():
        data = live[name]
        if type(total) is not int or total < 0:
            raise ValueError(f"Invalid total for {name}")
        rows[name] = dict(
            chapter=data["used"],
            planned=total,
            limit=data["limit"],
            reserve=data["limit"] - total,
            fits=data["used"] <= total <= data["limit"],
        )
    return dict(
        status="passed" if all(r["fits"] for r in rows.values()) else "failed",
        project=doc.manifest["package_id"],
        format=doc.adventure["format"],
        capacity=rows,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, required=True, help="New private folder for evidence"
    )
    parser.add_argument(
        "--sdl",
        action="store_true",
        help="Replay ordinary recorded keys in the SDL player",
    )
    parser.add_argument(
        "--windows", action="store_true", help="Compare states and frames under Wine"
    )
    args = parser.parse_args()
    validator = binary("btp-project")
    settings = default_settings()
    settings.pop("player")
    result = run(
        read_json(DEFAULT),
        args.output,
        validator,
        binary("btp-author-playtest"),
        binary("btp-author-analyze"),
        settings,
        checks=True,
    )
    if result["status"] != "passed":
        raise SystemExit(f"See {args.output}/demo-report.json for the failure")
    root = Path(result["source"]).parent
    doc = ProjectDocument(root / "source", validator)
    costs = budget(doc, read_json(DEFAULT.with_name("scope.json")))
    (root / "budget.json").write_bytes(encoded(costs))
    for name, counts in costs["capacity"].items():
        print(
            f"{name:24} chapter {counts['chapter']:5}    planned {counts['planned']:5} / {counts['limit']:5}",
            flush=True,
        )
    if costs["status"] != "passed":
        raise SystemExit("Revise the campaign plan or its runtime capacity.")
    routes = result["checks"]["routes"]
    print(
        len(routes["checkpoints"]),
        "saves and",
        len(routes["cases"]),
        "compared routes passed",
        flush=True,
    )
    for issue in result["checks"]["diagnostics"]:
        print(issue["code"], issue.get("object_id"), issue["message"], flush=True)
    if args.sdl:
        compare_sdl(routes, root / "sdl", settings)
    if args.windows:
        compare_windows(routes, root / "windows", validator, settings)


if __name__ == "__main__":
    main()
