"""Play, edit and rebuild an editable campaign on a private test desktop."""

from pathlib import Path
import json
import subprocess
import tempfile
import time
import tkinter as tk

from PIL import ImageGrab

from app_runtime import binary, game_command, settings, project_slot_name
from authoring_service import revision
from campaign_source import build
from editor_model import ProjectDocument, encoded
from editor_sources import open_sources
from launcher import Launcher, BELL_RUN, CINDER_LINE, WINTER_QUARTERS, PREVIOUS_WINTER, PREVIOUS_DRY_CREEK, PREVIOUS_YARD, PREVIOUS_ANTIAS, PREVIOUS_SALT, PREVIOUS_COUNTRY, PREVIOUS_DUNES, PREVIOUS_DEPOT, PREVIOUS_PORTABLE_DEPOT, PREVIOUS_PIPE, PREVIOUS_PORTABLE_PIPE
from launcher import PREVIOUS_TWO_WORLDS, PREVIOUS_PORTABLE_TWO_WORLDS
from reference_session import WindowKeys


def run(env, work, source=None, *, cinder=False, winter=False):
    if winter:
        title_prefix,game,package="BattleTech - Winter Quarters",WINTER_QUARTERS,"winter-quarters"
        first,decision,alternative="wq:dry-creek","wq:risk","wq:tow"
        expected={"damage","damaged-tow","back"}
    elif cinder:
        title_prefix,game,package="The Cinder Line",CINDER_LINE,"cinder-line"
        first,decision,alternative="cinder:scales","cinder:copy","cinder:silence"
        expected={"wire","sealed","delay"}
    else:
        title_prefix,game,package="The Bell Run",BELL_RUN,"bell-run"
        first,decision,alternative="bell:bellwater","bell:rescue","bell:slow"
        expected={"crew","steel","decline"}
    with tempfile.TemporaryDirectory(prefix=package+"-gui-", dir=work) as temporary:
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
                (w for w, title in keys.windows() if title.startswith("BtechPort") or title_prefix in title),
                None,
            )

        def launch(resume, title_slot=False, quit_on_title=False):
            # Use the actual launcher's command and SDL input in an isolated
            # profile. No test reads the owner's saves or writes to their project.
            process = desktop.play(resume)
            pump(lambda: process.poll() is not None or player())
            assert process.poll() is None, (desktop.state_dir / "player.log").read_text()
            handle = player()
            time.sleep(0.25)
            if quit_on_title:
                keys.key(handle,"space")
            elif title_slot:
                # Start cold, select Continue on the title, load slot one, walk
                # one half-tile east and save. Reading the slot with the regular
                # player proves we resumed the field instead of starting over.
                for button in ("space","space","Down","Return","Return","Right","F5"):
                    keys.key(handle,button)
            elif not resume:
                keys.key(handle, "space")
                if winter:
                    # Read the three illustrated pages and the job briefing.
                    for button in ("space", "Return", "space", "Return", "space", "space", "Return", "space"):
                        keys.key(handle, button)
                keys.key(handle, "Up")
                keys.key(handle, "F5")
                pump(lambda: any(desktop.state_dir.glob(f"games/{package}/*/*.btp")))
            else:
                assert "--load" in process.args
                if winter:
                    # Continue loaded slot one. Fill the other five using
                    # the real menu, keeping the chosen row between visits.
                    current = ProjectDocument(desktop.selected_project(), tool)
                    quick = Path(process.args[process.args.index("--load") + 1])
                    assert quick.name == project_slot_name(current)
                    for slot in range(2, 7):
                        for button in ("space", "Up", "Up", "Up", "Return", "KP_Down",
                                       "KP_Enter" if slot == 6 else "space"):
                            keys.key(handle, button)
                        target = quick.parent / project_slot_name(current, slot)
                        pump(lambda: target.is_file(), 4)
                        assert target.stat().st_size > 160
                    # The last two items in the field menu are Journal
                    # and Overhead Map. Back out before restoring the save.
                    for button in ("space", "Up", "Up", "space", "Escape",
                                   "space", "Up", "Return", "Escape", "F9"):
                        keys.key(handle, button)
                    print("PASS Winter Quarters six save slots and keypad input", flush=True)
            keys.key(handle, "Ctrl+Shift+Escape")
            pump(lambda: process.poll() is not None)
            assert process.returncode == 0

        try:
            if source:
                # Exercise a real first launch with the DOS folder outside
                # the kit and all three cache files absent. Keep test data
                # out of both the distribution and the user's own profile.
                desktop.setup()
                setup = desktop.editors[-1]
                pump()
                dialog = next(w for w in setup.window.winfo_children()
                              if isinstance(w, tk.Toplevel) and w.title() == "Player setup")
                paths = [Path(source), folder / "talk.bin", folder / "combat.bin", folder / "world.bin"]
                for row, path in enumerate(paths, 3):
                    entry = dialog.grid_slaves(row=row, column=1)[0]
                    entry.delete(0, tk.END)
                    entry.insert(0, str(path))
                next(w for w in dialog.winfo_children()
                     if w.winfo_class() == "TButton" and w.cget("text") == "Save setup").invoke()
                pump()
                assert settings(desktop.state_dir)["data"] == str(source)
                setup.window.withdraw()
            if winter:
                # Simulate an existing personal project in the private profile.
                # Its selection must survive the new recipe's first launch.
                older = []
                for label, older_folder in ((PREVIOUS_WINTER, "winter-quarters"),
                                      (PREVIOUS_DRY_CREEK, "winter-quarters-dry-creek"),
                                      (PREVIOUS_YARD, "winter-quarters-yard"),
                                      (PREVIOUS_ANTIAS, "winter-quarters-antias"),
                                      (PREVIOUS_SALT, "winter-quarters-salt"),
                                      (PREVIOUS_COUNTRY, "winter-quarters-country"),
                                      (PREVIOUS_DUNES, "winter-quarters-dunes"),
                                      (PREVIOUS_DEPOT, "winter-quarters-v6-antias"),
                                      (PREVIOUS_PORTABLE_DEPOT, "winter-quarters-v6-portable"),
                                      (PREVIOUS_PIPE, "winter-quarters-pipe-road"),
                                      (PREVIOUS_PORTABLE_PIPE, "winter-quarters-pipe-road-portable"),
                                      (PREVIOUS_TWO_WORLDS, "winter-quarters-two-worlds"),
                                      (PREVIOUS_PORTABLE_TWO_WORLDS, "winter-quarters-two-worlds-portable")):
                    assert label not in desktop.game["values"]
                    previous = desktop.state_dir / "campaigns" / older_folder / "source"
                    previous.mkdir(parents=True)
                    marker = previous / "SOURCE.json"
                    marker.write_bytes(b"preserve this earlier draft")
                    older.append(marker)
                    desktop.refresh_imported_projects()
                    desktop.game.set(label)
                    assert desktop.selected_project() == previous
            desktop.game.set(game)
            desktop.game.event_generate("<<ComboboxSelected>>")
            pump()
            assert game in desktop.game["values"]
            launch(False)
            if winter:
                for marker in older:
                    assert desktop.selected_project() != marker.parent
                    assert marker.read_bytes() == b"preserve this earlier draft"
            if source:
                assert all(path.is_file() for path in paths[1:])
            save = next(desktop.state_dir.glob(f"games/{package}/*/*.btp"))
            data = save.read_bytes()
            assert len(data) > 160
            launch(True)
            if winter:
                def state_of_saved_slot():
                    cmd=game_command(game,desktop.paths,desktop.state_dir,desktop.selected_project(),True)
                    replay=subprocess.run([binary("btech-headless"),*cmd[1:]],capture_output=True,
                                          check=True,text=True,timeout=30)
                    return json.loads(replay.stdout)
                before=state_of_saved_slot()
                assert save.read_bytes() == data
                launch(False,title_slot=True)
                after=state_of_saved_slot()
                assert after["mode"]==before["mode"]=="local-exploration"
                assert (after["x_half"],after["y_half"])==(before["x_half"]+1,before["y_half"])
                # The cold-title test deliberately overwrote slot one. Editor
                # builds below must preserve the position the player just saved.
                data = save.read_bytes()
                launch(False,quit_on_title=True)
                print("PASS cold title Continue loads the actual slot and quit during title music",flush=True)
            print(f"PASS {title_prefix} launcher, ordinary SDL input, F5 and Continue", flush=True)

            app = desktop.edit()
            assert app.settings == desktop.paths
            workspace = app.window.workspace
            app.window.geometry("1280x860+0+0")
            doc = app.document
            assert doc.root == desktop.selected_project()
            original = build(doc, folder / "baseline")
            initial = revision(doc)
            view = workspace.map_view()
            pump()
            assert view.scene()["id"] == first
            ImageGrab.grab(xdisplay=env["DISPLAY"]).save(work / f"{package}-map-gui.png")
            story = workspace.invoke("Narrative")
            route_file = doc.root.parent / "routes.json"
            if winter:
                # Keep the bridge branch regression alongside the chapter's
                # work and range plan, which starts after the first wage.
                from winter_routes import plan as first_shift
                route_file = folder / "first-shift.json"
                route_file.write_bytes(encoded(first_shift(dict(starting_credits=0))))
            story.open_plan(route_file)
            story.select_object("events", decision)
            story.select_event_routes()
            pump()
            assert set(story.cases.selection()) == expected
            # Edit a real destination and persist it. Reopening through the
            # launcher must not overwrite it with the recipe's original choice.
            form = story.change_branch()
            pump()
            form.values["destination"].set(
                next(label for label in form.widgets["destination"].ids if label.startswith(alternative+"  "))
            )
            form.apply_button.invoke()
            pump()
            assert not form.window.winfo_exists(), form.error.get()
            assert doc.dirty
            workspace.invoke("Save project")
            pump(lambda: not workspace.tasks.jobs)
            changed = ProjectDocument(desktop.selected_project(), tool)
            node = next(e for e in changed.adventure["events"] if e["id"] == decision)
            assert node["options"][0]["next"] == alternative
            assert revision(changed) != initial
            workspace.edit_history(False)
            pump()
            workspace.invoke("Save project")
            pump(lambda: not workspace.tasks.jobs)
            assert revision(ProjectDocument(doc.root, tool)) == initial
            story.select_object("events", decision)
            story.select_event_routes()
            story.run_selected(compare=True)
            pump(lambda: story.job is None)
            assert story.result and story.result["status"] == "passed", story.status.get()
            assert all(c["comparison"]["exact_final_save"] for c in story.result["cases"])
            ImageGrab.grab(xdisplay=env["DISPLAY"]).save(work / f"{package}-routes-gui.png")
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
            if winter:
                # Deliberately introduce a broken join in the disposable draft.
                # Keep this independent of what the shipped street looks like.
                from copy import deepcopy
                draft = deepcopy(doc.adventure)
                scene = next(m for m in draft["maps"] if m["id"] == first)
                for number in (97, 64):
                    draft["tiles"].append(dict(id=f"wq:probe-{number}", sheet="chi:land",
                                               graphic=number, terrain="clear", mini_color=2))
                scene["overlays"].append(dict(at=[2,2], rows=[["wq:probe-97"],["wq:probe-64"]]))
                doc.replace_adventure(draft)
                workspace.invoke("Check CHI tiles")
                pump(lambda: not workspace.tasks.jobs)
                index = next((i for i,p in enumerate(workspace.problems)
                              if p.get("tile") == "wq:probe-97" and p.get("side") == "S"), None)
                assert index is not None, workspace.status.get()
                workspace.open_problem(index=index)
                pump()
                assert view.scene()["id"] == first and view.cursor == (4,4)
                doc.undo()
                assert revision(doc) == initial
                print("PASS CHI tile review of unsaved draft and jump to affected cell", flush=True)
                # The inspector must edit the live caption, including its skip
                # route, without changing the artwork or baking in any text.
                graph = view.event_graph()
                graph.selected = "wq:orbit"
                graph.edit()
                props = graph.properties
                assert props.event_vars["cancel"].get() == "wq:summer"
                props.event_vars["heading"].set("ANTIAS")
                props.event_text.delete("1.0", "end")
                props.event_text.insert("1.0", "A new arrival.")
                pump()
                props.apply_pending()
                edited = next(e for e in doc.adventure["events"] if e["id"] == "wq:orbit")
                assert edited["heading"] == "ANTIAS" and edited["text"] == "A new arrival."
                assert edited["image"] == "wq:orbit" and edited["cancel"] == "wq:summer"
                doc.undo()
                props.select("wq:orbit")
                pump()
                assert revision(doc) == initial
                print("PASS illustrated prologue caption, skip route and Undo", flush=True)
            (work / f"{package}-gui-report.json").write_bytes(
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
                f"PASS {title_prefix} map, branch Save/reopen, Undo, three route comparisons, build and Play",
                flush=True,
            )
        finally:
            if source and desktop.editors:
                desktop.editors[0].window.workspace.tasks.shutdown()
            if workspace:
                workspace.play_session.shutdown()
                workspace.tasks.shutdown()
            for process in desktop.running:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)
            window.destroy()
