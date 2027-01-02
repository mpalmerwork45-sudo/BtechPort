"""Local CHI tile evidence and advisory structure checks for authored maps."""
from collections import Counter, defaultdict

from adventure_editing import composite
from chi_spatial import projection_terrain
from editor_model import EditorError

DIRECTIONS = [('N',0,-1), ('E',1,0), ('S',0,1), ('W',-1,0)]


def context(locations, limit=5):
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
                for side, dx, dy in DIRECTIONS:
                    if 0 <= y+dy < len(rows) and 0 <= x+dx < len(row):
                        neighbours[tile][side][rows[y+dy][x+dx]] += 1
    return {t: dict(uses=counts, example_xy=samples[t],
                    neighbours={k: v.most_common(limit) for k, v in neighbours[t].items()})
            for t, counts in uses.items()}


# Interpretations of displayed shapes. Keep these separate from observed joins,
# movement flags and service names, none of which uniquely identify a drawing.
LAND = {
    69: 'road north-south', 70: 'road east-west',
    71: 'road T east-south-west', 72: 'road turn east-south',
    73: 'road turn south-west', 75: 'road turn north-west',
    76: 'road T north-east-west', 77: 'road turn north-east',
    78: 'road T north-east-south',
    97: 'industrial striped inset corner / concave return',
    101: 'industrial entrance fascia', 115: 'recessed entrance fascia',
    119: 'roof return', 121: 'corrugated roof plane',
    179: 'slate roof upper right', 180: 'slate roof right edge',
    181: 'slate roof lower right', 182: 'slate roof plane',
    183: 'slate roof lower edge', 184: 'slate roof lower left',
    237: 'glazed fascia upper right', 238: 'glazed fascia right edge',
    239: 'glazed fascia lower edge', 240: 'glazed fascia lower right',
    244: 'glazed fascia lower left',
}


def role(tile):
    i = tile['graphic']
    if tile['sheet'] == 'chi:land':
        if i in (87, 88, 89, 90, 91, 105, 106, 107, 111, 113):
            return 'animated force field / electricity'
        if i in LAND:
            return LAND[i]
        for lo, hi, label in [(0,15,'water / bank'), (32,47,'woods / edge'),
                              (48,63,'rough ground / edge'), (64,67,'grass')]:
            if lo <= i <= hi:
                return label
    return 'unclassified'


def window(rows, x, y, radius=2):
    return [[rows[j][i] if 0 <= j < len(rows) and 0 <= i < len(rows[j]) else ' '
             for i in range(x-radius, x+radius+1)] for j in range(y-radius, y+radius+1)]


