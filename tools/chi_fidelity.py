#!/usr/bin/env python3
"""Compare both CHI editions to pre-M6 replays and index private reference art."""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from app_runtime import ROOT, binary
from chi_import import import_campaigns, output_path, plain_path
from editor_model import EditorError

FIXTURES = ROOT/'tests/fixtures'
BASELINE = FIXTURES/'chi-fidelity-v1.json'
EDITIONS = ('original', 'updated')
# Input prefixes, never edited player saves. Keep the two introduction skips
# separate from walking from an ordinary new game.
SCENES = {
    'publisher': '', 'title': 'menu', 'played-before': 'menu menu',
    'citadel': '', 'diagonal': 'down idle down-right',
    'space-menu': 'menu', 'settings': 'menu down accept',
    'four-steps': 'menu down accept accept down down accept down',
    'character': 'menu down down accept', 'overhead': 'menu up accept',
    'save-slots': 'menu up up accept',
    'doorway': ('reference-shops', 1605), 'shop': ('reference-shops', 1606),
    'stock': ('reference-shops', 1607), 'quiz': ('ordinary-combat', 871),
    'startup': ('ordinary-combat', 965), 'cutscene': ('ordinary-combat', 4201),
    'control': ('ordinary-combat', 4421), 'orders': ('ordinary-combat', 4526),
    'fire': ('ordinary-combat', 4739), 'impact': ('ordinary-combat', 4835),
    'outtake': ('ordinary-combat', 5184), 'destruction': ('ordinary-combat', 6439),
    'return': ('ordinary-combat', 6637)
}
INTRO = ('publisher','title','played-before')


def sha(data):
    return sha256(data).hexdigest()


def launch(command, cwd):
    proc = subprocess.run(command, cwd=cwd, capture_output=True, timeout=45, stdin=subprocess.DEVNULL)
    if proc.returncode:
        raise EditorError(f'{command[0]} failed ({proc.returncode}) ' +
                          proc.stderr.decode(errors='replace')[:1500])
    return json.loads(proc.stdout)


def actions(name):
    sequence = SCENES[name]
    if isinstance(sequence, str):
        return sequence.split()
    fixture, count = sequence
    lines = (FIXTURES/(fixture+'.actions')).read_text().splitlines()
    steps = [s.strip() for s in lines if s.strip() and not s.startswith('#')]
    if len(steps) < count:
        raise EditorError(f'Short input fixture for {name}')
    return steps[:count]


def commands(player, source, imports, edition):
    data = imports/'original/chi'
    return ([player, '--edition', edition, '--data', source, '--dialogue-data', data/'talk-data.bin',
             '--combat-data', data/'combat-data.bin', '--world-data', data/'world-data.bin',
             '--roster', ROOT/'content/updated/roster.json'],
            [player, '--project', imports/edition])


def checkpoint(command, name, scratch, reload=True):
    path, slot, replay = [scratch/f for f in ('scene.ppm', 'scene.btp', 'input.actions')]
    inputs = actions(name)
    replay.write_bytes(''.join(a+'\n' for a in inputs).encode())
    args = (['--intro-preview'] if name in INTRO else []) + (['--replay', replay] if inputs else [])
    state = launch([*command, *args, '--frame', path, '--save', slot], scratch)
    pixels, saved = path.read_bytes(), slot.read_bytes()
    if state['tick'] != len(inputs) or state['script_error']:
        raise EditorError(f'{name} stopped at tick {state["tick"]}, script error {state["script_error"]}')
    errors = []
    if reload:
        copy, frame = scratch/'restored.btp', scratch/'restored.ppm'
        restored = launch([*command, '--load', slot, '--frame', frame, '--save', copy], scratch)
        for key, ok in [('save', saved == copy.read_bytes()), ('frame', pixels == frame.read_bytes()),
                        ('state', state == restored)]:
            if not ok:
                errors.append('reload.'+key)
    metrics = dict(tick=state['tick'], mode=state['mode'], inputs=sha(replay.read_bytes()),
                   state=state['state_digest'], frame=sha(pixels), save=sha(saved))
    return metrics, state, pixels, errors


def compare(expected, native, project):
    metrics, state, frame, native_errors = native
    _, imported, other, project_errors = project
    errors = ['baseline.'+key for key in sorted(metrics.keys() | expected.keys())
              if expected.get(key) != metrics.get(key)]
    # Imported packages have a project marker and their own BTG1 identity.
    # Compare every exposed field separately, including sound and animation.
    errors += ['import.'+key for key in sorted(state.keys() | imported.keys())
               if key != 'state_digest' and state.get(key) != imported.get(key)]
    if frame != other:
        errors.append('import.frame')
    errors += ['native.'+k for k in native_errors] + ['import.'+k for k in project_errors]
    return errors


