"""Produce editable and playable campaigns from a recipe."""

from dataclasses import dataclass
from typing import Callable, Optional

import copy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from authoring_contract import AuthoringError, check, read_json
from authoring_service import revision
from campaign_routes import validate, run_routes
from campaign_source import canonical, convert, build as compile_source
from chi_import import output_path
from editor_model import ProjectDocument, encoded, create_project, EditorError
from unit_library import import_units

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "examples/adventure-demo"
PORTRAITS = ROOT / "content/updated/art"


@dataclass(frozen=True)
class CampaignRecipe:
    default: Path
    schema: dict
    units: tuple
    slots: tuple
    scripts: tuple
    credits: str
    key: Callable
    plan: Callable
    story: Callable
    maps: Callable
    notes: dict
    prepare: Optional[Callable] = None
    # Additional owned recipe inputs (such as title and interior artwork)
    # belong in the same reproduction record as the unit and portrait files.
    inputs: tuple = ()
    # A revised edition can start alongside an earlier personal project.
    # The package identity and content-specific save paths remain independent.
    launcher_folder: str = ""
    # Only forward recipe fields explicitly supported by this map builder.
    map_options: tuple = ()
    private_terrain: bool = False
    finish_document: Optional[Callable] = None

    def write_notes(self, doc):
        ledger = json.loads(doc.metadata["LIBRARY-SOURCES.json"])
        for name in ("SOURCE-README.md", "sources.json"):
            (doc.root / name).write_text(
                ledger[0]["provenance"]["documents"][name], encoding="utf-8"
            )
        (doc.root / "README.md").write_bytes(
            (self.default.parent / "BRIEF.md").read_bytes()
        )
        (doc.root / "CREDITS.md").write_text(
            self.credits,
            encoding="utf-8",
        )
        (doc.root / "LICENSE.md").write_text(
            "See CREDITS.md for separate data terms.\n\n"
            + (ROOT / "LICENSE").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    def compose(self, params, folder, validator):
        doc = create_project(
            TEMPLATE, folder, params["package_id"], params["title"], validator
        )
        import_units(doc, [read_json(path) for path in self.units], validate=False)
        art = copy.deepcopy(doc.art)
        a = self.story(params)
        a.update(self.maps(art, **{k: params[k] for k in self.map_options if k in params}))
        content = copy.deepcopy(doc.content)
        if self.prepare:
            self.prepare(content)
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
        for slot in self.slots:
            path = slot + ".anm"
            manifest["assets"].append(
                dict(id=self.key("portrait-" + slot), slot=slot, file=path)
            )
            metadata[path] = (PORTRAITS / path).read_bytes()
        editor = dict(event_descriptions={self.key(k): v for k, v in self.notes.items()})
        if self.private_terrain:
            # Carry the dependency through modular sources and local rebuilds.
            # Both distribution guards reject original-derived payloads.
            editor["terrain_source"] = dict(origin="original-derived", source="CHI DOS 1.03")
        metadata["EDITOR.json"] = encoded(editor)
        # Start modules in the same key order the compiler hands back to the
        # editor. Otherwise saving an edit then undoing it changes source bytes
        # even when the rebuilt game itself is identical.
        content, a, art, manifest = json.loads(canonical([content, a, art, manifest]))
        doc.replace_all(content, a, art, manifest, metadata)
        if self.finish_document:
            self.finish_document(doc)
        doc.save()
        self.write_notes(doc)
        return ProjectDocument(folder, validator)

    def expand(self, params, output, validator):
        check(params, self.schema)
        routes = self.plan(params)
        validate(routes)
        output = output_path(
            output, TEMPLATE, self.default.parent, self.units[0].parent, PORTRAITS
        )
        if output.exists():
            raise AuthoringError(
                "recipe.output",
                "Choose a new build directory. Existing files are preserved.",
            )
        output.mkdir(parents=True, mode=0o700)
        (output / "recipe.json").write_bytes(encoded(params))
        (output / "routes.json").write_bytes(encoded(routes))
        with TemporaryDirectory(dir=output) as draft:
            doc = self.compose(params, Path(draft) / "draft", validator)
            return convert(doc, output / "source")

    def build(self, params, output, validator):
        source = self.expand(params, output, validator)
        output = source.root.parent
        compiled = compile_source(source, output / "game")
        inputs = (
            [
                TEMPLATE / name
                for name in ("project.json", "adventure.json", "content.json")
            ]
            + list(self.units)
            + [PORTRAITS / (slot + ".anm") for slot in self.slots]
        )
        inputs.extend([ROOT / "LICENSE", self.default.parent / "BRIEF.md", *self.inputs])
        inputs.extend(
            ROOT / "tools" / name
            for name in (
                *self.scripts,
                "authored_recipe.py",
                "campaign_terrain.py",
                "landmark_art.py",
            )
        )
        evidence = dict(
            format="btp-recipe-build-v1",
            recipe=params,
            revision=revision(source),
            package_fingerprint=compiled["fingerprint"],
            inputs={
                str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest()
                for f in inputs
            },
            validator_sha256=hashlib.sha256(Path(validator).read_bytes()).hexdigest(),
            maps=len(source.adventure["maps"]),
            events=len(source.adventure["events"]),
            dependencies=dict(
                requires=source.manifest["requires"], original_assets_included=self.private_terrain
            ),
        )
        (output / "build-report.json").write_bytes(encoded(evidence))
        return source, evidence

    def launcher_project(self, state_dir, validator):
        """Create a user's own modules once. Never regenerate a damaged or edited copy."""
        from project_lock import project_lock

        root = output_path(Path(state_dir) / "campaigns" / (self.launcher_folder or self.default.parent.name))
        source = root / "source"
        with project_lock(root):
            if not root.exists():
                if not Path(validator).is_file():
                    raise EditorError(
                        "Build the application first using the button in the launcher."
                    )
                root.parent.mkdir(parents=True, exist_ok=True)
                # Publish the complete source, notes and its matching route plan
                # together. Keep compiled play versions with their own saves.
                with TemporaryDirectory(
                    dir=root.parent, prefix=".campaign-"
                ) as temporary:
                    folder = Path(temporary) / "project"
                    self.expand(read_json(self.default), folder, validator)
                    if root.exists():
                        raise EditorError(
                            "The campaign folder was created elsewhere. Try opening it again."
                        )
                    folder.rename(root)
            if not (source / "SOURCE.json").is_file():
                raise EditorError(
                    f"Existing campaign folder preserved. No SOURCE.json in {source}. Use Choose project to open another copy."
                )
        return source

    def verify(self, doc, output, runner, analyzer, settings, cancelled=lambda: False):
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
        source, other = self.build(
            read_json(output / "recipe.json"), output / "reproduction", doc.validator
        )
        for field in ("revision", "package_fingerprint", "inputs"):
            if base[field] != other[field]:
                raise AuthoringError(
                    "recipe.reproduction", "Second clean build differs in " + field
                )
        if (
            doc.files() != source.files()
            or (output / "routes.json").read_bytes()
            != (output / "reproduction/routes.json").read_bytes()
        ):
            raise AuthoringError(
                "recipe.reproduction",
                "Second clean build differs in gameplay, metadata or inputs.",
            )
        if self.private_terrain:
            # A private jigsaw build must be refused by the distribution guard.
            try:
                directory(output / "game", inventory=False)
            except EditorError as error:
                if "original-derived/unknown payload in distribution: EDITOR.json" not in str(error):
                    raise
                audit = dict(status="private", distribution="blocked", reason=str(error))
            else:
                raise AuthoringError("recipe.provenance", "Private terrain was not marked.")
        else:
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
