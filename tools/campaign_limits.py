"""Explicit campaign upgrades shared by human and automated authoring."""
import copy
from editor_model import EditorError

EXPANDED = dict(maps=64, encounters=64, events=1024, objectives=128, variables=128)
LEGACY = dict(maps=16, encounters=16, events=256, objectives=32, variables=32)
LARGE_WORLD_VERSION = 4
RUNTIME = {3:'0.2.0', 4:'0.4.0', 5:'0.7.0', 6:'0.8.0'}
CHI_NAMES = ('jason','rex','edward','russ','rick','zeke','possum','marco','rusty','hunter')


def actor_number(identity):
    if not isinstance(identity,str):
        raise EditorError('Actor identity must be a string.')
    if identity.startswith('chi:') and identity[4:] in CHI_NAMES:
        return CHI_NAMES.index(identity[4:])
    for i in range(32):
        if identity == f'actor:{i}':
            return i
    raise EditorError(f'Unsupported actor identity {identity}')


def available_identity(adventure, independent):
    occupied = {actor_number(p['identity']) for p in adventure['people']}
    expanded = adventure['schema_version'] >= 5
    for i in range(1, 32 if expanded else 10):
        if i not in occupied:
            return f'actor:{i}' if expanded or independent else 'chi:'+CHI_NAMES[i]
    raise EditorError('No free infantry actor identity. ' +
                      ('All 32 are in use.' if expanded else 'Campaign v5 allows 32 identities.'))


def actor_choices(adventure, current):
    expanded = adventure['schema_version'] >= 5
    occupied = {actor_number(p['identity']) for p in adventure['people'] if p['identity'] != current}
    choices = [f'actor:{i}' for i in range(32 if expanded else 10)] + ['chi:'+n for n in CHI_NAMES]
    return [v for v in choices if not expanded or actor_number(v) not in occupied]


def limits(adventure):
    if adventure.get('schema_version', 1) >= 6:
        return dict(EXPANDED, events=2048)
    return EXPANDED if adventure.get('schema_version', 1) >= 3 else LEGACY


def world_limits(adventure):
    return (768, 57344) if adventure['schema_version'] >= LARGE_WORLD_VERSION else (256, 16384)


def upgrade_adventure(adventure, validator, version):
    from authoring_inspect import capabilities
    from world_editing import upgrade
    if adventure is None or adventure.get('chi_native'):
        raise EditorError('Campaign upgrades are available for authored games.')
    if version not in RUNTIME:
        raise EditorError('Choose campaign format 3, 4, 5 or 6.')
    if adventure['schema_version'] >= version:
        return
    format_name = f'btp-adventure-v{version}'
    if format_name not in capabilities(validator)['runtime']['formats']:
        required = RUNTIME[version]
        raise EditorError(f'Campaign v{version} requires runtime {required} or later. Rebuild or select a newer validator.')
    if version >= 5:
        # Do not silently reassign a legacy actor shared by multiple templates.
        seen = {}
        for person in adventure['people']:
            slot = actor_number(person['identity'])
            if slot in seen:
                raise EditorError(f"Assign distinct identities to {seen[slot]} and {person['id']} before enabling v5.")
            seen[slot] = person['id']
    upgrade(adventure)
    adventure.update(format=format_name, schema_version=version)


def upgrade_campaign(document, version=3):
    if version>=LARGE_WORLD_VERSION and document.manifest.get('requires')=='chi-local-dos-1.03':
        raise EditorError('Large worlds require a separately authored campaign.')
    adventure = copy.deepcopy(document.adventure)
    upgrade_adventure(adventure, document.validator, version)
    # This is an ordinary undoable content edit. No save is relabelled or
    # silently migrated: the strict package fingerprint changes on purpose.
    document.replace_adventure(adventure)


def schema(version=3):
    import json
    from pathlib import Path
    value = json.loads((Path(__file__).resolve().parents[1]/'schemas/adventure-v2.schema.json').read_bytes())
    value['$id'] = f'https://btechport.local/schemas/adventure-v{version}.schema.json'
    runtime = RUNTIME[version]
    value['title'] = f'BtechPort authored campaign v{version} (runtime {runtime}+)'
    value['properties']['format']['const'] = f'btp-adventure-v{version}'
    value['properties']['schema_version']['const'] = version
    for key, maximum in EXPANDED.items():
        value['properties'][key]['maxItems'] = maximum
    if version >= LARGE_WORLD_VERSION:
        from living_world_schema import extend
        extend(value)
        from campaign_progress_schema import extend as extend_progress
        extend_progress(value)
        value['properties']['maps']['items']['properties']['origin']['items']['maximum'] = 1008
        value['$comment'] += ' V4 allows 768 world sectors and 57,344 discovery cells across all planets and interiors.'
    if version >= 5:
        for key in ('people','shops'):
            value['properties'][key]['maxItems'] = 32
        person = value['properties']['people']['items']
        high = [f'actor:{i}' for i in range(10,32)]
        person['properties']['identity']['enum'].extend(high)
        person['if'] = dict(properties=dict(identity=dict(enum=high)))
        person['then'] = dict(required=['name'])
        value['$comment'] += ' V5 requires unique actor numbers including CHI aliases and a name for actors 10 through 31.'
    if version >= 6:
        from campaign_progress_schema import extend_fleet
        extend_fleet(value)
        for key, limit in dict(events=2048, combat_groups=64, combat_hooks=128, tactical_units=64).items():
            value['properties'][key]['maxItems'] = limit
    return value
