"""Advisory tile checks use visible art, never project IDs or walkability."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))

from chi_tile_review import catalogue, context, review, window
from editor_model import EditorError


def scene(rows, **changes):
    value = dict(id='test:town', rows=rows, overlays=[], origin=[0,0])
    value.update(changes)
    return value


class Evidence(unittest.TestCase):
    def setUp(self):
        locations = [scene([['a','z']]*4, id=i) for i in ['one','two']]
        refs = context(locations, limit=None)
        tiles = [dict(id=k, sheet='chi:land', graphic=i, terrain='clear') for i,k in enumerate('azg')]
        self.book = dict(tiles={t['id']:dict(t, terrain_hint='wall' if i<2 else 'clear',
                          **refs.get(t['id'], dict(uses={}, neighbours={}))) for i,t in enumerate(tiles)})
        tiles += [dict(id='clone', sheet='chi:land', graphic=0),
                  dict(id='alt', sheet='chi:cache', graphic=0),
                  dict(id='art', sheet='package:art', graphic=0)]
        self.doc = SimpleNamespace(adventure=dict(tiles=tiles, maps=[scene([['clone','g','art']])]))

    def test_visible_bank_alias_transparency_and_limits(self):
        report = review(self.doc, self.book)
        warning, = report['diagnostics']
        self.assertEqual(warning['source'], 'a')
        self.assertEqual(warning['observed'], {'z':8})
        self.assertEqual(warning['context'][2], [' ',' ','clone','g','art'])
        self.assertEqual(report['manual_samples'][0]['tile'], 'art')
        item = self.doc.adventure['maps'][0]
        item['overlays'] = [dict(at=[0,0], rows=[[' ','z']])]
        self.assertEqual(review(self.doc, self.book)['warning_count'], 0)
        item['overlays'][0]['rows'] = [['alt','g']]
        self.assertEqual(review(self.doc, self.book)['warning_count'], 0)
        item['overlays'][0]['rows'] = [[' ','art']]
        self.assertEqual(review(self.doc, self.book)['compared_edges'], 0)
        item['overlays'].clear()
        self.assertEqual(review(self.doc, self.book, limit=0)['warning_count'], 1)
        self.assertEqual(review(self.doc, self.book, limit=0)['diagnostics'], [])
        self.assertEqual(window([['a']], 0, 0, 1)[0], [' ']*3)

    def test_world_halo_patch_and_town_priority(self):
        world = dict(id='test:world', pieces=[['p','p']], cities=[], patches=[
            dict(at=[7,3], rows=[['clone']])])
        self.doc.adventure.update(world=world, jigsaws=[dict(id='p',rows=[['g']*8]*8)])
        def scan():
            return review(self.doc, self.book, world_id=world['id'], rect=[7,3,1,1])
        item, = scan()['diagnostics']
        self.assertEqual(item['tile_at'], [7,3])
        self.assertEqual(item['location'], dict(world='test:world', at=[14,6]))
        world['cities'] = ['test:town']
        self.doc.adventure['maps'][0].update(origin=[8,3], rows=[['z']])
        self.assertEqual(scan()['warning_count'], 0)
        with self.assertRaises(EditorError):
            review(self.doc, self.book, world_id=world['id'], rect=[15,3,2,1])
        with self.assertRaises(EditorError):
            review(self.doc, self.book, map_id='missing')

    def test_legacy_door_context_without_mutation(self):
        a = self.doc.adventure
        for i,tile in enumerate(a['tiles']):
            tile['key'] = str(i)
        a.update(schema_version=1, maps=[scene(['302','222'], entrances=[
            dict(id='test:shop',at=[3,2]), dict(id='test:npc',at=[0,2],person='test:b')])])
        report = review(self.doc, self.book)
        door, = report['entrances']
        self.assertEqual(door['above'], ['a','a','g'])
        self.assertEqual(door['context'][2][2], 'g')
        self.assertEqual(a['maps'][0]['rows'], ['302','222'])


@unittest.skipUnless((ROOT/'Original DOS/BTECH.EXE').is_file(), 'Needs local DOS 1.03')
class LocalEvidence(unittest.TestCase):
    def test_private_reference_control_and_injected_fault(self):
        book, places = catalogue(ROOT/'Original DOS')
        self.assertEqual((len(book['tiles']),len(places)), (1000,32))
        self.assertEqual(len({(d['map'],*d['tile_at']) for d in book['entrances']}), len(book['entrances']))
        self.assertTrue(any('Mechit-Lube' in d['names'] for d in book['entrances']))
        from chi_spatial import projection
        # Feed the same whole-tile entrance projection as the native editor.
        doc = SimpleNamespace(adventure=projection(dict(tiles=list(book['tiles'].values()),
            maps=[p for p in places if 'slot' in p], world=dict(jigsaws=[], mini_colors=[0]*256))))
        control = review(doc, book)
        self.assertEqual(control['entrances'][0]['tile_at'], book['entrances'][0]['tile_at'])
        self.assertGreater(control['compared_edges'], 0)
        self.assertEqual(control['warning_count'], 0)
        doc.adventure['maps'] = [scene([['chi:land-97'],['chi:land-65']])]
        warning, = review(doc, book)['diagnostics']
        self.assertEqual(warning['side'], 'S')
        self.assertEqual(sum(warning['observed'].values()),15)
        self.assertEqual(warning['location']['at'], [0,0])
