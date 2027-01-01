"""Expand one district into ordinary v4 authoring operations and native player tests."""
import hashlib
from pathlib import Path

from authoring_contract import ID, POINT, AuthoringError, array, check, check_batch, enum, integer, obj
from authoring_service import revision
from editor_model import encoded
from world_editing import all_worlds

FORMAT = 'btp-district-recipe-v1'
EXAMPLE = Path('examples/authoring/district/switchyard.json')


def text(width):
    return dict(type='string', minLength=1, maxLength=width, pattern=r'^[ -~]+$')


# A template is a formation around the party, independent of the town or job.
LOCAL = array(integer(0, 127), 2, 2)
SITE = obj(dict(id=ID, name=text(24), at=LOCAL, icon=ID), ['id', 'name', 'at'])
ENEMY = obj(dict(kind=enum('mech', 'person'), definition=ID, offset=array(integer(-127, 127), 2, 2)),
            ['kind', 'definition', 'offset'])
TEMPLATE = obj(dict(id=ID, enemies=array(ENEMY, 1, 12)), ['id', 'enemies'])
DEPLOY = obj(dict(template=ID, party_at=LOCAL), ['template', 'party_at'])
JOB = obj(dict(id=ID, name=text(48), brief=text(200), success=text(384), pay=integer(1, 999999),
               site=SITE, fact=ID, requires=ID, deploy=DEPLOY),
          ['id', 'name', 'brief', 'success', 'pay', 'site', 'fact'])
SCHEMA = obj(dict(format={'const': FORMAT}, id=ID, name=text(63), world=ID, map=ID, at=POINT,
                  layout=ID, tiles=dict(type='object', additionalProperties=ID), office=SITE,
                  suite=dict(type='string', pattern=r'^[a-zA-Z0-9_-]{1,48}$'),
                  facts=array(obj(dict(id=ID, name=text(63)), ['id', 'name']), 1, 8),
                  templates=array(TEMPLATE, 0, 8), jobs=array(JOB, 1, 8)),
             ['format', 'id', 'name', 'world', 'map', 'at', 'layout', 'office', 'suite',
              'facts', 'templates', 'jobs'])


def describe():
    return dict(id='district', format=FORMAT, schema=SCHEMA, example=EXAMPLE.as_posix(),
                guide='docs/DISTRICT_RECIPES.md', requires='authored v4 campaign with a planet and a layout')


def request(doc, label, scope, operations, **extra):
    batch = dict(api_version=1, project_id=doc.manifest['package_id'], expected_revision=revision(doc),
                 label=label, scope=scope, operations=operations, **extra)
    batch['request_id'] = 'district-' + hashlib.sha256(encoded(batch)).hexdigest()[:24]
    check_batch(batch)
    return batch


def _validate(doc, recipe):
    check(recipe, SCHEMA)
    a = doc.adventure or {}
    if a.get('chi_native') or a.get('schema_version',1) < 4:
        raise AuthoringError('district.version', 'Choose an authored v4 or later campaign.')
    source = next((m for m in a['maps'] if m['id'] == recipe['layout']), None)
    if not source or source['entrances']:
        raise AuthoringError('district.layout', 'Use a layout without doors. Define the local doors in the recipe.',
                             '$.layout', recipe['layout'])
    if not any(w['id'] == recipe['world'] for w in all_worlds(a)):
        raise AuthoringError('object.missing', 'Choose a planet in this project.', '$.world', recipe['world'])
    check(recipe['id'] + '-refused', ID, '$.id')
    for key in recipe.get('tiles', {}):
        check(key, ID, '$.tiles')
    used = set()
    for item in [recipe, recipe['office'], *recipe['facts'], *recipe['templates'], *recipe['jobs'],
                 *(job['site'] for job in recipe['jobs']), dict(id=recipe['map'])]:
        if item['id'] in used:
            raise AuthoringError('district.duplicate', 'Use distinct district IDs.', object_id=item['id'])
        used.add(item['id'])
    facts = {f['id'] for f in recipe['facts']}
    templates = {t['id']: t['enemies'] for t in recipe['templates']}
    earned = set()
    for i, job in enumerate(recipe['jobs']):
        path = f'$.jobs[{i}]'
        # Suffixes are fixed so even a reordered contract keeps its public IDs.
        check(job['id'] + '-settled', ID, path + '.id')
        if job['fact'] not in facts - earned:
            raise AuthoringError('district.fact', 'Award a distinct declared fact.', path + '.fact', job['fact'])
        if 'requires' in job and job['requires'] not in earned:
            raise AuthoringError('district.order', 'Require a fact from an earlier job.', path + '.requires', job['requires'])
        earned.add(job['fact'])
        if 'deploy' in job and job['deploy']['template'] not in templates:
            raise AuthoringError('district.template', 'Unknown formation.', path + '.deploy.template', job['deploy']['template'])
    if facts != earned:
        raise AuthoringError('district.fact', 'Each declared fact needs a job that earns it.', '$.facts')
    return source, templates


