"""Real native route comparison and the earliest actionable failure."""

import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from authoring_contract import AuthoringError, read_json
from authoring_service import revision
from campaign_routes import run_routes, validate
from campaign_routes_demo import FORK, plan, prepare
from campaign_route_comparison import compare_evidence
from convoy_demo import RUNNER
from editor_model import encoded
from narrative_context import NarrativeContext


class CampaignRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(prefix='campaign-routes-')
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.doc = prepare(cls.root / 'game')
        cls.plan = plan()
        cls.compare = run_routes(cls.doc, cls.plan, cls.root / 'compare', RUNNER, compare=True)

    def test_shared_setup_and_uninterrupted_routes_agree(self):
        self.assertEqual(self.compare['status'], 'passed', self.compare['cases'])
        self.assertEqual(len(self.compare['checkpoints']), 7)
        self.assertEqual(len(self.compare['cases']), 8)
        for case in self.compare['cases']:
            self.assertEqual(case['comparison']['status'], 'matched', case)
            self.assertTrue(case['comparison']['exact_final_save'])
            self.assertGreater(case['comparison']['uninterrupted_ticks'], case['comparison']['continuation_ticks'])
        loss = self.root / 'compare/case-carrier-loss/from-checkpoint/report.json'
        self.assertEqual(read_json(loss)['combat'][0]['outcome'], 'loss')

    def test_focused_run_only_plays_selected_setup_and_continuation(self):
        before = revision(self.doc)
        result = run_routes(self.doc, self.plan, self.root / 'focused', RUNNER, case_ids=['ferry-crew', 'tow-crew'])
        self.assertEqual(result['status'], 'passed', result)
        self.assertEqual(list(result['checkpoints']), ['repair', 'withdrew', 'rescue-choice'])
        self.assertEqual(len(result['unselected_cases']), 6)
        self.assertNotIn('uninterrupted', result['cases'][0])
        self.assertFalse((self.root / 'focused/case-last-wave').exists())
        self.assertEqual(revision(self.doc), before)

    def test_comparison_reports_first_changed_payload_with_its_scene(self):
        # Use evidence from actual player runs. Changing one recorded state
        # hash tests the comparison without forcing a non-deterministic game.
        import shutil

        output = self.root / 'compare'
        case = output / 'case-ferry-crew'
        changed = self.root / 'different'
        shutil.copytree(case / 'from-checkpoint', changed)
        report = read_json(changed / 'report.json')
        report['steps'][1]['state_sha256'] = '0' * 64
        report['steps'][1]['state']['credits'] += 1
        report['steps'][3]['state_sha256'] = '1' * 64
        (changed / 'report.json').write_bytes(encoded(report))
        setup, chains = validate(self.plan)
        chain = chains['rescue-choice']
        segments = [(name, output / ('setup-' + name) / 'report.json', len(setup[name]['steps'])) for name in chain]
        segments.append((None, changed / 'report.json', len(report['steps'])))
        result = compare_evidence(case / 'from-start/report.json', segments)
        self.assertEqual(result['status'], 'diverged')
        issue = result['first_difference']
        self.assertEqual(issue['segment_step'], 2)
        self.assertEqual(issue['object_id'], 'copper:ferry-report')
        self.assertEqual(issue['full_step'], 2 + sum(len(setup[name]['steps']) for name in chain))
        self.assertEqual(issue['difference']['fields']['credits']['actual'], report['steps'][1]['state']['credits'])

    def test_cycles_and_stale_plan_fail_before_starting_player(self):
        broken = copy.deepcopy(self.plan)
        broken['checkpoints'][0]['after'] = 'withdrew'
        with self.assertRaises(AuthoringError):
            validate(broken)
        with patch('campaign_routes.run') as launch:
            with self.assertRaises(AuthoringError):
                run_routes(self.doc, dict(self.plan, expected_revision='0'*64), self.root / 'stale', RUNNER)
            launch.assert_not_called()
        self.assertFalse((self.root / 'stale').exists())

    def test_cancelled_selection_retains_report_and_no_success(self):
        result = run_routes(self.doc, self.plan, self.root / 'cancelled', RUNNER,
                            case_ids=['ferry-crew'], cancelled=lambda: True)
        self.assertEqual(result['status'], 'cancelled')
        self.assertEqual(result['checkpoints'], {})
        self.assertEqual(result['cases'][0]['status'], 'not_run')
        self.assertTrue((self.root / 'cancelled/report.json').is_file())

    def test_narrative_links_use_identity_and_include_timed_triggers(self):
        context = NarrativeContext(self.doc)
        first = context.records[('objectives', 'copper:lift-crew')]
        second = context.records[('objectives', 'copper:ferry-crew')]
        self.assertEqual(first['title'], second['title'])
        self.assertNotEqual(first['id'], second['id'])
        self.assertIn(('To', 'Send the tow crew', ('events', 'copper:check-road')), context.links[('events', FORK)])
        self.assertIn(('From', 'event', ('world_events', 'copper:flood-watch')), context.links[('events', 'copper:night-order')])


if __name__ == '__main__':
    unittest.main()
