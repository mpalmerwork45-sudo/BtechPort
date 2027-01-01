"""Run checkpoint captures, retain provenance and create a local visual report."""

import hashlib
import html
import json
from pathlib import Path

from PIL import Image, ImageDraw
from authoring_contract import AuthoringError, diagnostic, read_json
from authoring_scenarios import pin_checkpoint, run
from authoring_service import revision
from chi_import import output_path, plain_path
from editor_model import EditorError, encoded
from visual_findings import draft, seam, sprite
from visual_geometry import Geometry, source_location
from visual_plan import validate

REPORT = "btp-visual-report-v1"


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _motion(folder, camera, previous, current):
    if not previous or camera["plane"] != "exploration":
        return None
    before = previous.get("world_at")
    after = current.get("world_at")
    if not before or not after or before == after:
        return None
    dx, dy = after[0] - before[0], after[1] - before[1]
    x, y = (108, 76) if camera["renderer"] == "independent" else (208, 96)
    path = Path(folder) / "overlay.png"
    image = Image.open(path).convert("RGB")
    draw = ImageDraw.Draw(image)
    start = (x - dx * 8, y - dy * 8)
    end = (x, y)
    draw.line((*start, *end), fill="#00ff99", width=2)
    draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill="#00ff99")
    image.save(path)
    return dict(
        from_world_movement=before, to_world_movement=after, screen=[*start, *end]
    )


