"""New-game choices shared by Construction Kit views and command batches."""
import copy
import json
from pathlib import Path
import tempfile

from editor_model import EditorError

FORMAT = 'btp-gameplay-v1'
LEGACY, UPDATED = 'chi:legacy-v1', 'chi:updated-lrm-v1'
SKILLS = ('bow_blade', 'pistol', 'rifle', 'gunnery', 'piloting', 'tech', 'medical')
KITS = ('medical', 'surgery')
FIELDS = {
    'combat_default': {'enum': ['legacy', 'enhanced']},
    'allow_combat_change': {'type': 'integer', 'minimum': 0, 'maximum': 1},
    'movement_steps': {'type': 'integer', 'enum': [1, 2, 4]},
    'combat_speed': {'type': 'integer', 'minimum': 0, 'maximum': 5},
    'outtakes': {'type': 'integer', 'minimum': 0, 'maximum': 2}
}
SCHEMA = dict(type='object', required=['format'], additionalProperties=False,
              properties={'format': {'const': FORMAT}, **FIELDS})


def profile(document, cancel=None):
    """Compile the exact draft, including a source project or an imported game."""
    from chi_import import run
    with tempfile.TemporaryDirectory(prefix='btp-profile-') as name:
        document.stage(Path(name))
        reply = run([document.validator, 'profile', name], cancel)
    try:
        result = json.loads(reply)
        if result['format'] == FORMAT:
            return result
    except (KeyError, TypeError, ValueError):
        pass
    raise EditorError('Rebuild btp-project to inspect campaign rules.')


def configure(document, changes):
    """Patch just the selected keys. Inherited settings stay out of old files."""
    manifest = copy.deepcopy(document.manifest)
    content = copy.deepcopy(document.content)
    patch = dict(changes)
    gameplay = patch.pop('gameplay', None)
    manifest.update(patch)
    content['content_version'] = manifest['content_version']
    rules = manifest['rules_profile']
    if rules != content['rules']['id']:
        if manifest['startup'] == 'chi-import-v1':
            raise EditorError('Imported campaigns retain their edition. Use the Updated import for Enhanced combat.')
        if rules == UPDATED:
            # Mirror the shipped combat policy. Reapplying the current profile
            # must preserve any hand-tuned thresholds and the exact save digest.
            content['rules'] = dict(id=UPDATED, distance_scale=3, minimum_range=6,
                                    short_range=7, medium_range=14, long_range=21)
        elif rules == LEGACY:
            content['rules'] = dict(id=LEGACY)
        else:
            raise EditorError('Unknown rules profile.')
    if gameplay == 'inherit':
        manifest.pop('gameplay', None)
    elif gameplay:
        options = manifest.setdefault('gameplay', {'format': FORMAT})
        options.update(gameplay)
    document.replace_all(content, document.adventure, document.art, manifest)
    return manifest['package_id']