def _encounter(job, scene, templates, index):
    deployment = job['deploy']
    origin = deployment['party_at']
    enemies = []
    for enemy in templates[deployment['template']]:
        at = [x + dx for x, dx in zip(origin, enemy['offset'])]
        check(at, LOCAL, f'$.jobs[{index}].deploy.party_at')
        enemies.append(dict(kind=enemy['kind'], definition=enemy['definition'], at=at))
    return dict(id=job['id'] + '-patrol', map=scene, party_at=origin, enemies=enemies, completion='eliminate')


def _story(recipe, templates, operations):
    def put(collection, **record):
        operations.append(dict(op='object.put', collection=collection, value=record))

    def event(key, op, **fields):
        put('events', id=key, op=op, **fields)

    def door(site, target):
        operations.append(dict(op='entrance.put', map=recipe['map'], value=dict(site, event=target)))

    def say(key, text):
        event(key, 'say', text=text, next=end)

    def branch(key, yes, no, *tests):
        conditions = [dict(kind=kind, id=identity, compare='eq', value=value) for kind, identity, value in tests]
        event(key, 'check', match='all', conditions=conditions, then=yes, **{'else': no})

    def choice(key, text, label, target):
        event(key, 'choice', text=text, options=[dict(label=label, next=target), dict(label='Leave', next=end)],
              cancel=end)

    for fact in recipe['facts']:
        put('variables', **fact, type='boolean', initial=0)
    end, closed, locked, refused = (recipe['id'] + '-' + s for s in ('end', 'closed', 'locked', 'refused'))
    event(end, 'end')
    say(closed, 'All contracts here have been paid. Safe travels.')
    say(locked, 'No outstanding orders here. Check with ' + recipe['office']['name'] + '.')
    say(refused, 'Dispatch cannot clear that request yet. Check your orders.')
    jobs = recipe['jobs']
    door(recipe['office'], jobs[0]['id'] + '-desk')
    for i, job in enumerate(jobs):
        key = job['id']
        goal = key + '-goal'
        site = job['site']
        door(site, key + '-site')
        put('objectives', id=goal, title=job['name'], text=job['brief'], initial='inactive')
        put('contracts', id=key, name=job['name'], objective=goal, fee=0, deduction=0, pay=job['pay'])

        # The shared dispatcher skips paid jobs. A second visit while active
        # must go through native settlement, which checks objective completion.
        following = jobs[i + 1]['id'] + '-desk' if i + 1 < len(jobs) else closed
        branch(key + '-desk', following, key + '-status', ('contract', key, 'paid'))
        offer = key + '-offer'
        if 'requires' in job:
            branch(key + '-gate', offer, locked, ('variable', job['requires'], 1))
            offer = key + '-gate'
        branch(key + '-status', key + '-report', offer, ('contract', key, 'active'))
        choice(key + '-offer', f"{job['brief']} Pay {job['pay']:,} C-bills.", 'Accept job', key + '-accept')
        choice(key + '-report', job['brief'], 'Report back', key + '-settle')
        for action, success in [('accept', 'orders'), ('settle', 'settled')]:
            event(key + '-' + action, 'contract', action=action, contract=key, next=key + '-' + success,
                  unchanged=refused, failure=refused)
        say(key + '-orders', 'Orders received. Proceed to ' + site['name'] + '.')
        say(key + '-settled', f"{job['name']} complete. Dispatch paid {job['pay']:,} C-bills.")

        # Off-duty and already completed doors cannot farm another fight or reward.
        task = key + '-fact'
        if 'deploy' in job:
            encounter = _encounter(job, recipe['map'], templates, i)
            put('encounters', **encounter)
            event(key + '-battle', 'battle', encounter=encounter['id'], win=task, loss=key + '-retry',
                  flee=key + '-retry', failure=refused)
            say(key + '-retry', 'The patrol still holds the site. Your orders stand.')
            choice(key + '-engage', job['brief'], 'Engage patrol', key + '-battle')
            task = key + '-engage'
        branch(key + '-site', task, locked, ('contract', key, 'active'), ('objective', goal, 'active'))
        event(key + '-fact', 'variable', variable=job['fact'], action='set', value=1, once=0,
              next=key + '-done', failure=refused)
        event(key + '-done', 'objective', objective=goal, state='complete', next=key + '-success', failure=refused)
        say(key + '-success', job['success'] + ' Return to ' + recipe['office']['name'] + '.')


