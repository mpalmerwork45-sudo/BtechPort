"""Private visual references and port-version regression sentinels."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from chi_fidelity import BASELINE, SCENES, actions, compare, create_folder, sha
from editor_model import EditorError


class FidelityChecks(unittest.TestCase):
    def test_inputs_cannot_silently_shorten_or_change(self):
        baseline = json.loads(BASELINE.read_bytes())
        for edition in ('original', 'updated'):
            cases = baseline['editions'][edition]
            self.assertEqual(set(cases), set(SCENES))
            for scene, metrics in cases.items():
                inputs = actions(scene)
                self.assertEqual(metrics['tick'], len(inputs))
                self.assertEqual(metrics['inputs'], sha(''.join(a+'\n' for a in inputs).encode()))
                self.assertEqual((len(metrics['state']), len(metrics['frame']), len(metrics['save'])), (16,64,64))

    def test_comparison_checks_state_pixels_and_reload(self):
        metrics = dict(frame='hash', state='old', save='save')
        state = dict(state_digest='old', audio={'effect': 7}, mode='building')
        native = (metrics, state, b'example', [])
        self.assertFalse(compare(metrics, native, (metrics, dict(state,state_digest='new'), b'example', [])))
        imported = (metrics, dict(state,audio={'effect':0}), b'edited', ['reload.save'])
        self.assertEqual(compare(dict(metrics,state='other'), native, imported),
                         ['baseline.state','import.audio','import.frame','import.reload.save'])

    def test_output_never_targets_inputs_or_an_existing_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            for folder in [ROOT/'Original DOS/private', ROOT/'UnBattletech/private', Path(tmp)/'private']:
                with self.assertRaises(EditorError):
                    create_folder(folder, ROOT/'Original DOS')
        with tempfile.TemporaryDirectory(dir=ROOT/'work') as tmp:
            folder = Path(tmp)
            with self.assertRaises(EditorError):
                create_folder(folder/'nested', folder)
            with self.assertRaises(FileExistsError):
                create_folder(folder, ROOT/'Original DOS')
            self.assertEqual(list(folder.iterdir()), [])

    def test_neighbours_do_not_wrap_or_cross_areas(self):
        from chi_style import context
        refs = context([dict(id='town', rows=[['a','b'],['b','c']]),
                        dict(id='piece', rows=[['b']])])
        self.assertEqual(refs['a']['neighbours'], dict(E=[('b',1)],S=[('b',1)]))
        self.assertEqual(refs['b']['uses'], {'town':2, 'piece':1})
        self.assertEqual(refs['b']['example_xy']['town'], [1,0])


@unittest.skipUnless(all((ROOT/name).is_file() for name in
    ('Original DOS/BTECH.EXE','build/btech-headless','build/btp-project')), 'Needs native tools and DOS 1.03')
class LocalLibrary(unittest.TestCase):
    def test_both_editions_native_imported_and_art(self):
        from chi_style import inspect_art, lookup
        from PIL import Image
        with tempfile.TemporaryDirectory(dir=ROOT/'work') as tmp:
            folder = Path(tmp)/'references'
            cmd = [sys.executable, ROOT/'tools/chi_fidelity.py', 'check', '--output', folder]
            report = json.loads(subprocess.check_output(cmd, cwd=tmp, timeout=150))
            self.assertTrue(report['passed'])
            self.assertEqual(report['scenes'], 2*len(SCENES))
            self.assertFalse(list(folder.rglob('*.btp')))
            self.assertFalse(list(folder.rglob('*.bin')))
            self.assertEqual(lookup(folder, ['tile'], 1)['matches'], 1000)
            self.assertEqual(lookup(folder, ['electricity'], 1)['matches'], 10)
            self.assertEqual(lookup(folder, ['sprite'], 1)['matches'], 376)
            tile, = lookup(folder, ['chi:land-87'], 1)['entries']
            self.assertEqual(tile['crop'], [112,80,16,16])
            self.assertEqual(tile['loop']['ticks'],4)
            walk, = lookup(folder, ['chi:walk-146'], 1)['entries']
            self.assertEqual(walk['directions']['Right'], [152,153,150,151])
            frame, = lookup(folder, ['chi:o0'], 1)['entries']
            self.assertEqual(len(frame['retrace_units']),18)
            self.assertEqual(len(frame['crops']), 18)
            index = json.loads((folder/'index.json').read_bytes())
            self.assertEqual(len(index['entries']), 1492)
            for name in {e['file'] for e in index['entries']}:
                with Image.open(folder/name) as png:
                    png.verify()
            self.assertIn('All scene checks passed', (folder/'index.html').read_text())
            tool = ROOT/'build/btp-project'
            project = ROOT/'examples/beacon-demo'
            self.assertEqual(inspect_art(folder, project, tool)['reviewed'], 0)
            # Exercise the advisory check without writing to a real project.
            from unittest.mock import patch
            art = {'id': 'test:door', 'kind': 'tile', 'width':16, 'height':16,
                   'frames': [['010203ff'*16]*16]}
            before = copy.deepcopy(art)
            with patch('editor_model.ProjectDocument') as doc:
                doc.return_value.art = dict(images=[art])
                doc.return_value.manifest = dict(package_id='test')
                result = inspect_art(folder, project, tool, art['id'], tile['id'])
                self.assertEqual(result['images'][0]['warnings'], ['loop_timing','palette'])
                self.assertEqual(result['images'][0]['outside_pixels'], 256)
                self.assertEqual(art, before)
                with self.assertRaises(EditorError):
                    inspect_art(folder, project, tool, 'missing')
