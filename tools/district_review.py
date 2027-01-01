"""Keep district generation, repair and clean builds on the ordinary review path."""
import hashlib
from pathlib import Path
import tempfile

import authoring_review as review
from authoring_context import context
from authoring_contract import ID, AuthoringError, check, read_json
from authoring_service import apply_batch, revision
from campaign_source import DOCUMENTS, build
from chi_import import output_path
from district_recipe import LOCAL, compile_recipe, request
from editor_model import ProjectDocument, child, encoded

PLAN = 'btp-district-plan-v1'
REPAIR = 'btp-door-repair-v1'


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def _documents(root):
    return {name: hashlib.sha256(child(root, name).read_bytes()).hexdigest()
            for name in DOCUMENTS if child(root, name).is_file()}


def _record(folder, record, kind, **details):
    result = dict(api_version=1, format=kind, status=record['status'], review=str(folder),
                  project_id=record['project_id'], base_revision=record['base_revision'],
                  result_revision=record.get('result_revision'), operations=len(record['request']['operations']),
                  changes=len(record['changes']), conflicts=record['conflicts'], diagnostics=record['diagnostics'],
                  commands_sha256=digest(record['request']), documents=_documents(folder / 'before'), **details)
    (folder / 'commands.json').write_bytes(encoded(record['request']))
    (folder / 'plan.json').write_bytes(encoded(result))
    return result


def prepare(doc, recipe, folder, **kwargs):
    """Retain portable scenarios alongside the linked, editable test suite."""
    folder = output_path(folder, doc.root)
    batch = compile_recipe(doc, recipe)
    record = review.prepare(doc, batch, folder, **kwargs)
    (folder / 'recipe.json').write_bytes(encoded(recipe))
    suite = batch['operations'][-1]['value']
    cases = []
    (folder / 'scenarios').mkdir()
    for case in suite['cases']:
        name = case['id'] + '.json'
        (folder / 'scenarios' / name).write_bytes(encoded(case['scenario']))
        cases.append(dict(id=case['id'], file=name))
    (folder / 'scenarios' / 'suite.json').write_bytes(encoded(dict(format='btp-author-suite-v1', cases=cases)))
    instances = [dict(contract=j['id'], entrance=j['site']['id'], objective=j['id'] + '-goal', fact=j['fact'],
                      **(dict(template=j['deploy']['template'], encounter=j['id'] + '-patrol') if 'deploy' in j else {}))
                 for j in recipe['jobs']]
    return _record(folder, record, PLAN, recipe_sha256=digest(recipe), suite='scenarios/suite.json',
                   map=recipe['map'], layout=recipe['layout'], instances=instances)


def failed_door(doc, report):
    """Only a failed walk to the current door may suggest a marker move."""
    if not isinstance(report, dict) or report.get('project_id') != doc.manifest['package_id']:
        raise AuthoringError('project.mismatch', 'Use a failed scenario from this project.')
    if report.get('revision') != revision(doc):
        raise AuthoringError('revision.conflict', 'Run the failed walk again on the current version.')
    diagnostics = report.get('diagnostics')
    problem = diagnostics[0] if isinstance(diagnostics, list) and len(diagnostics) == 1 else None
    result = report.get('result')
    nav = result.get('navigation') if isinstance(result, dict) else None
    repro = report.get('reproduction')
    step = repro.get('failed_step') if isinstance(repro, dict) else None
    if (report.get('status') != 'failed' or not isinstance(problem, dict) or not isinstance(nav, dict)
            or problem.get('code') != 'route.unreachable' or nav.get('code') != 'route.unreachable'
            or type(step) is not int or step < 1 or problem.get('field_path') != f'$.steps[{step-1}].entrance'):
        raise AuthoringError('district.route', 'Supply the individual report for an unreachable entrance walk.')
    identity = problem.get('object_id')
    check(identity, ID, '$.diagnostics[0].object_id')
    info = context(doc, 'entrances', identity, 0, 30)
    door = info['object']
    location = dict(map=door['map'], at=door['at'], coordinate_space='movement')
    if nav.get('destination') != location or problem.get('location') != location:
        raise AuthoringError('district.destination', 'The failed destination does not match this door.',
                             object_id=identity)
    return info


