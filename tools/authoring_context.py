"""Bounded cross-references and spatial queries over an authored game."""

from collections import defaultdict

from adventure_editing import composite
from authoring_contract import AuthoringError, COLLECTIONS
from authoring_protection import rules
from authoring_service import find
from editor_dependencies import TEXT_KEYS
from event_editing import editor_data
from world_editing import all_worlds, token
from world_review import Surface, city_rect, overlap


def page(values, offset, limit):
    return dict(total=len(values), offset=offset, items=values[offset:offset + limit],
                next_offset=offset + limit if offset + limit < len(values) else None)


def _objects(doc):
    """Expose nested entrances separately while keeping their actual write owner."""
    for collection, section in COLLECTIONS.items():
        for item in (getattr(doc, section) or {}).get(collection, []):
            yield collection, section + '.' + collection + '/' + item['id'], item
    adventure = doc.adventure
    for scene in adventure['maps']:
        for door in scene['entrances']:
            yield 'entrances', 'adventure.maps/' + scene['id'], dict(door, map=scene['id'])
    for world in all_worlds(adventure):
        path = 'adventure.world' if 'world' in adventure else 'adventure.worlds/' + world['id']
        yield 'worlds', path, world
    for flag in adventure.get('flags', []):
        yield 'flags', 'adventure.flags', dict(id=flag)
    yield 'start', 'adventure.start', dict(adventure['start'], id='start')
    for script in doc.manifest.get('scripts', []):
        yield 'scripts', 'scripts/' + script['id'], script
    data = editor_data(doc)
    for collection in ('test_suites', 'map_patterns', 'map_constructions', 'construction_sets'):
        for record in data.get(collection, []):
            yield collection, 'editor.' + collection + '/' + record['id'], record
    for link in data.get('town_layouts', []):
        yield 'town_layouts', 'editor.town_layouts', dict(link, id=link['map'])


def _source(doc, collection, record, scope):
    if doc.source is None:
        return None
    if scope.startswith('editor.'):
        return dict(file=doc.source.index['files'].get('EDITOR.json', 'files/EDITOR.json'))
    section = scope.split('.')[0]
    if collection == 'scripts':
        return dict(file=doc.source.index['files'][record['file']])
    owner = record['map'] if collection == 'entrances' else record['id']
    group = 'maps' if collection == 'entrances' else collection
    source = next((dict(file=item['file'], field_path=item['field_path'])
                   for item in doc.source.locations
                   if item['section'] == section and item['collection'] == group and item['id'] == owner), None)
    if source is None:
        key = scope.split('.', 1)[1].split('/')[0]
        source = dict(file=doc.source.index['sections'][section], field_path='$.' + key)
    if collection == 'entrances':
        source['field_path'] += '.entrances[' + record['id'] + ']'
    return source


def _references(value, tile_keys, field=''):
    # Summarize repeated grid cells by field. Crops provide precise locations
    # without returning millions of individual tile references for a planet.
    if isinstance(value, dict):
        for key, item in value.items():
            # "license" is also a flag ID on a contract.
            if (key in TEXT_KEYS and key != 'license') or key in ('frames', 'palette', 'pixels', 'brief', 'tags'):
                continue
            if key == 'id' and (not field or 'compare' not in value):
                continue
            if key == 'tiles' and isinstance(item, dict):
                for before, after in item.items():
                    yield 'tiles', before
                    yield 'tiles', after
                continue
            path = field + '.' + key if field else key
            yield from _references(item, tile_keys, path)
    elif isinstance(value, list):
        for item in value:
            yield from _references(item, tile_keys, field)
    elif isinstance(value, str):
        if tile_keys and field.split('.')[-1] == 'rows':
            for key in set(value) & tile_keys.keys():
                yield field, tile_keys[key]
        else:
            yield field, value
            if value.startswith('package:'):
                yield field, value[8:]


