"""Find a plausible reachable street entrance with bounded native route probes."""
from pathlib import Path
import tempfile
import time

from adventure_editing import composite
from authoring_contract import AuthoringError, check, read_json
from authoring_scenarios import SCHEMA, run
from authoring_service import apply_batch, detached, find
from chi_import import output_path, plain_path
from district_review import digest, failed_door, move_request, repair
from editor_model import EditorError, encoded
from world_editing import token

MAX_CANDIDATES = 12
RADIUS = 12


def frontages(doc, door):
    """Rank nearby open ground directly south of a wall, in movement coordinates."""
    scene = find(doc.adventure['maps'], door['map'])[1]
    terrain = {token(t): t['terrain'] for t in doc.adventure['tiles']}
    grid = composite(scene)
    occupied = {tuple(item['at']) for item in scene['entrances']}
    ox, oy = door['at']
    candidates = []
    for y in range(1, len(grid)):
        for x in range(len(grid[y])-1):
            if terrain[grid[y-1][x]] != 'wall' or terrain[grid[y][x]] not in ('clear', 'rough'):
                continue
            at = (2*x, 2*y)
            dx, dy = abs(at[0]-ox), abs(at[1]-oy)
            if at in occupied or dx + dy > 2*RADIUS:
                continue
            # A misplaced doorway inside a roof often retains its column.
            # Prefer that frontage to the side of an adjacent building.
            candidates.append((3*dx + dy, dx, dy, at))
    return [list(at) for _, _, _, at in sorted(candidates)[:MAX_CANDIDATES]]


def propose(doc, report_file, folder, runner, settings=None, cancelled=lambda: False):
    """Use a local report and its pinned scenario. No save or external fixture inputs."""
    folder = output_path(folder, doc.root)
    if folder.exists():
        raise AuthoringError('output.exists', 'Choose a fresh review directory.')
    report_file = plain_path(report_file)
    report = read_json(report_file)
    info = failed_door(doc, report)
    # The recorded command and its paths are evidence only. Read just the
    # sibling scenario, and require the exact staged bytes from this run.
    scenario = read_json(plain_path(report_file.parent / 'scenario.json'))
    check(scenario, SCHEMA)
    step = report['reproduction']['failed_step']
    if ('checkpoint' in scenario or digest(scenario) != report.get('scenario_sha256')
            or step > len(scenario['steps']) or scenario['steps'][step-1].get('entrance') != info['id']
            or scenario['steps'][step-1]['op'] != 'walk'):
        raise AuthoringError('district.scenario', 'Use the matching new-game walk and scenario.json.')
    prefix = dict(scenario, steps=scenario['steps'][:step])
    deadline = time.monotonic() + 45
    attempts = []

    def check_time():
        if cancelled():
            raise AuthoringError('job.cancelled', 'Door search cancelled.')
        if time.monotonic() >= deadline:
            raise AuthoringError('district.budget', 'Door search reached its time limit.')

    def probe(candidate):
        check_time()
        with tempfile.TemporaryDirectory(prefix='btp-frontage-') as scratch:
            result = run(candidate, prefix, Path(scratch) / 'probe', runner, settings, cancelled,
                         timeout_seconds=min(12, max(.01, deadline-time.monotonic())))
            check_time()
            if result['status'] == 'passed':
                return True
            problem = result['diagnostics'][0]
            if problem['code'] != 'route.unreachable' or problem['object_id'] != info['id']:
                raise AuthoringError('district.probe', 'Walk failed for another reason. ' + problem['message'],
                                     object_id=problem.get('object_id'))
            return False

    if probe(doc):
        raise AuthoringError('district.route', 'The reported failure no longer occurs. Keep the original door.')
    for at in frontages(doc, info['object']):
        check_time()
        candidate = detached(doc)
        try:
            result = apply_batch(candidate, move_request(doc, info, at), cancelled=cancelled)
        except AuthoringError as error:
            if error.diagnostic['code'] != 'protection.conflict':
                raise
            attempts.append(dict(at=at, status='protected'))
            continue
        except EditorError as error:
            # The static terrain filter cannot predict every formation or
            # marker constraint. Only a fully validated candidate may run.
            doc.unchanged_on_disk()
            attempts.append(dict(at=at, status='invalid', message=str(error)[:240]))
            continue
        if result['status'] != 'applied':
            attempts.append(dict(at=at, status='already_handled'))
            continue
        ok = probe(candidate)
        attempts.append(dict(at=at, status='passed' if ok else 'unreachable'))
        if not ok:
            continue
        proposal = repair(doc, report, at, folder, settings=settings, cancelled=cancelled)
        proof = dict(entrance=info['id'], reproduced=True, steps=step, attempts=attempts,
                     basis='Ordinary inputs through the failed walk. Check the complete scenario before applying.')
        (folder / 'frontage.json').write_bytes(encoded(proof))
        suite = folder / 'scenarios'
        suite.mkdir()
        (suite / 'route.json').write_bytes(encoded(scenario))
        (suite / 'suite.json').write_bytes(encoded(dict(format='btp-author-suite-v1',
                                                       cases=[dict(id='route', file='route.json')])))
        return dict(proposal, search=proof, suite='scenarios/suite.json')
    raise AuthoringError('district.no_frontage', 'No tested frontage worked. Inspect the layout and choose a position.',
                         object_id=info['id'], location=dict(map=info['object']['map'], attempts=attempts))
