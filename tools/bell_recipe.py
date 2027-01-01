"""Build The Bell Run entirely from shipped authoring inputs. No DOS reads."""

import copy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from authoring_contract import AuthoringError, check, integer, obj, read_json
from authoring_service import revision
from bell_maps import key, maps
from bell_story import story, NOTES
from bell_routes import plan
from campaign_routes import validate, run_routes
from campaign_source import canonical, convert, build as compile_source
from chi_import import output_path
from editor_model import ProjectDocument, encoded, create_project, EditorError
from unit_library import import_units

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "examples/authoring/bell-run/recipe.json"
FORMAT = "btp-bell-run-recipe-v1"
FIELDS = dict(
    format={"const": FORMAT},
    package_id=dict(type="string", pattern=r"^[a-z][a-z0-9-]{0,30}$"),
    title=dict(type="string", minLength=1, maxLength=80),
    starting_credits=integer(100, 100000),
    delivery_pay=integer(1000, 100000),
    repair_cost=integer(1, 400),
    hold_rounds=integer(5, 9),
)
SCHEMA = obj(FIELDS, FIELDS)
SLOTS = ("training", "comstar", "hospital", "inventor")
TEMPLATE = ROOT / "examples/adventure-demo"
UNITS = tuple(ROOT / "examples/authoring/units" / f"{name}.json" for name in ("jenner", "phoenix-hawk"))
PORTRAITS = ROOT / "content/updated/art"


def describe():
    return dict(
        id="bell-run",
        format=FORMAT,
        schema=SCHEMA,
        example=str(DEFAULT.relative_to(ROOT)),
        brief="examples/authoring/bell-run/BRIEF.md",
        components=[
            "Bellwater and Eastport on Vesper",
            "Morrow Quay and Number Nine",
            "Repeatable defence of the east wall",
        ],
        boundary="The recipe tunes the account and watch length. All maps, dialogue, units and objectives are editable in source.",
        dependency="chi-original-dos-1.03 for checks and play. Original files supplied separately.",
        commands=[
            "recipe list",
            "recipe build --file RECIPE --output NEW_DIRECTORY [--check] [--play]",
        ],
    )


def write_notes(doc):
    ledger = json.loads(doc.metadata["LIBRARY-SOURCES.json"])
    for name in ("SOURCE-README.md", "sources.json"):
        (doc.root / name).write_text(ledger[0]["provenance"]["documents"][name], encoding="utf-8")
    (doc.root / "README.md").write_bytes((DEFAULT.parent / "BRIEF.md").read_bytes())
    (doc.root / "CREDITS.md").write_text(
        """# The Bell Run

Original fan campaign created with AI assistance, continuing the project's work
with Sol 6.1 and Astra. The independent engine builds on the reverse engineering
credited in the BtechPort README, especially UnBattletech. It uses no original
game source code. Supply CHI DOS 1.03 separately for the graphics, font and sound.

The dispatcher, operator, clinician and engineer use the project's Updated
building portraits. Tank and dish drawings come from the project's terrain
trial. The Frontier editor template supplies the Rook and basis of the Cutter.
These are fictional units for the scenario.

The Jenner and Phoenix Hawk adapt the MegaMek mm-data contributors' numeric
records under CC BY-NC-SA 4.0. See SOURCE-README.md and sources.json for the
wider source roster and LIBRARY-SOURCES.json for the imported records. Their
licence is separate from the GPL-3.0-only scenario and project artwork.
""",
        encoding="utf-8",
    )
    (doc.root / "LICENSE.md").write_text(
        "See CREDITS.md for separate data terms.\n\n" + (ROOT / "LICENSE").read_text(encoding="utf-8"),
        encoding="utf-8",
    )


def compose(params, folder, validator):
    doc = create_project(TEMPLATE, folder, params["package_id"], params["title"], validator)
    import_units(doc, [read_json(path) for path in UNITS], validate=False)
    art = copy.deepcopy(doc.art)
    a = story(params)
    a.update(maps(art))
    content = copy.deepcopy(doc.content)
    # A light harassment unit. Let the defenders take attrition over several
    # rounds even though the scouts have a low chance of disabling a Hawk.
    cutter = copy.deepcopy(next(m for m in content["mechs"] if m["id"] == "workshop:rook"))
    cutter.update(
        id=key("cutter"),
        name="Cutter picket",
        label="Cutter",
        presentation="workshop:reverse-leg",
    )
    cutter["loadout"] = [
        dict(weapon="workshop:cool-beam", location=arm, ammunition=0) for arm in ("left_arm", "right_arm")
    ]
    cutter["armor"] = dict.fromkeys(cutter["armor"], 4)
    cutter["structure"] = dict.fromkeys(cutter["structure"], 4)
    content["mechs"].append(cutter)
    manifest = dict(
        doc.manifest,
        graphics="graphics.json",
        assets=[],
        gameplay=dict(
            format="btp-gameplay-v1",
            combat_default="enhanced",
            movement_steps=1,
            combat_speed=1,
            outtakes=1,
        ),
    )
    metadata = dict(doc.metadata)
    for slot in SLOTS:
        path = slot + ".anm"
        manifest["assets"].append(dict(id=key("portrait-" + slot), slot=slot, file=path))
        metadata[path] = (PORTRAITS / path).read_bytes()
    metadata["EDITOR.json"] = encoded(dict(event_descriptions={key(k): v for k, v in NOTES.items()}))
    # Start modules in the same key order the compiler hands back to the
    # editor. Otherwise saving an edit then undoing it changes source bytes
    # even when the rebuilt game itself is identical.
    content, a, art, manifest = json.loads(canonical([content, a, art, manifest]))
    doc.replace_all(content, a, art, manifest, metadata)
    doc.save()
    write_notes(doc)
    return ProjectDocument(folder, validator)


