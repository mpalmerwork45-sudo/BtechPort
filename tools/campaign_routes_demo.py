"""Build a private Copper Line inspection project and verify its campaign routes."""

import argparse
import copy
import json
from pathlib import Path

from campaign_routes import FORMAT, run_routes
from campaign_source import build
from chi_import import output_path
import convoy_demo as copper
from editor_model import ProjectDocument, encoded
from event_editing import editor_commit, editor_data


FORK = 'copper:rescue-board'
NIGHT = 'copper:night-order'
AT = [35, 24]  # Tile at the stranded crew's departure road.
DEADLINE = 150


def action(op, **fields):
    return dict(op=op, **fields)


def prepare(output):
    output = output_path(output)
    output.mkdir(parents=True, mode=0o700, exist_ok=False)
    copper.make_game(output / 'copper')
    doc = ProjectDocument(output / 'copper/source', copper.VALIDATOR)
    adventure = copy.deepcopy(doc.adventure)
    adventure['terrain_changes'].append(dict(id='copper:washed-road', name='Flooded approach',
                                              map=copper.YARD, rect=[*AT, 1, 1], tile='beacon:wall'))
    adventure.setdefault('world_events', []).append(dict(id='copper:flood-watch', minute=DEADLINE, event=NIGHT))
    adventure['flags'].append('copper:crew-safe')
    adventure['objectives'].extend([
        dict(id='copper:lift-crew', title='Bring the crew home', text='Reach the stranded signal crew.', initial='active'),
        dict(id='copper:ferry-crew', title='Bring the crew home', text='Arrange a ferry if the road floods.', initial='inactive'),
    ])
    siding = adventure['maps'][0]
    siding['entrances'].append(dict(id='copper:rescue-post', name='Rescue post', at=[57, 46], event=FORK))
    siding['entrances'].append(dict(id='copper:close-post', name='Close the report', at=[23, 44], event='copper:closing'))
    radio = next(event for event in adventure['events'] if event['id'] == 'copper:radio')
    radio['options'].append(dict(label='Wait out the rain', next='copper:rain-delay'))
    # A contained loss fixture uses the battle AI and a real named carrier.
    # Its attacker stays well away from the player's original convoy battle.
    content = copy.deepcopy(doc.content)
    weapon = copy.deepcopy(next(w for w in content['weapons'] if w['id'] == 'copper:cut-beam'))
    weapon.update(id='copper:heavy-cutter', name='Heavy cutter beam', label='Heavy Cut', damage=20)
    content['weapons'].append(weapon)
    raider = copy.deepcopy(next(m for m in content['mechs'] if m['id'] == 'copper:prowler'))
    raider.update(id='copper:road-raider', name='Flood road raider', label='Raider')
    raider['loadout'][0]['weapon'] = weapon['id']
    content['mechs'].append(raider)
    adventure['tactical_units'].append(dict(id='copper:signal-carrier', name='Signal carrier', initial='ready'))
    adventure['objectives'].append(dict(id='copper:protect-carrier', title='Protect the signal carrier',
                                         text='Keep the carrier from the raiders.', initial='active'))
    adventure['encounters'].append(dict(id='copper:road-ambush', map=copper.YARD, party_at=[6, 8], completion='scripted',
        enemies=[dict(kind='mech', definition=raider['id'], at=[60, 16])]))
    adventure['combat_groups'].append(dict(id='copper:signal-escort', name='Signal carrier', encounter='copper:road-ambush',
        affiliation='neutral', reserve=0, units=[dict(kind='mech', definition='copper:carrier', at=[64, 16], unit='copper:signal-carrier')]))
    adventure['combat_hooks'].append(dict(id='copper:carrier-down', encounter='copper:road-ambush', when='destroyed',
        group='copper:signal-escort', repeat='once', event='copper:carrier-lost'))
    siding['entrances'].append(dict(id='copper:signal-approach', name='Signal approach', at=[32, 47], event='copper:approach'))
    adventure['events'].extend([
        dict(id=FORK, op='choice', text='The signal crew is stranded. The tow road is open until the water rises.',
             options=[dict(label='Send the tow crew', next='copper:check-road'),
                      dict(label='Wait for the ferry', next='copper:call-ferry')], cancel=copper.END),
        dict(id='copper:check-road', op='check', match='all',
             conditions=[dict(kind='changed', id='copper:washed-road', compare='eq', value=0)],
             then='copper:tow-crew', **{'else': 'copper:flooded'}),
        dict(id='copper:tow-crew', op='objective', objective='copper:lift-crew', state='complete',
             next='copper:crew-safe', failure='copper:flooded'),
        dict(id='copper:crew-safe', op='flag', flag='copper:crew-safe', value=1, next='copper:safe'),
        dict(id='copper:safe', op='say', text='The crew is home. The tow road kept its promise.', next=copper.END),
        dict(id='copper:flooded', op='say', text='The tow road is flooded. The ferry can still reach them.', next=copper.END),
        dict(id='copper:rain-delay', op='wait', minutes=150, next=copper.END, failure=copper.END),
        dict(id='copper:call-ferry', op='wait', minutes=120, next='copper:check-ferry', failure='copper:flooded'),
        dict(id='copper:check-ferry', op='check', match='all',
             conditions=[dict(kind='minutes', compare='ge', value=DEADLINE)],
             then='copper:ferry-saves', **{'else': 'copper:flooded'}),
        dict(id='copper:ferry-saves', op='objective', objective='copper:ferry-crew', state='complete',
             next='copper:ferry-report', failure='copper:flooded'),
        dict(id='copper:ferry-report', op='say', text='The night ferry has the signal crew. They will sleep at the quay.',
             next='copper:crew-safe'),
        dict(id=NIGHT, op='terrain', change='copper:washed-road', value=1, next='copper:rising-water', failure=copper.END),
        dict(id='copper:rising-water', op='say', text='Flood watch: water has covered the approach road.', next=copper.END),
        dict(id='copper:closing', op='choice', text='You can file a final report or keep working on the crossing.',
             options=[dict(label='File the final report', next='copper:ending'),
                      dict(label='Keep working', next=copper.END)], cancel=copper.END),
        dict(id='copper:ending', op='finish', text='The last signal reaches the crossing. The watch is over.'),
        dict(id='copper:approach', op='choice', text='The signal carrier needs a guard on the east road.',
             options=[dict(label='Guard the signal carrier', next='copper:ambush')], cancel=copper.END),
        dict(id='copper:ambush', op='battle', encounter='copper:road-ambush', win=copper.END,
             loss='copper:failure-report', flee=copper.END, failure=copper.END),
        dict(id='copper:carrier-lost', op='objective', objective='copper:protect-carrier',
             state='failed', next='copper:lost-road', failure=copper.END),
        dict(id='copper:lost-road', op='battle_end', result='loss', next=copper.END, failure=copper.END),
        dict(id='copper:failure-report', op='say', text='The signal carrier is gone. The crew will need another way home.', next=copper.END),
    ])
    # Use the same visible label for two different events. Authors must still
    # be able to select and edit the right event by its stable ID.
    doc.replace_both(content, adventure)
    data = editor_data(doc)
    descriptions = data['event_descriptions']
    for key in ('safe', 'ferry-report'):
        descriptions['copper:' + key] = 'Signal crew report'
    editor_commit(doc, data)
    doc.save()
    return doc


