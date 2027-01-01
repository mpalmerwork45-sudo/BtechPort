"""Exercise the district authoring workflow on an isolated, reproducible campaign."""
import argparse
import copy
import json
from pathlib import Path

import authoring_review as review
from authoring_contract import read_json
from authoring_inspect import query
from authoring_protection import edit_rule, rules, world_region
from authoring_scenarios import pin_checkpoint, run
from authoring_service import revision
from campaign_limits import upgrade_adventure
from campaign_source import build, convert
from district_frontage import propose
from district_recipe import EXAMPLE
from district_review import prepare, replay
from editor_model import ProjectDocument, encoded
from large_world_demo import ROOT, VALIDATOR, RUNNER, template, tile_id
from world_editing import assign_city, create_world

# Inside a walled yard. Legal ground for a marker, inaccessible on foot.
BAD_DOOR = [24, 10]


def base_world(output, chi=False, validator=VALIDATOR):
    doc = template(Path(output) / 'draft', validator, chi, package_id='rail-spur', title='The Night Shift')
    a = copy.deepcopy(doc.adventure)
    upgrade_adventure(a, validator, 4)
    grass, road, wall, pond = (tile_id(key, chi) for key in ('grass', 'road', 'wall', 'water'))
    rows = [[grass] * 24 for _ in range(24)]
    rows[13] = [road] * 24
    for y in range(2, 9):
        for x in range(8, 17):
            if not (10 <= x <= 14 and 4 <= y <= 6):
                rows[y][x] = wall
    # Three street frontages with an open east-west approach. CHI runs
    # resolve the tile numbers from the player's local LAND sheet.
    if chi:
        for index in (179, 180, 181, 182, 183, 184, 121, 237, 238, 240, 239, 244):
            a['tiles'].append(dict(id=f'spur:roof-{index}', graphic=index, terrain='wall',
                                   sheet='chi:land', mini_color=3))
    for x in (2, 10, 18):
        apex, tr, side, br, base, bl = (121, 237, 238, 240, 239, 244) if x == 10 else (182, 179, 180, 181, 183, 184)
        for y, line in enumerate(([apex]*3 + [tr], [apex]*3 + [side], [bl, base, base, br]), 9):
            rows[y][x:x+4] = [f'spur:roof-{v}' if chi else wall for v in line]
    # The layout is a separate map so a later refresh cannot spread a
    # hand-painted landmark or a story door to every settlement.
    home = [[grass]*24 for _ in range(24)]
    home[13] = [road]*24
    landmark = dict(at=[11, 8], rows=[[grass, pond, pond], [pond, pond, grass], [pond, grass, grass]])
    a['maps'] = [dict(id='spur:home', name='Mill Pond', origin=[32, 16], rows=home,
                      overlays=[landmark], entrances=[]),
                 dict(id='spur:depot', name='Depot layout', origin=[0, 0], rows=rows, overlays=[], entrances=[])]
    world = create_world(a, 'spur', 16, 8, 'Marsh')
    assign_city(a, 'spur:home', at=[32, 16], world_id=world)
    a['start'].update(map='spur:home', at=[36, 26], event='spur:intro', party=a['start']['party'][:1], credits=500)
    a['people'][1].update(id='spur:raider', name='Picket', weapon=0, armor=0, skills=[0]*7)
    a['events'] = [dict(id='spur:intro', op='say', next='spur:end',
                        text='Mill Pond, night shift. Follow the road east to Switchyard. Report to the first office.'),
                   dict(id='spur:end', op='end')]
    manifest = dict(doc.manifest, gameplay=dict(format='btp-gameplay-v1', combat_default='enhanced',
                                               movement_steps=1, combat_speed=1, outtakes=0))
    manifest.pop('scripts', None)
    doc.replace_all(doc.content, a, doc.art, manifest, {})
    edit_rule(doc, dict(id='mill-pond', label='Hand-painted Mill Pond', kind='world_region',
                        world=world, rect=[42, 23, 5, 6]))
    (doc.root / 'README.md').write_text(
        '# The Night Shift\n\nFollow the road east to Switchyard. Take both jobs at Rail dispatch.\n'
        'Clear each picket, then report back for payment. The starting balance is 500 C-bills.\n')
    doc.save()
    # Reopen against the new manifest so removed template scripts are not
    # copied from the old editor snapshot into the district source.
    return convert(ProjectDocument(doc.root, validator), Path(output) / 'source')


def _require(result, status='passed'):
    if result['status'] != status:
        raise RuntimeError(f"Expected {status}, received {result['status']}. " +
                           str(result.get('diagnostics', result.get('report'))))
    return result


def _play(doc, scenario, output, settings, windows, runner):
    from world_route_demo import windows_check
    result = _require(run(doc, scenario, output, runner, settings))
    final = result['result']
    summary = dict(steps=final['steps'], ticks=final['ticks'], credits=final['state']['credits'], resumed=[])
    for i, action in enumerate(scenario['steps'], 1):
        if action['op'] != 'checkpoint':
            continue
        name = action['name']
        folder = output / ('resume-' + name)
        suffix = dict(format=scenario['format'], steps=scenario['steps'][i:],
                      checkpoint=pin_checkpoint(output / f'checkpoint-{name}.btp'))
        resumed = _require(run(doc, suffix, folder, runner, settings))['result']
        if (folder / resumed['save']).read_bytes() != (output / final['save']).read_bytes():
            raise RuntimeError('Save mismatch after resuming ' + name)
        summary['resumed'].append(name)
    if windows:
        summary['windows'] = windows_check(doc, scenario, output / 'windows', result, settings)
    return summary


