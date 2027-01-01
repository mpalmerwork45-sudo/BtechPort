"""Exercise district creation and a one-door repair through the real Tk workspace."""
import json
import subprocess
import tempfile
import time
import tkinter as tk
from pathlib import Path

from PIL import ImageGrab
from authoring_contract import read_json
from authoring_scenarios import run as play
from authoring_service import revision
from district_demo import BAD_DOOR, base_world
from district_recipe import EXAMPLE
from district_review import repair
from editor_changes import open_changes
from editor_model import ProjectDocument, encoded
from editor_tasks import snapshot
from editor_workspace import Workspace
from large_world_demo import ROOT, RUNNER, VALIDATOR
from suite_authoring import suites


def compare_players(env, game, folder):
    """Feed the generated route through SDL events and compare its complete replay."""
    common = ['--project', str(game), '--save-file', str(folder / 'smoke.btp')]
    actions, record = folder / 'replay.actions', folder / 'sdl.actions'

    def execute(tool, replay, frame, *options):
        result = subprocess.run([str(ROOT / 'build' / tool), *common, '--replay', str(replay),
                                 '--frame', str(folder / frame), *options], env=dict(env, SDL_AUDIODRIVER='dummy'),
                                cwd=ROOT, capture_output=True, text=True, timeout=45, check=True)
        return json.loads(result.stdout)

    native = execute('btech-port', actions, 'sdl.ppm', '--smoke-replay', '--smoke-fast', '--record', str(record))
    headless = execute('btech-headless', record, 'headless.ppm')
    assert record.read_text().splitlines() == actions.read_text().splitlines() + ['idle']*5
    assert native == headless and (folder / 'sdl.ppm').read_bytes() == (folder / 'headless.ppm').read_bytes()
    assert native['credits'] == read_json(folder / 'report.json')['result']['state']['credits']


def run(env, work):
    with tempfile.TemporaryDirectory(prefix='district gui ', dir=work) as temp:
        folder = Path(temp)
        doc = base_world(folder)
        window = tk.Tk()
        workspace = Workspace(window, VALIDATOR, folder / 'settings')
        window.geometry('1024x740+0+0')
        errors = []
        window.report_callback_exception = lambda kind, error, tb: errors.append(error)

        def pump():
            deadline = time.monotonic() + 35
            while True:
                window.update()
                if errors:
                    raise errors.pop(0)
                if not workspace.tasks.jobs:
                    return
                if time.monotonic() > deadline:
                    raise AssertionError('Worker did not finish. ' + workspace.status.get())
                time.sleep(.01)

        def capture(name):
            ImageGrab.grab(xdisplay=env['DISPLAY']).save(work / ('district-' + name + '.png'))

        try:
            app = workspace.app
            app.set_document(doc)
            scope = app._editor_scope
            baseline = revision(snapshot(scope))
            view = open_changes(app)
            view.load_file(ROOT / EXAMPLE)
            pump()
            assert view.record['status'] == 'ready', view.status.get()
            assert len(view.record['groups']) == 3 and 'mill-pond' in view.protected.get_children()
            assert view.apply_button.winfo_viewable()
            assert view.map_id.get() == 'spur:east' and view.photos
            assert 'spur:lamps-fact' in view.routes['after'].get('1.0', 'end')
            assert 'spur:lamps-fact' not in view.routes['before'].get('1.0', 'end')
            view.detail.select(3)
            pump()
            capture('events')
            view.detail.select(4)
            pump()
            checks = view.review_checks
            assert checks.recipe_cases.winfo_viewable()
            checks.recipe_cases.invoke()
            pump()
            assert checks.impact and checks.full_button.instate(['!disabled']), checks.note.get()
            checks.full_button.invoke()
            pump()
            assert all(checks.listing.set(name, 'result') == 'Passed' for name in ('contracts', 'gates'))
            capture('checks')
            assert revision(snapshot(scope)) == baseline
            view.apply_button.invoke()
            pump()
            clean = revision(snapshot(scope))
            assert clean != baseline and len(suites(doc)) == 1
            workspace.edit_history(False)
            pump()
            assert revision(snapshot(scope)) == baseline and not suites(doc)

            # Simulate a prior bad proposal. Ask for a fresh one so Undo
            # preserves the handled receipt of the earlier approved change.
            recipe = read_json(ROOT / EXAMPLE)
            recipe['jobs'][0]['site']['at'] = BAD_DOOR
            path = folder / 'bad.json'
            path.write_bytes(encoded(recipe))
            view.load_file(path)
            pump()
            assert view.record['status'] == 'ready'
            view.apply_button.invoke()
            pump()
            broken = revision(snapshot(scope))
            assert broken != clean and broken != baseline
            scenario = suites(doc)[0]['cases'][0]['scenario']
            result = play(snapshot(scope), scenario, folder / 'blocked', RUNNER)
            report = read_json(Path(result['report']))
            fix = folder / 'repair'
            assert repair(snapshot(scope), report, [24, 24], fix)['status'] == 'ready'
            view.open_saved(fix)
            view.detail.select(2)
            pump()
            assert not checks.recipe_cases.winfo_viewable()
            assert len(view.photos) == 2 and len(view.record['changes']) == 1
            capture('repair')
            view.apply_button.invoke()
            pump()
            assert revision(snapshot(scope)) == clean
            workspace.edit_history(False)
            pump()
            assert revision(snapshot(scope)) == broken
            workspace.edit_history(True)
            pump()
            assert revision(snapshot(scope)) == clean
            workspace.invoke('Save project')
            pump()
            reopened = ProjectDocument(doc.root, VALIDATOR)
            assert revision(reopened) == clean
            for case in suites(reopened)[0]['cases']:
                route = folder / case['id']
                assert play(reopened, case['scenario'], route, RUNNER)['status'] == 'passed'
                compare_players(env, route / 'game', route)
            (work / 'district-gui.json').write_bytes(encoded(dict(status='passed', revision=clean,
                checks=['review source events and maps', 'run both generated cases', 'undo creation',
                        'repair and undo just one door', 'redo, save, reopen and play both cases',
                        'same SDL inputs, final states and pixels as headless replays'])))
            print('PASS district review, scenarios, door repair, Undo, Redo, Save and reopen.', flush=True)
        finally:
            workspace.play_session.shutdown()
            workspace.tasks.shutdown()
            window.destroy()