def verify(player, source, imports, output, baseline):
    from PIL import Image
    from io import BytesIO
    if baseline.get('format') != 'chi-fidelity-v1' or set(baseline['editions']) != set(EDITIONS):
        raise EditorError('Invalid CHI fidelity baseline')
    results = []
    with tempfile.TemporaryDirectory(dir=output) as folder:
        scratch = Path(folder)
        for edition in EDITIONS:
            expected = baseline['editions'][edition]
            if set(expected) != set(SCENES):
                raise EditorError(f'Incomplete {edition} scene list')
            native, project = commands(player, source, imports, edition)
            a_folder, b_folder = scratch/edition, scratch/('import-'+edition)
            a_folder.mkdir()
            b_folder.mkdir()
            for name in SCENES:
                a = checkpoint(native, name, a_folder)
                b = checkpoint(project, name, b_folder)
                errors = compare(expected[name], a, b)
                image = f'{edition}-{name}.png'
                with Image.open(BytesIO(a[2])) as frame:
                    if frame.size != (320, 200):
                        raise EditorError('Expected a native 320 by 200 frame')
                    frame.save(output/image)
                if a[2] != b[2]:
                    Image.open(BytesIO(b[2])).save(output/('import-'+image))
                results.append(dict(edition=edition, scene=name, image=image, errors=errors,
                    **a[0], audio=a[1]['audio'], animation=a[1]['animation'], combat_phase=a[1]['combat']['phase']))
    return dict(format='chi-fidelity-report-v1', baseline=baseline['commit'], player=sha(player.read_bytes()),
                passed=all(not row['errors'] for row in results), scenes=results)


def create_folder(path, source):
    # Raw decoded material belongs in a new ignored local folder. Never replace
    # an earlier result, an import, an input file or a user's project.
    work = output_path(ROOT/'work', source)
    target = output_path(path, source) if path else None
    if target and not target.is_relative_to(work):
        raise EditorError('Choose a new directory under work/ for private material.')
    work.mkdir(exist_ok=True)
    if target:
        target.mkdir(parents=True, mode=0o700)
    else:
        target = Path(tempfile.mkdtemp(prefix='chi-reference-', dir=work))
    (target/'.gitignore').write_text('*\n')
    return target


def check(source, target, include_library):
    validator, player = binary('btp-project'), binary('btech-headless')
    if not validator.is_file() or not player.is_file():
        raise EditorError('Build btp-project and btech-headless first.')
    folder = create_folder(target, source)
    print('Local results in '+str(folder), file=sys.stderr)
    # Validate the full 1.03 installation first, then work from two clean
    # private imports. Temporary packages and all saves expire with this run.
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        imports = Path(tmp)/'imports'
        import_campaigns(source, imports, validator=validator)
        result = verify(player, source, imports, folder, json.loads(BASELINE.read_bytes()))
        result['inputs'] = json.loads((imports/'original/IMPORT.json').read_bytes())['inputs']
        (folder/'report.json').write_text(json.dumps(result, indent=2)+'\n')
        if include_library:
            from chi_style import build_library
            build_library(validator, imports/'original', folder, result)
    failed = [f"{s['edition']}/{s['scene']} " + ', '.join(s['errors']) for s in result['scenes'] if s['errors']]
    print(json.dumps(dict(passed=result['passed'], directory=str(folder), scenes=len(result['scenes']),
                          failures=failed, library=include_library), indent=2))
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    run = commands.add_parser('check', help='Run both editions, generate a local reference library.')
    run.add_argument('--data', type=Path, default=ROOT/'Original DOS')
    run.add_argument('--output', type=Path, help='New directory under work/ (default unique)')
    run.add_argument('--scenes-only', action='store_true')
    find = commands.add_parser('find', help='Find local reference IDs, palettes and crops.')
    find.add_argument('folder', type=Path)
    find.add_argument('query', nargs='+', help='Exact ID, or words that must all match.')
    find.add_argument('--limit', type=int, default=10)
    audit = commands.add_parser('art', help='Compare authored artwork with CHI references, read only.')
    audit.add_argument('folder', type=Path)
    audit.add_argument('project', type=Path)
    audit.add_argument('--image', help='Restrict review to one project artwork ID')
    audit.add_argument('--reference', help='Compare that image to an exact ID from find')
    args = parser.parse_args()
    try:
        if args.command == 'find':
            from chi_style import lookup
            print(json.dumps(lookup(args.folder, args.query, args.limit), indent=2))
            return 0
        if args.command == 'art':
            from chi_style import inspect_art
            print(json.dumps(inspect_art(args.folder, args.project, binary('btp-project'),
                                         args.image, args.reference), indent=2))
            return 0
        return check(plain_path(args.data), args.output, not args.scenes_only)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired, EditorError, ImportError) as exc:
        print(f'CHI fidelity check failed. {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
