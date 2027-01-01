"""Exercise the native preview and full-size worlds from the Tk editor."""
import copy
import json
from pathlib import Path
import time

from PIL import ImageGrab
from authoring_scenarios import run as run_scenario
from campaign_source import build, convert
from editor_model import ProjectDocument, encoded
from editor_workspace import Workspace, existing_view
from large_world_demo import ORIGIN, ROOT, RUNNER, VALIDATOR, enable_travel, journey, template
from town_layouts import layout_for
from world_editing import all_worlds, patch_cells


def run(output):
    import tkinter as tk
    output.mkdir(parents=True,exist_ok=False)
    doc=template(output/'game')
    window=tk.Tk()
    window.geometry('1440x940+0+0')
    workspace=Workspace(window,VALIDATOR,output/'settings')
    workspace.app.set_document(doc)
    workspace.app.settings['player']=str(ROOT/'build/btech-port')
    failures=[]
    window.report_callback_exception=lambda kind,error,trace:failures.append(error)
    timings={}

    def pump(done=lambda:True):
        deadline=time.monotonic()+20
        while True:
            window.update()
            if failures:raise failures.pop(0)
            if done():return
            if time.monotonic()>deadline:raise AssertionError('Timed out. '+workspace.status.get())
            time.sleep(.01)

    def measure(label,operation):
        started=time.monotonic()
        result=operation()
        pump()
        timings[label]=round(1000*(time.monotonic()-started),2)
        return result

    def apply(form, **values):
        pump()
        assert form.apply_button.winfo_viewable()
        for key,value in values.items():form.values[key].set(value)
        form.apply_button.invoke()
        pump()
        assert not form.window.winfo_exists(),form.error.get()

    def click(world,point,end=None):
        def emit(sequence,p):
            scale=int(world.zoom.get())
            x=round((p[0]+.5)*scale-world.canvas.canvasx(0))
            y=round((p[1]+.5)*scale-world.canvas.canvasy(0))
            assert 0<=x<world.canvas.winfo_width() and 0<=y<world.canvas.winfo_height()
            world.canvas.event_generate(sequence,x=x,y=y)
            pump()
        emit('<Button-1>',point)
        if end:emit('<B1-Motion>',end)
        emit('<ButtonRelease-1>',end or point)

    try:
        measure('open_view',workspace.open_world)
        maps=workspace.map_view()
        world=maps.world_editor
        measure('create_first',lambda:apply(world.new_world(),name='Aster',large='Yes'))
        first=all_worlds(doc.adventure)[0]['id']
        measure('create_second',lambda:apply(world.new_world(),name='Boreal'))
        planets=all_worlds(doc.adventure)
        second=planets[1]['id']
        assert all(len(w['pieces'])==len(w['pieces'][0])==128 for w in planets)
        assert doc.adventure['schema_version']==4
        workspace.edit_history(False)
        pump()
        assert len(all_worlds(doc.adventure))==1 and doc.adventure['schema_version']==4
        workspace.edit_history(False)
        pump()
        assert not all_worlds(doc.adventure) and doc.adventure['schema_version']==2
        workspace.edit_history(True)
        pump()
        workspace.edit_history(True)
        workspace.open_world(first)
        pump()

        x,y=ORIGIN
        apply(world.city_form(),map='lab:yard',x=x,y=y)
        assert world.town_choice.get()=='Aster Yard'
        world.zoom_control.set(8)
        world.center(x+9,y+12)
        world.window.lift()
        pump()
        previous=world.zoom.get()
        ow,oh=world.overview_size
        world.overview.event_generate('<Control-Button-4>',
            x=round((x+9)*ow/1024),y=round((y+12)*oh/1024))
        pump()
        assert int(world.zoom.get())>int(previous)
        world.zoom_control.set(8)
        world.center(x+9,y+12)
        world.tool.set('Move city')
        measure('drag_town',lambda:click(world,(x+3,y+3),(x+3,y+5)))
        assert world.city_at((x+3,y+3))['origin']==[x,y+2]
        workspace.edit_history(False)
        pump()
        assert world.city_at((x,y))['origin']==ORIGIN
        assert doc.adventure['maps'][0]['entrances'][0]['at']==[34,28]

        world.planet.current(1)
        world.planet.event_generate('<<ComboboxSelected>>')
        pump()
        assert world.world_id==second
        before=copy.deepcopy(doc.adventure)
        measure('clone_layout',lambda:apply(world.layout_form(False),source='lab:yard',name='Boreal Yard',x=x,y=y,tiles='beacon:grass=beacon:road'))
        variant=world.city
        assert layout_for(doc,variant)['source']=='lab:yard'
        assert doc.adventure['maps'][-1]['rows'][0][0]=='beacon:road'
        workspace.edit_history(False)
        pump()
        assert doc.adventure==before and layout_for(doc,variant) is None
        workspace.edit_history(True)
        pump()
        world.town_choice.current(0)
        world.town_choice.event_generate('<<ComboboxSelected>>')
        pump()
        apply(world.layout_form(True))

        shuttle=enable_travel(doc,variant)
        maps.refresh()
        world.window.lift()
        world.center(x+7,y+12)
        world.layer_choice.current(1)
        world.layer_choice.event_generate('<<ComboboxSelected>>')
        world.choose_tile_brush('beacon:water')
        measure('paint_under_town',lambda:click(world,(x+3,y+2)))
        assert patch_cells(world.current_world())[x+3,y+2]=='beacon:water'
        world.layer_choice.current(2)
        world.layer_choice.event_generate('<<ComboboxSelected>>')
        pump()
        world.selection_rect=(x+3,y+2,x+3,y+2)
        world.copy_selection()
        assert world.clipboard==[['beacon:grass']]
        world.selection_rect=None
        world.listing.selection_set('lab:jigsaw-2')
        world.tool.set('Jigsaw')
        measure('paint_jigsaw',lambda:click(world,(x-8,y+12)))
        assert world.current_world()['pieces'][(y+12)//8][(x-8)//8]=='lab:jigsaw-2'
        world.layer_choice.current(0)
        world.layer_choice.event_generate('<<ComboboxSelected>>')
        world.center(x+12,y+10)
        pump()
        ImageGrab.grab().save(output/'world-editor.png')
        compiled_at=time.monotonic()
        world.preview_button.invoke()
        pump(lambda:not workspace.tasks.jobs)
        timings['runtime_preview']=round(1000*(time.monotonic()-compiled_at),2)
        preview=existing_view(world,'compiled-world')
        assert preview is not None,workspace.status.get()
        px,py=preview.result['at']
        assert preview.result['rows'][y+2-py][x+3-px]=='beacon:road'
        assert preview.result['entrances']==[dict(id=shuttle,map=variant,at=[2*x+34,2*y+28])]
        ImageGrab.grab().save(output/'runtime-preview.png')

        world.window.lift()
        world.center(1012,1012)
        world.tool.set('Play here')
        click(world,(1012,1012))
        pump(lambda:not workspace.play_session.preparing)
        process=workspace.play_session.process
        assert process is not None,workspace.status.get()
        alive_at=time.monotonic()+.3
        pump(lambda:time.monotonic()>=alive_at)
        assert process.poll() is None,workspace.status.get()
        assert 'world:planet-2-sector-15-15' in process.args
        assert doc.dirty
        workspace.play_session.stop()
        pump(lambda:workspace.play_session.process is None)

        started=time.monotonic()
        workspace.invoke('Save project')
        pump(lambda:not workspace.tasks.jobs)
        timings['save']=round(1000*(time.monotonic()-started),2)
        reopened=ProjectDocument(doc.root,VALIDATOR)
        assert reopened.adventure==doc.adventure and layout_for(reopened,variant)==layout_for(doc,variant)
        source=convert(reopened,output/'source')
        build(source,output/'built')
        interior=reopened.adventure['maps'][1]['origin']
        result=run_scenario(ProjectDocument(output/'built',VALIDATOR),journey(first,second,shuttle,ORIGIN,interior),output/'route',RUNNER)
        assert result['status']=='passed',result
        (output/'report.json').write_bytes(encoded(dict(status='passed',timings_ms=timings,route=result['report'])))
        print(json.dumps(timings))
    finally:
        workspace.play_session.shutdown()
        workspace.tasks.shutdown()
        window.destroy()


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    run(parser.parse_args().output.resolve())