def build(
    doc,
    scenario,
    scenario_base,
    plan,
    output,
    runner,
    settings=None,
    cancelled=lambda: False,
):
    from authoring_contract import check
    from authoring_scenarios import SCHEMA

    check(scenario, SCHEMA)
    validate(plan, scenario)
    output = output_path(output, doc.root)
    if output.exists():
        raise AuthoringError("output.exists", "Choose a fresh visual report directory.")
    output.mkdir(parents=True, mode=0o700)
    base = revision(doc)
    settings = settings or {}
    (output / "plan.json").write_bytes(encoded(plan))
    (output / "original-scenario.json").write_bytes(encoded(scenario))
    result = run(
        doc,
        scenario,
        output / "route",
        runner,
        settings,
        cancelled,
        base_dir=scenario_base,
    )
    route = read_json(Path(result["report"]))
    records = {
        item["checkpoint"]["file"][11:-4]: item
        for item in route["steps"]
        if item.get("checkpoint", {}).get("file", "").startswith("checkpoint-")
    }
    geometry = Geometry(doc, settings)
    frames = []
    findings = []
    warnings = list(route["diagnostics"]) if result["status"] != "passed" else []
    folder = output / "frames"
    folder.mkdir()
    for shot in plan["shots"]:
        if cancelled():
            raise AuthoringError("job.cancelled", "Visual report cancelled.")
        name = shot["checkpoint"]
        saved = output / "route" / ("checkpoint-" + name + ".btp")
        if name not in records or not saved.is_file():
            warnings.append(
                dict(
                    code="visual.checkpoint_missing",
                    object_id=name,
                    message="The route did not reach this checkpoint.",
                )
            )
            continue
        actions = []
        for i in range(shot.get("frames", 1)):
            if i:
                actions.append(
                    dict(
                        op="input",
                        action=shot.get("action", "idle"),
                        repeat=shot.get("interval", 1),
                    )
                )
            actions.append(dict(op="capture"))
        branch = dict(
            format="btp-author-scenario-v1",
            checkpoint=pin_checkpoint(saved),
            steps=actions,
        )
        sample = run(
            doc, branch, output / ("sample-" + shot["id"]), runner, settings, cancelled
        )
        evidence = read_json(Path(sample["report"]))
        if sample["status"] != "passed":
            warnings.extend(evidence["diagnostics"])
        previous = None
        index = 0
        for item in evidence["steps"]:
            if "visual" not in item:
                continue
            frame_id = shot["id"] + "-" + str(index + 1)
            index += 1
            directory = folder / frame_id
            directory.mkdir()
            ppm = output / ("sample-" + shot["id"]) / ("step-%03d.ppm" % item["step"])
            actual = Image.open(ppm).convert("RGB")
            actual.save(directory / "runtime.png")
            camera = item["visual"]
            state = item["state"]
            try:
                view = geometry.render(
                    directory / "runtime.png", state, camera, directory
                )
            except (AuthoringError, ValueError, KeyError, IndexError) as exc:
                view = dict(plane="unavailable", reason=str(exc))
                warnings.append(
                    dict(
                        code="visual.preview_unavailable",
                        object_id=frame_id,
                        message=str(exc),
                    )
                )
            motion = (
                _motion(directory, camera, previous, state)
                if view["plane"] == "exploration"
                else None
            )
            if view["plane"] == "exploration":
                view["ground_sha256"] = _sha(directory / "ground.png")
            previous = state
            frame = dict(
                id=frame_id,
                shot=shot["id"],
                checkpoint=name,
                step=item["step"],
                tick=state["tick"],
                state=state,
                camera=camera,
                view=view,
                runtime="frames/" + frame_id + "/runtime.png",
                runtime_sha256=_sha(directory / "runtime.png"),
                motion=motion,
            )
            if view["plane"] == "event":
                frame["event_source"] = source_location(
                    doc, "adventure", "events", state["event"], geometry.source
                )
            frames.append(frame)
        if index < shot.get("frames", 1) and sample["status"] == "passed":
            warnings.append(
                dict(
                    code="visual.capture_metadata_missing",
                    object_id=shot["id"],
                    message="The runner lacks capture metadata. Rebuild btp-author-playtest.",
                )
            )
    tick = frames[0]["tick"] if frames else 0
    for collection, operation in (
        ("seams", lambda item: seam(geometry, item, tick, output)),
        ("sprites", lambda item: sprite(doc, item, output, geometry.source)),
        ("drafts", lambda item: draft(doc, item, output, geometry.source)),
    ):
        for item in plan.get(collection, []):
            try:
                findings.append(operation(item))
            except (EditorError, OSError) as error:
                problem = diagnostic(error)
                problem["object_id"] = item["id"]
                warnings.append(problem)
    crops = []
    for item in plan.get("crops", []):
        frame = next((frame for frame in frames if frame["id"] == item["frame"]), None)
        if not frame:
            warnings.append(
                dict(
                    code="visual.crop_missing",
                    object_id=item["id"],
                    message="The selected frame was not captured.",
                )
            )
            continue
        x, y, w, h = item["rect"]
        image = (
            Image.open(output / frame["runtime"])
            .convert("RGB")
            .crop((x, y, x + w, y + h))
        )
        target = output / ("crop-" + item["id"] + ".png")
        image.save(target)
        crops.append(
            dict(
                id=item["id"],
                frame=item["frame"],
                rect=item["rect"],
                image=target.name,
                sha256=_sha(target),
            )
        )
    doc.unchanged_on_disk()
    if revision(doc) != base:
        raise AuthoringError(
            "revision.conflict", "The project changed during the visual inspection."
        )
    status = (
        "passed"
        if result["status"] == "passed"
        and not warnings
        and len(frames) == sum(s.get("frames", 1) for s in plan["shots"])
        else "incomplete"
    )
    report = dict(
        format=REPORT,
        api_version=1,
        status=status,
        revision=base,
        project_id=doc.manifest["package_id"],
        plan_sha256=_sha(output / "plan.json"),
        scenario_sha256=_sha(output / "original-scenario.json"),
        runtime_sha256=_sha(runner),
        route_status=result["status"],
        frames=frames,
        findings=findings,
        crops=crops,
        warnings=warnings,
        report="index.html",
        limitations=[
            "Exploration terrain is traced from the authored map and saved state.",
            "Sprites are candidate rectangles. Effects, interfaces and transparency can obscure them.",
            "Seam and silhouette findings are comparisons chosen by the author, not judgments of appearance.",
        ],
    )
    (output / "report.json").write_bytes(encoded(report))
    html_report(output, report)
    return dict(
        api_version=1,
        status=status,
        revision=base,
        output=str(output),
        report=str(output / "report.json"),
        browser=str(output / "index.html"),
        frames=len(frames),
        findings=len([f for f in findings if f["status"] == "review"]),
        warnings=warnings,
    )


