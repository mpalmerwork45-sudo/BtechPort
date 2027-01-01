"""Explicit campaign upgrades shared by human and automated authoring."""
import copy
from editor_model import EditorError

EXPANDED = dict(maps=64, encounters=64, events=1024, objectives=128, variables=128)
LEGACY = dict(maps=16, encounters=16, events=256, objectives=32, variables=32)
LARGE_WORLD_VERSION = 4


def limits(adventure):
    return EXPANDED if adventure.get('schema_version', 1) >= 3 else LEGACY


def world_limits(adventure):
    return (768, 57344) if adventure['schema_version'] >= LARGE_WORLD_VERSION else (256, 16384)


def upgrade_adventure(adventure, validator, version):
    from authoring_inspect import capabilities
    from world_editing import upgrade
    if adventure is None or adventure.get('chi_native'):
        raise EditorError('Campaign upgrades are available for authored games.')
    if version not in (3, LARGE_WORLD_VERSION):
        raise EditorError('Choose campaign format 3 or 4.')
    if adventure['schema_version'] >= version:
        return
    format_name = f'btp-adventure-v{version}'
    if format_name not in capabilities(validator)['runtime']['formats']:
        required = '0.2.0' if version == 3 else '0.4.0'
        raise EditorError(f'Campaign v{version} requires runtime {required} or later. Rebuild or select a newer validator.')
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
    runtime = '0.2.0' if version == 3 else '0.4.0'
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
    return value
