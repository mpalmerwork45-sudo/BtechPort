"""Use a temporary copy to exercise the Campaign rules tab and native player."""
from pathlib import Path
import json
import shutil
import subprocess
import tempfile
import time


def run(env, work):
    import tkinter as tk
    from editor_model import ProjectDocument
    from editor_workspace import Workspace, existing_view
    from gameplay import profile
    from PIL import ImageGrab

    root = Path(__file__).resolve().parents[1]
    tool = root/'build/btp-project'
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        folder = Path(tmp)
        path = folder/'game'
        shutil.copytree(root/'examples/beacon-demo', path)
        window = tk.Tk()
        workspace = Workspace(window, tool, folder/'settings')
        window.geometry('1280x820+0+0')
        errors = []
        window.report_callback_exception = lambda kind, error, tb: errors.append(error)

        def pump():
            deadline = time.monotonic()+10
            while True:
                window.update()
                if errors:
                    raise errors.pop(0)
                if not workspace.tasks.jobs:
                    return
                if time.monotonic() > deadline:
                    raise AssertionError('Timed out checking draft')
                time.sleep(.015)

        try:
            doc = ProjectDocument(path, tool)
            workspace.app.set_document(doc)
            workspace.invoke('Campaign rules')
            pump()
            view = existing_view(workspace.app, 'gameplay')
            assert view and view.reset_button.instate(['disabled'])
            assert view.controls['combat_default'].get() == 'Enhanced'

            def choose(key, index):
                widget = view.controls[key]
                assert widget.winfo_viewable() and not widget.instate(['disabled'])
                widget.current(index)
                widget.event_generate('<<ComboboxSelected>>')
                pump()

            choose('combat_default', 0)
            choose('allow_combat_change', 1)
            choose('movement_steps', 2)
            workspace.edit_history(False)
            pump()
            assert view.controls['movement_steps'].get() == 'One step'
            workspace.edit_history(True)
            pump()
            assert view.controls['movement_steps'].get() == 'Four steps'
            view.inspect()
            pump()
            assert 'Legacy combat, locked' in view.status.get(), view.status.get()
            assert view.reset_button.winfo_viewable()
            ImageGrab.grab(xdisplay=env['DISPLAY']).save(work/'campaign-rules.png')
            workspace.invoke('Save project')
            pump()
            assert profile(ProjectDocument(path, tool))['movement_steps'] == 4
            state = json.loads(subprocess.check_output([root/'build/btech-headless','--project',path],timeout=10))
            assert state['combat_rules'] == 'legacy' and state['actions_menu']['steps'] == 4
            view.reset_button.invoke()
            pump()
            assert 'gameplay' not in doc.manifest
            choose('rules_profile', 0)
            assert view.controls['combat_default'].instate(['disabled'])
            choose('rules_profile', 1)
            assert view.controls['combat_default'].get() == 'Enhanced'
            assert not workspace.problems, workspace.problems
            print('PASS Campaign rules, native check, Undo/Redo, Save, Play state and inheritance.')
        finally:
            workspace.play_session.shutdown()
            workspace.tasks.shutdown()
            workspace.closing = True
            window.destroy()


if __name__ == '__main__':
    from editor_runtime import prefer_system_tk
    prefer_system_tk()
    import os
    work = Path(__file__).resolve().parents[1]/'work/m6-editor'
    work.mkdir(exist_ok=True, parents=True)
    run(dict(os.environ), work)
