"""Play, edit and rebuild The Bell Run on a private test desktop."""

from pathlib import Path
import tempfile
import time
import tkinter as tk
from unittest.mock import patch

from PIL import ImageGrab

from app_runtime import binary, default_settings
from authoring_service import revision
from campaign_source import build
from editor_model import ProjectDocument, encoded
from editor_sources import open_sources
from launcher import Launcher, BELL_RUN
from reference_session import WindowKeys


def run(env, work):
    with tempfile.TemporaryDirectory(prefix="bell-run-gui-", dir=work) as temporary:
        folder = Path(temporary)
        window = tk.Tk()
        errors = []
        window.report_callback_exception = lambda kind, error, tb: errors.append(error)
        desktop = Launcher(window, folder / "state")
        tool = binary("btp-project")
        keys = WindowKeys()
        workspace = None

        def pump(condition=lambda: True, timeout=50):
            limit = time.monotonic() + timeout
            while True:
                window.update()
                if errors:
                    raise errors.pop(0)
                if condition():
                    return
                if time.monotonic() >= limit:
                    raise AssertionError((workspace or desktop).status.get())
                time.sleep(0.01)

        def player():
            return next(
                (w for w, title in keys.windows() if title.startswith("BtechPort") or "The Bell Run" in title),
                None,
            )

        def launch(resume):
            # Use the actual launcher's command and SDL input in an isolated
            # profile. No test reads the owner's saves or writes to their project.
            with patch("launcher.settings", default_settings):
                process = desktop.play(resume)
            pump(lambda: process.poll() is not None or player())
            assert process.poll() is None, (desktop.state_dir / "player.log").read_text()
            handle = player()
            time.sleep(0.25)
            if not resume:
                keys.key(handle, "space")
                keys.key(handle, "Up")
                keys.key(handle, "F5")
                pump(lambda: any(desktop.state_dir.glob("games/bell-run/*/*.btp")))
            else:
                assert "--load" in process.args
            keys.key(handle, "Ctrl+Shift+Escape")
            pump(lambda: process.poll() is not None)
            assert process.returncode == 0

        try:
            desktop.game.set(BELL_RUN)
            desktop.game.event_generate("<<ComboboxSelected>>")
            pump()
            assert BELL_RUN in desktop.game["values"]
            launch(False)
            save = next(desktop.state_dir.glob("games/bell-run/*/*.btp"))
            data = save.read_bytes()
            assert len(data) > 160
            launch(True)
            print("PASS Bell Run launcher, ordinary SDL input, F5 and Continue", flush=True)

            app = desktop.edit()
            app.settings.update(default_settings())
            workspace = app.window.workspace
            app.window.geometry("1280x860+0+0")
            doc = app.document
            assert doc.root == desktop.selected_project()
            original = build(doc, folder / "baseline")
            initial = revision(doc)
            view = workspace.map_view()
            pump()
            assert view.scene()["id"] == "bell:bellwater"
            ImageGrab.grab(xdisplay=env["DISPLAY"]).save(work / "bell-run-map-gui.png")
            story = workspace.invoke("Narrative")
            story.open_plan(doc.root.parent / "routes.json")
            story.select_object("events", "bell:rescue")
            story.select_event_routes()
            pump()
            assert set(story.cases.selection()) == {"crew", "steel", "decline"}
            # Edit a real destination and persist it. Reopening through the
            # launcher must not overwrite it with the recipe's original choice.
            form = story.change_branch()
            pump()
            form.values["destination"].set(
                next(label for label in form.widgets["destination"].ids if label.startswith("bell:slow  "))
            )
            form.apply_button.invoke()
            pump()
            assert not form.window.winfo_exists(), form.error.get()
            assert doc.dirty
            workspace.invoke("Save project")
            pump(lambda: not workspace.tasks.jobs)
            changed = ProjectDocument(desktop.selected_project(), tool)
            node = next(e for e in changed.adventure["events"] if e["id"] == "bell:rescue")
            assert node["options"][0]["next"] == "bell:slow"
            assert revision(changed) != initial
            workspace.edit_history(False)
            pump()
            workspace.invoke("Save project")
            pump(lambda: not workspace.tasks.jobs)
            assert revision(ProjectDocument(doc.root, tool)) == initial
            story.select_object("events", "bell:rescue")
            story.select_event_routes()
            story.run_selected(compare=True)
            pump(lambda: story.job is None)
            assert story.result and story.result["status"] == "passed", story.status.get()
            assert all(c["comparison"]["exact_final_save"] for c in story.result["cases"])
            ImageGrab.grab(xdisplay=env["DISPLAY"]).save(work / "bell-run-routes-gui.png")
            sources = open_sources(app)
            sources.build(folder / "rebuilt")
            pump(lambda: not workspace.tasks.jobs)
            assert original["fingerprint"][:16] in sources.status.get(), sources.status.get()
            rebuilt = ProjectDocument(folder / "rebuilt", tool)
            assert rebuilt.files() == ProjectDocument(folder / "baseline", tool).files()
            assert data == save.read_bytes()
            workspace.invoke("Play from start")
            pump(lambda: not workspace.play_session.preparing)
            pump(lambda: player())
            assert workspace.play_session.process.poll() is None
            workspace.play_session.stop()
            pump(lambda: workspace.play_session.process is None)
            assert not workspace.problems, workspace.problems
            (work / "bell-run-gui-report.json").write_bytes(
                encoded(
                    dict(
                        status="passed",
                        fingerprint=original["fingerprint"],
                        revision=initial,
                        edited=revision(changed),
                        routes=[c["id"] for c in story.result["cases"]],
                    )
                )
            )
            print(
                "PASS Bell Run map, rescue branch Save/reopen, Undo, three route comparisons, build and Play",
                flush=True,
            )
        finally:
            if workspace:
                workspace.play_session.shutdown()
                workspace.tasks.shutdown()
            for process in desktop.running:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)
            window.destroy()