def trace(folder, frame_id, at):
    folder = plain_path(folder)
    report = read_json(folder / "report.json")
    if report.get("format") != REPORT:
        raise AuthoringError("visual.report", "Choose a visual report directory.")
    frame = next((item for item in report["frames"] if item["id"] == frame_id), None)
    if frame is None:
        raise AuthoringError("object.missing", "Unknown frame ID.", object_id=frame_id)
    if (
        len(at) != 2
        or any(type(v) is not int for v in at)
        or not (0 <= at[0] < 320 and 0 <= at[1] < 200)
    ):
        raise AuthoringError(
            "coordinate.bounds", "Use a screen pixel inside 320 by 200."
        )
    from editor_model import child

    path = child(folder, frame["runtime"])
    if _sha(path) != frame["runtime_sha256"]:
        raise AuthoringError("visual.changed", "The captured frame changed.")
    actual = list(Image.open(path).convert("RGB").getpixel(tuple(at)))
    view = frame["view"]
    x, y = at
    result = dict(
        status="ok",
        frame=frame_id,
        tick=frame["tick"],
        screen=at,
        rgb=actual,
        plane=view["plane"],
        project_id=report["project_id"],
        revision=report["revision"],
    )
    if view["plane"] == "event":
        result.update(
            event=frame["state"]["event"],
            event_page=frame["camera"]["event_page"],
            source=frame.get("event_source"),
        )
        return result
    if view["plane"] != "exploration":
        result["reason"] = view.get("reason", "This screen has no map projection.")
        return result
    cell = next(
        (
            v
            for v in view["cells"]
            if v["clip"][0] <= x < v["clip"][0] + v["clip"][2]
            and v["clip"][1] <= y < v["clip"][1] + v["clip"][3]
        ),
        None,
    )
    if not cell:
        result["reason"] = "This pixel is outside the traced map viewport."
        return result
    candidates = []
    for unit in view["units"]:
        ux, uy, w, h = unit["rect"]
        if ux <= x < ux + w and uy <= y < uy + h:
            item = {key: value for key, value in unit.items() if key != "alpha_mask"}
            mask = unit.get("alpha_mask")
            item["pixel_has_alpha"] = (
                bool(mask[y - uy][x - ux] == "1") if mask else None
            )
            candidates.append(item)
    ground = child(folder, "frames/" + frame_id + "/ground.png")
    if _sha(ground) != view.get("ground_sha256"):
        raise AuthoringError("visual.changed", "The retained map projection changed.")
    expected = list(Image.open(ground).convert("RGB").getpixel(tuple(at)))
    result.update(
        terrain=cell,
        terrain_rgb=expected,
        matches_terrain=actual == expected,
        unit_candidates=candidates,
        basis="A matching color is evidence of the ground color. Sprite pixels may be obscured by later drawing.",
    )
    return result