def move_request(doc, info, at):
    check(at, LOCAL, '$.at')
    identity, door = info['id'], info['object']
    if door['at'] == at:
        raise AuthoringError('district.destination', 'Choose a different door position.', object_id=identity)
    kind = 'npc' if 'person' in door else 'entrance'
    operation = dict(op='marker.move', map=door['map'], kind=kind, id=identity, at=at)
    return request(doc, 'Move unreachable door ' + identity, [info['scope']], [operation])


def repair(doc, report, at, folder, **kwargs):
    folder = output_path(folder, doc.root)
    info = failed_door(doc, report)
    batch = move_request(doc, info, at)
    record = review.prepare(doc, batch, folder, **kwargs)
    (folder / 'failure.json').write_bytes(encoded(report))
    (folder / 'context.json').write_bytes(encoded(info))
    return _record(folder, record, REPAIR, failure_sha256=digest(report), entrance=info['id'],
                   previous=info['object']['at'], at=at)


def _replay_step(doc, folder, kind, cancelled):
    # Recompile from data. Never execute an arbitrary replacement command
    # file, follow a report's absolute paths or import protected exceptions.
    plan = read_json(folder / 'plan.json')
    if not isinstance(plan, dict) or plan.get('format') != kind or plan.get('status') != 'ready':
        raise AuthoringError('district.plan', 'Select a complete conflict-free plan.')
    if plan.get('base_revision') != revision(doc):
        raise AuthoringError('revision.conflict', 'The retained world or order of proposals changed.')
    if _documents(doc.root) != plan.get('documents'):
        raise AuthoringError('district.changed', 'Retained documentation or attribution changed.')
    if kind == PLAN:
        value = read_json(folder / 'recipe.json')
        expected = plan['recipe_sha256']
        batch = compile_recipe(doc, value)
    else:
        value = read_json(folder / 'failure.json')
        expected = plan['failure_sha256']
        batch = move_request(doc, failed_door(doc, value), plan['at'])
    if digest(value) != expected or digest(batch) != plan['commands_sha256'] or batch != read_json(folder / 'commands.json'):
        raise AuthoringError('district.changed', 'Retained inputs or the recipe expansion changed. Prepare a fresh plan.')
    apply_batch(doc, batch, expected_result=plan['result_revision'], cancelled=cancelled)
    if revision(doc) != plan['result_revision']:
        raise AuthoringError('district.changed', 'Replayed project differs from the reviewed revision.')


def replay(folder, output, validator, repairs=(), cancelled=lambda: False):
    """Rehearse without access to the live project, even after moving the inputs."""
    folder = Path(folder)
    repairs = [Path(p) for p in repairs]
    output = output_path(output, folder, *repairs)
    if output.exists():
        raise AuthoringError('output.exists', 'Use a fresh destination for the replay.')
    if len(repairs) > 16:
        raise AuthoringError('query.bounds', 'Replay up to 16 door corrections in order.')
    doc = ProjectDocument(folder / 'before', validator, recover=False)
    _replay_step(doc, folder, PLAN, cancelled)
    for item in repairs:
        _replay_step(doc, item, REPAIR, cancelled)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.district-', dir=output.parent) as temp:
        stage = Path(temp) / 'replay'
        doc.stage_authoring(stage / 'source')
        clean = ProjectDocument(stage / 'source', validator, recover=False)
        result = build(clean, stage / 'game')
        if revision(clean) != revision(doc):
            raise AuthoringError('district.changed', 'Staged source differs from the proposal.')
        report = dict(api_version=1, status='built', revision=revision(clean), repairs=len(repairs),
                      output=str(output), fingerprint=result['fingerprint'], files=result['files'])
        (stage / 'build.json').write_bytes(encoded(report))
        doc.unchanged_on_disk()
        if cancelled():
            raise AuthoringError('job.cancelled', 'Rehearsal cancelled.')
        if output.exists():
            raise AuthoringError('output.exists', 'Destination appeared during replay.')
        stage.rename(output)
    return report
