"""Check actual Tk canvas pixels against the CHI terrain trial's player frames."""

import json
import time
import tkinter as tk

from PIL import ImageGrab, Image, ImageChops
from editor_workspace import Workspace, existing_view
from large_world_demo import VALIDATOR
from world_review import Surface


def capture(doc, output, settings, frames, sites):
    window = tk.Tk()
    workspace = Workspace(window, VALIDATOR, output / "settings")
    window.geometry("1600x1050+0+0")
    errors = []
    window.report_callback_exception = lambda kind, error, tb: errors.append(error)

    def pump():
        deadline = time.monotonic() + 30
        while True:
            window.update()
            if errors:
                raise errors.pop(0)
            if not workspace.tasks.jobs:
                return
            if time.monotonic() > deadline:
                raise RuntimeError(workspace.status.get())
            time.sleep(0.01)

    def crop(x, y, width, height):
        canvas = world.canvas
        px = round(x * 16 - canvas.canvasx(0))
        py = round(y * 16 - canvas.canvasy(0))
        if min(px, py) < 0 or px + width > canvas.winfo_width() or py + height > canvas.winfo_height():
            raise AssertionError(
                ("Crop outside the editor", x, y, px, py, canvas.winfo_width(), canvas.winfo_height())
            )
        left = canvas.winfo_rootx() + px
        top = canvas.winfo_rooty() + py
        return ImageGrab.grab(bbox=(left, top, left + width, top + height)).convert("RGB")

    def display(value):
        world.display_choice.set(value)
        world.display_choice.event_generate("<<ComboboxSelected>>")
        pump()

    records = json.loads((output / "route/report.json").read_bytes())["steps"]
    checks = {}
    try:
        workspace.app.settings.update(settings)
        workspace.app.set_document(doc)
        workspace.open_world()
        world = workspace.app.map_editor.world_editor
        world.window.lift()
        pump()
        world.zoom_control.set(16)
        pump()
        for index, (site, _, (ox, oy)) in enumerate(sites):
            world.planet.current(int(index == 2))
            world.planet.event_generate("<<ComboboxSelected>>")
            world.guides.set(False)
            world.markers.set(False)
            world.clear_hover()
            world.center(ox + 12, oy + 12)
            display("Artwork")
            crop(ox, oy, 384, 384).save(output / (site + "-town.png"))
            surface = Surface(doc, world.world_id)
            assert surface.row(oy + 13, ox + 13, 4, cities=False) == ["trial:bank-15"] * 4
            for label, step in frames.items():
                if not label.startswith(site + "-") or label.endswith("-door"):
                    continue
                state = records[step - 1]["state"]
                assert state["world"] == world.world_id
                x, y = state["world_at"]
                left, top = x / 2 - 6, y / 2 - 6
                world.center(left + 7, top + 6)
                pump()
                expected = crop(left, top, 216, 200)
                expected.save(output / (label + "-editor.png"))
                actual = Image.open(output / (label + ".png")).crop((104, 0, 320, 200))
                # Mask the two live units only. Check the complete sign
                # separately, including its appearance across sector edges.
                diff = ImageChops.difference(actual, expected)
                for box in [(96, 64, 120, 88), (104, 96, 112, 104)]:
                    diff.paste((0, 0, 0), box)
                sx, sy = round((ox + 8 - left) * 16) + 4, round((oy + 15 - top) * 16) - 8
                if sx < 216 and sx + 8 > 0 and sy < 200 and sy + 8 > 0:
                    box = (sx, sy, sx + 8, sy + 8)
                    sign = next(im for im in doc.art["images"] if im["name"] == "Yard sign")
                    icon = Image.frombytes("RGBA", (8, 8), bytes.fromhex("".join(sign["frames"][0])))
                    expected.paste(icon, (sx, sy), icon)
                    diff.paste(ImageChops.difference(actual, expected).crop(box), box)
                if diff.getbbox():
                    diff.save(output / (label + "-diff.png"))
                    raise AssertionError((label, left, top, diff.getbbox()))
                checks[label] = dict(origin=[left, top], checked_pixels=216 * 200 - 24 * 24 - 8 * 8)
            world.center(ox + 12, oy + 12)
            world.markers.set(True)
            display("Walls")
            assert len(world.canvas.find_withtag("entrance")) == 2 * len(world.town_choices)
            assert world.canvas.find_withtag("wall")
            crop(ox, oy, 384, 384).save(output / (site + "-walls.png"))
            if index == 0:
                ImageGrab.grab().save(output / "workspace.png")
                world.markers.set(False)
                display("Overhead")
                # The first location is within one camera radius of both
                # positive edges. The world map clamps to 704,856 here.
                overhead = Image.open(output / "overhead.png")
                mini = crop(ox, oy, 384, 384)
                checked = 0
                for y in range(8, 24):
                    for x in range(24):
                        if (x - 20) ** 2 + (y - 10) ** 2 <= 4:
                            continue
                        assert mini.getpixel((16 * x + 8, 16 * y + 8)) == overhead.getpixel(
                            (ox + x - 704, oy + y - 856 + 16)
                        ), (x, y)
                        checked += 1
                checks["overhead"] = dict(checked_pixels=checked)
                display("Artwork")
            world.markers.set(False)
            world.draw()
            world.preview_button.invoke()
            pump()
            view = existing_view(world, "compiled-world")
            assert view and not view.canvas.find_withtag("entrance")
            x, y = view.result["at"]
            assert view.result["rows"] == [surface.row(yy, x, 32) for yy in range(y, y + 24)]
            assert sorted(d["at"] for d in view.result["entrances"]) == [
                [2 * ox + 16, 2 * oy + 30],
                [2 * ox + 40, 2 * oy + 12],
            ]
            world.window.lift()
            pump()
        world.planet.current(0)
        world.planet.event_generate("<<ComboboxSelected>>")
        pump()
        for x, y in [(1023, 0), (0, 1023), (1023, 1023), (0, 0)]:
            world.center(x, y)
            pump()
            crop(x, y, 16, 16)
        # Check the live image at the jigsaw boundary without redrawing the canvas.
        from unittest.mock import patch

        clock = world.owner.tile_animation
        with patch.object(clock, "frame", return_value=0) as phase:
            clock.refresh()
            pump()
            first = crop(0, 0, 16, 16)
            phase.return_value = 1
            clock.refresh()
            pump()
            assert ImageChops.difference(first, crop(0, 0, 16, 16)).getbbox()
        checks["jigsaw_animation"] = True
        assert not doc.dirty
        return checks
    finally:
        workspace.play_session.shutdown()
        workspace.tasks.shutdown()
        window.destroy()