def context(doc, collection, identity, offset, limit):
    """Direct references in both directions, with stable edit and source paths."""
    from authoring_inspect import compact
    objects = list(_objects(doc))
    matches = [(kind, scope, obj) for kind, scope, obj in objects
               if obj['id'] == identity and (kind == collection if collection else kind != 'town_layouts')]
    if not matches:
        raise AuthoringError('object.missing', 'Unknown authored object.', object_id=identity)
    if len(matches) != 1:
        raise AuthoringError('object.ambiguous', 'Select one unique ID and collection.', object_id=identity)
    kind, scope, record = matches[0]
    names = defaultdict(list)
    for group, write_scope, item in objects:
        if group != 'town_layouts':
            names[item['id']].append((group, write_scope))
    tile_keys = {t['key']: t['id'] for t in doc.adventure['tiles'] if 'key' in t}
    links = set()
    for group, write_scope, item in objects:
        selected = group == kind and item is record
        if group == 'maps':
            item = dict(item, entrances=[door['id'] for door in item['entrances']])
        for field, target in _references(item, tile_keys):
            if selected:
                for other, other_scope in names.get(target, ()):
                    links.add(('out', other, target, field, other_scope))
            if target == identity and kind != 'town_layouts':
                links.add(('in', group, item['id'], field, write_scope))
    refs = [dict(direction=direction, collection=group, id=key, field=field, scope=owner)
            for direction, group, key, field, owner in sorted(links)]
    # Test steps and world patches have their own potentially large arrays.
    value = compact(record)
    for key in ('patches', 'cases'):
        if key in value:
            value[key + '_count'] = len(value.pop(key))
    return dict(collection=kind, id=identity, scope=scope, object=value,
                source=_source(doc, kind, record, scope), references=page(refs, offset, limit),
                basis='Explicit ID fields grouped by owner. Lua bodies are opaque. '
                      'Repeated IDs across collections can have multiple candidate references.')