def html_report(folder, report):
    # The report is local and contains decoded assets. It never contacts a
    # service. Escape inline JSON so a project string cannot close the script.
    payload = json.dumps(report, ensure_ascii=True, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    pages = [
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
        "<title>Visual inspection</title><style>",
        "body{font:15px system-ui;background:#172431;color:#eaf2f7;margin:24px}",
        "h1,h2{color:#fff} section{background:#243847;padding:16px;margin:16px 0;border-radius:8px}",
        "img{image-rendering:pixelated;max-width:100%;height:auto;background:#000}",
        ".frames{display:flex;gap:18px;flex-wrap:wrap}.frame{max-width:640px}",
        ".frame img{width:640px;cursor:crosshair;border:1px solid #789}",
        "pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#101b22;padding:10px}",
        ".finding img{max-width:480px}a{color:#9fe4ff}</style></head><body>",
        "<h1>Visual inspection</h1><p>Click a runtime image to inspect its map position and candidate sources. Images are local to this report.</p>",
        "<p>Status "
        + html.escape(report["status"])
        + " · Revision "
        + html.escape(report["revision"])
        + " · Route "
        + html.escape(report["route_status"])
        + "</p>",
        '<section><h2>Checkpoint frames</h2><div class="frames">',
    ]
    for frame in report["frames"]:
        view = frame["view"]
        path = html.escape(frame["runtime"], quote=True)
        pages.append(
            '<div class="frame"><h3>'
            + html.escape(frame["id"])
            + " · tick "
            + str(frame["tick"])
            + "</h3>"
            + '<img src="'
            + path
            + '" data-frame="'
            + html.escape(frame["id"], quote=True)
            + '" alt="Runtime capture">'
            + "<p>Click to inspect · "
        )
        if view["plane"] == "exploration":
            base = "frames/" + frame["id"] + "/"
            pages.append(
                '<a href="'
                + html.escape(base + "comparison.png", quote=True)
                + '">Map and runtime</a> · '
                + '<a href="'
                + html.escape(base + "overlay.png", quote=True)
                + '">Movement and collision overlay</a>'
            )
        else:
            pages.append(html.escape(view.get("reason", "No terrain projection")))
        pages.append(
            '</p><pre id="trace-'
            + html.escape(frame["id"], quote=True)
            + '">Select a pixel.</pre></div>'
        )
    pages.append("</div></section><section><h2>Selected crops</h2>")
    for crop in report["crops"]:
        pages.append(
            '<div class="finding"><h3>'
            + html.escape(crop["id"])
            + "</h3><p>Frame "
            + html.escape(crop["frame"])
            + " · screen "
            + html.escape(str(crop["rect"]))
            + '</p><img src="'
            + html.escape(crop["image"], quote=True)
            + '" alt="Selected runtime crop"></div>'
        )
    pages.append("</section><section><h2>Declared checks</h2>")
    for finding in report["findings"]:
        ident = finding.get("id", finding.get("object_id", ""))
        pages.append(
            '<div class="finding" id="finding-'
            + html.escape(ident, quote=True)
            + '"><h3>'
            + html.escape(ident)
            + " · "
            + html.escape(finding["status"])
            + "</h3><p>"
            + html.escape(finding["message"])
            + '</p><img src="'
            + html.escape(finding["image"], quote=True)
            + '" alt="Check crop"><pre>'
            + html.escape(json.dumps(finding, indent=2))
            + "</pre></div>"
        )
    pages.append(
        "</section><section><h2>Warnings</h2><pre>"
        + html.escape(json.dumps(report["warnings"], indent=2))
        + "</pre>"
    )
    pages.append(
        "</section><section><h2>Interpretation</h2><p>"
        + html.escape(" ".join(report["limitations"]))
        + " In the overlay, red marks walls, blue marks water, amber marks rough ground, pale green marks woods, yellow outlines units and a green arrow shows movement."
        + "</p></section>"
    )
    pages.append(
        "<script>const report="
        + payload
        + """;
document.querySelectorAll('img[data-frame]').forEach(img=>img.addEventListener('click',e=>{
 const r=img.getBoundingClientRect(),x=Math.floor((e.clientX-r.left)*320/r.width),y=Math.floor((e.clientY-r.top)*200/r.height);
 const f=report.frames.find(q=>q.id===img.dataset.frame),v=f.view;
 const result={screen:[x,y],tick:f.tick,plane:v.plane};
 if(v.plane==='exploration'){
  result.terrain=v.cells.find(c=>x>=c.clip[0]&&x<c.clip[0]+c.clip[2]&&y>=c.clip[1]&&y<c.clip[1]+c.clip[3])||null;
  result.unit_candidates=v.units.filter(u=>x>=u.rect[0]&&x<u.rect[0]+u.rect[2]&&y>=u.rect[1]&&y<u.rect[1]+u.rect[3]).map(u=>{
   const {alpha_mask,...item}=u;item.pixel_has_alpha=alpha_mask?alpha_mask[y-u.rect[1]][x-u.rect[0]]==='1':null;return item;
  });
  result.note='Sprite pixels may be obscured by later drawing.';
 }else if(v.plane==='event'){result.event=f.state.event;result.page=f.camera.event_page;result.source=f.event_source;}
 else result.reason=v.reason;
 document.getElementById('trace-'+f.id).textContent=JSON.stringify(result,null,2);
}));
</script></body></html>"""
    )
    (Path(folder) / "index.html").write_text("".join(pages), encoding="utf-8")