def expand(params, output, validator):
    check(params, SCHEMA)
    routes = plan(params)
    validate(routes)
    output = output_path(output, TEMPLATE, DEFAULT.parent, UNITS[0].parent, PORTRAITS)
    if output.exists():
        raise AuthoringError(
            "recipe.output",
            "Choose a new build directory. Existing files are preserved.",
        )
    output.mkdir(parents=True, mode=0o700)
    (output / "recipe.json").write_bytes(encoded(params))
    (output / "routes.json").write_bytes(encoded(routes))
    with TemporaryDirectory(dir=output) as draft:
        doc = compose(params, Path(draft) / "draft", validator)
        return convert(doc, output / "source")


def build(params, output, validator):
    source = expand(params, output, validator)
    output = source.root.parent
    compiled = compile_source(source, output / "game")
    inputs = (
        [TEMPLATE / name for name in ("project.json", "adventure.json", "content.json")]
        + list(UNITS)
        + [PORTRAITS / (slot + ".anm") for slot in SLOTS]
    )
    inputs.extend([ROOT / "LICENSE", DEFAULT.parent / "BRIEF.md"])
    inputs.extend(
        ROOT / "tools" / name
        for name in (
            "bell_maps.py",
            "bell_story.py",
            "bell_recipe.py",
            "bell_routes.py",
            "landmark_art.py",
        )
    )
    evidence = dict(
        format="btp-recipe-build-v1",
        recipe=params,
        revision=revision(source),
        package_fingerprint=compiled["fingerprint"],
        inputs={str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs},
        validator_sha256=hashlib.sha256(Path(validator).read_bytes()).hexdigest(),
        maps=len(source.adventure["maps"]),
        events=len(source.adventure["events"]),
        dependencies=dict(requires=source.manifest["requires"], original_assets_included=False),
    )
    (output / "build-report.json").write_bytes(encoded(evidence))
    return source, evidence


def launcher_project(state_dir, validator):
    """Create a user's own modules once. Never regenerate a damaged or edited copy."""
    from project_lock import project_lock

    root = output_path(Path(state_dir) / "campaigns" / "bell-run")
    source = root / "source"
    with project_lock(root):
        if not root.exists():
            if not Path(validator).is_file():
                raise EditorError("Build the application first using the button in the launcher.")
            root.parent.mkdir(parents=True, exist_ok=True)
            # Publish the complete source, notes and its matching route plan
            # together. Keep compiled play versions with their own saves.
            with TemporaryDirectory(dir=root.parent, prefix=".bell-") as temporary:
                folder = Path(temporary) / "project"
                expand(read_json(DEFAULT), folder, validator)
                if root.exists():
                    raise EditorError("The campaign folder was created elsewhere. Try opening it again.")
                folder.rename(root)
        if not (source / "SOURCE.json").is_file():
            raise EditorError(
                f"Existing campaign folder preserved. No SOURCE.json in {source}. Use Choose project to open another copy."
            )
    return source


def verify(doc, output, runner, analyzer, settings, cancelled=lambda: False):
    """Check a fresh independent expansion, then exercise saves and uninterrupted play."""
    from campaign_demo import dependencies
    from authoring_analysis import analyze
    from release_guard import directory

    missing = dependencies(settings)
    if missing:
        return dict(status="failed", diagnostics=missing)
    if cancelled():
        return dict(status="cancelled")
    base = read_json(output / "build-report.json")
    source, other = build(read_json(output / "recipe.json"), output / "reproduction", doc.validator)
    for field in ("revision", "package_fingerprint", "inputs"):
        if base[field] != other[field]:
            raise AuthoringError("recipe.reproduction", "Second clean build differs in " + field)
    if (
        doc.files() != source.files()
        or (output / "routes.json").read_bytes() != (output / "reproduction/routes.json").read_bytes()
    ):
        raise AuthoringError(
            "recipe.reproduction", "Second clean build differs in gameplay, metadata or inputs."
        )
    audit = directory(output / "game", inventory=False)
    if cancelled():
        return dict(status="cancelled")
    lint = analyze(doc, analyzer, settings, output=output / "analysis.json")
    if lint["status"] == "failed" or not lint["navigation"]:
        return dict(status="failed", diagnostics=lint["diagnostics"])
    routes = run_routes(
        doc,
        read_json(output / "routes.json"),
        output / "verification",
        runner,
        settings,
        compare=True,
        cancelled=cancelled,
    )
    return dict(
        status=routes["status"],
        diagnostics=lint["diagnostics"],
        provenance=audit,
        reproduction=dict(identical=True, fingerprint=other["package_fingerprint"]),
        routes=routes,
        report=str(output / "verification/report.json"),
    )
