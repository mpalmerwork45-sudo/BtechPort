"""Edit Copper Line through the real Construction Kit and replay the draft."""

import argparse
from pathlib import Path
import tkinter as tk

import convoy_demo as demo
from campaign_source import build
from editor_model import ProjectDocument
from editor_workspace import Workspace


def run(output):
    output.mkdir(parents=True)
    demo.make_game(output)
    doc = ProjectDocument(output / "source", demo.VALIDATOR)
    root = tk.Tk()
    root.geometry("1440x940+0+0")
    kit = Workspace(root, demo.VALIDATOR, output / "settings")
    kit.app.set_document(doc)
    errors = []
    root.report_callback_exception = lambda kind, exc, tb: errors.append(exc)

    def pump():
        root.update()
        if errors:
            raise errors.pop(0)

    def apply(form, **values):
        pump()
        assert form.apply_button.winfo_viewable()
        for key, value in values.items():
            form.values[key].set(value)
        form.apply_button.invoke()
        pump()
        assert not form.window.winfo_exists(), form.error.get()

    try:
        kit.app.edit_adventure()
        maps = kit.app.map_editor
        inspector = maps.missions()
        inspector.select_page("contracts")
        apply(inspector.edit("contracts", identity=demo.CONTRACT), name="Copper crossing escort")
        assert doc.adventure["contracts"][0]["name"] == "Copper crossing escort"
        kit.edit_history(False)
        pump()
        assert doc.adventure["contracts"][0]["name"] == "Crossing escort"
        kit.edit_history(True)
        pump()
        assert doc.adventure["contracts"][0]["name"] == "Copper crossing escort"
        inspector = maps.missions()
        inspector.select_page("tactical_units")
        apply(inspector.edit("tactical_units", identity=demo.GUN), name="Spur battery crew")
        inspector.select_page("combat_groups")
        apply(inspector.edit("combat_groups", identity=demo.WAVE))
        g = next(g for g in doc.adventure["combat_groups"] if g["id"] == demo.WAVE)
        assert g["stock"] == 14 and g["repeatable"] == 1
        form = inspector.edit("combat_groups", identity=demo.NORTH + "-route")
        child = form.recovery_children["actor"](True, 0)
        apply(child)
        apply(form)
        assert doc.adventure["combat_groups"][0]["units"][0]["unit"] == demo.NORTH
        for event in list(doc.adventure["events"]):
            if event["op"] in ("contract", "pay_debt", "tactical_unit", "recruit", "check"):
                maps.event_id = event["id"]
                maps.render_event_form(event)
                maps.apply_event()
                pump()
                assert next(e for e in doc.adventure["events"] if e["id"] == event["id"]) == event
        doc.save()
        reopened = ProjectDocument(doc.root, demo.VALIDATOR)
        assert reopened.adventure == doc.adventure
        game = output / "rebuilt"
        build(reopened, game)
        print(demo.verify(ProjectDocument(game, demo.VALIDATOR), output))
    finally:
        kit.play_session.shutdown()
        kit.tasks.shutdown()
        root.destroy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output.resolve())
