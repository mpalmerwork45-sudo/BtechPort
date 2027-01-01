"""Small, explicit visual checks with editable locations and honest limits."""

import copy
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw
from authoring_contract import AuthoringError, diagnostic
from authoring_service import detached, find
from editor_model import EditorError
from event_editing import editor_data
from visual_geometry import source_location


def seam(geometry, spec, tick, output):
    x, y = spec["at"]
    other = [
        x + int(spec["direction"] == "east"),
        y + int(spec["direction"] == "south"),
    ]
    left = geometry.tile_at(spec["collection"], spec["area"], x, y)
    right = geometry.tile_at(spec["collection"], spec["area"], *other)
    if left is None or right is None:
        raise AuthoringError(
            "coordinate.bounds",
            "Both sides of a join must be within the map or world.",
            object_id=spec["area"],
        )
    first, _ = geometry.pixels(left, tick)
    second, _ = geometry.pixels(right, tick)
    a = (
        [first[i][15] for i in range(16)]
        if spec["direction"] == "east"
        else list(first[15])
    )
    b = (
        [second[i][0] for i in range(16)]
        if spec["direction"] == "east"
        else list(second[0])
    )
    different = [i for i in range(16) if a[i] != b[i]]
    horizontal = spec["direction"] == "east"
    picture = Image.new("RGB", (32 if horizontal else 16, 16 if horizontal else 32))
    for n, rows in enumerate((first, second)):
        tile = Image.new("RGB", (16, 16))
        tile.putdata([tuple(bytes.fromhex(v[1:])) for row in rows for v in row])
        picture.paste(tile, (n * 16, 0) if horizontal else (0, n * 16))
    picture = picture.resize(
        (picture.width * 6, picture.height * 6), Image.Resampling.NEAREST
    )
    draw = ImageDraw.Draw(picture)
    if horizontal:
        draw.line((95, 0, 95, picture.height - 1), fill="#ffff00")
    else:
        draw.line((0, 95, picture.width - 1, 95), fill="#ffff00")
    path = Path(output) / ("seam-" + spec["id"] + ".png")
    picture.save(path)
    threshold = spec.get("max_different_pixels", 0)
    problem = len(different) > threshold
    return dict(
        id=spec["id"],
        kind="seam",
        status="review" if problem else "within_threshold",
        different_pixels=len(different),
        threshold=threshold,
        edge_offsets=different,
        first=left,
        second=right,
        image=path.name,
        location=dict(
            **{spec["collection"][:-1]: spec["area"]},
            at=spec["at"],
            coordinate_space="map_tile"
            if spec["collection"] == "maps"
            else "world_tile",
        ),
        message="Edge pixels differ. Review the join in context."
        if problem
        else "Edge difference is within the declared limit.",
        basis="The author selected this join and threshold. Different colors can be intentional.",
    )