def plan():
    crossing = copper.crossing()
    rescue = copper.rescue()
    prefix_len = len(copper.prefix())
    def parts(steps):
        return [step for step in steps if step['op'] != 'checkpoint']

    retreat = next(i for i, step in enumerate(rescue) if step.get('name') == 'withdrew')
    start = next(i for i, step in enumerate(crossing) if step.get('name') == 'next-wave')
    paid = next(i for i, step in enumerate(crossing) if step.get('name') == 'before-payment')
    field = next(i for i, step in enumerate(crossing) if step.get('entrance') == 'copper:field')
    rescue_post = copper.visit('rescue-post')
    return dict(format=FORMAT, checkpoints=[
        dict(id='repair', steps=parts(crossing[:prefix_len])),
        dict(id='second-wave', after='repair', steps=parts(crossing[prefix_len:start])),
        dict(id='withdrew', after='repair', steps=parts(rescue[prefix_len:retreat])),
        dict(id='rescue-choice', after='withdrew', steps=rescue_post),
        dict(id='late-arrival', after='withdrew', steps=[
            *copper.visit('field', 'Wait out the rain'), copper.PAGES,
            copper.observe(fired='copper:flood-watch', value=1), *rescue_post,
        ]),
        dict(id='guard-carrier', steps=[*crossing[:field], *copper.visit('signal-approach')]),
        dict(id='report-choice', after='second-wave',
             steps=[*parts(crossing[start+1:paid]), *copper.visit('close-post')]),
    ], cases=[
        dict(id='last-wave', name='Exhaust the reserves and settle', checkpoint='second-wave', event='copper:wave-check',
             steps=parts(crossing[start+1:])),
        dict(id='tow-recovery', name='Withdraw and recover the manifest with Ivo', checkpoint='withdrew', event='copper:check-rescue',
             steps=parts(rescue[retreat+1:])),
        dict(id='tow-crew', name='Rescue before the flood', checkpoint='rescue-choice', event=FORK, steps=[
            action('choose', label='Send the tow crew'), copper.observe(event='copper:safe'),
            copper.observe(objective='copper:lift-crew', status='complete'),
            copper.observe(fired='copper:flood-watch', value=0), copper.PAGES,
            copper.observe(tile=dict(map=copper.YARD, at=AT, id='beacon:road')),
            copper.observe(phase='exploration'),
        ]),
        dict(id='ferry-crew', name='Rescue after the flood', checkpoint='rescue-choice', event=FORK, steps=[
            action('choose', label='Wait for the ferry'), copper.observe(event='copper:ferry-report'),
            copper.observe(objective='copper:ferry-crew', status='complete'), copper.PAGES,
            copper.observe(fired='copper:flood-watch', value=1),
            copper.observe(tile=dict(map=copper.YARD, at=AT, id='beacon:wall')),
            copper.observe(flag='copper:crew-safe', value=1),
        ]),
        dict(id='late-tow', name='Reach the rescue post after the flood', checkpoint='late-arrival', event=FORK, steps=[
            action('choose', label='Send the tow crew'), copper.observe(event='copper:flooded'),
            copper.observe(objective='copper:lift-crew', status='active'),
            copper.observe(tile=dict(map=copper.YARD, at=AT, id='beacon:wall')), copper.PAGES,
        ]),
        dict(id='carrier-loss', name='Lose the signal carrier in combat', checkpoint='guard-carrier', event='copper:approach', steps=[
            action('choose', label='Guard the signal carrier'), action('battle', control='hold'),
            copper.observe(battle_outcome='loss', objective='copper:protect-carrier', status='failed'),
            copper.state('copper:signal-carrier', 'destroyed'), copper.PAGES,
            copper.observe(phase='exploration', alive_party=1),
        ]),
        dict(id='ending', name='File the final report', checkpoint='report-choice', event='copper:closing', steps=[
            action('choose', label='File the final report'), copper.observe(event='copper:ending', phase='text'),
            copper.PAGES, copper.observe(phase='complete', quit=0), copper.ACCEPT, copper.observe(quit=1),
        ]),
        dict(id='continue', name='Keep playing after the report', checkpoint='report-choice', event='copper:closing', steps=[
            action('choose', label='Keep working'), copper.observe(phase='exploration', quit=0),
            *copper.visit('office', 'Hand in manifest'), copper.observe(event='copper:settled'), copper.PAGES,
        ]),
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--windows', action='store_true', help='Repeat retained routes with the Windows player under Wine.')
    args = parser.parse_args()
    output = args.output.resolve()
    doc = prepare(output)
    routes = plan()
    (output / 'routes.json').write_bytes(encoded(routes))
    build(doc, output / 'game')
    report = run_routes(doc, routes, output / 'verification', copper.RUNNER, compare=True)
    if args.windows and report['status'] == 'passed':
        from authoring_contract import read_json
        from world_route_demo import windows_check

        windows = output / 'windows'
        windows.mkdir()
        runs = {f"{case['id']}-{mode}": case[mode]['report']
                for case in report['cases'] for mode in ('continuation', 'uninterrupted')}
        for key, path in runs.items():
            folder = Path(path).parent
            staged = ProjectDocument(folder / 'game', copper.VALIDATOR, recover=False)
            windows_check(staged, read_json(folder / 'scenario.json'), windows / key,
                          dict(report=path), state_hashes=True)
        (windows / 'report.json').write_bytes(encoded(dict(status='passed', runs=list(runs))))
    print(json.dumps(report, indent=2))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
