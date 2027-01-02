"""Generate an isolated, deterministic pair of full-size campaign loading tests."""

import subprocess
from copy import deepcopy
from pathlib import Path
from time import perf_counter

from app_runtime import binary
from art_editing import new_image
from authoring_contract import read_json
from campaign_source import MAX_FILES, canonical, convert
from cinder_verify import budget
from editor_model import ProjectDocument, encoded
from world_editing import discovery_cells

SCOPE = Path(__file__).resolve().parents[1] / "docs/winter-quarters-budget.json"
RISK = ("events", "combat_groups", "combat_hooks", "tactical_units")
END = "trial:end"


def fill(a, kind, count, make):
    items = a.setdefault(kind, [])
    for n in range(len(items), count):
        items.append(dict(id=f"load:{kind}-{n}", **make(n)))


def projection(doc, totals):
    """Keep the range operational, including one live encounter at the high IDs."""
    a = deepcopy(doc.adventure)
    a["flags"] = [f"load:flag-{i}" for i in range(totals["flags"])]
    fill(
        a,
        "people",
        totals["people"],
        lambda i: dict(
            name=f"Pilot {i}", identity=f"actor:{i}", attributes=[9] * 3, skills=[2] * 7, weapon=4, armor=1
        ),
    )
    fill(a, "shops", totals["shops"], lambda i: dict(stock=["vehicles:galleon"]))
    fill(
        a,
        "objectives",
        totals["objectives"],
        lambda i: dict(title="Issue", text="Mark the docket.", initial="inactive"),
    )
    fill(
        a,
        "contracts",
        totals["contracts"],
        lambda i: dict(name="Loan", fee=0, pay=1, deduction=0, objective=a["objectives"][i]["id"]),
    )
    fill(a, "variables", totals["variables"], lambda i: dict(name="Due", type="boolean", initial=0))
    fill(
        a,
        "tiles",
        totals["tiles"],
        lambda i: dict(sheet="chi:land", graphic=64 + i % 4, terrain="clear", mini_color=2),
    )
    fill(
        a,
        "jigsaws",
        totals["jigsaws"],
        lambda i: dict(
            name="Test",
            rows=[
                [a["tiles"][100 + (i + x + 3 * y) % (len(a["tiles"]) - 100)]["id"] for x in range(8)]
                for y in range(8)
            ],
        ),
    )
    fill(
        a,
        "maps",
        totals["maps"],
        lambda i: dict(
            name=f"Site {i}",
            origin=[64 * (i % 12) + 64, 64 * (i // 12)],
            rows=[["trial:grass-0"] * 64 for _ in range(64)],
            overlays=[],
            entrances=[],
        ),
    )
    # Twenty-four city overlays and eight separate 64x64 interiors.
    fill(a, "worlds", totals["worlds"], lambda i: dict(name="Spare", patches=[]))
    for i, world in enumerate(a["worlds"]):
        world["cities"] = [m["id"] for m in a["maps"][i * 12 : (i + 1) * 12]]
        world["pieces"] = [
            [a["jigsaws"][(x + 128 * y + i) % len(a["jigsaws"])]["id"] for x in range(128)]
            for y in range(128)
        ]
    assert discovery_cells(a) == totals["discovery_cells"]
    fill(
        a,
        "world_actors",
        totals["world_actors"],
        lambda i: dict(
            name="Post",
            kind="post",
            world="trial:planet",
            tile="trial:wagon",
            period=1,
            stops=[[10 + i, 100]],
        ),
    )
    fill(a, "world_events", totals["world_events"], lambda i: dict(minute=1 + i, event=END))
    fill(
        a,
        "travel_links",
        totals["travel_links"],
        lambda i: dict(
            name="Trip",
            minutes=5,
            at=[12, 12],
            **{"from": a["worlds"][i % 2]["id"], "map": a["maps"][1 + 12 * (1 - i % 2)]["id"]},
        ),
    )
    fill(
        a,
        "regions",
        totals["regions"],
        lambda i: dict(
            name="Watch", world="trial:planet", rect=[i + 200, 200, 1, 1], enter=END, repeat="once"
        ),
    )
    fill(
        a,
        "terrain_changes",
        totals["terrain_changes"],
        lambda i: dict(name="Gate", world="trial:planet", rect=[i + 100, 120, 1, 1], tile="trial:road-70"),
    )

    def target(x, y, **props):
        return dict(kind="mech", definition="vehicles:galleon", at=[x, y], **props)

    fill(
        a,
        "encounters",
        totals["encounters"],
        lambda i: dict(map="trial:range", party_at=[20, 28], enemies=[target(60, 28)]),
    )
    fill(a, "tactical_units", totals["tactical_units"], lambda i: dict(name=f"Actor {i}", initial="ready"))
    added_encounters = a["encounters"][len(doc.adventure["encounters"]) :]
    first_group = len(a["combat_groups"])
    fill(
        a,
        "combat_groups",
        totals["combat_groups"],
        lambda i: dict(
            name="Detail",
            encounter=added_encounters[(i - first_group) % len(added_encounters)]["id"],
            affiliation="hostile",
            reserve=0,
            units=[],
        ),
    )
    # Distribute named actors across the new encounters, including the last
    # group. All of them have actual deployment points, even the high IDs.
    extra = a["combat_groups"][first_group:]
    for i, unit in enumerate(reversed(a["tactical_units"][len(doc.adventure["tactical_units"]) :])):
        team = extra[-1 - i % len(extra)]
        members = team["units"]
        members.append(target(50 + 3 * (len(members) % 4), 16 + 3 * (len(members) // 4), unit=unit["id"]))
    for team in extra:
        if not team["units"]:
            team["units"].append(target(50, 38))
    if a["schema_version"] >= 6:
        # Several detachments can share an encounter in the full projection.
        # Give every member a free deployment cell, including the saved high IDs.
        placed = {}
        for team in extra:
            encounter = team["encounter"]
            n = placed.get(encounter, 0)
            for member in team["units"]:
                member["at"] = [50 + 3 * (n % 4), 16 + 3 * (n // 4)]
                n += 1
            placed[encounter] = n
    last = extra[-1]["encounter"]
    fill(
        a,
        "combat_hooks",
        totals["combat_hooks"],
        lambda i: dict(encounter=last, when="round_end", round=i + 1, every=0, event=END, repeat="once"),
    )
    a["combat_hooks"][-1].update(when="start", event="trial:lane-start")
    for k in ("round", "every"):
        del a["combat_hooks"][-1][k]
    fill(
        a,
        "events",
        totals["events"],
        lambda i: dict(op="say", text="Test record.", portrait="none", next=END),
    )
    a["events"][-2] = dict(
        id="load:high-battle", op="battle", encounter=last, win=END, loss=END, flee=END, failure=END
    )
    a["events"][-1] = dict(id="load:last", op="reward", credits=7, next=a["events"][-2]["id"], failure=END)
    a["start"]["event"] = "load:last"
    return a


def art_load(doc, pixels):
    art = deepcopy(doc.art)
    images = art["images"]
    remaining = pixels - sum(im["width"] * im["height"] * len(im["frames"]) for im in images)
    # Use the real exercise sprites and add inexpensive blank screen frames.
    # Pixel count is exact. The shape mix and number of files are estimates.
    while remaining:
        width = min(320, remaining)
        height = min(200, remaining // width)
        images.append(new_image("load", images, "Blank", "screen", width, height))
        remaining -= width * height
    return art


def timed(command):
    begin = perf_counter()
    result = subprocess.run(command, capture_output=True, text=True, timeout=60)
    return result, round(1000 * (perf_counter() - begin), 2)


def boundary_cases(doc, bounded, limits):
    """Cheap small inputs for each *other* cost-sheet limit.

    Discovery cannot overflow independently. With three full planets and
    64 unplaced, maximally misaligned local maps the bound is 54,336 cells.
    """
    for name, limit in limits.items():
        if name in (*RISK, "discovery_cells", "art_pixels"):
            continue
        data = deepcopy(doc.adventure)

        def blank(i, side=8):
            return dict(
                id=f"load:world-{i}",
                name="Blank",
                cities=[],
                patches=[],
                pieces=[["trial:field"] * side for _ in range(side)],
            )

        error = "too many definitions"
        if name == "world_sectors_total":
            data["worlds"] += [blank(i, 128) for i in range(3)]
            error = "at most 768 sectors"
        elif name == "worlds":
            data[name] += [blank(i) for i in range(limit)]
            error = "at most 16 worlds"
        elif name == "flags":
            data[name] = [f"load:f{i}" for i in range(limit + 1)]
            error = "too many flags"
        else:
            if name == "objectives":
                error = "at most 128 objectives"
            template = bounded[name][-1]
            # IDs are scanned before the records. Keep maps and jigsaws small
            # so that this test reaches the bound, even on the largest array.
            if name == "maps":
                template = dict(template, rows=[["trial:grass-0"] * 8 for _ in range(8)])
            data[name] = [dict(template, id=f"load:n{i}") for i in range(limit + 1)]
        yield name, data, error
    # Two structural limits independent of the global group count.
    for name, reason in (
        ("named-reserve", "named unit needs one initial slot"),
        ("hostile-guide", "waypoints require a friendly or neutral actor"),
    ):
        data = deepcopy(doc.adventure)
        if name == "named-reserve":
            data["tactical_units"].append(dict(id="load:carry", name="Carry", initial="ready"))
            data["combat_groups"][-1]["units"][0]["unit"] = "load:carry"
        else:
            data["combat_groups"][3]["affiliation"] = "hostile"
        yield name, data, reason


def check_limits(doc, folder, bounded, limits):
    small = folder / "boundaries"
    doc.stage(small)
    reasons = {}
    for name, data, reason in boundary_cases(doc, bounded, limits):
        (small / (name + ".json")).write_bytes(canonical(data))
        reasons[name] = reason
    reasons["art_pixels"] = "graphics frame/total pixel budget exceeded"
    (small / "limits.txt").write_text(
        "".join(f"{name} {reason}\n" for name, reason in reasons.items()), encoding="ascii"
    )
    (small / "art_pixels.json").write_bytes(canonical(art_load(doc, limits["art_pixels"] + 1)))
    maximum = 3 * 128 * 128 + limits["maps"] * 9 * 9
    assert maximum < limits["discovery_cells"]
    return maximum


def capacity(doc, out):
    scope = read_json(SCOPE)
    assessment = budget(doc, scope)
    counts = scope["planned_total"]
    limits = {k: v["limit"] for k, v in assessment["capacity"].items()}
    assert {k for k, v in counts.items() if v > limits[k]} == set(RISK)
    target = {k: min(v, limits[k]) for k, v in counts.items()}
    bounded = projection(doc, target)
    full = projection(doc, counts)
    art = art_load(doc, target["art_pixels"])
    folder = out / "capacity"
    folder.mkdir()
    base = folder / "bounded"
    doc.stage(base)
    (base / "adventure.json").write_bytes(canonical(bounded))
    (base / "graphics.json").write_bytes(canonical(art))
    result, ms = timed([binary("btp-project"), "validate", base])
    if result.returncode:
        raise RuntimeError(result.stderr)
    print(result.stdout.strip(), ms, "ms")
    check = ProjectDocument(base, binary("btp-project"))
    actual = budget(check, scope)
    for name, row in actual["capacity"].items():
        assert row["chapter"] == target[name], (name, row)
    t = perf_counter()
    source = convert(check, folder / "bounded-source")
    convert_ms = round((perf_counter() - t) * 1000, 2)
    files = len(source.source_files())
    expected = files + sum(counts[k] - target[k] for k in RISK)
    report = dict(
        capacity=actual["capacity"],
        validate_ms=ms,
        convert_ms=convert_ms,
        source_files=files,
        projected_files=expected,
        file_limit=MAX_FILES,
        negative={},
    )
    # Keep rejected inputs for future positive tests. Share the same art
    # in each case. Do not write through links to the original project.
    for name in (*RISK, "projected"):
        dest = folder / name
        doc.stage(dest)
        data = full if name == "projected" else dict(bounded)
        if name != "projected":
            items = bounded[name]
            data[name] = items + [dict(items[-1], id="load:one-extra")]
        (dest / "adventure.json").write_bytes(canonical(data))
        (dest / "graphics.json").write_bytes(canonical(art))
        errors = []
        for _ in range(2):
            result, ms = timed([binary("btp-project"), "validate", dest])
            if result.returncode != 1 or "too many definitions" not in result.stderr:
                raise RuntimeError((name, result.returncode, result.stderr))
            errors.append(result.stderr.strip().split("adventure.json: ")[-1])
        assert errors[0] == errors[1]
        report["negative"][name] = errors[0]
    report["geometric_discovery_ceiling"] = check_limits(doc, folder, bounded, limits)
    (folder / "report.json").write_bytes(encoded(report))
    return report
