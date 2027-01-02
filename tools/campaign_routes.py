"""Run selected campaign scenes from saves made by ordinary game inputs."""

import hashlib
import re
import time
from pathlib import Path

from authoring_contract import API_VERSION, ID, AuthoringError, array, check, diagnostic, integer, obj, read_json
from authoring_scenarios import CHECKPOINT_NAME, STEP_SCHEMAS, pin_checkpoint, run
from authoring_service import revision
from chi_import import output_path
from editor_model import EditorError, child, encoded


FORMAT = 'btp-campaign-routes-v1'
REPORT = 'btp-campaign-route-report-v1'
# Keep the save points at the declared boundaries. The full comparison can
# then run the exact same scenario steps with no intermediate save or load.
STEPS = array(dict(oneOf=[schema for schema in STEP_SCHEMAS
                         if schema['properties']['op']['const'] != 'checkpoint']), 1, 256)
HASH = dict(type='string', minLength=64, maxLength=64, pattern='^[0-9a-f]{64}$')
SCHEMA = obj(dict(
    format={'const': FORMAT}, expected_revision=HASH, seed=integer(1, 16777215),
    max_seconds=integer(1, 300), max_ticks=integer(1, 120000),
    checkpoints=array(obj(dict(id=CHECKPOINT_NAME, after=CHECKPOINT_NAME, steps=STEPS),
                          ['id', 'steps']), 1, 16),
    cases=array(obj(dict(id=CHECKPOINT_NAME, checkpoint=CHECKPOINT_NAME, event=ID,
                         name=dict(type='string', minLength=1, maxLength=120), steps=STEPS),
                    ['id', 'checkpoint', 'steps']), 1, 32),
), ['format', 'checkpoints', 'cases'])


def validate(plan):
    check(plan, SCHEMA)
    for collection in ('checkpoints', 'cases'):
        names = [item['id'] for item in plan[collection]]
        if any(re.fullmatch(CHECKPOINT_NAME['pattern'], name) is None for name in names):
            raise AuthoringError('routes.id', 'Use only letters, digits, dashes or underscores in route IDs.')
        if len({name.casefold() for name in names}) != len(names):
            raise AuthoringError('routes.id', 'Route and checkpoint IDs must be distinct within their lists.')
    checkpoints = {item['id']: item for item in plan['checkpoints']}
    chains = {}
    for name in checkpoints:
        chain = []
        current = name
        while current is not None:
            if current not in checkpoints or current in chain:
                raise AuthoringError('routes.checkpoint', 'Every checkpoint needs an existing, acyclic setup chain.',
                                     object_id=current)
            chain.append(current)
            current = checkpoints[current].get('after')
        chains[name] = list(reversed(chain))
        if len(checkpoints[name]['steps']) >= 256:
            raise AuthoringError('routes.steps', 'Leave one setup step for the generated checkpoint.', object_id=name)
    for case in plan['cases']:
        chain = chains.get(case['checkpoint'])
        if chain is None:
            raise AuthoringError('routes.checkpoint', 'Select a declared checkpoint for this route.', object_id=case['id'])
        if sum(len(checkpoints[key]['steps']) for key in chain) + len(case['steps']) > 256:
            raise AuthoringError('routes.steps', 'The uninterrupted route exceeds 256 steps.', object_id=case['id'])
    return checkpoints, chains


def _scenario(plan, steps, saved=None):
    scenario = dict(format='btp-author-scenario-v1', steps=steps)
    for key in ('max_ticks', 'expected_revision'):
        if key in plan:
            scenario[key] = plan[key]
    if saved is not None:
        scenario['checkpoint'] = saved
    elif 'seed' in plan:
        scenario['seed'] = plan['seed']
    return scenario


def _skipped(code, message, status='failed'):
    return dict(status=status, report=None, diagnostics=[diagnostic(AuthoringError(code, message))])


