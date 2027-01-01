"""Private, offline CHI visual references. All original decoding uses the player."""
from collections import Counter, defaultdict
import html
import json
from pathlib import Path
import subprocess

from PIL import Image

from chi_resources import decode_world_editor_preview
from chi_spatial import projection_terrain
from editor_model import EditorError
from editor_tiles import load_original_atlas, load_original_animations
from sprite_editing import DIRECTIONS, sequence

FORMAT = 'btp-chi-reference-v1'
BANKS = {'chi:land': 'BTTLTECH.ICN', 'chi:destroyed': 'DESTRUCT.ICN',
         'chi:cache': 'STARLEAG.ICN', 'chi:maproom': 'MAP.ICN'}
SCREENS = {'INFOCOM.CMP': 'publisher', 'BTTITLE.CMP': 'title', 'BTBORDER.CMP': 'border',
           'TINYLAND.CMP': 'overhead map', 'BTSTATS.CMP': 'mech inspection', 'ENDMECH.CMP': 'ending'}
# Same-size batches for chi-resource. The sprite rectangle decoder remains
# authoritative for each crop, including the non-square shapes at the end.
SPRITE_CUTS = (0, 16, 32, 120, 124, 126, 128, 130, 146, 162, 166, 182, 270, 286, 374, 376)
WALKS = {0: 'mech locust reverse legs', 146: 'mech biped', 16: 'human infantry',
         166: 'human infantry', 270: 'human infantry'}


def rgb(rows):
    return Image.frombytes('RGB', (len(rows[0]), len(rows)),
                           bytes.fromhex(''.join(pixel[1:] for row in rows for pixel in row)))


def palette(image):
    # Leave black foreground pixels intact. The original sprite mask makes
    # index zero transparent, even though a second index also maps to black.
    return sorted('#%02x%02x%02x' % color[:3] for _, color in image.getcolors(256)
                  if len(color) < 4 or color[3])


def reference_frame(tool, project, kind, resource, first=0, count=1):
    raw = subprocess.check_output([tool, 'chi-resource', project, kind, resource, str(first), str(count)],
                                  timeout=20)
    item = json.loads(raw)
    frames = [Image.frombytes('RGBA', (item['width'], item['height']), bytes.fromhex(''.join(rows)))
              for rows in item['frames']]
    if not frames or (kind != 'animation' and len(frames) != count):
        raise EditorError(f'Invalid frame count for {resource}')
    return item, frames


