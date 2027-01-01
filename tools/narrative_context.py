"""Connected authored story records for the Construction Kit narrative view."""

from collections import defaultdict

from authoring_context import _objects, _references
from event_editing import edges, editor_data, event_description


STORY = {'events': 'Event', 'objectives': 'Objective', 'world_events': 'Schedule'}
RELATED = {
    **STORY, 'start': 'Campaign start', 'entrances': 'Entrance', 'regions': 'Region',
    'combat_hooks': 'Combat hook', 'world_actors': 'World actor', 'terrain_changes': 'Terrain change',
    'travel_links': 'Travel link', 'contracts': 'Contract', 'combat_groups': 'Combat group',
    'tactical_units': 'Named unit', 'variables': 'Variable', 'flags': 'Flag', 'encounters': 'Encounter',
    'maps': 'Map', 'worlds': 'World', 'people': 'Person', 'mechs': 'Unit', 'shops': 'Shop',
    'scripts': 'Script', 'images': 'Image',
}


def branch_title(event, branch):
    if branch.startswith('choice '):
        index = int(branch.split()[1]) - 1
        return event['options'][index]['label']
    return {'then': 'Condition met', 'else': 'Condition not met', 'flee': 'Retreat'}.get(branch, branch.capitalize())


class NarrativeContext:
    def __init__(self, doc):
        notes = editor_data(doc)
        self.records = {}
        self.links = defaultdict(list)
        identities = defaultdict(list)
        for group, _, value in _objects(doc):
            if group not in RELATED:
                continue
            key = (group, value['id'])
            title = value.get('title') or value.get('name') or value['id']
            if group == 'events':
                title = event_description(value, notes)
            elif group == 'world_events':
                title = f"Minute {value['minute']:,}"
            self.records[key] = dict(collection=group, id=value['id'], title=title, value=value)
            identities[value['id']].append(key)
        for key, row in self.records.items():
            group = row['collection']
            value = row['value']
            # Map rows and planet pieces cannot be narrative links. Entrances
            # are indexed separately so they keep their actual stable IDs.
            if group in ('maps', 'worlds', 'images', 'mechs'):
                continue
            outputs = list(edges(value)) if group == 'events' else []
            declared = [(branch_title(value, edge), 'events', target) for edge, target in outputs]
            edge_fields = {edge for edge, _ in outputs} | {'options', 'routes'} if outputs else set()
            other = {k: v for k, v in value.items() if k not in edge_fields}
            declared.extend((field.replace('_', ' '), None, target) for field, target in _references(other, {}))
            for field, collection, target in sorted(set(declared), key=lambda link: (link[0], link[1] or '', link[2])):
                for other_key in identities[target]:
                    if collection is not None and other_key[0] != collection:
                        continue
                    self.links[key].append(('To', field, other_key))
                    self.links[other_key].append(('From', field, key))

    def describe(self, entry):
        row = self.records[entry]
        value = row['value']
        category = row['collection']
        lines = [f"{row['id']}  ·  {RELATED[category]}"]
        if category == 'objectives':
            lines.extend([row['title'], value['text']])
            if 'initial' in value:
                lines.append('Initial state  ' + value['initial'])
            else:
                lines.append(f"Active when {value['active']} is set. Complete when {value['complete']} is set.")
        elif category == 'world_events':
            lines.append(f"At campaign minute {value['minute']:,}, run {value['event']}.")
        elif category == 'events':
            lines.append(value.get('text') or row['title'])
            for condition in value.get('conditions', []):
                comparison = {'eq': '=', 'ne': '≠', 'lt': '<', 'le': '≤', 'gt': '>', 'ge': '≥'}
                lines.append(' '.join([condition['kind'].replace('_', ' '), condition.get('id', ''),
                                       comparison[condition['compare']], str(condition['value'])]).replace('  ', ' '))
            if value.get('conditions'):
                lines.insert(2, 'All conditions must hold.' if value['match'] == 'all' else 'Any condition may hold.')
            if value['op'] == 'if':
                lines.append(f"Requires {value['flag']} = {value['value']}.")
            for branch, target in edges(value):
                lines.append(f"{branch_title(value, branch)} → {target}")
        else:
            lines.append(row['title'])
            for key in ('event', 'when', 'round', 'minute', 'map', 'world', 'state', 'next', 'enter', 'leave'):
                if key in value:
                    lines.append(f"{key.capitalize()}  {value[key]}")
        return '\n'.join(lines)