def run_routes(document, plan, output, runner, settings=None, *, case_ids=None, compare=False, cancelled=lambda: False):
    """Generate shared saves on this revision, then run just the requested cases."""
    checkpoints, chains = validate(plan)
    names = [case['id'] for case in plan['cases']]
    selected = set(names if case_ids is None else case_ids)
    if not selected or selected.difference(names):
        raise AuthoringError('routes.selection', 'Select one or more existing campaign route IDs.')
    base = revision(document)
    if plan.get('expected_revision', base) != base:
        raise AuthoringError('revision.conflict', 'The route plan pins a different project revision.')
    document.unchanged_on_disk()
    data_root = (settings['data'],) if settings and settings.get('data') else ()
    output = output_path(output, document.root, *data_root)
    runner = Path(runner).resolve()
    if not runner.is_file():
        raise AuthoringError('runtime.unavailable', 'Build btp-author-playtest before running campaign routes.')
    output.mkdir(parents=True, mode=0o700, exist_ok=False)
    plan_bytes = encoded(plan)
    (output / 'plan.json').write_bytes(plan_bytes)
    started = time.monotonic()
    deadline = started + plan.get('max_seconds', 180)
    setups = {}
    routes = []

    def play(scenario, folder):
        remaining = deadline - time.monotonic()
        if cancelled():
            return _skipped('job.cancelled', 'Campaign route run cancelled.', status='cancelled')
        if remaining <= 0:
            return _skipped('routes.timeout', 'Campaign routes exceeded the shared time budget.')
        try:
            return run(document, scenario, folder, runner, settings, cancelled, min(45, remaining), state_hashes=compare)
        except (EditorError, OSError) as error:
            return dict(status='failed', report=None, diagnostics=[diagnostic(error)])

    for case in plan['cases']:
        if case['id'] not in selected:
            continue
        folder = output / ('case-' + case['id'])
        record = dict(id=case['id'], name=case.get('name', case['id']), checkpoint=case['checkpoint'],
                      event=case.get('event'), status='not_run', diagnostics=[])
        routes.append(record)
        if cancelled():
            continue
        chain = chains[case['checkpoint']]
        for name in chain:
            if name not in setups:
                setup = checkpoints[name]
                start = setups[setup['after']]['save'] if 'after' in setup else None
                folder_name = output / ('setup-' + name)
                steps = [*setup['steps'], dict(op='checkpoint', name=name)]
                result = play(_scenario(plan, steps, start), folder_name)
                result['save'] = None
                if result['status'] == 'passed':
                    try:
                        evidence = read_json(Path(result['report']))
                        marker = evidence['steps'][-1].get('checkpoint', {})
                        if marker.get('file') == 'checkpoint-' + name + '.btp':
                            pinned = pin_checkpoint(folder_name / marker['file'])
                            if pinned['sha256'] == marker.get('sha256'):
                                result['save'] = pinned
                        if result['save'] is None:
                            raise AuthoringError('routes.checkpoint', 'The player did not retain the declared save.')
                    except (EditorError, OSError, IndexError, KeyError) as error:
                        result.update(status='failed', diagnostics=[diagnostic(error)])
                setups[name] = result
            result = setups[name]
            if result['status'] != 'passed':
                record.update(status=result['status'], diagnostics=result['diagnostics'], failed_checkpoint=name)
                break
        else:
            continuation = play(_scenario(plan, case['steps'], setups[chain[-1]]['save']), folder / 'from-checkpoint')
            record.update(status=continuation['status'], continuation=_summary(continuation),
                          diagnostics=list(continuation['diagnostics']))
            if compare and continuation['report'] and continuation['status'] != 'cancelled':
                from campaign_route_comparison import compare_evidence

                setup_steps = [step for name in chain for step in checkpoints[name]['steps']]
                full = play(_scenario(plan, setup_steps + case['steps']), folder / 'from-start')
                record['uninterrupted'] = _summary(full)
                record['diagnostics'].extend(full['diagnostics'])
                if full['report'] and full['status'] != 'cancelled':
                    segments = [(name, setups[name]['report'], len(checkpoints[name]['steps'])) for name in chain]
                    segments.append((None, continuation['report'], len(case['steps'])))
                    try:
                        comparison = compare_evidence(full['report'], segments)
                    except (EditorError, OSError, ValueError, KeyError, IndexError) as error:
                        comparison = dict(status='incomplete', first_difference=None)
                        record['diagnostics'].append(diagnostic(error))
                    record['comparison'] = comparison
                    if comparison['first_difference']:
                        record['diagnostics'].append(comparison['first_difference'])
                if full['status'] != 'passed' or record.get('comparison', {}).get('status') != 'matched':
                    record['status'] = 'cancelled' if full['status'] == 'cancelled' else 'failed'

    if cancelled() or any(case['status'] == 'cancelled' for case in routes):
        status = 'cancelled'
    elif all(case['status'] == 'passed' for case in routes):
        status = 'passed'
    else:
        status = 'failed'
    report = dict(api_version=API_VERSION, format=REPORT, status=status, project_id=document.manifest['package_id'],
                  revision=base, plan_sha256=hashlib.sha256(plan_bytes).hexdigest(),
                  mode='compare' if compare else 'focused', elapsed_seconds=round(time.monotonic() - started, 4),
                  checkpoints={name: dict(_summary(result), save=result['save']) for name, result in setups.items()},
                  cases=routes, unselected_cases=[name for name in names if name not in selected])
    (output / 'report.json').write_bytes(encoded(report))
    return report


def _summary(run_result):
    final = run_result.get('result', {})
    report = run_result.get('report')
    return dict(status=run_result['status'], report=report, ticks=final.get('ticks'),
                save_path=str(child(Path(report).parent, final['save'])) if report and run_result['status'] == 'passed' else None,
                diagnostics=run_result['diagnostics'])
