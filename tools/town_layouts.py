"""Share a settlement's layout through ordinary, independently placed maps."""
from __future__ import annotations

import copy
from adventure_editing import composite
from campaign_limits import limits
from editor_model import EditorError, encoded
from world_editing import assign_city, identity


def layout_for(document, map_id):
    from event_editing import editor_data
    return next((link for link in editor_data(document).get('town_layouts', [])
                 if link['map'] == map_id), None)


def _map(adventure, map_id):
    result = next((m for m in adventure['maps'] if m['id'] == map_id), None)
    if result is None:
        raise EditorError('Choose an existing local map.')
    return result


def _regenerate(adventure, source, variant, link, prefix, reserved):
    tiles = {tile['id']: tile for tile in adventure['tiles']}
    substitutions = link['tiles']
    for before, after in substitutions.items():
        if before not in tiles or after not in tiles:
            raise EditorError('A layout tile substitution uses a missing tile.')
        if tiles[before]['terrain'] != tiles[after]['terrain']:
            raise EditorError('Layout tile substitutions must preserve terrain rules.')
    # Reserve the variant's base for the shared layout. Separate overlays
    # keep local details and construction objects editable across refreshes.
    rows = [[substitutions.get(value, value) for value in row] for row in composite(source)]
    width, height = len(rows[0]), len(rows)
    for overlay in variant['overlays']:
        x, y = overlay['at']
        if x + len(overlay['rows'][0]) > width or y + len(overlay['rows']) > height:
            raise EditorError('The new layout would crop a variant overlay. Resize that overlay first.')
    variant['rows'] = rows
    doors = {door['id']: door for door in variant['entrances']}
    used = [door for scene in adventure['maps'] for door in scene['entrances']]
    # A newly added entrance must not inherit an omitted doorway's identity.
    used.extend(dict(id=value) for value in reserved)
    anchors = {anchor['source']: anchor['entrance'] for anchor in link['anchors']}
    synced = []
    for door in source['entrances']:
        local = doors.get(anchors.get(door['id']))
        if local is None:
            if door['id'] in anchors:
                # A variant may omit a shared doorway. Keep that choice when
                # refreshing the position of doors that still exist there.
                synced.append(dict(source=door['id'],entrance=anchors[door['id']]))
                continue
            local = dict(copy.deepcopy(door), id=identity(prefix, used, 'entrance'))
            used.append(local)
            variant['entrances'].append(local)
        # Local door behavior and artwork are independently editable.
        local['at'] = list(door['at'])
        synced.append(dict(source=door['id'], entrance=local['id']))
    link['anchors'] = synced
    if len(variant['entrances']) > 16:
        raise EditorError('A local map can contain at most 16 entrances.')
    positions = set()
    view = composite(variant)
    for door in variant['entrances']:
        x, y = door['at']
        if min(x,y)<0 or x >= 2*width-2 or y >= 2*height or tiles[view[y//2][(x+1)//2]]['terrain'] == 'wall':
            raise EditorError(door['id']+' needs accessible ground in the new layout.')
        if (x, y) in positions:
            raise EditorError('A shared entrance would overlap another entrance.')
        positions.add((x, y))


def change_layout(document, map_id, *, source_id=None, name=None, world=None, at=None, tiles=None):
    """Create a linked town or refresh an existing variant with one undo."""
    from event_editing import editor_data
    from world_editing import all_worlds, upgrade
    if not document.adventure or document.adventure.get('chi_native'):
        raise EditorError('Linked town layouts are available for authored worlds.')
    adventure = copy.deepcopy(document.adventure)
    upgrade(adventure)
    data = editor_data(document)
    links = data.setdefault('town_layouts', [])
    link = next((entry for entry in links if entry['map'] == map_id), None)
    prefix = document.manifest['package_id']
    if world is not None and all(w['id']!=world for w in all_worlds(adventure)):
        raise EditorError('Choose an existing planet.')
    if source_id is None:
        if link is None:
            raise EditorError('Select a linked town variant.')
        source = _map(adventure, link['source'])
        variant = _map(adventure, map_id)
    else:
        from authoring_contract import check,ID
        check(map_id,ID)
        if not name or len(name)>63 or not name.isascii() or not name.isprintable():
            raise EditorError('Use a printable name of 1–63 characters for the variant.')
        if any(m['id'] == map_id for m in adventure['maps']):
            raise EditorError('Choose a new map ID for the variant.')
        if any(entry['map'] == source_id for entry in links):
            raise EditorError('Choose the original layout as the template.')
        if len(adventure['maps']) >= limits(adventure)['maps']:
            raise EditorError('The local map budget is full.')
        source = _map(adventure, source_id)
        variant = dict(id=map_id, name=name, origin=list(at), rows=[], overlays=[], entrances=[])
        adventure['maps'].append(variant)
        link = dict(map=map_id, source=source_id, tiles={}, anchors=[])
        links.append(link)
    if tiles is not None:
        link['tiles'] = dict(tiles)
    reserved={anchor['entrance'] for entry in links for anchor in entry['anchors']}
    _regenerate(adventure, source, variant, link, prefix, reserved)
    placement = world or next((w['id'] for w in all_worlds(adventure) if map_id in w['cities']), None)
    if placement:
        assign_city(adventure, map_id, at=at, world_id=placement)
    metadata = dict(document.metadata)
    metadata['EDITOR.json']=encoded(data)
    document.replace_all(document.content, adventure, document.art, document.manifest, metadata)
    return map_id


def detach_layout(document, map_id):
    from event_editing import editor_data, editor_commit
    data = editor_data(document)
    links = data.get('town_layouts', [])
    data['town_layouts'] = [link for link in links if link['map'] != map_id]
    if data['town_layouts']==links:
        raise EditorError('Select a linked town variant.')
    editor_commit(document, data)


def validate_layouts(document, data):
    """Reject broken authoring links without adding a player dependency."""
    if 'town_layouts' not in data:
        return
    from authoring_contract import check, obj, array, ID
    adventure = document.adventure or {}
    maps = {m['id'] for m in adventure.get('maps', [])}
    tiles = {tile['id']:tile['terrain'] for tile in adventure.get('tiles', [])}
    links = data['town_layouts']
    if not isinstance(links,list) or len(links)>len(maps):
        raise EditorError('Town layouts must list at most one link per map.')
    anchor=obj(dict(source=ID,entrance=ID),['source','entrance'])
    link_schema=obj(dict(map=ID,source=ID,tiles=dict(type='object',additionalProperties=ID),
                         anchors=array(anchor,0,16)),['map','source','tiles','anchors'])
    found = set()
    for link in links:
        check(link,link_schema)
        if link['map'] in found or link['map'] not in maps or link['source'] not in maps or link['source'] == link['map']:
            raise EditorError('A town layout needs distinct existing source and variant maps.')
        if not all(a in tiles and b in tiles for a, b in link['tiles'].items()):
            raise EditorError('A town layout uses a missing tile.')
        if any(tiles[a]!=tiles[b] for a,b in link['tiles'].items()):
            raise EditorError('Layout tile substitutions must preserve terrain rules.')
        for field in ('source','entrance'):
            if len({anchor[field] for anchor in link['anchors']})!=len(link['anchors']):
                raise EditorError('Town layout entrance links must be unique.')
        found.add(link['map'])
    if any(link['source'] in found for link in links):
        raise EditorError('Town layouts must link directly to their original template.')
