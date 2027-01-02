"""Drive the real Tk workspace against a temporary, independent freight yard."""

import argparse
from pathlib import Path
import tkinter as tk

from editor_model import ProjectDocument
from editor_workspace import Workspace
from living_world_demo import HOME, ORIGIN, VALIDATOR, make_game, verify


def run(output):
    output.mkdir(parents=True)
    doc = make_game(output, False)
    root = tk.Tk()
    root.geometry("1440x940+0+0")
    kit = Workspace(root, VALIDATOR, output / "settings")
    kit.app.set_document(doc)
    failures = []
    root.report_callback_exception = lambda kind, error, trace: failures.append(error)

    def pump():
        root.update()
        if failures:
            raise failures.pop(0)

    def apply(form, **values):
        pump()
        assert form.apply_button.winfo_viewable()
        for k, v in values.items():
            form.values[k].set(v)
        form.apply_button.invoke()
        pump()
        assert not form.window.winfo_exists(), form.error.get()

    try:
        kit.open_world(HOME)
        pump()
        maps = kit.app.map_editor
        world = maps.world_editor
        x, y = ORIGIN
        world.zoom_control.set(12)
        world.center(x + 4, y + 12)
        pump()
        for tag in ("regions", "terrain_changes", "world_actors"):
            assert world.canvas.find_withtag(tag), tag
        assert world.living_button.winfo_viewable()
        world.selection_rect = (x - 4, y + 1, x - 2, y + 2)
        apply(world.living_form("regions"), id="freight:test", name="North crossing", kind="road")
        assert doc.adventure["regions"][-1]["rect"] == [x - 4, y + 1, 3, 2]
        assert doc.adventure["regions"][-1]["world"] == HOME
        kit.edit_history(False)
        pump()
        assert doc.adventure["regions"][-1]["id"] != "freight:test"
        kit.edit_history(True)
        pump()
        assert doc.adventure["regions"][-1]["id"] == "freight:test"
        kit.open_world(HOME)
        pump()
        world.selection_rect = (x - 4, y + 1, x - 2, y + 2)
        apply(world.living_form("terrain_changes"), id="freight:north", tile="beacon:road")
        assert doc.adventure["terrain_changes"][-1]["world"] == HOME
        inspector = maps.missions()
        for collection, changes in [
            ("world_actors", dict(name="Night rail service")),
            ("travel_links", dict(name="North ferry")),
            ("world_events", dict(minute="602")),
            ("combat_groups", dict(stock="1")),
            ("regions", dict(kind="road")),
        ]:
            inspector.select_page(collection)
            pump()
            key = doc.adventure[collection][0]["id"]
            apply(inspector.edit(collection, identity=key), **changes)
            for k, v in changes.items():
                assert str(doc.adventure[collection][0][k]) == v
        inspector.select_page("world_actors")
        poses = ["freight:train"] * 4
        apply(inspector.edit("world_actors", identity="freight:freighter"),
              stop_tiles=" ".join(poses))
        assert doc.adventure["world_actors"][0]["stop_tiles"] == poses
        inspector.listings["world_actors"].selection_set("freight:freighter")
        inspector.show_map("world_actors")
        pump()
        assert world.problem_location == (HOME, x + 15, y + 6)
        for event in doc.adventure["events"]:
            if event["op"] in ("wait", "actor", "travel", "terrain", "check"):
                maps.event_id = event["id"]
                maps.render_event_form(event)
                maps.apply_event()
                pump()
                assert next(e for e in doc.adventure["events"] if e["id"] == event["id"]) == event
        doc.save()
        loaded = ProjectDocument(doc.root, VALIDATOR)
        assert loaded.adventure == doc.adventure
        print(verify(loaded, output, False))
    finally:
        kit.play_session.shutdown()
        kit.tasks.shutdown()
        root.destroy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output.resolve())