def catalogue(data, cancel=None):
    from chi_import import read_source, plain_path, check_cancel
    from chi_spatial import extract
    from prepare_world import extract as world
    source = read_source(plain_path(data), cancel)
    files = {'chi/'+name: raw for name, raw in source.items()}
    files['chi/world-data.bin'] = world(source['BTECH.EXE'], source['MAP1.MTP'])[0]
    spatial = extract(files)
    places = spatial['maps'] + spatial['world']['jigsaws']
    observations = context(places, limit=None)
    records = {}
    for tile in spatial['tiles']:
        key = tile['id']
        observed = observations.get(key, dict(uses={}, example_xy={}, neighbours={}))
        records[key] = dict(tile, interpretation=role(tile), terrain_hint=projection_terrain(tile['rule']),
                            count=sum(observed['uses'].values()), **observed)
    # Several entrance slots can name the very same threshold. Count it once.
    doors = {}
    for scene in spatial['maps']:
        check_cancel(cancel)
        for door in scene['entrances']:
            if not door['active']:
                continue
            x, y = [n//2 for n in door['half']]
            example = window(scene['rows'], x, y, 1)
            if example[1][1] != ' ':
                doors.setdefault((scene['id'], x, y), dict(map=scene['id'], tile_at=[x,y],
                                 names=[], above=example[0]))['names'].append(door['name'])
    return dict(format='btp-chi-tile-evidence-v1', tiles=records, entrances=list(doors.values()),
                places={p['id']: p['name'] for p in places}), places


def continuations(records):
    """Suggest only narrow structural joins with support across multiple maps."""
    rules = {}
    for key, tile in records.items():
        if (tile['sheet'] != 'chi:land' or tile['terrain_hint'] != 'wall'
                or len(tile['uses']) < 2):
            continue
        for side, counts in tile['neighbours'].items():
            if (len(counts) <= 3 and sum(n for _, n in counts) >= 8
                    and all(records[k]['terrain_hint'] == 'wall' for k, _ in counts)):
                rules.setdefault(key, {})[side] = dict(counts)
    return rules


def regions(doc, map_id, world_id, rect):
    if world_id:
        from world_review import Surface
        surface = Surface(doc, world_id)
        if not rect:
            raise EditorError('Select a bounded world region with --rect X Y WIDTH HEIGHT.')
        x, y, w, h = rect
        if (min(x,y) < 0 or min(w,h) < 1 or x+w > surface.width or y+h > surface.height
                or w*h > 65536):
            raise EditorError('Choose an in-bounds region of up to 65536 tiles.')
        # One cell beyond every edge avoids manufacturing seams at the crop.
        left, top = max(0,x-1), max(0,y-1)
        rows = [surface.row(j, left, min(surface.width,x+w+1)-left)
                for j in range(top, min(surface.height,y+h+1))]
        yield dict(world=world_id), rows, left, top, (x-left,y-top,w,h)
        return
    if rect:
        raise EditorError('--rect requires --world.')
    maps = [m for m in doc.adventure['maps'] if map_id is None or m['id'] == map_id]
    if not maps:
        raise EditorError('No matching map.')
    for scene in maps:
        rows = composite(scene)
        # Version 1 stores single-character palette keys. Keep the report and
        # crop renderer in stable IDs without upgrading the author's project.
        if doc.adventure.get('schema_version') == 1:
            ids = {t['key']: t['id'] for t in doc.adventure['tiles']}
            rows = [[ids[c] for c in row] for row in rows]
        yield dict(map=scene['id']), rows, 0, 0, (0,0,len(rows[0]),len(rows))


def review(doc, book, map_id=None, world_id=None, rect=None, cancel=None, limit=200):
    from chi_import import check_cancel
    if not doc.adventure:
        raise EditorError('Select a project with adventure maps.')
    records = book['tiles']
    by_source = {(t['sheet'],t['graphic']): k for k,t in records.items()}
    keys = {t['id']: by_source.get((t['sheet'],t['graphic'])) for t in doc.adventure['tiles']}
    rules = continuations(records)
    findings, manual, entrances = [], {}, []
    total = cells = checked = 0
    for place, rows, left, top, bounds in regions(doc, map_id, world_id, rect):
        label = next(iter(place.values()))
        x0, y0, w, h = bounds
        if 'map' in place:
            # Door art can be aligned internally and still miss the actual
            # trigger. Give the reviewer the unoccupied ground below the icon.
            scene = next(m for m in doc.adventure['maps'] if m['id'] == label)
            for door in scene.get('entrances', []):
                if 'person' in door:
                    continue
                # Native projections store door positions in whole tiles.
                scale = 1 if doc.adventure.get('chi_native') else 2
                x, y = (n//scale for n in door['at'])
                crop = window(rows, x, y)
                entrances.append(dict(**place, id=door['id'], tile_at=[x,y], context=crop,
                                      above=[keys.get(k) for k in crop[1][1:4]]))
        for y in range(y0, y0+h):
            check_cancel(cancel)
            for x in range(x0, x0+w):
                cells += 1
                tile = rows[y][x]
                key = keys.get(tile)
                if key is None:
                    if (label,tile) not in manual:
                        manual[label,tile] = dict(**place, tile=tile, count=0,
                            tile_at=[x+left,y+top], context=window(rows,x,y))
                    manual[label,tile]['count'] += 1
                    continue
                if key not in rules:
                    continue
                for side, dx, dy in DIRECTIONS:
                    expected = rules[key].get(side)
                    if not expected or not (0 <= y+dy < len(rows) and 0 <= x+dx < len(rows[y+dy])):
                        continue
                    other = keys.get(rows[y+dy][x+dx])
                    if other is None or records[other]['sheet'] != records[key]['sheet']:
                        continue
                    checked += 1
                    if other in expected:
                        continue
                    total += 1
                    if len(findings) >= limit:
                        continue
                    tx, ty = x+left, y+top
                    options = ', '.join(f'{k} ({n})' for k,n in expected.items())
                    findings.append(dict(code='chi.unusual-join', severity='warning',
                        message=f'{label} ({tx},{ty}) {key} meets {other} to {side}. Observed {options}.',
                        tile=tile, source=key, side=side, neighbour=other, observed=expected,
                        tile_at=[tx,ty], location=dict(**place, at=[2*tx,2*ty]),
                        examples=records[key]['example_xy'], context=window(rows,x,y)))
    return dict(format='btp-chi-tile-review-v1', cells=cells, compared_edges=checked,
                warning_count=total, diagnostics=findings, manual_samples=list(manual.values()),
                entrances=entrances)


def check_tiles(workspace):
    """Review a detached draft, including edits that have not yet been saved."""
    import json
    from editor_tasks import snapshot, signature
    from editor_session import clear_problems
    scope = workspace.active_scope()
    candidate, stamp = snapshot(scope), signature(scope)
    data = scope.owner.settings.get('data')
    if not data:
        raise EditorError('Set Original data in Player setup to compare CHI tiles.')

    def run(cancel):
        return review(candidate, catalogue(data, cancel)[0], cancel=cancel, limit=100)

    def done(report):
        if stamp != signature(scope):
            raise EditorError('The project changed. Run Check CHI tiles again.')
        clear_problems(scope, 'chi-tiles')
        for item in report['diagnostics']:
            problem = dict(item, owner=scope.owner, field=None, category='chi-tiles',
                           details=json.dumps(item, indent=2))
            scope.problems.append(problem)
            workspace.problem(scope, problem)
        shown = len(report['diagnostics'])
        message = (f"CHI maps · {report['compared_edges']} edges checked · "
                   f"{shown} of {report['warning_count']} unusual joins shown · "
                   f"{len(report['manual_samples'])} custom tile samples need visual review")
        workspace.status.set(message)
        workspace.log(message)
        for item in report['manual_samples']:
            workspace.log(f"{item['map']} {item['tile']} at {item['tile_at']} ({item['count']} cells)")

    return workspace.tasks.submit('Check CHI tiles', scope.owner, run, done)