def scenarios(recipe):
    """Use walks and ordinary choices so doors, combat and payouts are exercised together."""
    def visit(site, label=None):
        steps = [dict(op='walk', entrance=site['id']), dict(op='enter')]
        if label:
            steps.append(dict(op='choose', label=label))
        return steps

    def observe(**fields):
        return dict(op='assert', **fields)

    def case(name, steps):
        return dict(id=name, scenario=dict(format='btp-author-scenario-v1', max_ticks=60000, steps=steps))

    office, jobs = recipe['office'], recipe['jobs']
    pages = dict(op='pages')
    chain, gates = [pages], [pages]
    first, last = jobs[0], jobs[-1]
    gates.extend([*visit(last['site']), observe(event=recipe['id'] + '-locked', variable=last['fact'], value=0),
                  pages, *visit(office, 'Accept job'), pages, *visit(office, 'Report back'),
                  observe(contract=first['id'], contract_status='active', event=recipe['id'] + '-refused'),
                  observe(objective=first['id'] + '-goal', status='active'), pages])
    if 'deploy' in first:
        gates.extend([*visit(first['site'], 'Engage patrol'), dict(op='battle', control='retreat'),
                      observe(battle_outcome='retreat', variable=first['fact'], value=0),
                      observe(contract=first['id'], contract_status='active'), pages])
    total = 0
    for i, job in enumerate(jobs):
        key = job['id']
        total += job['pay']
        chain.extend([*visit(office, 'Accept job'), observe(contract=key, contract_status='active'),
                      observe(objective=key + '-goal', status='active'), pages])
        if 'deploy' in job:
            chain.extend([*visit(job['site'], 'Engage patrol'), dict(op='battle', control='computer'),
                          observe(battle_outcome='win')])
        else:
            chain.extend(visit(job['site']))
        chain.extend([observe(variable=job['fact'], value=1), observe(objective=key + '-goal', status='complete'),
                      pages, *visit(office, 'Report back'), observe(contract=key, contract_status='paid',
                      earnings=total), pages, dict(op='checkpoint', name=f'paid-{i + 1}')])
    chain.extend([*visit(office), observe(event=recipe['id'] + '-closed', earnings=total), pages])
    return dict(id=recipe['suite'], name=recipe['name'] + ' contract routes',
                cases=[case('contracts', chain), case('gates', gates)])


def compile_recipe(doc, recipe):
    from suite_authoring import validate_suite
    source, templates = _validate(doc, recipe)
    scene = recipe['map']
    ops = [dict(op='city.variant', source=source['id'], tiles=recipe.get('tiles', {}),
                map=scene, at=recipe['at'], world=recipe['world'], name=recipe['name']),
           dict(op='object.put', collection='regions', value=dict(id=recipe['id'], map=scene,
                name=recipe['name'], kind='district', repeat='always',
                rect=[0, 0, len(source['rows'][0]), len(source['rows'])]))]
    _story(recipe, templates, ops)
    suite = scenarios(recipe)
    validate_suite(suite, runnable=True)
    ops.append(dict(op='suite.put', value=suite))
    # Reviewers can keep just the layout, or the game without its test suite.
    groups = [dict(id='layout', label='Place linked map and district', operations=[0, 1]),
              dict(id='story', label='Dispatch, contracts and encounters', operations=list(range(2, len(ops)-1)),
                   requires=['layout']),
              dict(id='tests', label='Playable test routes', operations=[len(ops)-1], requires=['story'])]
    world = 'adventure.world' if 'world' in doc.adventure else 'adventure.worlds/' + recipe['world']
    scope = [world, 'adventure.maps/' + scene, 'editor.town_layouts', 'editor.test_suites/' + suite['id']]
    scope += sorted({'adventure.' + op['collection'] for op in ops if op['op'] == 'object.put'})
    return request(doc, 'Build ' + recipe['name'], scope, ops, groups=groups,
                   brief='Place a variant of ' + source['id'] + ' and link dispatch to ' +
                   ', '.join(job['id'] for job in recipe['jobs']) + '.')
