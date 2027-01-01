"""End-to-end checks for opt-in campaign defaults and shared party queries."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from authoring_contract import check, AuthoringError
from authoring_service import apply_batch, revision
from editor_model import EditorError, ProjectDocument, encoded
from gameplay import LEGACY, UPDATED, FORMAT, SKILLS, KITS, profile
from save_migration import compatible

TOOL, PLAYER = ROOT/'build/btp-project', ROOT/'build/btech-headless'


def play(project, folder, *args, actions=(), valid=True):
    replay = folder/'test.actions'
    replay.write_text(''.join(a+'\n' for a in actions))
    result = subprocess.run([PLAYER, '--project', project, '--replay', replay, *args], cwd=folder,
                            capture_output=True, text=True, timeout=15)
    if valid:
        if result.returncode:
            raise AssertionError(result.stderr)
        return json.loads(result.stdout)
    if not result.returncode:
        raise AssertionError('Unexpectedly accepted incompatible save')
    return result.stderr


class CampaignRules(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.game = self.root/'game'
        shutil.copytree(ROOT/'examples/beacon-demo', self.game)
        self.doc = ProjectDocument(self.game, TOOL)
        self.number = 0

    def change(self, scope=None, **changes):
        self.number += 1
        request = dict(api_version=1, request_id='profile-'+str(self.number),
                       project_id=self.doc.manifest['package_id'], expected_revision=revision(self.doc),
                       label='Configure campaign', scope=scope or ['manifest', 'content'],
                       operations=[dict(op='project.configure', changes=changes)])
        return apply_batch(self.doc, request)

    def test_no_implicit_upgrade_rules_and_source_roundtrip(self):
        from authoring_inspect import summary, capabilities
        from campaign_source import convert, build
        initial = self.doc.files()
        info = summary(self.doc, TOOL)['gameplay']
        self.assertEqual(info['configured'], 0)
        self.assertEqual(info['campaign'], 'independent')
        self.assertEqual(info['combat_default'], 'enhanced')
        self.assertEqual(info['native_bld'], 0)
        self.assertEqual(self.doc.files(), initial)
        caps = capabilities(TOOL)['runtime']['gameplay']
        self.assertEqual(caps['skills'], list(SKILLS))
        self.assertEqual(caps['kits'], list(KITS))
        self.change(rules_profile=LEGACY)
        self.assertEqual(profile(self.doc)['allow_combat_change'], 0)
        self.change(rules_profile=UPDATED)
        self.assertEqual(self.doc.content['rules'], json.loads(initial['content.json'])['rules'])
        custom = copy.deepcopy(self.doc.content)
        custom['rules']['minimum_range'] = 5
        self.doc.replace(custom)
        self.change(rules_profile=UPDATED)
        self.assertEqual(self.doc.content['rules']['minimum_range'], 5)
        self.change(gameplay={'movement_steps': 2, 'combat_default': 'legacy'})
        self.doc.save()
        source = convert(self.doc, self.root/'source')
        self.assertEqual(profile(source)['movement_steps'], 2)
        build(source, self.root/'built')
        self.assertEqual(profile(source), profile(ProjectDocument(self.root/'built', TOOL)))
        self.change(gameplay='inherit')
        self.assertNotIn('gameplay', self.doc.manifest)
        self.assertEqual(profile(self.doc)['combat_default'], 'enhanced')

    def test_settings_player_lock_and_revision_bound_save(self):
        old = self.root/'old.btp'
        play(self.game, self.root, '--save', old)
        settings = dict(movement_steps=4, combat_speed=1, outtakes=2,
                        combat_default='legacy', allow_combat_change=0)
        self.change(gameplay=settings)
        check(self.doc.manifest, json.loads((ROOT/'schemas/project-v1.schema.json').read_bytes()))
        with self.assertRaisesRegex(EditorError, 'gameplay'):
            compatible(ProjectDocument(self.game, TOOL), self.doc)
        self.doc.undo()
        self.assertNotIn('gameplay', self.doc.manifest)
        self.doc.redo()
        self.doc.save()
        self.assertIn('exact saved content', play(self.game, self.root, '--load', old, valid=False))
        actions = ['accept','menu','down','accept']
        legacy = play(self.game, self.root, actions=actions)
        menu = legacy['actions_menu']
        self.assertEqual((menu['steps'],menu['speed'],menu['outtakes']), (4,1,2))
        self.assertEqual(legacy['combat_rules'], 'legacy')
        self.assertGreater(menu['phase'], 0)
        self.change(gameplay=dict(combat_default='enhanced'))
        self.doc.save()
        locked = play(self.game,self.root, actions=actions)
        self.assertEqual(locked['actions_menu']['phase'], menu['phase'])
        self.assertEqual(locked['combat_rules'], 'enhanced')
        self.change(gameplay=dict(allow_combat_change=1))
        self.doc.save()
        unlocked = play(self.game,self.root, actions=actions)
        self.assertNotEqual(unlocked['actions_menu']['phase'], menu['phase'])
        # A player selects Legacy, then resumes against the Enhanced default.
        saved = self.root/'played.btp'
        selected = play(self.game, self.root, '--save', saved,
                        actions=actions+['down']*4+['accept','down','accept','cancel'])
        self.assertEqual(selected['combat_rules'], 'legacy')
        self.assertEqual(selected, play(self.game,self.root,'--load',saved))

    def test_invalid_combinations_refused_without_publishing(self):
        self.change(rules_profile=LEGACY)
        before = self.doc.files()
        for setting in (dict(combat_default='enhanced'),dict(allow_combat_change=1),
                        dict(movement_steps=3),dict(movement_steps=True),dict(outtakes=3),
                        dict(combat_speed=6),dict(unknown=1)):
            with self.subTest(setting=setting), self.assertRaises(EditorError):
                self.change(gameplay=setting)
            self.assertEqual(before, self.doc.files())
        with self.assertRaises(AuthoringError):
            self.change(scope=['content'],gameplay=dict(movement_steps=4))
        for bad in [dict(format='future'),dict(format=FORMAT,movement_steps=3),
                    dict(format=FORMAT,allow_combat_change=2),dict(format=FORMAT,hidden=1)]:
            manifest = dict(self.doc.manifest,gameplay=bad)
            self.doc.replace_all(self.doc.content,self.doc.adventure,self.doc.art,manifest)
            with self.assertRaisesRegex(EditorError, 'gameplay'):
                self.doc.validate()
            self.doc.undo()

    def test_party_state_in_graph_and_bounded_lua(self):
        a = copy.deepcopy(self.doc.adventure)
        a['start']['event']='test:check'
        a['events'].extend([
            {'id':'test:check','op':'check','match':'all','then':'test:lua','else':'beacon:script-error',
             'conditions':[dict(kind='party_skill',id='gunnery',compare='ge',value=3),
                           dict(kind='has_kit',id='surgery',compare='eq',value=0),
                           dict(kind='credits',compare='gt',value=1999)]},
            dict(id='test:lua',op='lua',script='beacon:contract',
                 routes=['beacon:welcome','beacon:script-error'],failure='beacon:script-error')])
        check(a,json.loads((ROOT/'schemas/adventure-v1.schema.json').read_bytes()))
        (self.game/'adventure.json').write_bytes(encoded(a))
        (self.game/'contract.lua').write_text(
            'if game.credits() == 2000 and game.party_skill("gunnery") == 3 and not game.has_kit("medical") '
            'then return game.command("beacon:welcome") end return game.command("beacon:script-error")')
        def reached():
            return a['events'][play(self.game,self.root)['authored_event']['node']]['id']
        self.assertEqual(reached(), 'beacon:welcome')
        a['events'][-2]['conditions'][0]['value'] = 4
        (self.game/'adventure.json').write_bytes(encoded(a))
        self.assertEqual(reached(), 'beacon:script-error')
        a['events'][-2]['conditions'][0]['id'] = 'invalid'
        (self.game/'adventure.json').write_bytes(encoded(a))
        with self.assertRaises(EditorError):
            ProjectDocument(self.game,TOOL).validate()

    @unittest.skipUnless((ROOT/'Original DOS/BTECH.EXE').exists(), 'Local originals required')
    def test_imports_lock_edition_and_keep_native_services(self):
        from chi_import import import_campaigns
        from chi_bridge import enable
        import_campaigns(ROOT/'Original DOS',self.root/'imports',validator=TOOL)
        for edition,code in [('original',0),('updated',1)]:
            path=self.root/'imports'/edition
            self.doc=ProjectDocument(path,TOOL)
            info=profile(self.doc)
            self.assertEqual((info['native_bld'],info['native_broker'],info['allow_combat_change']),(1,code,code))
            with self.assertRaisesRegex(EditorError,'edition'):
                self.change(rules_profile=LEGACY if code else UPDATED)
            enable(self.doc)
            self.change(gameplay=dict(combat_default='legacy', movement_steps=2))
            self.doc.save()
            self.assertEqual(profile(self.doc)['bridge'],1)
            state=play(path,self.root)
            self.assertEqual(state['actions_menu']['steps'],2)
            self.assertEqual(state.get('combat_rules','legacy'),'legacy')
