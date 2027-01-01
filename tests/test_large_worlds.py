"""Regressions unique to wide world indices, discovery and layout variants."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from art_editing import new_image
from authoring_scenarios import pin_checkpoint, run
from authoring_service import apply_batch, revision
from editor_model import EditorError, ProjectDocument, encoded
from large_world_demo import ORIGIN, RUNNER, VALIDATOR, create, journey
from town_layouts import change_layout, layout_for


class LargeWorlds(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.output=Path(temp.name)
        self.doc,self.first,self.second,self.shuttle=create(self.output/'game')
        self.doc.save()

    def native(self,*args):
        return subprocess.run([str(VALIDATOR),*map(str,args)],capture_output=True,text=True,timeout=15)

    def test_overhead_detail_edge_pan_and_resume(self):
        from PIL import Image
        def press(action):
            return dict(op='input',action=action)
        shot=dict(op='capture')
        scenario=dict(format='btp-author-scenario-v1',steps=[
            press('menu'),press('up'),press('accept'),shot,press('left'),shot,
            dict(op='checkpoint',name='camera'),press('right'),shot])
        folder=self.output/'overhead'
        result=run(self.doc,scenario,folder,RUNNER)
        self.assertEqual(result['status'],'passed',result)
        # South-east corner. World origin on screen is (-704,16-856).
        initial=Image.open(folder/'step-004.ppm')
        self.assertEqual(initial.getpixel((258,138)),(244,241,222))  # party
        self.assertEqual(initial.getpixel((261,130)),(70,86,107))    # roof
        self.assertEqual(initial.getpixel((260,130)),(40,87,77))     # grass
        self.assertEqual(initial.getpixel((272,130)),(11,19,32))     # unseen
        self.assertEqual(initial.tobytes(),Image.open(folder/'step-009.ppm').tobytes())
        panned=Image.open(folder/'step-006.ppm')
        self.assertEqual(panned.getpixel((318,138)),(40,87,77))
        self.assertEqual(panned.getpixel((258,138)),(11,19,32))
        resume=dict(format=scenario['format'],checkpoint=pin_checkpoint(folder/'checkpoint-camera.btp'),steps=[shot])
        result=run(self.doc,resume,self.output/'reload',RUNNER)
        self.assertEqual(result['status'],'passed',result)
        self.assertEqual(panned.tobytes(),Image.open(self.output/'reload/step-001.ppm').tobytes())

    def test_sign_visible_from_neighbouring_sector(self):
        from PIL import Image
        a,art=copy.deepcopy(self.doc.adventure),copy.deepcopy(self.doc.art)
        sign=new_image('lab',art['images'],'Sign','icon',8,8)
        sign['frames'][0]=['aa0000ff'*8]*8
        art['images'].append(sign)
        # Sign at x=958. Player starts at x=962 across sector boundary 960.
        a['maps'][0]['entrances'][0].update(at=[4,24],icon=sign['id'])
        self.doc.replace_art(art,a)
        scenario=dict(format='btp-author-scenario-v1',steps=[dict(op='capture')])
        result=run(self.doc,scenario,self.output/'sign',RUNNER)
        self.assertEqual(result['status'],'passed',result)
        frame=Image.open(self.output/'sign/step-001.ppm')
        self.assertEqual(frame.crop((40,36,48,44)).getcolors(),[(64,(170,0,0))])

    def test_two_planets_workshop_and_pinned_high_sector_save(self):
        route=journey(self.first,self.second,self.shuttle,ORIGIN)
        evidence=self.output/'route'
        result=run(self.doc,route,evidence,RUNNER)
        self.assertEqual(result['status'],'passed',result)
        saved=evidence/'checkpoint-boreal-shuttle.btp'
        raw=saved.read_bytes()
        self.assertEqual((len(raw),raw[160:165]),(25760,b'BTPs\x36'))
        self.assertTrue(any(raw[20640:]))
        prefix=dict(format=route['format'],checkpoint=dict(file=str(saved),sha256=hashlib.sha256(raw).hexdigest()),
                    steps=route['steps'][-4:])
        resumed=run(self.doc,prefix,self.output/'resumed',RUNNER)
        self.assertEqual(resumed['status'],'passed',resumed)
        self.assertEqual((self.output/'resumed'/resumed['result']['save']).read_bytes(),(evidence/result['result']['save']).read_bytes())
        # Use a valid checksum so the unused-bit check reaches the v4 decoder.
        changed=bytearray(raw)
        changed[-1]|=1
        changed[8:12]=zlib.crc32(changed[16:]).to_bytes(4,'little')
        saved_corrupt=self.output/'unused-fog.btp'
        saved_corrupt.write_bytes(changed)
        prefix['checkpoint']=dict(file=str(saved_corrupt),sha256=hashlib.sha256(changed).hexdigest())
        refused=run(self.doc,prefix,self.output/'invalid',RUNNER)
        self.assertEqual(refused['status'],'failed')
        self.assertIn('invalid or unsupported game state',refused['diagnostics'][0]['message'])

    def test_version_and_aggregate_sector_budget(self):
        candidate=copy.deepcopy(self.doc.adventure)
        candidate.update(format='btp-adventure-v3',schema_version=3)
        # Keep local map origins within v3 to isolate the aggregate budget.
        for m in candidate['maps']:m['origin'][1]=960
        self.doc.replace_adventure(candidate)
        fixture=self.output/'limits'
        fixture.mkdir()
        self.doc.stage(fixture)
        self.assertIn('256 sectors',self.native('validate',fixture).stderr)
        candidate.update(format='btp-adventure-v4',schema_version=4)
        planet=copy.deepcopy(candidate['worlds'][0])
        planet.update(id='lab:third',name='Third',cities=[])
        candidate['worlds'].append(planet)
        path=fixture/self.doc.manifest['adventure']
        path.write_bytes(encoded(candidate))
        self.assertEqual(self.native('validate',fixture).returncode,0)
        candidate['worlds'].append(dict(planet,id='lab:fourth',pieces=[['lab:jigsaw-1']*8 for _ in range(8)],patches=[]))
        path.write_bytes(encoded(candidate))
        self.assertIn('768 sectors',self.native('validate',fixture).stderr)

    def test_runtime_composition_at_last_sector(self):
        result=self.native('preview-world',self.doc.root,self.second,ORIGIN[0],ORIGIN[1],24,24)
        self.assertEqual(result.returncode,0,result.stderr)
        fragment=json.loads(result.stdout)
        self.assertEqual(fragment['rows'][2][4],'beacon:road')  # City over water patch.
        self.assertEqual(fragment['rows'][6][9],'beacon:wall')  # Shared building overlay.
        self.assertEqual(fragment['entrances'],[dict(id=self.shuttle,map='lab:variant',at=[2*ORIGIN[0]+34,2*ORIGIN[1]+28])])
        self.assertEqual(self.native('preview-world',self.doc.root,self.second,1018,1018,8,8).returncode,1)

    def test_refresh_preserves_variant_overlay_and_door_event(self):
        original=self.doc.adventure
        a=copy.deepcopy(original)
        a['maps'][0]['entrances'][0]['at']=[36,28]
        a['maps'][0]['rows'][2][2]='beacon:wall'
        a['maps'][-1]['overlays'].append(dict(at=[1,1],rows=[['beacon:rocks']]))
        self.doc.replace_adventure(a)
        request=dict(api_version=1,project_id=self.doc.manifest['package_id'],request_id='refresh-layout',label='Update winter yard',scope=['adventure.maps','editor.town_layouts'],
                     expected_revision=revision(self.doc),operations=[dict(op='city.refresh',map='lab:variant')])
        apply_batch(self.doc,request)
        variant=self.doc.adventure['maps'][-1]
        self.assertEqual(variant['rows'][2][2],'beacon:wall')
        self.assertEqual(variant['rows'][0][0],'beacon:road')
        self.assertEqual(variant['entrances'][0],dict(id=self.shuttle,name='Shuttle to Aster',at=[36,28],event='lab:homeward'))
        self.assertEqual(len(variant['entrances']),1)
        self.assertEqual(variant['overlays'],a['maps'][-1]['overlays'])
        self.doc.undo()
        self.assertEqual(self.doc.adventure,a)
        self.doc.redo()
        self.doc.save()
        reopened=ProjectDocument(self.doc.root,VALIDATOR)
        self.assertEqual(layout_for(reopened,'lab:variant'),layout_for(self.doc,'lab:variant'))
        before=revision(reopened)
        with self.assertRaisesRegex(EditorError,'preserve terrain'):
            change_layout(reopened,'lab:variant',tiles={'beacon:grass':'beacon:wall'})
        self.assertEqual(revision(reopened),before)


if __name__=='__main__':
    unittest.main()