def _features(doc):
    """Yield local tile boxes. Markers also carry their exact movement positions."""
    a = doc.adventure
    for scene in a['maps']:
        key = scene['id']
        yield 'maps', key, ('maps', key), [0, 0, *city_rect(scene)[2:]], {}
        for door in scene['entrances']:
            x, y = door['at']
            # Match btp_scene_stand and the native doorway anchor on odd x.
            yield 'entrances', door['id'], ('maps', key), [(x+1) // 2, y // 2, 1, 1], dict(
                at=door['at'], event=door['event'], name=door['name'])
    def space(item):
        return ('maps', item['map']) if 'map' in item else ('worlds', item['world'])

    for field in ('regions', 'terrain_changes'):
        for item in a.get(field, []):
            yield field, item['id'], space(item), item['rect'], dict(name=item['name'])
    for rule in rules(doc):
        if 'rect' in rule:
            yield 'protection', rule['id'], space(rule), rule['rect'], dict(label=rule['label'])
    for actor in a.get('world_actors', []):
        for index, (x, y) in enumerate(actor['stops']):
            yield 'world_actors', actor['id'], space(actor), [x, y, 1, 1], dict(stop=index)
    battles = {b['id']: b for b in a.get('encounters', [])}
    for item in [*battles.values(), *a.get('combat_groups', [])]:
        if 'encounter' in item:
            group = 'combat_groups'
            owner = battles[item['encounter']]['map']
            members = item['units']
        else:
            group, owner = 'encounters', item['map']
            members = [dict(at=item['party_at'], kind='party'), *item['enemies']]
        for member in members:
            x, y = member['at']
            yield group, item['id'], ('maps', owner), [x // 2, y // 2, 1, 1], dict(
                at=member['at'], role=member['kind'], definition=member.get('definition'))
    for item in [dict(a['start'], id='start'), *a.get('travel_links', [])]:
        x, y = item['at']
        group = 'start' if item['id'] == 'start' else 'travel_links'
        yield group, item['id'], space(item), [x // 2, y // 2, 1, 1], dict(at=item['at'])


def region(doc, collection, identity, rect, offset, limit):
    """Query a named region, or an explicit rectangle on a map or planet."""
    a = doc.adventure
    extent = None
    if collection in (None, 'regions'):
        item = find(a.get('regions', []), identity)[1]
        collection = 'maps' if 'map' in item else 'worlds'
        identity, extent = item.get('map') or item['world'], item['rect']
    if collection not in ('maps', 'worlds'):
        raise AuthoringError('query.invalid', 'Use regions, maps or worlds for a region query.')
    scenes = {scene['id']: scene for scene in a['maps']}
    parents = {key: w['id'] for w in all_worlds(a) for key in w['cities']}

    def placement(kind, key):
        # A detached layout and a planet can share an ID across collections.
        if kind == 'maps' and key in parents:
            return ('worlds', parents[key]), scenes[key]['origin']
        return (kind, key), [0, 0]

    world, (ox, oy) = placement(collection, identity)
    if collection == 'maps':
        scene = find(a['maps'], identity)[1]
        bounds = [0, 0, *city_rect(scene)[2:]]
        grid = composite(scene)
        ids = {token(tile): tile['id'] for tile in a['tiles']}
    else:
        surface = Surface(doc, identity)
        bounds = [0, 0, surface.width, surface.height]
    box = extent or bounds
    if rect is None:
        rect = [*box[:2], min(32, box[2]), min(32, box[3])]
    if (len(rect) != 4 or any(type(v) is not int for v in rect) or
            min(rect[2:]) < 1 or max(rect[2:]) > 32 or overlap(rect, box) != rect):
        raise AuthoringError('coordinate.bounds', 'Choose a crop inside the area, up to 32 by 32 tiles.')
    x, y, width, height = rect
    if collection == 'maps':
        rows = [[ids[tile] for tile in line[x:x + width]] for line in grid[y:y + height]]
    else:
        rows = [surface.row(cy, x, width) for cy in range(y, y + height)]
    terrain = {}
    if collection == 'worlds':
        # A town may conceal a road patch on top of an unrelated jigsaw.
        terrain['ground'] = [surface.row(cy, x, width, cities=False) for cy in range(y, y + height)]
        terrain['jigsaws'] = [dict(at=[cx, cy], id=surface.world['pieces'][cy][cx])
                              for cy in range(y // 8, (y + height + 7) // 8)
                              for cx in range(x // 8, (x + width + 7) // 8)]
    visible = {v for line in rows for v in line}
    visible.update(v for line in terrain.get('ground', []) for v in line)
    features = []
    for group, key, (kind, owner), area, fields in _features(doc):
        parent, (px, py) = placement(kind, owner)
        if parent != world:
            continue
        translated = [area[0] + px - ox, area[1] + py - oy, *area[2:]]
        if overlap(rect, translated):
            features.append(dict(collection=group, id=key, owner=owner, owner_collection=kind, rect=translated, **fields))
    features.sort(key=lambda f: (f['collection'], f['id'], f['rect']))
    return dict(id=identity, coordinate_space='map_tile' if collection == 'maps' else 'world_tile',
                extent=box, rect=rect, rows=rows, tiles=[t for t in a['tiles'] if t['id'] in visible],
                features=page(features, offset, limit), marker_coordinates='Movement half-tiles on the owner.',
                basis='Composed base terrain. Changes and scheduled stops are listed as authored features.',
                **terrain)


def inspect(doc, kind, collection, identity, rect, offset, limit):
    if not doc.adventure or doc.adventure.get('chi_native'):
        raise AuthoringError('capability.unavailable', 'Select an authored adventure for this query.')
    if not identity:
        raise AuthoringError('query.invalid', 'Supply an object ID.')
    if kind == 'region':
        return region(doc, collection, identity, rect, offset, limit)
    return context(doc, collection, identity, offset, limit)
