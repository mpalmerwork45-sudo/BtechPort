"""Roster editor document operations; game semantics belong to btp-project.

Edits are staged in a private package and validated by the same C loader as
the player. Saving replaces only the definition file after validation. The
open snapshot also detects external edits, including changes to maps/assets.
"""
from __future__ import annotations

import copy
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from contextlib import contextmanager


class EditorError(Exception):
    pass


def run_validator(tool: Path, directory: Path) -> str:
    try:
        process = subprocess.run([str(tool.resolve()), "validate", str(directory.resolve())],
                                 capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise EditorError(f"Cannot run the shared validator: {exc}") from exc
    if process.returncode:
        raise EditorError(process.stderr.strip() or process.stdout.strip())
    return process.stdout.strip()


def child(root: Path, relative: str) -> Path:
    # Defense in depth for the file copier, independently of C validation.
    parts = relative.split("/")
    if not parts or any(not p or p in (".", "..") or "\\" in p or ":" in p for p in parts):
        raise EditorError(f"Unsafe project path: {relative}")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise EditorError(f"Symlink is not a package file: {relative}")
    if not path.resolve().is_relative_to(root.resolve()):
        raise EditorError(f"Path leaves project: {relative}")
    return path


def references(manifest: dict) -> list[str]:
    return list(dict.fromkeys(["project.json", manifest["definitions"],
        *([manifest["adventure"]] if "adventure" in manifest else []),
        *([manifest["presentation"]] if "presentation" in manifest else []),
        *([manifest["graphics"]] if "graphics" in manifest else []),
        *([manifest["campaign"]] if "campaign" in manifest else []),
        *([manifest["chi_spatial"]] if "chi_spatial" in manifest else []),
        *([manifest["chi_presentation"]] if "chi_presentation" in manifest else []),
        *([manifest["chi_scripts"]] if "chi_scripts" in manifest else []),
        *([manifest["chi_services"]] if "chi_services" in manifest else []),
        *([manifest["chi_missions"]] if "chi_missions" in manifest else []),
        *([manifest["chi_bridge"]] if "chi_bridge" in manifest else []),
        *([manifest["chi_events"]] if "chi_events" in manifest else []),
        *manifest.get("resources", []),
        *[script["file"] for script in manifest.get("scripts", [])],
        *[asset["file"] for asset in manifest["assets"]],
        *([manifest["title_audio"]["file"]] if "title_audio" in manifest else [])]))


def play_revision(manifest, files):
    """Keep legacy launch paths. The optional title's declared hash is already
    in project.json, so unplugging the audio cannot hide an existing slot."""
    music=manifest.get("title_audio",{}).get("file")
    h=hashlib.sha256()
    for name in references(manifest):
        if name!=music:
            h.update(files[name])
    return h.hexdigest()


def encoded(value: dict) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=True) + "\n").encode("ascii")


AUTHORING_RECEIPTS = 'AUTHORING.json'
METADATA_FILES = ('LIBRARY-SOURCES.json', 'EDITOR.json', AUTHORING_RECEIPTS,
                  'campaign.json', 'IMPORT.json', 'CHI-TILES.json', 'chi-spatial.json', 'chi-presentation.json', 'chi-scripts.json', 'chi-services.json', 'chi-missions.json', 'chi-bridge.json', 'chi-events.json')


def needs_original(manifest):
    """Only external CHI dependencies require machine-wide player setup."""
    return manifest['requires'] not in ('none', 'chi-local-dos-1.03')


def resource_settings(document, settings):
    """Preview the imported project's resources, including modular sources."""
    value=dict(settings)
    if document.manifest.get('requires')=='chi-local-dos-1.03':
        name='chi/MAP1.MTP'
        if document.source is not None:name=document.source.index['files'][name]
        folder=child(document.root,name).parent
        value['data']=str(folder)
        for key,name in [('dialogue','talk-data.bin'),('combat','combat-data.bin'),('world','world-data.bin')]:
            value[key+'-data']=str(folder/name)
    return value