def sprite(doc, spec, output, compiled_source=None):
    image = find((doc.art or {}).get("images", []), spec["image"])[1]
    indices = spec["frames"]
    if len(set(indices)) != len(indices) or max(indices) >= len(image["frames"]):
        raise AuthoringError(
            "visual.frame",
            "Choose distinct existing sprite frames.",
            object_id=image["id"],
        )
    frames = []
    boxes = []
    for index in indices:
        frame = Image.new("RGBA", (image["width"], image["height"]))
        frame.putdata(
            [
                tuple(bytes.fromhex(row[x : x + 8]))
                for row in image["frames"][index]
                for x in range(0, len(row), 8)
            ]
        )
        box = frame.getchannel("A").getbbox()
        frames.append(frame)
        boxes.append(box)
    valid = [box for box in boxes if box]
    if not valid:
        raise AuthoringError(
            "visual.frame",
            "The selected frames are entirely transparent.",
            object_id=image["id"],
        )
    centre = median((box[0] + box[2]) / 2 for box in valid)
    bottom = median(box[3] for box in valid)
    tolerance = spec.get("tolerance", 2)
    details = []
    for index, box in zip(indices, boxes):
        dx = abs((box[0] + box[2]) / 2 - centre) if box else None
        dy = abs(box[3] - bottom) if box else None
        details.append(
            dict(
                frame=index,
                box=list(box) if box else None,
                horizontal_shift=dx,
                bottom_shift=dy,
                status="review"
                if box is None or max(dx, dy) > tolerance
                else "within_tolerance",
            )
        )
    scale = max(1, min(6, 160 // max(image["width"], image["height"])))
    width, height = image["width"] * scale, image["height"] * scale
    sheet = Image.new("RGB", (width * len(frames), height + 18), "#bcbcbc")
    draw = ImageDraw.Draw(sheet)
    for i, frame in enumerate(frames):
        tile = frame.resize((width, height), Image.Resampling.NEAREST)
        sheet.paste(tile, (i * width, 0), tile)
        if details[i]["box"]:
            left, top, right, bottom = details[i]["box"]
            draw.rectangle(
                (
                    i * width + left * scale,
                    top * scale,
                    i * width + right * scale - 1,
                    bottom * scale - 1,
                ),
                outline="#ffff00",
            )
        draw.text((i * width + 2, height + 2), str(indices[i]), fill="#000000")
    path = Path(output) / ("sprite-" + spec["id"] + ".png")
    sheet.save(path)
    return dict(
        id=spec["id"],
        kind="sprite",
        object_id=image["id"],
        status="review"
        if any(d["status"] == "review" for d in details)
        else "within_threshold",
        frames=details,
        tolerance=tolerance,
        median_centre=centre,
        median_bottom=bottom,
        image=path.name,
        source=source_location(doc, "art", "images", image["id"], compiled_source),
        origin=editor_data(doc).get("tile_sources", {}).get(image["id"]),
        field_path="art.images/" + image["id"],
        message="A sprite silhouette shifts beyond the declared tolerance."
        if any(d["status"] == "review" for d in details)
        else "Selected silhouettes are within the declared tolerance.",
        basis="Opaque bounds are a heuristic. Movement, attacks and perspective can intentionally change silhouettes.",
    )


def wrap(text):
    # Match btp_event_lines, including its 25-column fallback for a long word.
    lines = []
    at = 0
    while at < len(text) and len(lines) < 96:
        while at < len(text) and text[at] in " \n":
            at += 1
        if at == len(text):
            break
        end = text.find("\n", at)
        count = (end if end != -1 else len(text)) - at
        if count > 25:
            count = 25
            while count and text[at + count] != " ":
                count -= 1
            if not count:
                count = 25
        lines.append(text[at : at + count])
        at += count
    return lines


def draft(doc, spec, output, compiled_source=None):
    event = find(doc.adventure["events"], spec["id"])[1]
    if event["op"] != "choice":
        raise AuthoringError(
            "visual.event",
            "Text-overflow trials need an existing choice event.",
            object_id=event["id"],
        )
    lines = wrap(spec["text"])
    options = len(event["options"])
    count = len(lines) + options
    candidate = detached(doc)
    adventure = copy.deepcopy(candidate.adventure)
    find(adventure["events"], event["id"])[1]["text"] = spec["text"]
    candidate.replace_adventure(adventure)
    error = None
    try:
        candidate.validate()
    except EditorError as exc:
        error = diagnostic(exc)
    # A rejected draft has no valid runtime frame. This diagram shows the
    # same row positions, explicitly labelled as a layout simulation.
    image = Image.new("RGB", (320, 200), "#111111")
    draw = ImageDraw.Draw(image)
    draw.rectangle((104, 0, 319, 199), outline="#888888")
    for i, line in enumerate(lines[:25]):
        draw.text((112, 8 + i * 8), line, fill="#ffffff")
    for i, option in enumerate(event["options"]):
        draw.text((112, 16 + 8 * (len(lines) + i)), option["label"], fill="#ffff00")
    path = Path(output) / ("draft-" + event["id"].replace(":", "-") + ".png")
    image.save(path)
    problem = count > 21
    return dict(
        kind="text",
        id=event["id"],
        object_id=event["id"],
        field_path="adventure.events/" + event["id"] + ".text",
        status="review" if problem or error else "within_threshold",
        wrapped_lines=len(lines),
        choices=options,
        total_rows=count,
        maximum_rows=21,
        validator=error,
        image=path.name,
        source=source_location(
            doc, "adventure", "events", event["id"], compiled_source
        ),
        message="Text and choices exceed the event panel."
        if problem
        else "The draft fits the declared event row budget.",
        basis="Invalid drafts cannot be loaded by the player. The image is a layout simulation, not a runtime capture.",
    )
