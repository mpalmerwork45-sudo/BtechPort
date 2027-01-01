"""Write and replay a branch through the Construction Kit's actual controls."""

import copy
from pathlib import Path
import tempfile
import time
import tkinter as tk

from PIL import ImageGrab

from authoring_service import revision
from campaign_routes_demo import AT, FORK, NIGHT, plan, prepare
from campaign_source import build
from convoy_demo import VALIDATOR, YARD
from editor_model import ProjectDocument, encoded
from editor_sources import open_sources
from editor_tasks import snapshot
from editor_workspace import Workspace


def run(env, work):
    with tempfile.TemporaryDirectory(prefix='narrative-gui-', dir=work) as temporary:
        output = Path(temporary)
        doc = prepare(output / 'trial')
        original = build(doc, output / 'baseline')
        root = tk.Tk()
        workspace = Workspace(root, VALIDATOR, output / 'settings')
        root.geometry('1024x740+0+0')
        errors = []
        root.report_callback_exception = lambda kind, error, traceback: errors.append(error)

        def pump(until=lambda: True):
            deadline = time.monotonic() + 35
            while True:
                root.update()
                if errors:
                    raise errors.pop(0)
                if until():
                    return
                if time.monotonic() >= deadline:
                    raise AssertionError(workspace.status.get())
                time.sleep(.01)

        try:
            app = workspace.app
            app.set_document(doc)
            app.settings['player'] = str(VALIDATOR.parent / 'btech-port')
            view = workspace.invoke('Narrative')
            pump()
            assert view.window.winfo_viewable()
            view.search.set('bring the crew home')
            pump()
            assert set(view.record_rows.values()) == {('objectives', 'copper:lift-crew'), ('objectives', 'copper:ferry-crew')}
            view.select_object('events', NIGHT)
            assert ('From', 'event', ('world_events', 'copper:flood-watch')) in view.context.links[view.selected]
            view.select_object('events', 'copper:check-road')
            assert 'changed copper:washed-road = 0' in view.story.get('1.0', 'end')

            routes = plan()
            routes['cases'] = [case for case in routes['cases'] if case['id'] != 'late-tow']
            mistaken_tile = copy.deepcopy(next(case for case in routes['cases'] if case['id'] == 'ferry-crew'))
            mistaken_tile.update(id='tile-finding', name='Deliberate tile assertion')
            next(step['tile'] for step in mistaken_tile['steps'] if 'tile' in step)['id'] = 'beacon:road'
            routes['cases'].append(mistaken_tile)
            path = output / 'routes.json'
            path.write_bytes(encoded(routes))
            baseline = revision(snapshot(app._editor_scope))
            undo_count = len(doc.undo_stack)
            view.open_plan(path)
            view.select_object('events', FORK)
            form = view.change_branch()
            pump()
            assert form.apply_button.winfo_viewable()
            # Both destinations have the same displayed title. The selected
            # value still explicitly identifies which story node to edit.
            destination = next(value for value in form.widgets['destination'].ids if value.startswith('copper:ferry-report  '))
            form.values['destination'].set(destination)
            form.apply_button.invoke()
            pump()
            assert not form.window.winfo_exists(), form.error.get()
            assert next(event for event in doc.adventure['events'] if event['id'] == FORK)['options'][0]['next'] == 'copper:ferry-report'
            assert len(doc.undo_stack) == undo_count + 1

            view.select_event_routes()
            assert set(view.cases.selection()) == {'tow-crew', 'ferry-crew', 'tile-finding'}
            view.run_selected()
            pump(lambda: view.job is None)
            results = {case['id']: case for case in view.result['cases']}
            assert {key: case['status'] for key, case in results.items()} == {
                'tow-crew': 'failed', 'ferry-crew': 'passed', 'tile-finding': 'failed',
            }
            assert set(view.result['checkpoints']) == {'repair', 'withdrew', 'rescue-choice'}
            event_item = next(key for key, finding in view.result_rows.items() if finding.get('object_id') == 'copper:ferry-report')
            view.findings.selection_set(event_item)
            view.open_finding()
            pump()
            assert app.map_editor.event_graph().selected == 'copper:ferry-report'
            view.window.lift()
            tile_item = next(key for key, finding in view.result_rows.items() if finding.get('field_path', '').endswith('.tile'))
            view.findings.selection_set(tile_item)
            view.open_finding()
            pump()
            assert app.map_editor.scene()['id'] == YARD
            assert app.map_editor.cursor == tuple(v * 2 for v in AT)

            view.window.lift()
            workspace.invoke('Undo')
            pump()
            assert revision(snapshot(app._editor_scope)) == baseline
            view.cases.selection_set('tow-crew', 'ferry-crew')
            view.run_selected(compare=True)
            pump(lambda: view.job is None)
            assert view.result['status'] == 'passed', view.result
            assert all(case['comparison']['exact_final_save'] for case in view.result['cases'])
            assert 'tile-finding' in view.result['unselected_cases']
            ImageGrab.grab(xdisplay=env['DISPLAY']).save(work / 'narrative-routes-gui.png')
            view.cases.selection_set('tow-crew')
            view.play_checkpoint()
            pump(lambda: not workspace.play_session.preparing)
            assert workspace.play_session.process and workspace.play_session.process.poll() is None
            assert workspace.play_session.save_slot.is_relative_to(workspace.play_session.folder)
            workspace.play_session.stop()
            pump(lambda: workspace.play_session.process is None)
            view.select_object('events', 'copper:check-road')
            pump()
            ImageGrab.grab(xdisplay=env['DISPLAY']).save(work / 'narrative-context-gui.png')

            sources = open_sources(app)
            sources.build(output / 'rebuilt')
            pump(lambda: not any(job.owner is sources for job in workspace.tasks.jobs))
            rebuilt = ProjectDocument(output / 'rebuilt', VALIDATOR)
            assert original['fingerprint'][:16] in sources.status.get()
            assert rebuilt.adventure == doc.adventure
            assert revision(snapshot(app._editor_scope)) == baseline
            assert not workspace.problems, workspace.problems
            print('PASS narrative search and links, branch edit, route comparisons, finding navigation, checkpoint Play, Undo and rebuild.', flush=True)
        finally:
            workspace.play_session.shutdown()
            workspace.tasks.shutdown()
            root.destroy()
