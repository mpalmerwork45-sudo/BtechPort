"""Inspect checkpoint frames and follow findings into the current project."""

import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk
import uuid
import webbrowser

from authoring_contract import AuthoringError, read_json
from authoring_service import revision
from editor_problems import navigate
from editor_session import guard, report as report_error, scope_of
from editor_tasks import signature, snapshot
from editor_ui import flow_toolbar
from editor_workspace import open_view, view_window, workspace_of
from visual_report import REPORT, build, trace


class VisualInspection:
    def __init__(self, owner):
        self.owner = owner
        self.scope = scope_of(owner)
        self.workspace = workspace_of(owner)
        self.window = view_window(self, owner, "visual-inspection", "Visual inspection")
        self.plan = tk.StringVar()
        self.scenario = tk.StringVar()
        self.frame_id = tk.StringVar()
        self.view_kind = tk.StringVar(value="Runtime")
        self.zoom = tk.StringVar(value="2")
        self.message = tk.StringVar(
            value="Choose a scenario and a visual plan, then capture checkpoints."
        )
        self.folder = None
        self.data = None
        self.last_trace = None
        self.photo = None
        self.make_ui()

    def button(self, parent, text, action):
        result = ttk.Button(
            parent, text=text, command=lambda: guard(self, action, publish=False)
        )
        result.pack(side="left", padx=3, pady=3)
        return result

    def show_error(self, error):
        self.message.set(str(error))

    def make_ui(self):
        top = ttk.Frame(self.window, padding=4)
        top.pack(fill="x")
        self.button(
            top,
            "Scenario…",
            lambda: self.choose(self.scenario, "Choose a gameplay scenario"),
        )
        self.button(
            top,
            "Plan…",
            lambda: self.choose(self.plan, "Choose a visual inspection plan"),
        )
        self.button(top, "Capture", self.capture)
        self.button(top, "Open report…", self.open_report)
        self.button(top, "Open in browser", self.open_browser)
        flow_toolbar(top)
        ttk.Label(
            self.window, textvariable=self.message, wraplength=700, padding=(8, 4)
        ).pack(fill="x")
        controls = ttk.Frame(self.window, padding=4)
        controls.pack(fill="x")
        ttk.Label(controls, text="Frame").pack(side="left")
        self.frames = ttk.Combobox(
            controls, textvariable=self.frame_id, state="readonly", width=20
        )
        self.frames.pack(side="left", padx=4)
        self.frames.bind(
            "<<ComboboxSelected>>",
            lambda event: guard(self, self.display, publish=False),
        )
        ttk.Label(controls, text="View").pack(side="left")
        self.views = ttk.Combobox(
            controls,
            textvariable=self.view_kind,
            state="readonly",
            width=20,
            values=[
                "Runtime",
                "Map and runtime",
                "Collision and movement",
                "Finding crop",
            ],
        )
        self.views.pack(side="left", padx=4)
        self.views.bind(
            "<<ComboboxSelected>>",
            lambda event: guard(self, self.display, publish=False),
        )
        from editor_canvas import CanvasZoom

        self.zoom_control = CanvasZoom(
            controls, self.zoom, self.display, base=1, steps=(1, 2, 3, 4)
        )
        self.zoom_control.pack(side="left", padx=4)
        self.button(controls, "Open selected source", self.open_source)
        flow_toolbar(controls)
        body = ttk.Panedwindow(self.window, orient="horizontal")
        body.pack(fill="both", expand=True, padx=5, pady=5)
        pictures = ttk.Frame(body)
        details = ttk.Frame(body)
        body.add(pictures, weight=2)
        body.add(details, weight=1)
        self.canvas = tk.Canvas(
            pictures, background="#1b2830", highlightthickness=0, width=430, height=260
        )
        vertical = ttk.Scrollbar(pictures, command=self.canvas.yview)
        horizontal = ttk.Scrollbar(
            pictures, orient="horizontal", command=self.canvas.xview
        )
        self.canvas.configure(
            xscrollcommand=horizontal.set, yscrollcommand=vertical.set
        )
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        self.canvas.pack(fill="both", expand=True)
        self.zoom_control.attach(self.canvas)
        self.canvas.bind(
            "<Button-1>",
            lambda event: guard(self, lambda: self.click(event), publish=False),
        )
        ttk.Label(details, text="Findings", style="Section.TLabel").pack(anchor="w")
        self.findings = ttk.Treeview(
            details, columns=("status",), show="tree headings", height=5
        )
        self.findings.heading("#0", text="Check")
        self.findings.heading("status", text="Result")
        self.findings.column("#0", width=112, minwidth=70)
        self.findings.column("status", width=72, minwidth=50)
        self.findings.pack(fill="both", expand=False)
        self.findings.bind("<<TreeviewSelect>>", lambda event: self.show_finding())
        self.findings.bind(
            "<Double-1>", lambda event: guard(self, self.open_source, publish=False)
        )
        ttk.Label(details, text="Pixel or finding", style="Section.TLabel").pack(
            anchor="w", pady=(8, 0)
        )
        self.details = tk.Text(
            details, wrap="word", width=30, height=8, state="disabled"
        )
        self.details.pack(fill="both", expand=True)

    def choose(self, target, title):
        name = filedialog.askopenfilename(
            parent=self.window, title=title, filetypes=[("JSON", "*.json")]
        )
        if name:
            target.set(name)
            self.message.set("Scenario and plan are ready to capture.")

    def capture(self):
        if not self.plan.get() or not self.scenario.get():
            raise AuthoringError(
                "visual.input", "Choose both a scenario and a visual plan."
            )
        plan_path = Path(self.plan.get())
        scenario_path = Path(self.scenario.get())
        plan = read_json(plan_path)
        scenario = read_json(scenario_path)
        candidate = snapshot(self.scope)
        stamp = signature(self.scope)
        # The player accepts resource paths only. GUI settings also include
        # editor preferences and executable paths with no runner option.
        settings = {
            key: str(self.owner.settings[key])
            for key in ("data", "dialogue-data", "combat-data", "world-data")
            if self.owner.settings.get(key)
        }
        output = self.workspace.state_dir / "visual-inspections" / uuid.uuid4().hex
        runner = (
            Path(__file__).resolve().parents[1]
            / "build"
            / ("btp-author-playtest.exe" if os.name == "nt" else "btp-author-playtest")
        )
        self.message.set(
            "Capturing checkpoints in the player. The project remains editable."
        )

        def work(cancel):
            return build(
                candidate,
                scenario,
                scenario_path.parent,
                plan,
                output,
                runner,
                settings,
                cancelled=cancel.is_set,
            )

        def done(result):
            if not self.window.winfo_exists():
                return
            self.load(Path(result["output"]))
            if signature(self.scope) != stamp:
                self.message.set(
                    "The project changed during capture. The report shows the earlier snapshot."
                )
            elif result["status"] != "passed":
                self.message.set(
                    "Capture incomplete. Check the report warnings and route diagnostics."
                )
            else:
                self.message.set(
                    f"{result['frames']} frames captured. {result['findings']} checks need review."
                )

        def failed(error):
            if self.window.winfo_exists():
                report_error(self, error, category="visual")

        return self.workspace.tasks.submit(
            "Capture visual inspection", self.owner, work, done, failed
        )

    def open_report(self, path=None):
        path = path or filedialog.askopenfilename(
            parent=self.window,
            title="Open visual report",
            filetypes=[("Visual report", "report.json")],
        )
        if path:
            self.load(Path(path).parent if Path(path).is_file() else Path(path))

    def load(self, folder):
        data = read_json(folder / "report.json")
        if data.get("format") != REPORT:
            raise AuthoringError("visual.report", "Choose a visual inspection report.")
        self.folder = folder
        self.data = data
        self.last_trace = None
        self.findings.delete(*self.findings.get_children())
        for i, item in enumerate(data["findings"]):
            self.findings.insert(
                "",
                "end",
                iid=str(i),
                text=item["id"],
                values=("Review" if item["status"] == "review" else "Within limit",),
            )
        frames = [f["id"] for f in data["frames"]]
        self.frames.configure(values=frames)
        self.frame_id.set(frames[0] if frames else "")
        self.view_kind.set("Runtime")
        if frames:
            self.display()
        self.message.set(
            "Report loaded. Click a runtime pixel or double-click a finding to open its source."
        )

    def display(self):
        if not self.data:
            return
        frame = next(f for f in self.data["frames"] if f["id"] == self.frame_id.get())
        kind = self.view_kind.get()
        if kind == "Finding crop":
            selected = self.findings.selection()
            if not selected:
                self.message.set("Select a finding to view its crop.")
                return
            path = self.folder / self.data["findings"][int(selected[0])]["image"]
        else:
            name = {
                "Runtime": "runtime.png",
                "Map and runtime": "comparison.png",
                "Collision and movement": "overlay.png",
            }[kind]
            path = self.folder / "frames" / frame["id"] / name
        if not path.is_file():
            self.message.set("This capture has no terrain projection. Choose Runtime.")
            return
        # Tk reads PNG directly, including on systems without Pillow's Tk
        # bridge. Retain the original while the enlarged image is displayed.
        self.original_photo = tk.PhotoImage(master=self.window, file=str(path))
        self.photo = self.original_photo.zoom(int(self.zoom.get()))
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
        self.canvas.configure(
            scrollregion=(0, 0, self.photo.width(), self.photo.height())
        )
        self.last_trace = None

    def click(self, event):
        if not self.data or self.view_kind.get() != "Runtime":
            self.message.set("Choose Runtime to inspect a screen pixel.")
            return
        x = int(self.canvas.canvasx(event.x) // int(self.zoom.get()))
        y = int(self.canvas.canvasy(event.y) // int(self.zoom.get()))
        self.last_trace = trace(self.folder, self.frame_id.get(), [x, y])
        self.findings.selection_remove(*self.findings.selection())
        self.describe(self.last_trace)

    def describe(self, value):
        import json

        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", json.dumps(value, indent=2, ensure_ascii=True))
        self.details.configure(state="disabled")

    def show_finding(self):
        selected = self.findings.selection()
        if selected and self.data:
            self.last_trace = None
            self.describe(self.data["findings"][int(selected[0])])
            self.view_kind.set("Finding crop")
            self.display()

    def open_browser(self):
        if not self.folder:
            raise AuthoringError("visual.report", "Capture or open a report first.")
        webbrowser.open((self.folder / "index.html").resolve().as_uri())

    def open_source(self):
        if not self.data:
            raise AuthoringError("visual.report", "Capture or open a report first.")
        if revision(snapshot(self.scope)) != self.data["revision"]:
            raise AuthoringError(
                "revision.conflict",
                "The project differs from this report. Capture it again before navigating.",
            )
        selected = self.findings.selection()
        item = self.data["findings"][int(selected[0])] if selected else self.last_trace
        if not item:
            raise AuthoringError(
                "visual.selection", "Select a finding or click a runtime pixel."
            )
        problem = dict(
            owner=self.owner,
            document=self.scope.document,
            message=item.get("message", "Visual inspection"),
            object_id=item.get("object_id"),
            field_path=item.get("field_path"),
        )
        if item.get("kind") == "seam":
            loc = item["location"]
            problem["location"] = dict(
                loc,
                at=[v * 2 for v in loc["at"]],
                coordinate_space="world_movement" if "world" in loc else "movement",
            )
        elif item.get("terrain"):
            unit = next(
                (
                    u
                    for u in item.get("unit_candidates", [])
                    if u.get("image") and u.get("pixel_has_alpha")
                ),
                None,
            )
            if unit:
                problem["object_id"] = unit["image"]
            else:
                terrain = item["terrain"]
                owner = terrain["owner"]
                if owner["collection"] == "maps":
                    problem["location"] = dict(
                        map=owner["id"],
                        at=[v * 2 for v in owner["at"]],
                        coordinate_space="movement",
                    )
                else:
                    problem["location"] = dict(
                        world=self.data_frame()["view"]["area"],
                        at=[v * 2 for v in terrain["at"]],
                        coordinate_space="world_movement",
                    )
        elif item.get("event"):
            problem["object_id"] = item["event"]
        if not navigate(self.workspace, problem):
            raise AuthoringError(
                "visual.source", "This pixel has no editable source location."
            )

    def data_frame(self):
        return next(f for f in self.data["frames"] if f["id"] == self.frame_id.get())


def open_visual(owner):
    return open_view(owner, "visual-inspection", lambda: VisualInspection(owner))