def verify(output, chi=False, settings=None, windows=False, runner=RUNNER):
    settings = settings or {}
    doc = base_world(output, chi)
    before = revision(doc)
    landmark = world_region(doc, rules(doc)[0])
    original = read_json(ROOT / EXAMPLE)
    # The checked-in example is playable. Only this disposable test world
    # receives the bad doorway, simulating a defect in an earlier proposal.
    broken = copy.deepcopy(original)
    broken['jobs'][0]['site']['at'] = BAD_DOOR
    plan, fix = output / 'district', output / 'repair'
    proposal = _require(prepare(doc, broken, plan, settings=settings), 'ready')
    if before != revision(doc) or not review.read(plan)['artifacts']:
        raise RuntimeError('Missing preview or the live document changed during review.')
    _require(review.apply(doc, plan, save=True), 'applied')
    scenario = read_json(plan / 'scenarios/contracts.json')
    problem = _require(run(doc, scenario, output / 'blocked', runner, settings), 'failed')
    report = read_json(Path(problem['report']))
    diagnostic = report['diagnostics'][0]
    if diagnostic.get('code') != 'route.unreachable' or not diagnostic.get('object_id'):
        raise RuntimeError(f"Expected a blocked entrance walk. See {problem['report']} and stderr.txt. {diagnostic}")
    identity = diagnostic['object_id']
    # Resolve the failed door from the native diagnostic. Do not give the
    # search the correct coordinate from the working example.
    info = query(doc, 'context', 'entrances', identity)
    area = query(doc, 'region', identity=original['id'])
    if not any(item['id'] == identity for item in area['features']['items']):
        raise RuntimeError('Failed door missing from district query.')
    (output / 'region.json').write_bytes(encoded(area))
    (output / 'fact.json').write_bytes(encoded(query(doc, 'context', 'variables', original['facts'][0]['id'])))
    correction = _require(propose(doc, problem['report'], fix, runner, settings), 'ready')
    record = review.read(fix)
    if correction['operations'] != 1 or record['request']['scope'] != [info['scope']]:
        raise RuntimeError('Correction exceeded the door owner.')
    checks = _require(review.check_candidate(fix, VALIDATOR, settings=settings, runner=runner,
                                             suite=plan / 'scenarios/suite.json'))
    _require(review.apply(doc, fix, save=True), 'applied')
    doc = ProjectDocument(doc.root, VALIDATOR)
    if world_region(doc, rules(doc)[0]) != landmark:
        raise RuntimeError('Protected landmark changed.')
    game = build(doc, output / 'game')
    rebuilt = replay(plan, output / 'replay', VALIDATOR, [fix])
    if revision(doc) != rebuilt['revision'] or game['fingerprint'] != rebuilt['fingerprint']:
        raise RuntimeError('Replayed revision or game fingerprint differs.')

    def files(path):
        return {p.relative_to(path): p.read_bytes() for p in path.rglob('*') if p.is_file()}
    if files(output / 'game') != files(output / 'replay/game'):
        raise RuntimeError('Replayed package bytes differ.')
    # Review a corrected recipe from scratch too. A new project need not
    # apply the broken intermediate plan in order to get the working game.
    clean = ProjectDocument(plan / 'before', VALIDATOR)
    ready = _require(prepare(clean, original, output / 'corrected', settings=settings), 'ready')
    if ready['result_revision'] != revision(doc):
        raise RuntimeError('Corrected recipe disagrees with scoped repair.')
    built = ProjectDocument(output / 'game', VALIDATOR)
    routes = {name: _play(built, read_json(plan / f'scenarios/{name}.json'), output / name, settings, windows, runner)
              for name in ('contracts', 'gates')}
    result = dict(status='passed', base_revision=before, result_revision=revision(doc), fingerprint=game['fingerprint'],
                  operations=proposal['operations'], failure=diagnostic, repair=record['request']['operations'][0],
                  attempts=correction['search']['attempts'],
                  protected=rules(doc)[0]['id'], identical_files=sorted(map(str, files(output / 'game'))),
                  review_checks=checks['case_results'], routes=routes)
    (output / 'report.json').write_bytes(encoded(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--data', type=Path, default=ROOT / 'Original DOS')
    parser.add_argument('--independent', action='store_true', help='Use only the portable test assets.')
    parser.add_argument('--base-only', action='store_true', help='Prepare just the starting source world.')
    parser.add_argument('--windows', action='store_true', help='Compare both route results and saves under Wine.')
    parser.add_argument('--sanitize', action='store_true', help='Use the instrumented Linux author player.')
    args = parser.parse_args()
    runner = ROOT / 'build/sanitize/btp-author-playtest' if args.sanitize else RUNNER
    from app_runtime import prepare_original
    from chi_fidelity import create_folder
    output = create_folder(args.output, args.data)
    chi = not args.independent
    settings = {}
    if chi:
        settings = dict(data=str(args.data.resolve()), **{k + '-data': str(output / (k + '-data.bin'))
                        for k in ('dialogue', 'combat', 'world')})
        prepare_original(settings)
    if args.base_only:
        doc = base_world(output, chi)
        print(json.dumps(dict(source=str(doc.root), revision=revision(doc))))
    else:
        print(json.dumps(verify(output, chi, settings, args.windows, runner), indent=2))


if __name__ == '__main__':
    main()
