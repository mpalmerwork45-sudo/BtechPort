"""Generate a two-planet navigation and capacity fixture from owned sample art."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from authoring_scenarios import run
from campaign_limits import upgrade_adventure
from campaign_source import build, convert
from editor_model import ProjectDocument, create_project, encoded
from town_layouts import change_layout
from world_editing import add_jigsaw, assign_city, create_world, get_world, upgrade

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT/'build/btp-project'
RUNNER = ROOT/'build/btp-author-playtest'
ORIGIN = [956, 964]  # Straddles the last vertical sector boundary at x=960.
CHI_TILES = {'grass':'grass','road':'road','wall':'roof','water':'water'}


def tile_id(name,chi):
    return 'frontier:'+CHI_TILES[name] if chi else 'beacon:'+name


def template(output, validator=VALIDATOR, chi=False, *, package_id='world-lab', title='World Lab'):
    base='adventure-demo' if chi else 'beacon-demo'
    doc=create_project(ROOT/'examples'/base,output,package_id,title,validator)
    adventure=copy.deepcopy(doc.adventure)
    upgrade(adventure)
    if chi:
        # Use a through road and a roof centre.
        # The older template used a building shadow and an outside corner.
        for tile in adventure['tiles']:
            if tile['id']=='frontier:road':tile.update(graphic=70,mini_color=8)
            if tile['id']=='frontier:roof':tile['graphic']=182
        adventure['tiles'].append(dict(id='lab:meadow',graphic=65,terrain='clear',sheet='chi:land',mini_color=10))
    grass,road,wall=(tile_id(name,chi) for name in ('grass','road','wall'))
    town=dict(id='lab:yard',name='Aster Yard',origin=[20,20],rows=[[grass]*24 for _ in range(24)],
              overlays=[dict(at=[9,6],rows=[[wall]*6 for _ in range(3)])],
              entrances=[dict(id='lab:shuttle',name='Shuttle to Boreal',at=[34,28],event='lab:outbound'),
                         dict(id='lab:workshop',name='Workshop',at=[18,36],event='lab:inside')])
    if chi:town['rows'][14]=[road]*24
    interior=dict(id='lab:interior',name='Workshop',origin=[20,20],rows=[[road]*24 for _ in range(24)],
                  overlays=[],entrances=[dict(id='lab:exit',name='Exit workshop',at=[32,36],event='lab:outside')])
    adventure['maps']=[town,interior]
    adventure['events']=[dict(id='lab:end',op='end'),dict(id='lab:outbound',op='end')]
    adventure['events'] += [
        dict(id='lab:'+event,op='transfer',map=target,at=at,next='lab:end',failure='lab:end')
        for event,target,at in [('inside','lab:interior',[12,12]),('outside','lab:yard',[12,28])]
    ]
    for name in ('shops','encounters','objectives','flags'):
        adventure[name]=[]
    pilot=adventure['people'][0]
    other=copy.deepcopy(pilot)
    other.update(id='lab:scout',identity='chi:rex' if chi else 'actor:1',name='Scout')
    adventure['people']=[pilot,other]
    adventure['start'].update(map='lab:yard',at=[12,28],event='lab:end',
        party=[dict(person=pilot['id'],mech='workshop:rook'),dict(person=other['id'],mech='none')])
    add_jigsaw(adventure,'lab',[[grass]*8 for _ in range(8)],'Open ground')
    add_jigsaw(adventure,'lab',[[road if not chi or y==2 else grass]*8 for y in range(8)],'Road surface')
    doc.replace_adventure(adventure)
    doc.save()
    return doc


def enable_travel(document, variant_id):
    a=copy.deepcopy(document.adventure)
    outbound=next(e for e in a['events'] if e['id']=='lab:outbound')
    outbound.update(op='transfer',map=variant_id,at=[12,28],next='lab:end',failure='lab:end')
    a['events'].append(dict(id='lab:homeward',op='transfer',map='lab:yard',at=[12,28],next='lab:end',failure='lab:end'))
    variant=next(m for m in a['maps'] if m['id']==variant_id)
    shuttle=next(door for door in variant['entrances'] if door['event']=='lab:outbound')
    shuttle.update(name='Shuttle to Aster',event='lab:homeward')
    # The workshop is a local destination on Aster.
    variant['entrances']=[shuttle]
    document.replace_adventure(a)
    return shuttle['id']


def create(output, side=128, validator=VALIDATOR, chi=False):
    doc=template(output,validator,chi)
    a=copy.deepcopy(doc.adventure)
    for m in a['maps']:m['origin']=ORIGIN[:] if side==128 else [side*8-68,side*8-60]
    if side==128:upgrade_adventure(a,validator,4)
    else:upgrade_adventure(a,validator,3)
    first=create_world(a,'lab',side,side,'Aster')
    second=create_world(a,'lab',side,side,'Boreal')
    origin=a['maps'][0]['origin']
    assign_city(a,'lab:yard',at=origin,world_id=first)
    for wi in (first,second):
        w=get_world(a,wi)
        if chi:
            # Continue the yard road across the jigsaw joins on either side.
            w['pieces'][(origin[1]+14)//8]=['lab:jigsaw-2']*side
        else:
            w['pieces'][origin[1]//8][origin[0]//8]='lab:jigsaw-2'
        w['patches'].append(dict(at=[origin[0]+4,origin[1]+2],rows=[[tile_id('water',chi)]]))
    doc.replace_adventure(a)
    change_layout(doc,'lab:variant',source_id='lab:yard',name='Boreal Yard',world=second,at=origin,
                  tiles={tile_id('grass',chi):'lab:meadow' if chi else tile_id('road',chi)})
    return doc, first, second, enable_travel(doc,'lab:variant')


def journey(first, second, shuttle, origin, interior_origin=None):
    def at(x,y):return [2*origin[0]+x,2*origin[1]+y]
    def walk(world,x,y):return dict(op='walk',world=world,at=at(x,y))
    def visit(world,x,y):return dict(op='assert',phase='exploration',world=world,world_at=at(x,y),formation='compact')
    def seen(seen,**area):return dict(op='assert',discovered=dict(**area,seen=seen))
    tile=[origin[0]+6,origin[1]+14]
    inside=dict(map='lab:interior',at=[6,6])
    indoor_at=[2*value+12 for value in (interior_origin or origin)]
    steps=[
        visit(first,12,28),seen(1,world=first,at=tile),seen(0,world=second,at=tile),seen(0,**inside),
        dict(op='walk',entrance='lab:workshop'),dict(op='enter'),
        dict(op='assert',phase='exploration',map='lab:interior',world_at=indoor_at,formation='compact'),
        seen(1,**inside),seen(0,world=second,at=tile),dict(op='checkpoint',name='inside'),
        dict(op='walk',entrance='lab:exit'),dict(op='enter'),visit(first,12,28),seen(1,**inside)
    ]
    def cross(world,name):
        # Walk out of the settlement, along its edge and back in. Crossing
        # x=8 in local half-tiles crosses into the world's final sector.
        return [walk(world,-10,28),visit(world,-10,28),walk(world,-10,56),
            walk(world,28,56),visit(world,28,56),dict(op='checkpoint',name=name),
            walk(world,28,28),visit(world,28,28),dict(op='capture')]
    steps += cross(first,'aster-outside')
    steps += [dict(op='walk',entrance='lab:shuttle'),dict(op='assert',phase='entry'),
              dict(op='checkpoint',name='aster-shuttle'),dict(op='enter'),visit(second,12,28),
              seen(1,world=second,at=tile),seen(1,world=first,at=tile),seen(1,**inside)]
    steps += cross(second,'boreal-outside')
    # Open the same overhead map the player sees and save while it is held.
    steps += [dict(op='input',action='menu'),dict(op='input',action='up'),
              dict(op='input',action='accept'),dict(op='capture'),
              dict(op='checkpoint',name='boreal-overhead'),dict(op='input',action='accept')]
    steps += [dict(op='walk',entrance=shuttle),dict(op='assert',phase='entry'),
              dict(op='checkpoint',name='boreal-shuttle'),dict(op='enter'),visit(first,12,28),
              seen(1,world=second,at=tile),dict(op='checkpoint',name='return')]
    return dict(format='btp-author-scenario-v1',steps=steps)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--windows',action='store_true',help='Verify exact state and saves using Wine.')
    parser.add_argument('--chi',action='store_true',help='Use local CHI graphics and presentation. Requires the original files.')
    parser.add_argument('--data',type=Path,default=ROOT/'Original DOS',help='Directory of supplied DOS resources for --chi.')
    args=parser.parse_args()
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    settings={}
    if args.chi:
        from app_runtime import prepare_original
        settings={'data':str(args.data.resolve()),**{key+'-data':str(output/(key+'-data.bin'))
            for key in ('dialogue','combat','world')}}
        prepare_original(settings)
    document,first,second,shuttle=create(output/'draft',chi=args.chi)
    document.save()
    source=convert(document,output/'source')
    build(source,output/'game')
    built=ProjectDocument(output/'game',VALIDATOR)
    scenario=journey(first,second,shuttle,ORIGIN)
    (output/'journey.json').write_bytes(encoded(scenario))
    result=run(built,scenario,output/'journey',RUNNER,settings=settings)
    if result['status']=='passed':
        checkpoint=output/'journey'/'checkpoint-boreal-shuttle.btp'
        suffix=dict(format=scenario['format'],checkpoint=dict(file=str(checkpoint),
                       sha256=hashlib.sha256(checkpoint.read_bytes()).hexdigest()),
                    steps=scenario['steps'][-4:])
        resumed=run(built,suffix,output/'resumed',RUNNER,settings=settings)
        if resumed['status']!='passed' or (output/'resumed'/resumed['result']['save']).read_bytes() != (output/'journey'/result['result']['save']).read_bytes():
            raise RuntimeError('Resuming the high sector checkpoint changed the final save.')
        result['resumed']=resumed['report']
        if args.windows:
            from world_route_demo import windows_check
            result['windows']=windows_check(built,scenario,output/'windows',result,settings=settings)
    print(json.dumps(result,indent=2))
    return result['status']!='passed'


if __name__=='__main__':
    raise SystemExit(main())
