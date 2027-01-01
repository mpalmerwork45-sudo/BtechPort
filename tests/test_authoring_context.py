"""Stable IDs and cropped queries across maps, source files and world space."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from authoring_contract import AuthoringError
from authoring_inspect import query
from authoring_protection import edit_rule
from authoring_scenarios import run
from authoring_service import revision
from campaign_source import convert
from world_route_demo import create

TOOL = ROOT / 'build/btp-project'


class Context(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        doc = create(self.root / 'base', TOOL)
        a = copy.deepcopy(doc.adventure)
        a['regions'] = [dict(id='survey:gate', name='Gate', map='survey:port',
                             rect=[4, 9, 4, 4], repeat='always')]
        doc.replace_adventure(a)
        edit_rule(doc, dict(id='landmark', label='Landmark', kind='world_region',
                            world='survey:aster', rect=[65, 26, 1, 1]))
        self.doc = convert(doc, self.root / 'source')

    def test_region_coordinates_and_hidden_ground(self):
        before = self.doc.source_files()
        local = query(self.doc, 'region', identity='survey:gate')
        self.assertEqual(local['rect'], [4, 9, 4, 4])
        features = {v['id']: v for v in local['features']['items']}
        self.assertEqual(features['landmark']['rect'], [5, 10, 1, 1])
        self.assertEqual(features['survey:shuttle']['at'], [10, 20])
        world = query(self.doc, 'region', 'worlds', 'survey:aster', rect=[63, 23, 4, 4])
        self.assertEqual(world['rows'][0][1], 'beacon:grass')
        self.assertEqual(world['ground'][0][1], 'beacon:water')
        self.assertEqual(len(world['jigsaws']), 4)
        other = query(self.doc, 'region', 'worlds', 'survey:boreal', rect=[63, 23, 4, 4])
        self.assertFalse(other['features']['items'])
        self.assertEqual(before, self.doc.source_files())
        for rect in ([5, 10, 4, 4], [4, 9, 0, 1], [4, 9, 33, 2]):
            with self.assertRaises(AuthoringError):
                query(self.doc, 'region', identity='survey:gate', rect=rect)

    def test_odd_door_anchor_and_cross_collection_ids(self):
        a = copy.deepcopy(self.doc.adventure)
        port = next(m for m in a['maps'] if m['id'] == 'survey:port')
        port['entrances'][0]['at'] = [9, 20]
        # Detached layout shares a name with a planet, not its coordinate space.
        a['maps'].append(dict(copy.deepcopy(port), id='survey:aster', entrances=[]))
        self.doc.replace_adventure(a)
        crop = query(self.doc, 'region', 'worlds', 'survey:aster', rect=[65, 26, 1, 1])
        door = next(item for item in crop['features']['items'] if item['id']=='survey:shuttle')
        self.assertEqual(door['owner_collection'], 'maps')
        self.assertEqual(door['rect'], [65, 26, 1, 1])
        corner = query(self.doc, 'region', 'worlds', 'survey:aster', rect=[0, 0, 4, 4])
        self.assertFalse(corner['features']['items'])

    def test_door_owner_source_and_reference_pages(self):
        value = query(self.doc, 'context', 'entrances', 'survey:shuttle', limit=1)
        self.assertEqual(value['scope'], 'adventure.maps/survey:port')
        self.assertIn('survey-port', value['source']['file'])
        self.assertIn('survey:shuttle', value['source']['field_path'])
        self.assertEqual(value['references']['next_offset'], 1)
        refs = query(self.doc, 'context', identity='survey:outbound')['references']['items']
        self.assertTrue(any(r['id'] == 'survey:shuttle' and r['direction'] == 'in' for r in refs))
        self.assertTrue(any(r['id'] == 'survey:landing' and r['direction'] == 'out' for r in refs))
        with self.assertRaises(AuthoringError):
            query(self.doc, 'context', 'entrances', 'survey:missing')

    def test_cli_revision_check(self):
        command = [sys.executable, str(ROOT / 'tools/author.py'), 'inspect', str(self.doc.root),
                   '--query', 'context', '--id', 'survey:shuttle', '--expected-revision']
        for stamp, status in [(revision(self.doc), 'ok'), ('0' * 64, 'error')]:
            execution = subprocess.run(command + [stamp], cwd=self.root, capture_output=True, text=True)
            report = json.loads(execution.stdout)
            self.assertEqual(report['status'], status)
            if status == 'error':
                self.assertEqual(report['diagnostics'][0]['code'], 'revision.conflict')

    def test_route_failure_identifies_requested_door(self):
        case = dict(format='btp-author-scenario-v1', steps=[dict(op='pages'), dict(op='walk', entrance='survey:return')])
        report = run(self.doc, case, self.root / 'proof', ROOT / 'build/btp-author-playtest')
        issue = report['diagnostics'][0]
        self.assertEqual(issue['code'], 'route.transfer_required')
        self.assertEqual(issue['field_path'], '$.steps[1].entrance')
        self.assertEqual(issue['object_id'], 'survey:return')
        self.assertEqual(issue['location']['map'], 'survey:landing')


if __name__ == '__main__':
    unittest.main()
