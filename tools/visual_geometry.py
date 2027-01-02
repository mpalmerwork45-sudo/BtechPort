"""Map pixels back to editable terrain and bounded runtime capture coordinates."""

from pathlib import Path
import copy
import hashlib
import json

from PIL import Image, ImageDraw
from authoring_contract import AuthoringError
from authoring_service import find
from authoring_visuals import VisualSource
from editor_model import encoded
from event_editing import editor_data
from world_editing import token
from world_review import Surface


def source_location(doc, section, collection, identity, compiled_source=None):
    if doc.source is not None:
        source = compiled_source or doc.source
        match = next(
            (
                item
                for item in source.locations
                if item["section"] == section
                and item["collection"] == collection
                and item["id"] == identity
            ),
            None,
        )
        if match:
            return dict(file=match["file"], field_path=match["field_path"])
        if section in source.index["sections"]:
            if collection == "worlds" and "world" in (doc.adventure or {}):
                collection = "world"
            return dict(
                file=source.index["sections"][section], field_path="$." + collection
            )
    else:
        key = {"adventure": "adventure", "art": "graphics", "content": "definitions"}[
            section
        ]
        if key in doc.manifest:
            return dict(
                file=doc.manifest[key],
                field_path="$." + collection + "[" + identity + "]",
            )
    return None