def sheet(frames, path, columns):
    w, h = frames[0].size
    result = Image.new('RGBA', (columns*w, ((len(frames)+columns-1)//columns)*h))
    crops = []
    for n, frame in enumerate(frames):
        if frame.size != (w, h):
            raise EditorError('Mixed frame dimensions in '+path.name)
        x, y = (n % columns)*w, (n // columns)*h
        result.paste(frame, (x, y))
        crops.append([x, y, w, h])
    result.save(path)
    return crops


def context(locations):
    """Count only actual adjacent cells in the stored map or piece, never wrap."""
    neighbours = defaultdict(lambda: defaultdict(Counter))
    uses = defaultdict(Counter)
    samples = defaultdict(dict)
    for place in locations:
        rows, key = place['rows'], place['id']
        for y, row in enumerate(rows):
            for x, tile in enumerate(row):
                uses[tile][key] += 1
                samples[tile].setdefault(key, [x, y])
                for side, dx, dy in [('N',0,-1), ('E',1,0), ('S',0,1), ('W',-1,0)]:
                    if 0 <= y+dy < len(rows) and 0 <= x+dx < len(row):
                        neighbours[tile][side][rows[y+dy][x+dx]] += 1
    return {t: dict(uses=counts, example_xy=samples[t],
                    neighbours={k: v.most_common(5) for k, v in neighbours[t].items()})
            for t, counts in uses.items()}


def terrain(tool, project, folder, spatial, entries):
    places = spatial['maps'] + spatial['world']['jigsaws']
    neighbours = context(places)
    names = {p['id']: p['name'] for p in places}
    ids = {(t['sheet'], t['graphic']): t for t in spatial['tiles']}
    images = {}
    loops = load_original_animations(tool, project, project=True)
    for bank, source in BANKS.items():
        file = bank.split(':')[1]+'.png'
        frames = [rgb(tile) for tile in load_original_atlas(tool, project/'chi', bank)]
        crops = sheet(frames, folder/file, 16)
        for i, frame in enumerate(frames):
            t = ids[bank, i]
            key = t['id']
            images[key] = frame
            usage = neighbours.get(key, {})
            # A tag describes how the CHI editor projects this raw rule.
            # Runtime movement also depends on position, vehicles and state.
            rule = t['rule']
            hint = projection_terrain(rule, t.get('water', 2))
            tags = [bank, 'terrain', hint] + [names[p] for p in usage.get('uses', {})]
            record = dict(id=key, kind='tile', tags=tags, source=source, sheet=bank, graphic=i,
                          file=file, crop=crops[i], palette=palette(frame), rule=rule,
                          mini_color=spatial['world']['mini_colors'][rule], **usage)
            if (bank, i) in loops:
                loop = loops[bank, i]
                strip = f'loop-{i}.png'
                animation = [rgb(rows) for rows in loop.frames]
                record['loop'] = dict(source='ANIMATE.ICN', file=strip, ticks=loop.ticks,
                    crops=sheet(animation, folder/strip, len(animation)),
                    palette=sorted(set().union(*(palette(f) for f in animation))))
                tags.extend(['animated', 'force field', 'electricity'])
            entries.append(record)
    # Local map rows and join templates provide real edge and corner examples.
    # These are static base cells, without actors, runtime overlays or fog.
    for place in places:
        key, rows = place['id'], place['rows']
        canvas = Image.new('RGB', (16*len(rows[0]), 16*len(rows)))
        for y, row in enumerate(rows):
            for x, tile in enumerate(row):
                canvas.paste(images[tile], (x*16, y*16))
        file = key.split(':')[1]+'.png'
        canvas.save(folder/file)
        kind = 'map' if 'slot' in place else 'jigsaw'
        entries.append(dict(id=key, kind=kind, tags=[place['name'], 'base cells'], file=file,
                            source=f"MAP{place['slot']}.MTP" if kind=='map' else 'BTECH.EXE',
                            crop=[0, 0, *canvas.size], palette=palette(canvas)))
    # Use the composed C preview. The mini-map palette is distinct from the
    # full-size atlas and its town joins cannot be inferred from terrain IDs.
    for ruined in (0, 1):
        world = decode_world_editor_preview(subprocess.check_output(
            [tool, 'chi-world-editor', project, str(ruined), '0'], timeout=20))
        mini = world['mini']
        frame = Image.frombytes('P', (mini['width'], mini['height']), mini['pixels'])
        frame.putpalette(mini['palette_bytes'])
        name = 'world-ruined' if ruined else 'world'
        frame.save(folder/(name+'.png'))
        entries.append(dict(id='chi:'+name, kind='world', tags=['tinyland', 'composed', name],
                            source='TINYLAND.CMP', file=name+'.png', crop=[0,0,*frame.size],
                            palette=palette(frame.convert('RGB'))))


def resources(tool, project, folder, entries):
    for start, end in zip(SPRITE_CUTS, SPRITE_CUTS[1:]):
        for first in range(start, end, 30):
            n = min(30, end-first)
            item, frames = reference_frame(tool, project, 'sprite', 'MECHSHAP.CMP', first, n)
            file = f'sprites-{first:03d}.png'
            crops = sheet(frames, folder/file, min(8, n))
            for offset, frame in enumerate(frames):
                entries.append(dict(id=f'chi:sprite-{first+offset}', kind='sprite',
                    tags=WALKS.get(first, '').split(), source='MECHSHAP.CMP', file=file,
                    crop=crops[offset], palette=palette(frame), graphic=first+offset))
            if first in WALKS:
                view = 'Original mech movement' if first in (0,146) else 'Character movement'
                directions = {d: [first+i for i in sequence(item, view, j)] for j,d in enumerate(DIRECTIONS)}
                entries.append(dict(id=f'chi:walk-{first}', kind='walk', tags=WALKS[first].split(),
                    source='MECHSHAP.CMP', file=file, crops=crops, directions=directions,
                    palette=sorted(set().union(*(palette(f) for f in frames)))))
    for resource, tag in [*SCREENS.items(), ('BTTA.FONT','glyphs 8x8')]:
        kind = 'font' if resource == 'BTTA.FONT' else 'screen'
        _, (frame,) = reference_frame(tool, project, kind, resource)
        file = resource.split('.')[0].lower()+'.png'
        frame.save(folder/file)
        entries.append(dict(id='chi:'+file[:-4], kind=kind, tags=[tag],
            source='BTECH.EXE' if kind=='font' else resource, file=file, crop=[0,0,*frame.size], palette=palette(frame)))
    for i in range(22):
        item, frames = reference_frame(tool, project, 'animation', 'O.ANM', i)
        file = f'o{i}.png'
        tags = {0:['startup'], 8:['dream']}.get(i, [])
        entries.append(dict(id=f'chi:o{i}', kind='animation', tags=tags, source=f'O{i}.ANM', file=file,
            crops=sheet(frames, folder/file, min(6, len(frames))), retrace_units=item['native_units'],
            palette=sorted(set().union(*(palette(f) for f in frames)))))


def build_library(tool, project, folder, report):
    spatial = json.loads((project/'chi-spatial.json').read_bytes())
    entries = []
    terrain(tool, project, folder, spatial, entries)
    resources(tool, project, folder, entries)
    for scene in report['scenes']:
        with Image.open(folder/scene['image']) as frame:
            entries.append(dict(id=scene['edition']+':'+scene['scene'], kind='scene',
                tags=[scene['mode'], scene['edition']], file=scene['image'], source='player',
                crop=[0,0,*frame.size], palette=palette(frame), tick=scene['tick'], errors=scene['errors']))
    if len({e['id'] for e in entries}) != len(entries):
        raise EditorError('Duplicate CHI reference ID')
    index = dict(format=FORMAT, passed=report['passed'], provenance='report.json',
                 coordinates='zero-based x, y, width, height in file pixels',
                 entries=entries)
    (folder/'index.json').write_text(json.dumps(index, indent=2)+'\n')
    write_gallery(folder, index)


def lookup(folder, words, limit):
    if not 1 <= limit <= 100:
        raise EditorError('Choose between 1 and 100 results.')
    index = json.loads((Path(folder)/'index.json').read_bytes())
    if index['format'] != FORMAT:
        raise EditorError('Unsupported CHI reference library')
    terms = [w.casefold() for w in words]
    exact = [e for e in index['entries'] if terms == [e['id'].casefold()]]
    matches = exact or [e for e in index['entries'] if all(w in ' '.join(
        [e['id'], e['kind'], e['source'], *e['tags']]).casefold() for w in terms)]
    return dict(passed=index['passed'], matches=len(matches), entries=matches[:limit])


def inspect_art(folder, project, tool, identity=None, reference=None):
    """Advisory only. Compare authored RGBA to pixels actually used by CHI."""
    from editor_model import ProjectDocument
    index = json.loads((folder/'index.json').read_bytes())
    if index.get('format') != FORMAT or not index.get('passed'):
        raise EditorError('Use a passing local CHI reference library.')
    refs = {e['id']: e for e in index['entries']}
    if reference and (reference not in refs or not identity):
        raise EditorError('Specify an image ID and a reference ID from the local index.')
    doc = ProjectDocument(project, tool, recover=False)
    groups = {'tile': ('tile',), 'sprite': ('sprite',), 'icon': ('animation','sprite','screen'),
              'screen': ('scene','screen','animation')}
    colors = {kind: {color for e in refs.values() if e['kind'] in kinds for color in e['palette']}
              for kind, kinds in groups.items()}
    checks = []
    for im in doc.art['images']:
        if identity and im['id'] != identity:
            continue
        size = [im['width'], im['height']]
        kind = im['kind']
        allowed = colors[kind]
        sizes = {'tile': [[16,16]], 'sprite': [[8,8],[24,24]], 'icon': [[88,88]],
                 'screen': [[320,200],[88,88]]}[kind]
        warnings = []
        if reference:
            ref = refs[reference]
            allowed = set(ref['palette'])
            sizes = [(ref['crop'] if 'crop' in ref else ref['crops'][0])[2:]]
            if 'loop' in ref:
                loop = ref['loop']
                allowed.update(loop['palette'])
                if len(im['frames']) != len(loop['crops']) or im.get('frame_ticks',8) != loop['ticks']:
                    warnings.append('loop_timing')
        if size not in sizes:
            warnings.append('dimensions')
        outside, translucent = Counter(), 0
        for frame in im['frames']:
            for row in frame:
                for offset in range(0,len(row),8):
                    alpha = int(row[offset+6:offset+8],16)
                    if alpha:
                        color = '#'+row[offset:offset+6].lower()
                        if color not in allowed:
                            outside[color] += 1
                        if alpha != 255:
                            translucent += 1
        if outside:
            warnings.append('palette')
        if translucent:
            warnings.append('partial_alpha')
        checks.append(dict(id=im['id'], kind=kind, size=size, frames=len(im['frames']),
                           reference_sizes=sizes, warnings=warnings, partial_alpha=translucent,
                           outside_pixels=sum(outside.values()), outside_colors=outside.most_common(16)))
    if identity and not checks:
        raise EditorError('No such project image. Use the artwork ID, not a tile definition ID.')
    return dict(format='btp-chi-art-review-v1', project=doc.manifest['package_id'], reference=reference,
                reviewed=len(checks), flagged=sum(bool(c['warnings']) for c in checks), images=checks)


def write_gallery(folder, index):
    cards = {}
    for e in index['entries']:
        if e['file'] not in cards:
            cards[e['file']] = [e['id'], e['id'], e['kind'], e['source'], list(e['tags'])]
        else:
            row = cards[e['file']]
            if row[2] == e['kind']:
                row[1] = e['id']
            elif e['kind'] == 'walk':
                row[2] = 'walk'
        if e.get('loop'):
            cards[e['loop']['file']] = [e['id'], e['id'], 'animated', 'ANIMATE.ICN', ['force field']]
    status = 'All scene checks passed' if index['passed'] else 'Scene differences detected. Check report.json.'
    markup = ['''<!doctype html><meta charset="utf-8"><title>CHI visual references</title>
<style>
body{font:16px system-ui;background:#101923;color:#ecf1f8;margin:2em}h1,h2{margin:.5em 0}
a{color:#8adacf}nav{display:flex;flex-wrap:wrap;gap:1em;align-items:center;padding:1em 0}
section{display:flex;flex-wrap:wrap;gap:1em}figure{margin:0;padding:1em;background:#1d2b39;border-radius:6px}
figcaption{padding-bottom:.7em}img{display:block;image-rendering:pixelated;max-width:100%}
code{color:#f4ca78}input,button{padding:.5em}small{display:block;color:#c4cdd9}
</style><h1>CHI visual references</h1>Private local material &nbsp; / &nbsp; ''', status,
''' &nbsp; / &nbsp; <a href="index.json">Asset index</a> &nbsp; <a href="report.json">Replay report</a>
<nav><input type=search placeholder="Filter sheets" aria-label="Filter sheets">
<button>1×</button><button>2×</button><button>3×</button>
<span>Point at an atlas cell for its ID. Open a sheet to see it full size.</span></nav>''']
    for kind in ('scene','tile','animated','walk','sprite','map','jigsaw','world','screen','font','animation'):
        markup.append('<article><h2>'+kind.title()+'</h2><section>')
        for file, (first, last, group, source, tags) in cards.items():
            if group != kind:
                continue
            title = first if first==last else first+' – '+last
            cell = ' data-sheet="'+html.escape(first.rsplit('-',1)[0])+'"' if kind=='tile' else ''
            label = html.escape(' · '.join([source, *tags[:2]])) if kind!='tile' else source
            markup.append(f'<figure><figcaption><code>{html.escape(title)}</code><small>{label}</small></figcaption>'
                          f'<a href="{file}"><img loading="lazy" alt="{html.escape(title)}"{cell} src="{file}"></a></figure>')
        markup.append('</section></article>')
    markup.append('''<script>
const all=q=>document.querySelectorAll(q);
let zoom=1;
function resize(img){if(img.naturalWidth) img.style.width=img.naturalWidth*zoom+'px'}
for(const img of all('img')){
  img.onload=()=>resize(img); resize(img);
  if(img.dataset.sheet) img.onmousemove=e=>{
    const i=Math.floor(e.offsetX*16/img.width)+16*Math.floor(e.offsetY*16/img.height);
    img.closest('figure').querySelector('code').textContent=i<250?img.dataset.sheet+'-'+i:'Unused';
  }
}
for(const b of all('button')) b.onclick=()=>{zoom=parseInt(b.textContent);all('img').forEach(resize)};
document.querySelector('input').oninput=e=>{
 const text=e.target.value.toLowerCase();
 for(const a of all('article')){
   for(const f of a.querySelectorAll('figure')) f.hidden=!(a.querySelector('h2').textContent+' '+f.textContent).toLowerCase().includes(text);
   a.hidden=!a.querySelector('figure:not([hidden])');
 }
};
</script>''')
    (folder/'index.html').write_text(''.join(markup), encoding='utf-8')
