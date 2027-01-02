#!/usr/bin/env python3
"""Browse private DOS tile evidence or review an authored map against it."""
import argparse
import html
import json
from pathlib import Path

from app_runtime import ROOT, binary, default_settings
from chi_import import output_path
from chi_tile_review import catalogue, review, window
from editor_model import EditorError, ProjectDocument


def gallery(folder, data, book, places, doc=None, report=None):
    """Keep contexts and crops private. Only the center cell is under review."""
    from authoring_visuals import VisualSource, png
    from editor_tiles import load_original_atlas
    visual = VisualSource(doc, dict(data=str(data))) if doc else None
    scenes = {p['id']: p['rows'] for p in places}
    sheets = {}
    frames = {' ': [['#dbe3e5']*16]*16}
    parts = ['''<!doctype html><meta charset="utf-8"><title>CHI tile evidence</title>
<style>body{background:#12202b;color:#f4f2df;font:16px system-ui;margin:2rem}
article{display:flex;align-items:center;flex-wrap:wrap;gap:1em;border-top:1px solid #567;padding:.5em 0}
figure{margin:0}img{image-rendering:pixelated;display:block}p{max-width:42em}
figcaption{font-size:.85em;color:#aeccdd}a{color:#f6cc67}</style>
<h1>CHI tile evidence · DOS 1.03</h1>
<p>Private local study. The middle cell of each 5 × 5 crop is the subject.
Pale grey marks missing context. Coordinates are zero-based terrain tiles.
These are static crops. Check the actual moving player view too.</p>''']

    def figure(rows, label, project=False):
        if project:
            pixels = visual.grid(rows)
        else:
            for line in rows:
                for key in line:
                    if key in frames:
                        continue
                    tile = book['tiles'][key]
                    bank = tile['sheet']
                    if bank not in sheets:
                        sheets[bank] = load_original_atlas(binary('btp-project'), data, bank)
                    frames[key] = sheets[bank][tile['graphic']]
            pixels = [[c for key in line for c in frames[key][i]] for line in rows for i in range(16)]
        filename = f'crop-{len(parts)}.png'
        (folder/filename).write_bytes(png(pixels))
        parts.append(f'<figure><img loading="lazy" width="240" src="{filename}">'
                     f'<figcaption>{html.escape(label)}</figcaption></figure>')

    def examples(tile):
        for scene, (x,y) in list(tile['example_xy'].items())[:3]:
            figure(window(scenes[scene], x, y), f'{scene} ({x},{y})')

    if report:
        parts.append(f"<p>{len(report['diagnostics'])} of {report['warning_count']} unusual joins. "
                     f"{report['compared_edges']} structural edges compared.</p>")
        for item in report['diagnostics']:
            parts.append(f"<article><p>{html.escape(item['message'])}</p>")
            figure(item['context'], item['tile'], True)
            examples(book['tiles'][item['source']])
            parts.append('</article>')
        if report['entrances']:
            parts.append('<h2>Entrance ground · trigger in centre, no live icon</h2>')
        for item in report['entrances']:
            parts.append('<article>')
            figure(item['context'], f"{item['map']} {item['tile_at']}", True)
            strip = ' · '.join(t or '?' for t in item['above'])
            parts.append(f"<p>{html.escape(item['id'])}<br>Above the trigger<br>{html.escape(strip)}</p></article>")
        parts.append('<h2>Custom or unknown graphics · first occurrence per map or region</h2>')
        for item in report['manual_samples']:
            parts.append('<article>')
            figure(item['context'], f"{item.get('map') or item.get('world')} {item['tile_at']}", True)
            parts.append(f"<p>{html.escape(item['tile'])} · {item['count']} cells</p></article>")
    else:
        for key, tile in book['tiles'].items():
            parts.append(f'<article id="{key}"><p>{key} · {tile["interpretation"]} · '
                         f'{tile["count"]} cells · {len(tile["uses"])} places</p>')
            figure([[key]], key)
            examples(tile)
            parts.append('</article>')
        parts.append('<h2>Active thresholds · ground only</h2>')
        for door in book['entrances']:
            scene, (x,y) = door['map'], door['tile_at']
            parts.append('<article>')
            figure(window(scenes[scene], x, y), f'{scene} ({x},{y})')
            names = ', '.join(dict.fromkeys(door['names']))
            parts.append(f'<p>{html.escape(names)}<br>{" · ".join(door["above"])}</p></article>')
    (folder/'index.html').write_text('\n'.join(parts), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path(default_settings()['data']))
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('catalog').add_argument('--output', type=Path, required=True)
    commands.add_parser('lookup').add_argument('tile')
    commands.add_parser('find').add_argument('term')
    scan = commands.add_parser('check')
    scan.add_argument('project', type=Path)
    target = scan.add_mutually_exclusive_group()
    target.add_argument('--map')
    target.add_argument('--world')
    scan.add_argument('--rect', nargs=4, type=int, metavar=('X','Y','WIDTH','HEIGHT'))
    scan.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        book, places = catalogue(args.data)
        if args.action == 'lookup':
            if args.tile not in book['tiles']:
                raise EditorError('Use an exact bank-qualified ID such as chi:land-97.')
            tile = book['tiles'][args.tile]
            samples = {p['id']: window(p['rows'], *tile['example_xy'][p['id']])
                       for p in places if p['id'] in tile['example_xy']}
            print(json.dumps(dict(tile, contexts=samples), indent=2))
            return
        if args.action == 'find':
            term = args.term.casefold()
            hits = [dict(id=k, interpretation=t['interpretation'], count=t['count'])
                    for k,t in book['tiles'].items() if term in (k+' '+t['interpretation']).casefold()]
            doors = [d for d in book['entrances'] if any(term in n.casefold() for n in d['names'])]
            print(json.dumps(dict(tiles=hits, entrances=doors), indent=2))
            return
        doc = report = None
        if args.action == 'check':
            doc = ProjectDocument(args.project, binary('btp-project'), recover=False)
            report = review(doc, book, args.map, args.world, args.rect)
            if not args.output:
                print(json.dumps(report, indent=2))
                return
        folder = output_path(args.output, args.data, *([doc.root] if doc else []))
        if folder == ROOT/'work' or not folder.is_relative_to(ROOT/'work') or folder.exists():
            raise EditorError('Use a new private output directory under work/.')
        folder.mkdir(parents=True)
        (folder/'index.json').write_text(json.dumps(report or book, indent=2), encoding='utf-8')
        gallery(folder, args.data, book, places, doc, report)
        print(folder/'index.html')
    except (EditorError, OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