class ProjectDocument:
    def __init__(self, directory: Path, validator: Path, recover=True):
        self.root, self.validator = directory.resolve(), validator.resolve()
        if recover:
            if child(self.root, '.btp-editor-transaction.json').exists():
                from project_lock import project_lock
                with project_lock(self.root): self.recover(self.root)
        elif child(self.root, '.btp-editor-transaction.json').exists():
            raise EditorError('Interrupted save needs recovery; open the project in the editor before inspecting it.')
        self.source = None
        if child(self.root, 'SOURCE.json').exists():
            from campaign_source import CampaignSource, SourceError
            if child(self.root, 'project.json').exists():
                raise SourceError('Both SOURCE.json and project.json exist. Keep compiled packages in a separate directory.')
            self.source = CampaignSource(self.root)
            self.snapshot = dict(self.source.package)
            with tempfile.TemporaryDirectory(prefix='btp-source-validate-') as temporary:
                for name,data in self.snapshot.items():
                    path=child(Path(temporary),name);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
                try:run_validator(self.validator,Path(temporary))
                except EditorError as error:raise self.source.locate_error(error) from error
            self.manifest = json.loads(self.snapshot['project.json'])
        else:
            run_validator(self.validator, self.root)
            self.manifest = json.loads((self.root / "project.json").read_bytes())
            music = self.manifest.get("title_audio", {}).get("file")
            self.snapshot = {name: child(self.root, name).read_bytes() for name in references(self.manifest)
                             if name != music or child(self.root, name).is_file()}
        # Attribution travels through history/save/export, without becoming
        # a runtime dependency or part of the game's content fingerprint.
        for name in METADATA_FILES:
            metadata=child(self.root,name)
            if self.source is None and metadata.exists():self.snapshot[name]=metadata.read_bytes()
        self.metadata = {name: data for name, data in self.snapshot.items() if name in METADATA_FILES}
        self.content = json.loads(self.snapshot[self.manifest["definitions"]])
        self.adventure = json.loads(self.snapshot[self.manifest["adventure"]]) if "adventure" in self.manifest else None
        if 'chi_spatial' in self.manifest:
            from chi_spatial import projection
            self.adventure=projection(json.loads(self.snapshot[self.manifest['chi_spatial']]))
        self.art = (json.loads(self.snapshot[self.manifest["graphics"]]) if "graphics" in self.manifest
                    else dict(format="btp-art-v1", schema_version=1, images=[], bindings=[]))
        self.saved = copy.deepcopy(self.content)
        self.saved_adventure = copy.deepcopy(self.adventure)
        self.saved_art = copy.deepcopy(self.art)
        self.saved_manifest = copy.deepcopy(self.manifest)
        self.saved_metadata = copy.deepcopy(self.metadata)
        self.undo_stack: list[dict] = []
        self.redo_stack: list[dict] = []
        self.undo_labels, self.redo_labels = [], []
        self.revision = 0
        self._command_depth = 0
        self._command_label = None

    @contextmanager
    def command(self, label=None):
        """Group one user action, including nested forms, into one undo step.

        No Tk objects or listeners live on the document: worker snapshots and
        recovery can safely copy it. Failed actions restore the in-memory state.
        """
        if self._command_depth:
            yield
            return
        before = (self.content, self.adventure, self.art, self.manifest, self.metadata)
        history = (list(self.undo_stack), list(self.redo_stack), list(self.undo_labels), list(self.redo_labels))
        revision = self.revision
        self._command_depth, self._command_label = 1, label
        try:
            yield
        except Exception:
            self.content, self.adventure, self.art, self.manifest, self.metadata = before
            self.undo_stack, self.redo_stack, self.undo_labels, self.redo_labels = history
            self.revision = revision
            raise
        finally:
            self._command_depth, self._command_label = 0, None

    def edit_label(self, content, adventure, art, manifest, metadata):
        if art != self.art: return 'Edit artwork'
        if content != self.content: return 'Edit unit definitions'
        if adventure != self.adventure:
            for key, label in [('maps','Edit map'), ('world','Edit world'), ('worlds','Edit planet'),
                               ('jigsaws','Edit jigsaw'), ('events','Edit event'), ('people','Edit character'),
                               ('regions','Edit mission region'), ('variables','Edit mission variable'), ('objectives','Edit objective'),
                               ('shops','Edit shop'), ('start','Edit starting party')]:
                if (adventure or {}).get(key) != (self.adventure or {}).get(key): return label
            return 'Edit adventure'
        return 'Edit authoring metadata' if metadata != self.metadata else 'Edit package'

    @property
    def dirty(self) -> bool:
        return (self.content != self.saved or self.adventure != self.saved_adventure
                or self.art != self.saved_art or self.manifest != self.saved_manifest or self.metadata != self.saved_metadata)

    def worker_copy(self):
        """An independent candidate without copying forty discarded Undo states.

        Workers need current content and disk/source baselines, never editor
        history. Supplying empty histories to deepcopy avoids traversing them
        in the first place; every other mutable document field stays isolated.
        This is not used for transaction rollback, which retains full history.
        """
        history=('undo_stack','redo_stack','undo_labels','redo_labels')
        candidate=copy.deepcopy(self,{id(getattr(self,key)):[] for key in history})
        candidate._command_depth=0;candidate._command_label=None
        return candidate

    def replace(self, content: dict) -> None:
        self.replace_both(content, self.adventure)

    def replace_adventure(self, adventure: dict) -> None:
        self.replace_both(self.content, adventure)

    def replace_both(self, content, adventure):
        self.replace_all(content, adventure, self.art, self.manifest)

    def replace_art(self, art, adventure=None,metadata=None):
        manifest = copy.deepcopy(self.manifest)
        if "graphics" not in manifest:
            name = "graphics.json"
            if name not in self.snapshot and child(self.root, name).exists():
                raise EditorError("graphics.json already exists outside this project's declarations. Rename it or declare it before editing graphics.")
            manifest["graphics"] = name
        self.replace_all(self.content, self.adventure if adventure is None else adventure, art, manifest,metadata)

    def replace_all(self, content, adventure, art, manifest, metadata=None):
        metadata = self.metadata if metadata is None else metadata
        if (content, adventure, art, manifest, metadata) != (self.content, self.adventure, self.art, self.manifest, self.metadata):
            label = self._command_label or self.edit_label(content, adventure, art, manifest, metadata)
            # Only the first replacement in a command records the previous state.
            if self._command_depth != 2:
                self.undo_stack.append(copy.deepcopy((self.content, self.adventure, self.art, self.manifest, self.metadata)))
                self.undo_stack = self.undo_stack[-40:]
                self.undo_labels.append(label); self.undo_labels = self.undo_labels[-40:]
            if self._command_depth: self._command_depth = 2
            self.redo_stack.clear()
            self.redo_labels.clear()
            self.revision += 1
            self.content = copy.deepcopy(content)
            self.adventure = copy.deepcopy(adventure)
            self.art = copy.deepcopy(art)
            self.manifest = copy.deepcopy(manifest)
            self.metadata = copy.deepcopy(metadata)

    def undo(self) -> None:
        if self.undo_stack:
            receipts = self.metadata.get(AUTHORING_RECEIPTS)
            self.redo_labels.append(self.undo_labels.pop() if self.undo_labels else 'Edit')
            self.redo_stack.append((self.content, self.adventure, self.art, self.manifest, self.metadata))
            self.content, self.adventure, self.art, self.manifest, self.metadata = self.undo_stack.pop()
            # Undo reverses the edit, not the record that this request ran.
            # A delayed CLI retry must never resurrect an intentionally undone edit.
            if receipts is not None: self.metadata = dict(self.metadata, **{AUTHORING_RECEIPTS: receipts})
            self.revision += 1

    def redo(self) -> None:
        if self.redo_stack:
            receipts = self.metadata.get(AUTHORING_RECEIPTS)
            self.undo_labels.append(self.redo_labels.pop() if self.redo_labels else 'Edit')
            self.undo_stack.append((self.content, self.adventure, self.art, self.manifest, self.metadata))
            self.content, self.adventure, self.art, self.manifest, self.metadata = self.redo_stack.pop()
            if receipts is not None: self.metadata = dict(self.metadata, **{AUTHORING_RECEIPTS: receipts})
            self.revision += 1

    def files(self) -> dict[str, bytes]:
        files = dict(self.snapshot)
        if self.content != self.saved:
            files[self.manifest["definitions"]] = encoded(self.content)
        if self.adventure != self.saved_adventure and 'adventure' in self.manifest:
            files[self.manifest["adventure"]] = encoded(self.adventure)
        if "graphics" in self.manifest and (self.art != self.saved_art or self.manifest["graphics"] not in files):
            files[self.manifest["graphics"]] = encoded(self.art)
        if self.manifest != self.saved_manifest:
            files["project.json"] = encoded(self.manifest)
        if 'LIBRARY-SOURCES.json' in files and 'LIBRARY-SOURCES.json' not in self.metadata:
            files['LIBRARY-SOURCES.json'] = encoded([])
        if 'EDITOR.json' in files and 'EDITOR.json' not in self.metadata:
            files['EDITOR.json'] = encoded({})
        files.update(self.metadata)
        if 'chi_spatial' in self.manifest and self.adventure:
            from chi_spatial import from_projection
            native=from_projection(self.adventure);name=self.manifest['chi_spatial']
            # Preserve the exact imported/source bytes until a semantic edit.
            if native!=json.loads(files[name]):files[name]=encoded(native)
        if self.source is not None:
            from campaign_source import canonical
            # Whitespace and dictionary insertion order in editable modules
            # cannot invalidate saves; runtime array order remains significant.
            for key in ('definitions','adventure','graphics','presentation','chi_spatial','chi_presentation','chi_scripts','chi_services','chi_missions','chi_bridge','chi_events'):
                if key in self.manifest:files[self.manifest[key]]=canonical(json.loads(files[self.manifest[key]]))
            files['project.json']=canonical(self.manifest)
            declared=set(references(self.manifest))|set(METADATA_FILES)
            files={name:data for name,data in files.items() if name in declared}
        return files

    def source_files(self):
        return self.source.updated(self.files()) if self.source is not None else self.files()

    def unchanged_on_disk(self) -> None:
        if self.source is not None:
            if child(self.root,'project.json').exists():
                raise EditorError('project.json appeared outside this editor. Keep build outputs separate from sources.')
            music=self.manifest.get("title_audio",{}).get("file")
            audio_source=self.source.index.get("files",{}).get(music)
            if audio_source and audio_source not in self.source.disk and child(self.root,audio_source).exists():
                raise EditorError(f'{audio_source} appeared outside this editor. Reopen before saving.')
            for name,original in self.source.disk.items():
                try:unchanged=child(self.root,name).read_bytes()==original
                except OSError:unchanged=False
                if not unchanged:raise EditorError(f'{name} changed outside this editor. Reopen before saving; your disk files were preserved.')
            for name in self.source_files().keys()-self.source.disk.keys():
                if child(self.root,name).exists():raise EditorError(f'{name} appeared outside this editor. Reopen before saving; your disk file was preserved.')
            return
        for name in METADATA_FILES:
            if name not in self.snapshot and child(self.root, name).exists():
                raise EditorError(f'{name} appeared outside this editor. Reopen before saving; your disk file was preserved.')
        for name, original in self.snapshot.items():
            try:
                unchanged = child(self.root, name).read_bytes() == original
            except OSError:
                unchanged = False
            if not unchanged:
                raise EditorError(f"{name} changed outside this editor. Reopen the project before saving; your disk files were preserved.")
        for name in self.files().keys() - self.snapshot.keys():
            if child(self.root, name).exists():
                raise EditorError(f"{name} appeared outside this editor. Reopen before saving; your disk file was preserved.")

    def stage(self, root: Path) -> None:
        for name, data in self.files().items():
            path = child(root, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def stage_authoring(self, root: Path) -> None:
        # Review/session snapshots retain source ownership and revision. Native
        # validators and players still use stage(), which produces a package.
        for name,data in self.source_files().items():
            path=child(root,name);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        # These files are outside the save fingerprint, but a clean build
        # from a retained source must keep its license and attribution.
        self.copy_documents(root)

    def copy_documents(self, root: Path) -> None:
        from campaign_source import DOCUMENTS
        for name in DOCUMENTS:
            source = child(self.root, name)
            if source.is_file():
                shutil.copyfile(source, child(root, name))

    @staticmethod
    def atomic_file(target: Path, data: bytes):
        fd, temporary = tempfile.mkstemp(prefix=".btp-editor-", dir=target.parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    @staticmethod
    def recover(root: Path):
        journal = child(root, ".btp-editor-transaction.json")
        if not journal.exists():
            return
        try:
            entries = json.loads(journal.read_bytes())
            if not isinstance(entries, list) or not 1 <= len(entries) <= 4096:
                raise ValueError("Invalid transaction")
            prepared = []
            for entry in entries:
                path = child(root, entry["file"])
                old = base64.b64decode(entry["old"], validate=True) if entry["old"] is not None else None
                current = path.read_bytes() if path.exists() else None
                if current != old and (current is None or hashlib.sha256(current).hexdigest() != entry["new_sha256"]):
                    raise EditorError("An interrupted save also has external edits. Files were preserved; restore or review .btp-editor-transaction.json before reopening.")
                prepared.append((path, old))
            # A crash leaves either old or new complete file snapshots. Roll
            # back all of them before the shared validator reads the package.
            for path, old in prepared:
                if old is None:
                    if path.exists(): path.unlink()
                else: ProjectDocument.atomic_file(path, old)
            journal.unlink()
        except (ValueError, KeyError, TypeError) as exc:
            raise EditorError("Cannot recover the editor's interrupted save journal; disk files were preserved.") from exc

    def validate(self) -> str:
        self.unchanged_on_disk()
        if 'EDITOR.json' in self.metadata:
            from town_layouts import validate_layouts
            validate_layouts(self,json.loads(self.metadata['EDITOR.json']))
        with tempfile.TemporaryDirectory(prefix="btp-editor-validate-") as directory:
            self.stage(Path(directory))
            try:return run_validator(self.validator, Path(directory))
            except EditorError as error:
                if self.source is not None:
                    from campaign_source import CampaignSource
                    raise CampaignSource(self.root,self.source_files()).locate_error(error) from error
                raise

    def save(self) -> str:
        from project_lock import project_lock
        with project_lock(self.root):
            return self._save_locked()

    def _save_locked(self) -> str:
        result = self.validate()
        self.unchanged_on_disk()
        if not self.dirty:
            return result  # Preserve original formatting and package digest.
        baseline = self.source.disk if self.source is not None else self.snapshot
        changed = {name: data for name, data in self.source_files().items() if data != baseline.get(name)}
        if not changed:return result
        journal = child(self.root, ".btp-editor-transaction.json")
        transaction = [{"file": name, "old": base64.b64encode(baseline[name]).decode("ascii") if name in baseline else None,
                        "new_sha256": hashlib.sha256(data).hexdigest()} for name, data in changed.items()]
        # Validate the entire candidate first. A durable rollback journal
        # protects a save that updates both definitions and adventure files.
        with journal.open("xb") as stream:
            stream.write(encoded(transaction))
            stream.flush()
            os.fsync(stream.fileno())
        try:
            self.unchanged_on_disk()
            for name, data in changed.items():
                path = child(self.root, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                self.atomic_file(path, data)
        except Exception:
            self.recover(self.root)
            raise
        journal.unlink()
        if self.source is not None:
            from campaign_source import CampaignSource
            self.source=CampaignSource(self.root);self.snapshot=dict(self.source.package)
        else:self.snapshot.update(changed)
        self.saved = copy.deepcopy(self.content)
        self.saved_adventure = copy.deepcopy(self.adventure)
        self.saved_art = copy.deepcopy(self.art)
        self.saved_manifest = copy.deepcopy(self.manifest)
        self.saved_metadata = copy.deepcopy(self.metadata)
        return result

    def duplicate(self, collection: str, index: int) -> str:
        content = copy.deepcopy(self.content)
        values = content[collection]
        original = copy.deepcopy(values[index])
        prefix = self.manifest["package_id"]
        stem = {"mechs":"mech","weapons":"weapon","equipment":"equipment"}[collection]
        existing = {item["id"] for item in values}
        serial = 1
        while f"{prefix}:{stem}-{serial}" in existing:
            serial += 1
        original["id"] = f"{prefix}:{stem}-{serial}"
        original["name"] = original["name"][:90] + " copy"
        label_limit = 15 if collection == "mechs" else 11
        original["label"] = original["label"][:label_limit - 5] + " Copy"
        values.append(original)
        self.replace(content)
        return original["id"]

    def play_command(self, settings: dict, state_dir: Path, here=None) -> list[str]:
        self.save()
        required = ["player", *(["data", "dialogue-data", "combat-data", "world-data"] if needs_original(self.manifest) else [])]
        for key in required:
            if not settings.get(key) or not Path(settings[key]).exists():
                raise EditorError(f"Configure an existing {key} path in Player setup.")
        # One save namespace per exact edit. Preview never loads or overwrites
        # a user's normal campaign or a previous content revision.
        digest = play_revision(self.manifest,self.snapshot)[:20]
        work = state_dir / "play" / self.manifest["package_id"] / digest
        work.mkdir(parents=True, exist_ok=True)
        # Native campaigns have the same logos/title/new-or-load flow as the
        # built-in game. An empty replay used to suppress that flow even for
        # Play from start. Authored games keep their existing preview startup.
        replay_args=[]
        if self.manifest.get('requires')!='chi-local-dos-1.03':
            replay = work / "start.actions"
            replay.write_text("", encoding="ascii")
            replay_args=["--replay",str(replay.resolve())]
        project=self.root
        if self.source is not None:
            project=work/'game'
            if not project.exists():self.export(project)
        return [str(Path(settings["player"]).resolve()), "--project", str(project),
                *[arg for key in required[1:] for arg in ("--" + key, str(Path(settings[key]).resolve()))],
                *(["--play-here", *map(str, here)] if here else []),
                *replay_args, "--save-file", str((work / "game.btp").resolve())]

    def export(self, target: Path):
        self.validate()
        if target.exists():
            raise EditorError("Export requires a new directory; existing files are preserved.")
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".btp-export-", dir=target.parent) as directory:
            staging = Path(directory) / "package"
            staging.mkdir()
            self.stage(staging)
            self.copy_documents(staging)
            run_validator(self.validator, staging)
            if target.exists():
                raise EditorError("Export directory appeared during validation.")
            staging.rename(target)


def create_project(template: Path, target: Path, package_id: str, title: str, validator: Path) -> ProjectDocument:
    if target.exists():
        raise EditorError("Choose a new project directory; existing directories are preserved.")
    source = ProjectDocument(template, validator, recover=False)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".btp-new-", dir=target.parent) as directory:
        staging = Path(directory) / "package"
        staging.mkdir()
        source.stage(staging)
        # A new package has its own request identity space. Export of the same
        # package retains receipts, but creation from a template starts fresh.
        if (staging / AUTHORING_RECEIPTS).exists(): (staging / AUTHORING_RECEIPTS).unlink()
        manifest = copy.deepcopy(source.manifest)
        manifest.update(package_id=package_id, title=title, content_version="1.0.0")
        content = copy.deepcopy(source.content)
        content.update(package_id=package_id, content_version="1.0.0")
        (staging / "project.json").write_bytes(encoded(manifest))
        child(staging, manifest["definitions"]).write_bytes(encoded(content))
        for name in ["README.md", "SOURCE-README.md", "ART-SOURCE-README.md", "VEHICLE-SOURCE-README.md", "LICENSE.md", "sources.json", "CREDITS.md"]:
            path = child(source.root, name)
            if path.is_file():
                shutil.copyfile(path, staging / name)
        run_validator(validator, staging)
        if target.exists():
            raise EditorError("The target directory appeared while creating the project.")
        staging.rename(target)
    return ProjectDocument(target, validator)
