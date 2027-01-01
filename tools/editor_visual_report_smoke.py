"""Exercise visual inspection and source navigation in the real workspace."""

import tempfile
import time
import tkinter as tk
from pathlib import Path
from types import SimpleNamespace

from PIL import ImageGrab
from authoring_service import revision
from editor_model import encoded
from editor_tasks import snapshot
from editor_visual_inspection import open_visual
from editor_workspace import Workspace
from large_world_demo import VALIDATOR
from visual_trial import INPUT, prepare


def run(env, work):
    with tempfile.TemporaryDirectory(prefix="visual-report-gui-", dir=work) as temp:
        folder = Path(temp)
        doc = prepare(folder)
        window = tk.Tk()
        workspace = Workspace(window, VALIDATOR, folder / "settings")
        window.geometry("1024x740+0+0")
        errors = []
        window.report_callback_exception = lambda kind, error, tb: errors.append(error)

        def pump():
            deadline = time.monotonic() + 40
            while True:
                window.update()
                if errors:
                    raise errors.pop(0)
                if not workspace.tasks.jobs:
                    return
                if time.monotonic() > deadline:
                    raise AssertionError(workspace.status.get())
                time.sleep(0.01)

        try:
            app = workspace.app
            app.set_document(doc)
            scope = app._editor_scope
            baseline = revision(snapshot(scope))
            view = open_visual(app)
            view.scenario.set(str(INPUT / "scenario.json"))
            view.plan.set(str(INPUT / "plan.json"))
            view.capture()
            pump()
            if not view.data or view.data["status"] != "passed":
                from authoring_contract import read_json

                raise AssertionError(
                    (
                        view.message.get(),
                        view.data and view.data["warnings"],
                        read_json(view.folder / "route/report.json")["diagnostics"],
                    )
                )
            assert len(view.data["frames"]) == 9
            assert [item["status"] for item in view.data["findings"]] == ["review"] * 3
            assert revision(snapshot(scope)) == baseline
            assert view.canvas.winfo_viewable() and view.findings.winfo_viewable()
            ImageGrab.grab(xdisplay=env["DISPLAY"]).save(work / "visual-report-gui.png")
            frame = view.data["frames"][0]
            cell = next(
                item for item in frame["view"]["cells"] if item["tile"] == "visual:road"
            )
            x, y, w, h = cell["clip"]
            view.click(SimpleNamespace(x=(x + w // 2) * 2, y=(y + h // 2) * 2))
            assert view.last_trace["terrain"]["tile"] == "visual:road"
            view.open_source()
            pump()
            assert app.map_editor.scene()["id"] == "spur:home"
            assert app.map_editor.cursor == (26, 26)
            view.window.lift()
            pump()
            view.findings.selection_set("1")
            view.show_finding()
            view.open_source()
            pump()
            assert any(key[1] == "graphics" for key in workspace.views), list(
                workspace.views
            )
            view.window.lift()
            pump()
            view.findings.selection_set("2")
            view.show_finding()
            view.open_source()
            pump()
            assert any(key[1] == "events" for key in workspace.views), list(
                workspace.views
            )
            graph = app.map_editor.event_graph()
            assert graph.selected == "spur:lamps-offer"
            assert graph.properties.event_id == "spur:lamps-offer"
            assert "exceed" in graph.properties.error.get()
            view.window.lift()
            pump()
            view.frame_id.set("dispatch-1")
            view.view_kind.set("Runtime")
            view.display()
            view.click(SimpleNamespace(x=240, y=64))
            assert view.last_trace["event"] == "spur:lamps-offer"
            view.open_source()
            pump()
            assert graph.selected == "spur:lamps-offer"
            assert revision(snapshot(scope)) == baseline
            (Path(work) / "visual-report-gui.json").write_bytes(
                encoded(
                    dict(
                        status="passed",
                        checks=[
                            "background capture",
                            "runtime click to map",
                            "sprite image navigation",
                            "dialogue event navigation",
                            "runtime dialogue pixel navigation",
                            "unchanged project",
                        ],
                    )
                )
            )
            print(
                "PASS visual capture, pixel tracing and map, sprite, dialogue navigation.",
                flush=True,
            )
        finally:
            workspace.play_session.shutdown()
            workspace.tasks.shutdown()
            window.destroy()
