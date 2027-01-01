"""District expansion, real navigation failures, ownership and deterministic builds."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import authoring_review as review
import district_review as district
from authoring_contract import AuthoringError, read_json
from authoring_inspect import query
from authoring_protection import edit_rule
from authoring_scenarios import run
from authoring_service import apply_batch, revision
from district_demo import BAD_DOOR, base_world, verify
from district_recipe import EXAMPLE, SCHEMA, compile_recipe, request, scenarios
from editor_model import EditorError, encoded
from large_world_demo import VALIDATOR, RUNNER
from suite_authoring import suites


class District(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='test district ')
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.recipe = read_json(ROOT / EXAMPLE)
        self.doc = base_world(self.path)

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, str(ROOT / 'tools/author.py'), *map(str, args)],
                                cwd=self.path, text=True, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout[:900] + result.stderr[:500])
        return json.loads(result.stdout)

    def test_native_district_roundtrip(self):
        root = self.path / 'proof'
        report = verify(root)
        self.assertEqual(report['failure']['object_id'], 'spur:box')
        self.assertEqual(report['repair']['at'], [24, 24])
        self.assertEqual([probe['status'] for probe in report['attempts']], ['unreachable']*3 + ['passed'])
        self.assertEqual(report['routes']['contracts']['resumed'], ['paid-1', 'paid-2'])
        self.assertEqual(report['routes']['contracts']['credits'], 2050)
        self.assertEqual(report['routes']['gates']['credits'], 500)
        self.assertTrue({'README.md', 'CREDITS.md', 'LICENSE.md'} <= set(report['identical_files']))
        self.assertEqual({a['kind'] for a in review.read(root / 'district')['artifacts']}, {'map', 'events', 'world'})

    def test_plan_partial_groups_and_exact_undo(self):
        baseline = revision(self.doc)
        plan = self.path / 'plan'
        self.assertEqual(district.prepare(self.doc, self.recipe, plan)['status'], 'ready')
        self.assertEqual(revision(self.doc), baseline)
        record = review.recheck(self.doc, plan, self.path / 'partial', ['layout'])
        self.assertEqual(record['status'], 'ready')
        self.assertEqual(record['selected'], ['layout'])
        self.assertFalse(any(c['path'].startswith('adventure.events') for c in record['changes']))
        self.assertEqual(review.selected_request(record['request'], ['tests'])[1], ['layout', 'story', 'tests'])
        review.apply(self.doc, plan)
        expected = revision(self.doc)
        self.assertEqual(expected, read_json(plan / 'plan.json')['result_revision'])
        self.assertEqual(len(self.doc.undo_stack), 1)
        self.assertEqual(len(suites(self.doc)), 1)
        self.doc.undo()
        self.assertEqual(revision(self.doc), baseline)
        self.assertFalse(suites(self.doc))
        self.doc.redo()
        self.assertEqual(revision(self.doc), expected)

    def test_template_instances_references_and_refresh(self):
        apply_batch(self.doc, compile_recipe(self.doc, self.recipe))
        a = self.doc.adventure
        self.assertEqual([e['enemies'][0]['at'] for e in a['encounters']], [[24, 30], [36, 32]])
        self.assertEqual(query(self.doc, 'context', identity='spur:east')['collection'], 'maps')
        self.assertEqual(query(self.doc, 'object', 'town_layouts', 'spur:east')['source'], 'spur:depot')
        self.assertEqual(query(self.doc, 'object', 'test_suites', 'switchyard')['cases'], ['contracts', 'gates'])
        info = query(self.doc, 'context', 'variables', 'spur:signal')
        self.assertEqual({r['id'] for r in info['references']['items']},
                         {'spur:lamps-fact', 'spur:stores-gate', 'switchyard'})
        old = copy.deepcopy(a['maps'][-1]['entrances'])
        a = copy.deepcopy(a)
        a['maps'][1]['rows'][1][1] = 'beacon:road'
        self.doc.replace_adventure(a)
        apply_batch(self.doc, request(self.doc, 'Refresh layout', ['adventure.maps/spur:east'],
                                      [dict(op='city.refresh', map='spur:east')]))
        self.assertEqual(self.doc.adventure['maps'][-1]['rows'][1][1], 'beacon:road')
        self.assertEqual(self.doc.adventure['maps'][-1]['entrances'], old)

    def test_story_only_job_and_second_planet(self):
        from world_editing import create_world
        a = copy.deepcopy(self.doc.adventure)
        second = create_world(a, 'spur', 16, 8, 'Other')
        self.doc.replace_adventure(a)
        for job in self.recipe['jobs']:
            job.pop('deploy')
        trial = dict(self.recipe, world=second, templates=[])
        proposal = compile_recipe(self.doc, trial)
        self.assertIn('adventure.worlds/' + second, proposal['scope'])
        apply_batch(self.doc, proposal, dry_run=True)
        apply_batch(self.doc, compile_recipe(self.doc, self.recipe))
        for case in scenarios(self.recipe)['cases']:
            result = run(self.doc, case['scenario'], self.path / case['id'], RUNNER)
            self.assertEqual(result['status'], 'passed', result['diagnostics'])

    def test_eight_job_chain_and_limit(self):
        for number in range(3, 9):
            job = copy.deepcopy(self.recipe['jobs'][0])
            job.update(id=f'spur:job-{number}', fact=f'spur:fact-{number}',
                       requires=self.recipe['facts'][-1]['id'])
            job.pop('deploy')
            job['site'].update(id=f'spur:door-{number}', at=[(number-2)*6, 34])
            self.recipe['jobs'].append(job)
            self.recipe['facts'].append(dict(id=job['fact'], name=f'Fact {number}'))
        apply_batch(self.doc, compile_recipe(self.doc, self.recipe))
        chain = suites(self.doc)[0]['cases'][0]['scenario']
        result = run(self.doc, chain, self.path / 'eight', RUNNER)
        self.assertEqual(result['status'], 'passed', result['diagnostics'])
        self.assertEqual(result['result']['state']['credits'], 5950)
        self.recipe['jobs'].append(self.recipe['jobs'][0])
        with self.assertRaises(AuthoringError) as caught:
            compile_recipe(self.doc, self.recipe)
        self.assertEqual(caught.exception.diagnostic['field_path'], '$.jobs')

    def test_validation_prevents_collisions_unknown_ids_and_cycles(self):
        for code, values in [('district.order', dict(requires='spur:keys')),
                             ('district.fact', dict(fact='spur:unknown')),
                             ('district.duplicate', dict(id='spur:lamps')),
                             ('district.template', dict(deploy=dict(template='spur:lost', party_at=[12, 14]))),
                             ('request.invalid', dict(id='spur:' + 'x'*57)),
                             ('request.invalid', dict(extra=True))]:
            with self.subTest(code=code):
                broken = copy.deepcopy(self.recipe)
                broken['jobs'][1].update(values)
                with self.assertRaises(AuthoringError) as caught:
                    compile_recipe(self.doc, broken)
                self.assertEqual(caught.exception.diagnostic['code'], code)
        baseline = revision(self.doc)
        duplicate = dict(self.recipe, map='spur:home')
        with self.assertRaises(EditorError):
            apply_batch(self.doc, compile_recipe(self.doc, duplicate))
        self.assertEqual(baseline, revision(self.doc))

    def test_protected_base_and_nested_marker(self):
        baseline = revision(self.doc)
        attack = request(self.doc, 'Change protected ground', ['adventure.maps/spur:home'], [
            dict(op='map.paint', map='spur:home', start=[11, 8], tile='beacon:wall')])
        conflict = review.prepare(self.doc, attack, self.path / 'attempt', visuals=False)
        self.assertEqual(conflict['conflicts'][0]['rule'], 'mill-pond')
        with self.assertRaisesRegex(AuthoringError, 'Protected content'):
            review.apply(self.doc, self.path / 'attempt')
        self.assertEqual(baseline, revision(self.doc))
        apply_batch(self.doc, compile_recipe(self.doc, self.recipe))
        for kind in ('map_region', 'world_region'):
            where = dict(map='spur:east', rect=[12, 12, 1, 1]) if kind == 'map_region' else dict(
                world='spur:world', rect=[68, 28, 1, 1])
            edit_rule(self.doc, dict(id='office', kind=kind, label='Preserve hand-tuned marker', **where))
            before = revision(self.doc)
            move = dict(op='marker.move', id='spur:box', map='spur:east', kind='entrance', at=[26, 24])
            with self.assertRaises(AuthoringError):
                apply_batch(self.doc, request(self.doc, 'Move marker', ['adventure.maps/spur:east'], [move]))
            self.assertEqual(revision(self.doc), before)

    def test_stale_human_work_is_preserved(self):
        folder = self.path / 'plan'
        district.prepare(self.doc, self.recipe, folder, visuals=False)
        a = copy.deepcopy(self.doc.adventure)
        a['events'][0]['text'] = 'Keep my writing.'
        self.doc.replace_adventure(a)
        with self.assertRaises(AuthoringError) as caught:
            review.apply(self.doc, folder)
        self.assertEqual(caught.exception.diagnostic['code'], 'revision.conflict')
        self.assertEqual(self.doc.adventure['events'][0]['text'], 'Keep my writing.')

    def test_no_external_inputs_in_suite_commands(self):
        for external in [dict(file='outside.json'), dict(scenario=dict(format='btp-author-scenario-v1',
                checkpoint=dict(file='outside.btp', sha256='0'*64), steps=[dict(op='pages')])),
                dict(fixture='ops.json', scenario=dict(format='btp-author-scenario-v1', steps=[dict(op='pages')]))]:
            proposal = compile_recipe(self.doc, self.recipe)
            proposal['operations'][-1]['value']['cases'] = [dict(id='remote', **external)]
            with self.assertRaises(AuthoringError) as caught:
                apply_batch(self.doc, proposal)
            self.assertEqual(caught.exception.diagnostic['code'], 'suite.external')
            self.assertFalse(suites(self.doc))

    def test_cli_plan_and_portable_replay(self):
        schema = read_json(ROOT / 'schemas/district-recipe-v1.schema.json')
        self.assertEqual({k: v for k, v in schema.items() if k != '$schema'}, SCHEMA)
        self.assertEqual(self.cli('recipe', 'list')['recipes'][1]['schema'], SCHEMA)
        args = ('recipe', 'plan', self.doc.root, '--file', ROOT / EXAMPLE, '--output', 'plan', '--expected-revision')
        issue = self.cli(*args, '0'*64, success=False)
        self.assertEqual(issue['diagnostics'][0]['code'], 'revision.conflict')
        plan = self.cli(*args, revision(self.doc))
        self.assertEqual(plan['status'], 'ready')
        # Prove replay has no dependency on the after snapshot or live files.
        folder = self.path / 'portable'
        folder.mkdir()
        for name in ('plan.json', 'commands.json', 'recipe.json', 'before'):
            (self.path / 'plan' / name).rename(folder / name)
        self.doc.root.rename(self.path / 'unavailable')
        replay = self.cli('recipe', 'replay', folder, '--output', 'built')
        self.assertEqual(replay['revision'], plan['result_revision'])
        self.assertTrue((self.path / 'built/game/README.md').exists())
        with self.assertRaises(EditorError):
            district.replay(folder, self.path / 'built', VALIDATOR)
        (folder / 'before/README.md').write_text('Changed')
        with self.assertRaisesRegex(AuthoringError, 'documentation'):
            district.replay(folder, self.path / 'changed', VALIDATOR)
        self.assertFalse((self.path / 'changed').exists())

    def test_reject_tampered_or_cancelled_replays(self):
        folder = self.path / 'plan'
        district.prepare(self.doc, self.recipe, folder, visuals=False)
        with self.assertRaises(AuthoringError):
            district.replay(folder, self.path / 'cancelled', VALIDATOR, cancelled=lambda: True)
        self.assertFalse((self.path / 'cancelled').exists())
        batch = read_json(folder / 'commands.json')
        batch['operations'][0]['at'] = [80, 8]
        (folder / 'commands.json').write_bytes(encoded(batch))
        with self.assertRaisesRegex(AuthoringError, 'expansion'):
            district.replay(folder, self.path / 'changed', VALIDATOR)
        self.assertFalse((self.path / 'changed').exists())
        with self.assertRaises(EditorError):
            district.prepare(self.doc, self.recipe, self.doc.root / 'overwrite')
        with self.assertRaises(EditorError):
            district.prepare(self.doc, self.recipe, ROOT / 'Original DOS')
        self.assertFalse((self.doc.root / 'overwrite').exists())

    def test_frontage_search_skips_protection_and_rejects_another_route(self):
        self.recipe['jobs'][0]['site']['at'] = BAD_DOOR
        apply_batch(self.doc, compile_recipe(self.doc, self.recipe))
        edit_rule(self.doc, dict(id='steps', kind='map_region', map='spur:east', rect=[12, 12, 1, 1],
                                 label='Keep these steps clear'))
        self.doc.save()
        baseline = revision(self.doc)
        scenario = scenarios(self.recipe)['cases'][0]['scenario']
        result = run(self.doc, scenario, self.path / 'route', RUNNER)
        args = ('recipe', 'repair', self.doc.root, '--report', result['report'], '--find-frontage')
        found = self.cli(*args, '--output', 'automatic')
        self.assertEqual(found['status'], 'ready')
        self.assertIn(dict(at=[24, 24], status='protected'), found['search']['attempts'])
        self.assertNotEqual(found['at'], [24, 24])
        self.assertEqual(found['search']['attempts'][-1]['status'], 'passed')
        self.assertEqual(revision(self.doc), baseline)
        self.assertEqual(review.check_candidate(self.path / 'automatic', VALIDATOR, runner=RUNNER,
                         suite=self.path / 'automatic' / found['suite'])['status'], 'passed')
        (self.path / 'route/scenario.json').write_bytes(encoded(dict(scenario, seed=17)))
        failure = self.cli(*args, '--output', 'tampered', success=False)
        self.assertEqual(failure['diagnostics'][0]['code'], 'district.scenario')
        self.assertFalse((self.path / 'tampered').exists())

    def test_repair_accepts_only_current_matching_failed_door(self):
        self.recipe['jobs'][0]['site']['at'] = BAD_DOOR
        apply_batch(self.doc, compile_recipe(self.doc, self.recipe), save=True)
        result = run(self.doc, scenarios(self.recipe)['cases'][0]['scenario'], self.path / 'route', RUNNER)
        report = read_json(Path(result['report']))
        output = self.path / 'repair'
        for field, wrong in [('code', 'route.interrupted'), ('code', 'route.budget'),
                             ('field_path', '$.steps[7].world'), ('object_id', 'spur:office')]:
            altered = copy.deepcopy(report)
            altered['diagnostics'][0][field] = wrong
            with self.assertRaises(AuthoringError):
                district.repair(self.doc, altered, [24, 24], output)
        with self.assertRaises(AuthoringError):
            district.repair(self.doc, report, BAD_DOOR, output)
        self.assertFalse(output.exists())
        fixed = self.cli('recipe', 'repair', self.doc.root, '--report', result['report'],
                         '--at', 24, 24, '--output', output)
        self.assertEqual(fixed['operations'], 1)
        review.apply(self.doc, output)
        with self.assertRaises(AuthoringError) as caught:
            district.repair(self.doc, report, [26, 24], self.path / 'stale')
        self.assertEqual(caught.exception.diagnostic['code'], 'revision.conflict')


if __name__ == '__main__':
    unittest.main()