class Geometry:
    def __init__(self, doc, settings=None):
        self.doc = doc
        self.a = doc.adventure
        if not self.a or self.a.get("chi_native"):
            raise AuthoringError(
                "visual.unsupported",
                "Visual terrain tracing requires an authored adventure.",
            )
        self.tiles = {token(tile): tile for tile in self.a["tiles"]}
        self.scenes = {m["id"]: m for m in self.a["maps"]}
        if doc.source is not None:
            from campaign_source import CampaignSource

            # Include valid unsaved forms and new definitions in the lookup.
            self.source = CampaignSource(doc.root, doc.source_files())
        else:
            self.source = None
        self.visual = VisualSource(doc, settings)
        self.worlds = {}
        self.frames = {}
        self.images = {im["id"]: im for im in (doc.art or {}).get("images", [])}
        self.origins = editor_data(doc).get("tile_sources", {})
        presentation = doc.manifest.get("presentation")
        palette = (
            json.loads(doc.files()[presentation]).get("palette", [])
            if presentation
            else []
        )
        self.background = tuple(bytes.fromhex(palette[0])) if palette else (0, 0, 0)

    def location(self, section, collection, identity):
        return source_location(self.doc, section, collection, identity, self.source)

    def world(self, identity):
        if identity not in self.worlds:
            self.worlds[identity] = Surface(self.doc, identity)
        return self.worlds[identity]

    def tile_at(self, collection, identity, x, y, state=None):
        source = None
        if collection == "worlds":
            surface = self.world(identity)
            if not (0 <= x < surface.width and 0 <= y < surface.height):
                return None
            piece = surface.world["pieces"][y // 8][x // 8]
            value = surface.jigsaws[piece][y % 8][x % 8]
            source = dict(
                collection="jigsaws",
                id=piece,
                at=[x % 8, y % 8],
                location=self.location("adventure", "jigsaws", piece),
            )
            for i, patch in enumerate(surface.world.get("patches", [])):
                px, py = patch["at"]
                rows = patch["rows"]
                if 0 <= y - py < len(rows) and 0 <= x - px < len(rows[y - py]):
                    value = rows[y - py][x - px]
                    source = dict(
                        collection="worlds",
                        id=identity,
                        layer="patch",
                        index=i,
                        at=[x, y],
                        location=self.location("adventure", "worlds", identity),
                    )
            for key, scene in surface.cities.items():
                sx, sy = scene["origin"]
                xx, yy = x - sx, y - sy
                if 0 <= yy < len(scene["rows"]) and 0 <= xx < len(scene["rows"][yy]):
                    value = scene["rows"][yy][xx]
                    layer = "base"
                    for i, overlay in enumerate(scene["overlays"]):
                        dx, dy = overlay["at"]
                        rows = overlay["rows"]
                        if (
                            0 <= yy - dy < len(rows)
                            and 0 <= xx - dx < len(rows[yy - dy])
                            and rows[yy - dy][xx - dx] != " "
                        ):
                            value = rows[yy - dy][xx - dx]
                            layer = "overlay " + str(i + 1)
                    source = dict(
                        collection="maps",
                        id=key,
                        layer=layer,
                        at=[xx, yy],
                        location=self.location("adventure", "maps", key),
                    )
                    break
        else:
            scene = find(self.a["maps"], identity)[1]
            if not (0 <= y < len(scene["rows"]) and 0 <= x < len(scene["rows"][y])):
                return None
            value = scene["rows"][y][x]
            layer = "base"
            for i, overlay in enumerate(scene["overlays"]):
                dx, dy = overlay["at"]
                rows = overlay["rows"]
                if (
                    0 <= y - dy < len(rows)
                    and 0 <= x - dx < len(rows[y - dy])
                    and rows[y - dy][x - dx] != " "
                ):
                    value = rows[y - dy][x - dx]
                    layer = "overlay " + str(i + 1)
            source = dict(
                collection="maps",
                id=identity,
                layer=layer,
                at=[x, y],
                location=self.location("adventure", "maps", identity),
            )
        living = (state or {}).get("living", {})
        for change in self.a.get("terrain_changes", []):
            if not living.get("changes", {}).get(change["id"]):
                continue
            if "world" in change:
                if collection != "worlds" or change["world"] != identity:
                    continue
                dx, dy = x, y
            elif collection == "maps":
                if change["map"] != identity:
                    continue
                dx, dy = x, y
            else:
                town = self.scenes[change["map"]]
                if change["map"] not in self.world(identity).cities:
                    continue
                dx, dy = x - town["origin"][0], y - town["origin"][1]
            rx, ry, rw, rh = change["rect"]
            if rx <= dx < rx + rw and ry <= dy < ry + rh:
                value = change["tile"]
                source = dict(
                    collection="terrain_changes",
                    id=change["id"],
                    at=[dx, dy],
                    location=self.location(
                        "adventure", "terrain_changes", change["id"]
                    ),
                )
                break
        else:
            if collection == "worlds":
                for actor in self.a.get("world_actors", []):
                    active = living.get("actors", {}).get(actor["id"], {})
                    if (
                        active.get("enabled")
                        and active.get("world") == identity
                        and active.get("at") == [x, y]
                    ):
                        value = (actor["stop_tiles"][active["stop"]]
                                 if "stop_tiles" in actor else actor["tile"])
                        source = dict(
                            collection="world_actors",
                            id=actor["id"],
                            at=[x, y],
                            location=self.location(
                                "adventure", "world_actors", actor["id"]
                            ),
                        )
                        break
        tile = self.tiles[value]
        asset = dict(sheet=tile["sheet"], graphic=tile["graphic"])
        if tile["sheet"] == "package:art" and tile["graphic"] in self.images:
            image = self.images[tile["graphic"]]
            asset.update(
                image=image["id"],
                sha256=hashlib.sha256(encoded(image)).hexdigest(),
                source=self.location("art", "images", image["id"]),
                origin=self.origins.get(image["id"]),
            )
        return dict(
            at=[x, y],
            tile=tile["id"],
            terrain=tile["terrain"],
            sheet=tile["sheet"],
            graphic=tile["graphic"],
            asset=asset,
            owner=source,
            definition=self.location("adventure", "tiles", tile["id"]),
        )

    def pixels(self, cell, tick):
        key = (cell["sheet"], str(cell["graphic"]))
        if key not in self.frames:
            tile = self.tiles[cell["tile"]]
            if tile["sheet"] == "package:art":
                image = self.images[tile["graphic"]]
                frames = []
                for frame in image["frames"]:
                    rows = []
                    for row in frame:
                        colors = []
                        for index in range(0, len(row), 8):
                            rgba = bytes.fromhex(row[index : index + 8])
                            rgb = [
                                (
                                    rgba[k] * rgba[3]
                                    + self.background[k] * (255 - rgba[3])
                                    + 127
                                )
                                // 255
                                for k in range(3)
                            ]
                            colors.append(
                                "#" + "".join(f"{value:02x}" for value in rgb)
                            )
                        rows.append(colors)
                    frames.append(rows)
                self.frames[key] = (frames, image.get("frame_ticks", 8))
            else:
                self.frames[key] = self.visual.tile_frames(tile)
        frames, ticks = self.frames[key]
        frame = (tick // ticks) % len(frames)
        return frames[frame], frame

    def render(self, frame, state, camera, output):
        actual = Image.open(frame).convert("RGB")
        if actual.size != (320, 200):
            raise AuthoringError(
                "visual.frame", "Expected a 320 by 200 player capture."
            )
        if camera["plane"] != "exploration":
            return dict(
                plane=camera["plane"],
                reason="The captured screen is an event, menu or combat view.",
            )
        viewport = camera["viewport"]
        vx, vy, width, height = viewport
        ox, oy = camera["origin"]
        collection = "worlds" if camera["coordinates"] == "world_pixels" else "maps"
        identity = camera["scene"]
        tick = state["tick"]
        ground = Image.new("RGB", actual.size, (0, 0, 0))
        overlay = actual.convert("RGBA")
        mark = Image.new("RGBA", actual.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(mark)
        cells = []
        mismatches = 0
        compared = 0
        left = (ox) // 16
        right = (ox + width + 15) // 16
        top = (oy + vy) // 16
        bottom = (oy + vy + height + 15) // 16
        for y in range(top, bottom):
            for x in range(left, right):
                cell = self.tile_at(collection, identity, x, y, state)
                if not cell:
                    continue
                rows, index = self.pixels(cell, tick)
                cell["frame"] = index
                sx = vx + x * 16 - ox
                sy = y * 16 - oy
                tile = Image.new("RGB", (16, 16))
                tile.putdata([tuple(bytes.fromhex(c[1:])) for row in rows for c in row])
                # The map can extend beyond the viewport. Crop before pasting
                # so its predicted pixels cannot leak into a HUD panel.
                x1, y1 = max(sx, vx), max(sy, vy)
                x2, y2 = min(sx + 16, vx + width), min(sy + 16, vy + height)
                if x2 <= x1 or y2 <= y1:
                    continue
                ground.paste(tile.crop((x1 - sx, y1 - sy, x2 - sx, y2 - sy)), (x1, y1))
                cell.update(screen=[sx, sy, 16, 16], clip=[x1, y1, x2 - x1, y2 - y1])
                cells.append(cell)
                color = {
                    "wall": (250, 45, 55, 100),
                    "water": (40, 125, 250, 60),
                    "rough": (255, 180, 35, 55),
                    "woods": (100, 200, 80, 45),
                }.get(cell["terrain"])
                if color:
                    draw.rectangle((x1, y1, x2 - 1, y2 - 1), fill=color)
                draw.rectangle((x1, y1, x2 - 1, y2 - 1), outline=(255, 255, 255, 75))
                for yy in range(y1, y2):
                    for xx in range(x1, x2):
                        compared += 1
                        mismatches += actual.getpixel((xx, yy)) != ground.getpixel(
                            (xx, yy)
                        )
        # Unit rectangles are candidates, including transparent pixels. They
        # must never be labelled as confirmed topmost pixels on that basis.
        units = copy.deepcopy(camera.get("units", []))
        for unit in units:
            x, y, w, h = unit["rect"]
            unit["definition"] = self.location("content", "mechs", unit["id"])
            if unit.get("image") in self.images:
                image = self.images[unit["image"]]
                frame = image["frames"][unit["frame"]]
                unit["image_source"] = self.location("art", "images", image["id"])
                unit["image_origin"] = self.origins.get(image["id"])
                unit["image_sha256"] = hashlib.sha256(encoded(image)).hexdigest()
                unit["alpha_mask"] = [
                    "".join(
                        "1" if int(row[i + 6 : i + 8], 16) else "0"
                        for i in range(0, len(row), 8)
                    )
                    for row in frame
                ]
            draw.rectangle(
                (x, y, x + w - 1, y + h - 1), outline=(255, 235, 0, 255), width=1
            )
        overlay = Image.alpha_composite(overlay, mark).convert("RGB")
        folder = Path(output)
        ground.save(folder / "ground.png")
        overlay.save(folder / "overlay.png")
        pair = Image.new("RGB", (640, 200))
        pair.paste(ground, (0, 0))
        pair.paste(actual, (320, 0))
        pair.save(folder / "comparison.png")
        return dict(
            plane="exploration",
            collection=collection,
            area=identity,
            cells=cells,
            units=units,
            viewport=viewport,
            origin=camera["origin"],
            camera_at=[vx, 0],
            ground=str((folder / "ground.png").name),
            overlay=str((folder / "overlay.png").name),
            comparison=str((folder / "comparison.png").name),
            compared_pixels=compared,
            different_pixels=mismatches,
            basis="Ground is the authored tile projection. Actors, markers, effects and UI may cover it.",
        )
