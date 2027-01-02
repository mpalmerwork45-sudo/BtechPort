"""Explicit jigsaw world painting and draggable local-map overlays."""
from __future__ import annotations
import copy
import tkinter as tk
from tkinter import ttk
from adventure_editor import Form
from adventure_editing import composite
from editor_recovery import recoverable_forms
from editor_model import EditorError
from editor_tiles import overhead_colors
from editor_session import guard, register, apply_draft, scope_of
from editor_workspace import view_window,open_view,workspace_of
from world_editing import (create_world, add_jigsaw, assign_city, world_size,
                           patch_cells, set_patch, line, token, all_worlds, get_world)


@recoverable_forms
class WorldEditor:
    def __init__(self, owner):
        self.owner=owner; self.document=owner.document
        self.window=view_window(self,owner,'world','Worlds and planets');self.window.geometry('1000x730');self.window.minsize(840,600)
        self.stroke=None;self.drag=None;self.cache={};self.pending=False;self.last=None;self.city=None;self.world_id=None
        self.selection_rect=None;self.clipboard=None;self.select_start=None
        self.problem_location=None;self.hover=None;self.overview_key=None;self.overview_image=None;self.overview_photos=[]
        self.overview_size=(192,192);self.town_choices=[]
        bar=ttk.Frame(self.window,padding=8);bar.pack(fill='x')
        for title,cb in [('Create world',self.new_world),('Place city',self.city_form),('Edit city',self.edit_city),('Remove city',self.remove_city),('Undo',owner.undo),('Redo',owner.redo),('Save',owner.save),('Validate',owner.validate)]:
            ttk.Button(bar,text=title,width=0,style='Toolbar.TButton',command=lambda f=cb:self.guard(f)).pack(side='left',padx=3)
        self.living_button=ttk.Menubutton(bar,text='Living world')
        menu=tk.Menu(self.living_button,tearoff=False)
        for label,collection in [('New region from selection','regions'),('Change terrain in selection','terrain_changes'),('Actor at selection','world_actors'),('Travel link','travel_links'),('Timed event','world_events')]:
            menu.add_command(label=label,command=lambda c=collection:self.guard(lambda:self.living_form(c)))
        menu.add_separator()
        menu.add_command(label='Manage definitions',command=lambda:self.guard(lambda:self.owner.missions().select_page('terrain_changes')))
        self.living_button.configure(menu=menu)
        self.living_button.pack(side='left',padx=3)
        controls=ttk.Frame(self.window,padding=(8,0,8,8));controls.pack(fill='x')
        self.planet=ttk.Combobox(controls,state='readonly',width=22);self.planet.pack(side='left',padx=(0,8));self.planet.bind('<<ComboboxSelected>>',lambda _:self.change_planet())
        self.layer=tk.StringVar(value='Composed')
        layer_group=ttk.Frame(controls)
        layer_group.pack(side='left',padx=(0,8))
        self.layer_choice=ttk.Combobox(layer_group,textvariable=self.layer,values=('Composed','Terrain','Jigsaws'),state='readonly',width=11)
        ttk.Label(layer_group,text='View').pack(side='left',padx=(0,4))
        self.layer_choice.pack(side='left')
        self.layer_choice.bind('<<ComboboxSelected>>',lambda _:self.draw())
        self.markers=tk.BooleanVar(value=True)
        ttk.Checkbutton(controls,text='Entrances',variable=self.markers,command=self.draw).pack(side='left',padx=(0,8))
        self.guides=tk.BooleanVar(value=True)
        ttk.Checkbutton(controls,text='Grid and labels',variable=self.guides,command=self.draw).pack(side='left',padx=(0,8))
        self.display=tk.StringVar(value='Artwork')
        self.display_choice=ttk.Combobox(controls,textvariable=self.display,values=('Artwork','Overhead','Walls'),state='readonly',width=10)
        self.display_choice.pack(side='left',padx=(0,8))
        self.display_choice.bind('<<ComboboxSelected>>',lambda _:self.draw())
        self.preview_button=ttk.Button(controls,text='Runtime preview',command=lambda:self.guard(self.preview))
        self.preview_button.pack(side='left',padx=(0,8))
        ttk.Button(controls,text='Planet settings',command=lambda:self.guard(self.rename_world)).pack(side='left',padx=(0,8))
        ttk.Button(controls,text='Generate...',command=lambda:self.guard(self.generate)).pack(side='left',padx=(0,8))
        self.tool=tk.StringVar(value='Jigsaw')
        ttk.Button(controls,text='Patterns...',command=lambda:self.guard(self.patterns)).pack(side='left',padx=4)
        ttk.Button(controls,text='Protect selection...',command=lambda:self.guard(self.protect_selection)).pack(side='left',padx=4)
        from editor_canvas import CanvasZoom,DrawingTools
        self.zoom=tk.StringVar(value='4');self.zoom_control=CanvasZoom(controls,self.zoom,self.draw,steps=(1,2,4,8,12,16,24,32));self.zoom_control.pack(side='left',padx=8)
        self.drawing_tools=DrawingTools(self.window,self.tool,[('World',[
            ('Jigsaw','Jigsaw','Paint with the selected 8 by 8 jigsaw.'),('Tile','Tile','Paint individual terrain tiles.'),
            ('Erase patch','Erase','Remove tile patches to reveal the jigsaw beneath.'),('Select','Select','Select a block to copy or save as a pattern.'),
            ('Paste','Paste','Place a copied block or pattern.'),('Move city','Move city','Drag a city overlay to a new location.'),
            ('Play here','Play here','Click to playtest from this location.')])],lambda tool:self.guard(lambda:self.change_tool(tool)))
        self.drawing_tools.pack(fill='x')
        body=ttk.Panedwindow(self.window,orient='horizontal');body.pack(fill='both',expand=True,padx=8)
        from adventure_editor import scroll_frame
        side_shell,side=scroll_frame(body,width=230,height=480);view=ttk.Frame(body);body.add(side_shell,weight=1);body.add(view,weight=5)
        from editor_pickers import ReferenceBox,pick_reference
        self.overview=tk.Canvas(side,width=192,height=192,background='#263842',highlightthickness=0)
        self.overview.ctrl_wheel_zoom=True
        self.overview.pack();self.overview.bind('<Button-1>',self.navigate);self.overview.bind('<B1-Motion>',self.navigate)
        self.overview.bind('<Configure>',lambda _:self.schedule())
        self.overview.bind('<Control-Button-4>',lambda e:self.zoom_at_overview(e,1))
        self.overview.bind('<Control-Button-5>',lambda e:self.zoom_at_overview(e,-1))
        self.overview.bind('<Control-MouseWheel>',lambda e:self.zoom_at_overview(e,1 if e.delta>0 else -1) if e.delta else 'break')
        ttk.Label(side,text='Click overview to navigate',style='Muted.TLabel').pack(anchor='w')
        ttk.Label(side,text='Settlements',style='Section.TLabel').pack(anchor='w',pady=(8,3))
        self.town_choice=ttk.Combobox(side,state='readonly',width=22)
        self.town_choice.pack(fill='x')
        self.town_choice.bind('<<ComboboxSelected>>',lambda _:self.guard(self.navigate_town))
        layout=ttk.Menubutton(side,text='Town layout')
        self.layout_actions=tk.Menu(layout,tearoff=False)
        self.layout_actions.add_command(label='Create linked variant...',command=lambda:self.guard(lambda:self.layout_form(False)))
        self.layout_actions.add_command(label='Refresh layout...',command=lambda:self.guard(lambda:self.layout_form(True)))
        self.layout_actions.add_command(label='Detach layout',command=lambda:self.guard(self.detach_layout))
        layout.configure(menu=self.layout_actions)
        layout.pack(fill='x',pady=(4,0))
        self.tile_id=tk.StringVar(value=owner.adventure['tiles'][0]['id'])
        ttk.Label(side,text='Tile brush',style='Section.TLabel').pack(anchor='w',pady=6)
        self.tile_choice=ReferenceBox(side,self,self.tile_id,[t['id'] for t in owner.adventure['tiles']],width=22);self.tile_choice.pack(fill='x')
        self.tile_choice.bind('<<ComboboxSelected>>',lambda _:self.tool.set('Tile'))
        ttk.Button(side,text='Browse tiles...',command=lambda:self.owner.graphic_picker(choose=self.choose_tile_brush,selected=self.tile_id.get())).pack(fill='x',pady=(4,8))
        ttk.Label(side,text='JIGSAWS',style='Section.TLabel',padding=6).pack(anchor='w')
        shell=ttk.Frame(side);shell.pack(fill='both',expand=True)
        self.listing=ttk.Treeview(shell,show='tree',selectmode='browse',style='Tiles.Treeview');self.listing.column('#0',width=200)
        scroll=ttk.Scrollbar(shell,command=self.listing.yview);self.listing.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');self.listing.pack(fill='both',expand=True)
        self.listing.bind('<Double-1>',lambda _:self.guard(self.edit_jigsaw))
        jigsaw_actions=ttk.Frame(side);jigsaw_actions.pack(side='bottom',fill='x',before=shell)
        for title,cb in [('New jigsaw',self.new_jigsaw),('Clone jigsaw',self.clone_jigsaw),('Paint jigsaw',self.edit_jigsaw)]:ttk.Button(jigsaw_actions,text=title,command=lambda f=cb:self.guard(f)).pack(fill='x',pady=3)
        view.rowconfigure(0,weight=1);view.columnconfigure(0,weight=1)
        self.canvas=tk.Canvas(view,background='#263842',highlightthickness=0)
        sx=ttk.Scrollbar(view,orient='horizontal',command=lambda *args:self.scroll('x',args));sy=ttk.Scrollbar(view,command=lambda *args:self.scroll('y',args))
        self.canvas.configure(xscrollcommand=sx.set,yscrollcommand=sy.set)
        self.canvas.grid(row=0,column=0,sticky='nsew');sx.grid(row=1,column=0,sticky='ew');sy.grid(row=0,column=1,sticky='ns')
        self.canvas.bind('<Configure>',lambda _:self.schedule())
        self.canvas.bind('<Button-1>',lambda e:self.guard(lambda:self.pointer(e,True)))
        self.canvas.bind('<B1-Motion>',lambda e:self.guard(lambda:self.pointer(e,False)))
        self.canvas.bind('<ButtonRelease-1>',lambda _:self.guard(self.finish))
        self.canvas.bind('<Double-1>',lambda e:self.guard(lambda:self.open_city(e)))
        self.canvas.bind('<Button-3>',lambda e:self.guard(lambda:self.context(e)))
        self.canvas.bind('<Motion>',self.hover_at);self.canvas.bind('<Leave>',lambda _:self.clear_hover())
        self.canvas.bind('<Button-2>',lambda e:self.canvas.scan_mark(e.x,e.y));self.canvas.bind('<B2-Motion>',self.pan)
        self.canvas.bind('<Control-c>',lambda _:self.guard(self.copy_selection))
        self.canvas.bind('<Control-x>',lambda _:self.guard(self.cut_selection))
        self.canvas.bind('<Control-v>',lambda _:self.tool.set('Paste'))
        self.zoom_control.attach(self.canvas,self.schedule)
        self.window.bind('<Escape>',lambda _:self.cancel())
        self.window.protocol('WM_DELETE_WINDOW',lambda:self.guard(self.close))
        self.info=tk.StringVar();ttk.Label(self.window,textvariable=self.info,style='Status.TLabel',padding=8).pack(side='bottom',fill='x',before=body)
        self.refresh()
        self.draft=register(self,pending=lambda:self.stroke is not None,apply=self.finish,
            capture=lambda:dict(stroke=copy.deepcopy(self.stroke),drag=self.drag),restore=self.restore_draft,priority=30)
        from editor_ui import flow_toolbar
        flow_toolbar(bar);flow_toolbar(controls)
    def guard(self, fn):return guard(self,fn)
    def show_error(self,error):self.info.set(str(error))
    def navigate(self,e):
        if not all_worlds(self.adventure):return
        w,h=world_size(self.adventure,self.world_id)
        ow,oh=self.overview_size
        if not (0<=e.x<ow and 0<=e.y<oh):return
        self.center(e.x/ow*w,e.y/oh*h)

    def zoom_at_overview(self,event,direction):
        self.navigate(event)
        scale=self.zoom_control.scale()
        candidates=[s for s in self.zoom_control.steps if (s-scale)*direction>0]
        if candidates:self.zoom_control.set(min(candidates,key=lambda s:abs(scale-s)))
        return 'break'

    def center(self,x,y):
        w,h=world_size(self.adventure,self.world_id)
        z=int(self.zoom.get())
        self.canvas.xview_moveto((x*z-self.canvas.winfo_width()/2)/(w*z))
        self.canvas.yview_moveto((y*z-self.canvas.winfo_height()/2)/(h*z))
        self.draw()

    def navigate_town(self):
        selected=self.town_choice.current()
        if selected<0:return
        scene=self.town_choices[selected]
        self.city=scene['id']
        x,y=scene['origin']
        self.center(x+len(scene['rows'][0])/2,y+len(scene['rows'])/2)

    def pan(self,e):self.canvas.scan_dragto(e.x,e.y,gain=1);self.schedule()
    def hover_at(self,e):
        z=int(self.zoom.get());self.hover=(int(self.canvas.canvasx(e.x)//z),int(self.canvas.canvasy(e.y)//z));self.draw_hover()
    def clear_hover(self):self.hover=None;self.canvas.delete('brush-hover')
    def draw_hover(self):
        self.canvas.delete('brush-hover')
        if not self.hover:return
        x,y=self.hover;u=8 if self.tool.get()=='Jigsaw' else 1;z=int(self.zoom.get());x=x//u*u;y=y//u*u
        self.canvas.create_rectangle(x*z,y*z,(x+u)*z,(y+u)*z,outline='#ffff88',width=2,tags='brush-hover')
    def context(self,e):
        if not all_worlds(self.adventure):return
        from world_review import Surface
        from construction_editor import tile_menu
        z=int(self.zoom.get());p=(int(self.canvas.canvasx(e.x)//z),int(self.canvas.canvasy(e.y)//z));surface=Surface(self.document,self.world_id)
        if not(0<=p[0]<surface.width and 0<=p[1]<surface.height):return
        cities=self.layer.get()=='Composed'
        patches=self.layer.get()!='Jigsaws'
        current=surface.row(p[1],p[0],1,cities,patches)[0]
        rows=[[v or ' ' for v in surface.row(y,p[0]-1,3,cities,patches)] for y in range(p[1]-1,p[1]+2)]
        def assign(identity):
            city=self.city_at(p)
            if city and cities:raise EditorError('This cell belongs to '+city['name']+'. Double-click the city to edit its visible tiles.')
            if not patches:raise EditorError('Use the Terrain view to paint a fine tile patch.')
            a=copy.deepcopy(self.document.adventure);world=get_world(a,self.world_id);cells=patch_cells(world);cells[p]=identity;set_patch(world,cells);self.owner.commit(a)
        tile_menu(self,self.owner,current,assign,e,lambda:dict(world_neighbourhood=rows,name=self.current_world()['name']+' at '+str(p),at=[1,1]))
    def draw_overview(self,x0,y0,x1,y1):
        from world_review import Surface
        # Sample at overview resolution. Camera moves reuse the terrain image.
        w,h=world_size(self.adventure,self.world_id)
        scale=min(self.overview.winfo_width()/w,self.overview.winfo_height()/h,384/max(w,h))
        ow,oh=max(1,int(w*scale)),max(1,int(h*scale))
        self.overview_size=(ow,oh)
        key=(self.document.revision,self.world_id,self.layer.get(),ow,oh)
        if self.overview_key!=key:
            surface=Surface(self.document,self.world_id);colors=self.mini_colors;rows=[]
            cities=self.layer.get()=='Composed'
            patches=self.layer.get()!='Jigsaws'
            for py in range(oh):
                source=surface.row(py*surface.height//oh,cities=cities,patches=patches);row=[]
                for px in range(ow):row.append(colors[source[px*surface.width//ow]])
                rows.append('{'+ ' '.join(row)+'}')
            self.overview_image=tk.PhotoImage(master=self.window,width=ow,height=oh)
            self.overview_image.put(' '.join(rows));self.overview_key=key
        self.overview.delete('all')
        self.overview.create_image(0,0,image=self.overview_image,anchor='nw')
        for town in self.town_choices:
            x,y=town['origin']
            tx,ty=x*ow/w,y*oh/h
            color='#ffff88' if town['id']==self.city else '#ffffff'
            self.overview.create_rectangle(tx,ty,max(tx+3,(x+len(town['rows'][0]))*ow/w),
                max(ty+3,(y+len(town['rows']))*oh/h),outline=color)
        self.overview.create_rectangle(x0*ow/w,y0*oh/h,x1*ow/w,y1*oh/h,outline='#ffff00',width=2)
    def choose_tile_brush(self,identity):
        self.tile_id.set(identity)
        self.tool.set('Tile')
        self.change_tool('Tile')

    def change_tool(self,tool):
        self.finish()
        if self.layer.get()=='Jigsaws' and tool in ('Tile','Erase patch','Paste'):
            self.layer.set('Terrain')
        if tool=='Move city':self.layer.set('Composed')
        self.draw()
    def city_at(self,point):
        world=self.current_world()
        return next((city for city in self.adventure['maps'] if city['id'] in world['cities']
                     and city['origin'][0]<=point[0]<city['origin'][0]+len(city['rows'][0])
                     and city['origin'][1]<=point[1]<city['origin'][1]+len(city['rows'])),None)
    def patterns(self):
        view=self.owner.patterns();view.target=self;view.info.set('World patterns: select up to 64 × 64 tiles, then Save selection. Paste adds terrain patches.');return view
    def living_form(self,collection):
        rect=None
        if collection in ('regions','terrain_changes','world_actors'):
            if not self.selection_rect:raise EditorError('Choose Select and drag a rectangle on this planet first.')
            x,y,xx,yy=self.selection_rect
            rect=[x,y,xx-x+1,yy-y+1]
        editor=self.owner.missions()
        editor.select_page(collection)
        return editor.edit(collection,new=True,rect=rect,world=self.world_id,tile=self.tile_id.get())
    def protect_selection(self):
        from editor_changes import open_changes
        if not self.selection_rect:raise EditorError('Choose Select and drag a rectangle to protect first.')
        x,y,xx,yy=self.selection_rect;view=open_changes(self.owner.parent)
        view.pages.select(view.protection_page)
        return view.protection_form(initial=dict(kind='world_region',world=self.world_id,rect=[x,y,xx-x+1,yy-y+1],label='Keep '+self.current_world()['name']+' terrain'))
    def copy_selection(self):
        from map_patterns import world_capture
        if not self.selection_rect:raise EditorError('Choose Select and drag a rectangle first; Ctrl+C copies and Ctrl+V pastes.')
        self.clipboard=world_capture(self.document,self.world_id,self.selection_rect,
            self.layer.get()=='Composed',self.layer.get()!='Jigsaws')
        self.info.set('Copied world terrain. Ctrl+V, then click to place.')
    def cut_selection(self):
        from map_patterns import world_paste
        self.copy_selection();a=copy.deepcopy(self.adventure)
        ground=next(t['id'] for t in a['tiles'] if t['terrain']=='clear')
        world_paste(a,self.world_id,*self.selection_rect[:2],[[ground]*len(self.clipboard[0]) for _ in self.clipboard],
                    under_towns=self.layer.get()!='Composed')
        self.owner.commit(a)
    def use_pattern(self,rows,name='Pattern',overlay=False):
        from map_patterns import check_rows
        if not self.current_world():raise EditorError('Create or select a world first.')
        check_rows(self.document,rows);self.clipboard=copy.deepcopy(rows);self.tool.set('Paste');self.window.lift();self.canvas.focus_set()
        self.info.set(name+': click to place terrain. City maps must be edited in their local map view.')
    def save_pattern(self):
        from map_patterns import world_capture,save_pattern
        if not self.selection_rect:raise EditorError('Choose Select and drag a rectangle first.')
        rows=world_capture(self.document,self.world_id,self.selection_rect,self.layer.get()=='Composed',self.layer.get()!='Jigsaws')
        f=Form(self,'Save world pattern');f.field('name','World pattern');f.submit(lambda v:save_pattern(self.document,rows,v['name']));return f
    def restore_draft(self,state):self.stroke=state['stroke'];self.drag=state['drag'];self.draw()
    def close(self):
        if hasattr(self.window,'workspace'):
            if scope_of(self).confirm_view(self):self.cancel();self.window.workspace.hide(self.window)
            return
        if scope_of(self).confirm_close(self):self.cancel();self.window.destroy()
    @property
    def adventure(self):return self.stroke or self.document.adventure
    def scroll(self,axis,args):getattr(self.canvas,axis+'view')(*args);self.schedule()
    def schedule(self):
        if not self.pending:self.pending=True;self.window.after_idle(self.draw)
    def current_world(self,a=None):return get_world(self.adventure if a is None else a,self.world_id)
    def change_planet(self):
        selected=self.planet.current()
        if selected<0:return
        self.stroke=None;self.drag=None;self.selection_rect=None;self.hover=None
        self.world_id=all_worlds(self.document.adventure)[selected]['id']
        self.city=None
        self.refresh()
    def show_location(self,world,at,message,coordinate_space='world_movement'):
        # Diagnostic coordinates are movement half-tiles; the world canvas
        # draws tiles. Keep the marker through redraws, zoom and scrolling.
        if not any(w['id']==world for w in all_worlds(self.adventure)):raise EditorError('This world is absent from the current project: '+world)
        self.world_id=world;self.refresh();self.window.lift()
        scale=.5 if coordinate_space=='world_movement' else 1
        x,y=(value*scale for value in at);self.problem_location=(world,x,y)
        self.window.update_idletasks();z=int(self.zoom.get());w,h=world_size(self.adventure,world)
        self.canvas.xview_moveto(max(0,(x*z-self.canvas.winfo_width()/2)/(w*z)))
        self.canvas.yview_moveto(max(0,(y*z-self.canvas.winfo_height()/2)/(h*z)))
        self.info.set(message);self.draw();self.canvas.focus_set()
    def refresh(self):
        self.living_button.state(['!disabled'] if self.adventure.get('schema_version',1)>=4 else ['disabled'])
        self.tile_choice.configure(values=[t['id'] for t in self.document.adventure['tiles']])
        worlds=all_worlds(self.document.adventure);self.planet.configure(values=[w['name'] for w in worlds])
        if worlds:
            w=get_world(self.document.adventure,self.world_id);self.world_id=w['id'];self.planet.current(worlds.index(w))
            if self.city not in w['cities']:self.city=None
        selected=self.listing.selection();self.cache={};self.loops={};self.listing.delete(*self.listing.get_children())
        self.mini_colors=overhead_colors(self.document)
        tiles={token(t):t for t in self.document.adventure['tiles']}
        for j in self.document.adventure.get('jigsaws',[]):self.listing.insert('','end',iid=j['id'],text=j['name'],image=self.picture(j,4,tiles))
        if selected and self.listing.exists(selected[0]):self.listing.selection_set(selected[0])
        elif self.listing.get_children():self.listing.selection_set(self.listing.get_children()[0])
        self.draw()
    def open_city(self,event):
        z=int(self.zoom.get());x=self.canvas.canvasx(event.x)/z;y=self.canvas.canvasy(event.y)/z
        world=self.current_world()
        if not world:return
        for scene in self.adventure['maps'] if self.layer.get()=='Composed' else ():
            ox,oy=scene['origin']
            if scene['id'] in world['cities'] and ox<=x<ox+len(scene['rows'][0]) and oy<=y<oy+len(scene['rows']):
                self.cancel();self.owner.map_choice.current(self.adventure['maps'].index(scene));self.owner.change_map();self.owner.tabs.select(self.owner.map_tab);self.owner.window.lift();return
        # Tk substitutes Double-1 for the second press. Outside a town that
        # press is still a paint action, not an event to silently discard.
        self.pointer(event,True)
    def new_world(self):
        from campaign_limits import upgrade_adventure, world_limits
        from world_editing import ORIGINAL_WORLD_JIGSAWS, discovery_cells
        f=Form(self,'Create world');f.field('name','World');f.field('width',ORIGINAL_WORLD_JIGSAWS,label='Width in 8x8 jigsaws');f.field('height',ORIGINAL_WORLD_JIGSAWS,label='Height in 8x8 jigsaws')
        f.field('cities','No',['Yes','No'],label='Place unassigned maps as settlements')
        if self.adventure['schema_version']<4 and self.document.manifest.get('requires')!='chi-local-dos-1.03':
            f.field('large','Yes',['Yes','No'],label='Enable large worlds (v4)')
            ttk.Label(f.body,text='A 128 × 128 jigsaw grid covers 1,024 × 1,024 tiles. V4 supports several full-size worlds. Keep a copy of the earlier package for its saves.',wraplength=530).grid(row=f.row,column=0,columnspan=3,padx=10,pady=8)
            f.row+=1
        def apply(v):
            a=copy.deepcopy(self.document.adventure)
            if v.get('large')=='Yes':upgrade_adventure(a,self.document.validator,4)
            if not v['name'].strip() or len(v['name'])>63 or not v['name'].isascii() or not v['name'].isprintable():
                raise EditorError('Use a printable planet name of 1–63 characters.')
            world_id=create_world(a,self.document.content['package_id'],int(v['width']),int(v['height']),v['name'])
            if v['cities']=='Yes':
                for scene in a['maps']:
                    if not any(scene['id'] in w['cities'] for w in all_worlds(a)):assign_city(a,scene['id'],world_id=world_id)
            if discovery_cells(a)>world_limits(a)[1]:
                raise EditorError('Worlds and detached maps exceed discovery capacity. Enable large worlds, place the local maps, or use smaller dimensions.')
            self.world_id=world_id
            self.owner.commit(a)
        f.submit(apply,'Create world')
        return f
    def rename_world(self):
        world=self.current_world()
        if not world:raise EditorError('Create a world first.')
        identity=world['id'];f=Form(self,'Planet settings');f.field('name',world['name'])
        if self.adventure.get('schema_version',1)>=6:
            f.field('wading',str(world.get('wading_tiles',0)),[str(i) for i in range(9)],
                    label='Wading distance from shore in tiles (0 = unlimited)')
        def apply(v):
            if not v['name'] or len(v['name'])>63:raise EditorError('Use a planet name of 1-63 characters.')
            a=copy.deepcopy(self.document.adventure);edited=get_world(a,identity);edited['name']=v['name']
            if 'wading' in v:edited['wading_tiles']=int(v['wading'])
            self.owner.commit(a)
        f.submit(apply)
    def generate(self):
        from event_workbench import editor_data
        from scene_tools import generate_world
        world=self.current_world();saved=editor_data(self.document).get('world_generation',{}).get(world['id'],{})
        f=Form(self,'Generate world from weighted jigsaws');f.field('seed',saved.get('seed',1));f.field('edges','Yes' if saved.get('match_edges',True) else 'No',['Yes','No'],label='Match terrain at jigsaw edges')
        for j in self.adventure['jigsaws']:f.field(j['id'],saved.get('weights',{}).get(j['id'],1),label=j['name']+' weight (0 excludes)')
        def apply(v):
            weights={j['id']:int(v[j['id']]) for j in self.adventure['jigsaws'] if int(v[j['id']])}
            generate_world(self.document,world['id'],int(v['seed']),weights,v['edges']=='Yes');self.owner.refresh()
        f.submit(apply)
    def selected_jigsaw(self):
        selected=self.listing.selection()
        return next((j for j in self.adventure.get('jigsaws',[]) if selected and j['id']==selected[0]),None)
    def new_jigsaw(self):
        a=copy.deepcopy(self.document.adventure);identity=add_jigsaw(a,self.document.content['package_id']);self.owner.commit(a);self.listing.selection_set(identity);self.edit_jigsaw()
    def clone_jigsaw(self):
        old=self.selected_jigsaw()
        if old:
            a=copy.deepcopy(self.document.adventure);identity=add_jigsaw(a,self.document.content['package_id'],old['rows'],old['name'][:88]+' copy');self.owner.commit(a);self.listing.selection_set(identity)
    def edit_jigsaw(self):
        j=self.selected_jigsaw()
        if j:return open_view(self,'jigsaw',lambda:JigsawEditor(self,j),j['id'])
    def city_form(self):
        if not all_worlds(self.adventure):raise EditorError('Create a world first.')
        world=self.current_world()
        elsewhere={m for w in all_worlds(self.adventure) if w is not world for m in w['cities']}
        candidates=[m for m in self.adventure['maps'] if m['id'] not in elsewhere]
        if not candidates:raise EditorError('All maps are placed on other worlds. Create a map or a linked town variant.')
        chosen=next((m for m in candidates if m['id']==self.city),candidates[0])
        f=Form(self,'Place settlement')
        f.field('map',chosen['id'],[m['id'] for m in candidates])
        f.field('x',chosen['origin'][0],label='World tile X')
        f.field('y',chosen['origin'][1],label='World tile Y')
        def apply(v):
            a=copy.deepcopy(self.document.adventure)
            x,y=int(v['x']),int(v['y'])
            assign_city(a,v['map'],(x,y),world_id=self.world_id)
            self.city=v['map']
            self.owner.commit(a)
            self.center(x,y)
        f.submit(apply)
        return f
    def remove_city(self):
        if self.city:
            a=copy.deepcopy(self.document.adventure);assign_city(a,self.city,enabled=False,world_id=self.world_id);self.city=None;self.owner.commit(a)
    def edit_city(self):
        if not self.city:raise EditorError('Choose Move city and click a city, or place one first.')
        self.owner.scene_index=next(i for i,m in enumerate(self.adventure['maps']) if m['id']==self.city)
        self.owner.layer_choice.current(0)
        self.owner.refresh()
        self.owner.tabs.select(self.owner.map_tab)
        self.owner.window.lift()

    def detach_layout(self):
        from town_layouts import detach_layout
        detach_layout(self.document,self.city)
        self.owner.refresh()

    def layout_form(self,refresh):
        from town_layouts import change_layout, layout_for
        from world_editing import identity
        from event_editing import editor_data
        if not all_worlds(self.adventure):raise EditorError('Create a world first.')
        current=self.city
        link=layout_for(self.document,current)
        if refresh and link is None:raise EditorError('Select a linked town variant.')
        f=Form(self,'Refresh town layout' if refresh else 'Create linked town')
        if refresh:
            ttk.Label(f.body,text='Layout template · '+link['source'],padding=10).grid(row=f.row,column=0,columnspan=3,sticky='w')
            f.row+=1
        else:
            variants={entry['map'] for entry in editor_data(self.document).get('town_layouts',[])}
            choices=[m['id'] for m in self.adventure['maps'] if m['id'] not in variants]
            source=link['source'] if link else current if current in choices else choices[0]
            f.field('source',source,choices,label='Layout template')
            f.field('name','Town variant')
            f.field('x',int(self.canvas.canvasx(self.canvas.winfo_width()/2)//int(self.zoom.get())),label='World tile X')
            f.field('y',int(self.canvas.canvasy(self.canvas.winfo_height()/2)//int(self.zoom.get())),label='World tile Y')
        f.field('tiles',', '.join(f'{a}={b}' for a,b in link['tiles'].items()) if refresh and link else '',
                label='Tile substitutions')
        ttk.Label(f.body,text='Optional. Use tile-id=variant-tile-id, separated by commas. Both tiles must have the same terrain rule. Edit local details on overlays to keep them when refreshing.',wraplength=530).grid(row=f.row,column=0,columnspan=3,padx=10,pady=8)
        f.row+=1
        world_id=self.world_id
        def apply(v):
            tiles={}
            for substitution in v['tiles'].split(','):
                if not substitution.strip():continue
                before,sep,after=substitution.partition('=')
                if not sep or not before.strip() or not after.strip():raise EditorError('Use tile-id=variant-tile-id for each substitution.')
                tiles[before.strip()]=after.strip()
            if refresh:
                change_layout(self.document,current,tiles=tiles)
            else:
                map_id=identity(self.document.manifest['package_id'],self.adventure['maps'],'town')
                x,y=int(v['x']),int(v['y'])
                change_layout(self.document,map_id,source_id=v['source'],name=v['name'],world=world_id,at=[x,y],tiles=tiles)
                self.city=map_id
            self.owner.refresh()
            if not refresh:self.center(x,y)
        f.submit(apply,'Refresh layout' if refresh else 'Create variant')
        return f

    def preview(self):
        from editor_tasks import signature, snapshot
        scope=scope_of(self)
        draft=snapshot(scope)
        stamp=signature(scope)
        world_id=self.world_id
        width,height=world_size(draft.adventure,world_id)
        cols,rows=32,24
        scale=int(self.zoom.get())
        x=max(0,min(width-cols,int(self.canvas.canvasx(self.canvas.winfo_width()/2)//scale)-cols//2))
        y=max(0,min(height-rows,int(self.canvas.canvasy(self.canvas.winfo_height()/2)//scale)-rows//2))
        def work(cancel):
            import json, subprocess, tempfile
            from pathlib import Path
            with tempfile.TemporaryDirectory(prefix='btp-world-preview-') as folder:
                draft.stage(Path(folder))
                result=subprocess.run([str(draft.validator),'preview-world',folder,world_id,
                    str(x),str(y),str(cols),str(rows)],capture_output=True,timeout=20)
            if result.returncode:
                raise EditorError(result.stderr.decode(errors='replace').strip())
            return json.loads(result.stdout)
        def ready(result):
            if stamp!=signature(scope):
                self.info.set('The draft changed. Refresh the runtime preview to check the current terrain.')
                return
            view=open_view(self,'compiled-world',lambda:RuntimeWorldPreview(self))
            view.show(draft,result)
            view.window.lift()
            if workspace:workspace.status.set('Runtime terrain preview ready.')
        workspace=workspace_of(self)
        if workspace:
            return workspace.tasks.submit('Compiling world preview',self,work,ready,quiet=True)
        else:
            ready(work(None))
    def picture(self,j,z,tiles,mini=False):
        key=(j['id'],z,mini)
        if key not in self.cache:
            from tile_animation import tile_loop
            # A cached jigsaw uses static pixels. Keep just its animated
            # cells on the same preview clock as town and patch artwork.
            self.loops[j['id']]=[(x,y,tiles[value]) for y,row in enumerate(j['rows']) for x,value in enumerate(row)
                if tile_loop(self.owner.graphics,tiles[value]['sheet'],tiles[value]['graphic'])]
            colors=[]
            for y in range(8*z):
                row=[]
                for x in range(8*z):
                    value=j['rows'][y//z][x//z]
                    if mini:
                        row.append(self.mini_colors[value])
                        continue
                    tile=tiles[value];sheet=self.owner.graphics.get(tile['sheet'],{})
                    try:rgb=sheet[tile['graphic']][(y%z)*16//z][(x%z)*16//z]
                    except (KeyError,IndexError,TypeError):rgb={'clear':'#28574d','rough':'#947b64','water':'#457caa','woods':'#397557','wall':'#b45a60'}[tile['terrain']]
                    row.append(rgb)
                colors.append('{'+ ' '.join(row)+'}')
            im=tk.PhotoImage(master=self.window,width=8*z,height=8*z);im.put(' '.join(colors));self.cache[key]=im
        return self.cache[key]
    def draw(self):
        self.pending=False
        if not self.window.winfo_exists():return
        self.canvas.delete('all');a=self.adventure
        if not all_worlds(a):
            self.overview.delete('all')
            self.town_choices=[]
            self.town_choice.set('')
            self.town_choice.configure(values=())
            self.info.set('Create a world, paint jigsaws, then place local maps as cities.');return
        world=self.current_world(a)
        towns=[m for m in a['maps'] if m['id'] in world['cities']]
        if towns!=self.town_choices:
            self.town_choices=towns
            self.town_choice.configure(values=[m['name'] for m in towns])
        chosen=next((i for i,m in enumerate(towns) if m['id']==self.city),None)
        if chosen is None:self.town_choice.set('')
        else:self.town_choice.current(chosen)
        composed=self.layer.get()=='Composed'
        show_patches=self.layer.get()!='Jigsaws'
        z=int(self.zoom.get());w,h=world_size(a,self.world_id);self.canvas.configure(scrollregion=(0,0,w*z,h*z))
        x0=max(0,int(self.canvas.canvasx(0)//z));y0=max(0,int(self.canvas.canvasy(0)//z))
        x1=min(w,int(self.canvas.canvasx(self.canvas.winfo_width())//z)+2);y1=min(h,int(self.canvas.canvasy(self.canvas.winfo_height())//z)+2)
        tiles={token(t):t for t in a['tiles']};jigs={j['id']:j for j in a['jigsaws']}
        mini=self.display.get()=='Overhead'
        guides=self.guides.get()
        for py in range(y0//8,(y1+7)//8):
            for px in range(x0//8,(x1+7)//8):
                j=jigs[world['pieces'][py][px]]
                self.canvas.create_image(px*8*z,py*8*z,image=self.picture(j,z,tiles,mini),anchor='nw')
                if not mini and z>=4:
                    for dx,dy,t in self.loops[j['id']]:
                        im=self.owner.tile_image(t['sheet'],t['graphic'],z)
                        if im:self.canvas.create_image((px*8+dx)*z,(py*8+dy)*z,image=im,anchor='nw')
                if guides and z>=4:self.canvas.create_rectangle(px*8*z,py*8*z,(px+1)*8*z,(py+1)*8*z,outline='#57615f')
        cells=patch_cells(world) if show_patches else {}
        # Only draw the visible viewport. A 1024-square world must not create
        # a million Tk canvas items every time a brush moves.
        for m in towns if composed else ():
            ox,oy=m['origin']
            if ox>=x1 or oy>=y1 or ox+len(m['rows'][0])<=x0 or oy+len(m['rows'])<=y0:continue
            grid=composite(m)
            for y in range(max(0,y0-oy),min(len(grid),y1-oy)):
                for x in range(max(0,x0-ox),min(len(grid[0]),x1-ox)):cells[ox+x,oy+y]=grid[y][x]
        for (x,y),value in cells.items():
            if not(x0<=x<x1 and y0<=y<y1):continue
            if mini:
                self.canvas.create_rectangle(x*z,y*z,(x+1)*z,(y+1)*z,fill=self.mini_colors[value],outline='')
                continue
            tile=tiles[value];im=self.owner.tile_image(tile['sheet'],tile['graphic'],z)
            if im:self.canvas.create_image(x*z,y*z,image=im,anchor='nw')
            else:self.canvas.create_rectangle(x*z,y*z,(x+1)*z,(y+1)*z,fill='#558866',outline='')
        if self.display.get()=='Walls':
            # Mark hard wall cells only. Vehicles can have further restrictions
            # and a mech tests both ground tiles in its footprint.
            from world_review import Surface
            from types import SimpleNamespace
            surface=Surface(SimpleNamespace(adventure=a),self.world_id)
            for y in range(y0,y1):
                row=surface.row(y,x0,x1-x0,cities=composed,patches=show_patches)
                start=None
                for x,value in enumerate([*row,None],x0):
                    if value and tiles[value]['terrain']=='wall':
                        if start is None:start=x
                    elif start is not None:
                        self.canvas.create_rectangle(start*z,y*z,x*z,(y+1)*z,fill='#ff4040',stipple='gray50',outline='',tags='wall')
                        start=None
        for m in towns if composed else ():
            ox,oy=m['origin'];color='#ffff88' if m['id']==self.city else '#ffffff'
            if guides:
                self.canvas.create_rectangle(ox*z,oy*z,(ox+len(m['rows'][0]))*z,(oy+len(m['rows']))*z,outline=color,width=2)
                self.canvas.create_text(ox*z+3,oy*z+3,text=m['name'],fill=color,anchor='nw')
            if self.markers.get():
                for door in m['entrances']:
                    x=(ox+door['at'][0]/2)*z
                    y=(oy+door['at'][1]/2)*z
                    self.canvas.create_oval(x-3,y-3,x+3,y+3,fill='#80ddee',outline='#142029',tags='entrance')
        if guides and composed and a.get('schema_version',1)>=4:
            from living_world_editor import draw
            draw(self,world['id'],towns,z)
        from authoring_protection import rules
        for rule in rules(self.document):
            if rule['kind']=='world_region' and rule['world']==self.world_id:
                x,y,rw,rh=rule['rect']
                self.canvas.create_rectangle(x*z,y*z,(x+rw)*z,(y+rh)*z,outline='#32d5ed',dash=(4,3),width=2,tags='protected-region')
        if self.selection_rect:
            x,y,xx,yy=self.selection_rect;self.canvas.create_rectangle(x*z,y*z,(xx+1)*z,(yy+1)*z,outline='#ffdb6e',width=2)
        if self.problem_location and self.problem_location[0]==self.world_id:
            _,x,y=self.problem_location;cx,cy=x*z,y*z
            self.canvas.create_rectangle(cx-6,cy-6,cx+6,cy+6,outline='#ffdb6e',width=2,tags='problem-location')
            self.canvas.create_line(cx-12,cy,cx+12,cy,fill='#ffdb6e',tags='problem-location')
            self.canvas.create_line(cx,cy-12,cx,cy+12,fill='#ffdb6e',tags='problem-location')
        self.info.set(f"{world['name']} · {w} × {h} tiles · {len(a['jigsaws'])} jigsaws · {len(towns)} settlements")
        self.draw_hover();self.draw_overview(x0,y0,x1,y1)
    def pointer(self,e,start):
        if not all_worlds(self.adventure):raise EditorError('Create a world first.')
        z=int(self.zoom.get());p=(int(self.canvas.canvasx(e.x)//z),int(self.canvas.canvasy(e.y)//z));w,h=world_size(self.adventure,self.world_id)
        if not(0<=p[0]<w and 0<=p[1]<h):return
        composed=self.layer.get()=='Composed'
        tool=self.tool.get()
        if start and self.layer.get()=='Jigsaws' and tool in ('Tile','Erase patch','Paste'):
            self.layer.set('Terrain')
        if start:self.canvas.focus_set();self.city_skipped=False
        if self.tool.get()=='Select':
            if start:self.select_start=p
            if self.select_start:
                self.selection_rect=(min(p[0],self.select_start[0]),min(p[1],self.select_start[1]),max(p[0],self.select_start[0]),max(p[1],self.select_start[1]));self.draw()
            return
        if self.tool.get()=='Paste':
            if start and self.clipboard:
                from map_patterns import world_paste
                a=copy.deepcopy(self.document.adventure)
                world_paste(a,self.world_id,*p,self.clipboard,under_towns=not composed)
                self.owner.commit(a)
            return
        if start:
            if composed and self.tool.get() not in ('Move city','Play here'):
                for city in self.document.adventure['maps']:
                    ox,oy=city['origin']
                    if city['id'] in self.current_world()['cities'] and ox<=p[0]<ox+len(city['rows'][0]) and oy<=p[1]<oy+len(city['rows']):
                        self.city=city['id'];self.draw();self.info.set(city['name']+': double-click to edit its visible tiles in the local map. World brushes paint outside cities.');return
            if tool=='Play here':
                self.cancel()
                planet=f"planet-{all_worlds(self.adventure).index(self.current_world())+1}-" if 'worlds' in self.adventure else ''
                self.owner.parent.launch_player((f'world:{planet}sector-{p[0]//64}-{p[1]//64}',(p[0]%64)*2,(p[1]%64)*2))
                return
            self.stroke=copy.deepcopy(self.document.adventure);self.last=p
            if self.tool.get()=='Move city':
                self.drag=None
                for m in self.stroke['maps']:
                    ox,oy=m['origin']
                    if m['id'] in self.current_world(self.stroke)['cities'] and ox<=p[0]<ox+len(m['rows'][0]) and oy<=p[1]<oy+len(m['rows']):self.city=m['id'];self.drag=(p[0]-ox,p[1]-oy);break
        if self.stroke is None:return
        skipped_city=False
        if self.tool.get()=='Move city':
            if self.drag:
                m=next(m for m in self.stroke['maps'] if m['id']==self.city);m['origin']=[max(0,min(w-len(m['rows'][0]),p[0]-self.drag[0])),max(0,min(h-len(m['rows']),p[1]-self.drag[1]))]
        elif self.tool.get()=='Jigsaw':
            j=self.selected_jigsaw()
            if j:
                world=self.current_world(self.stroke);stamps=set(line(self.last[0]//8,self.last[1]//8,p[0]//8,p[1]//8))
                for x,y in stamps:world['pieces'][y][x]=j['id']
                # A new piece replaces prior fine paint in its footprint;
                # otherwise water/building patches conceal the new brush.
                set_patch(world,{(x,y):v for (x,y),v in patch_cells(world).items() if (x//8,y//8) not in stamps})
        else:
            cells=patch_cells(self.current_world(self.stroke))
            tile=next((t for t in self.stroke['tiles'] if t['id']==self.tile_id.get()),None)
            if tile is None:raise EditorError('Choose a tile in this world view first.')
            value=token(tile)
            for x,y in line(*self.last,*p):
                # A city supplies the visible terrain here. Do not silently
                # hide a water/tile stroke underneath it when dragging in
                # from outside; the city map has its own visible-tile brush.
                if composed and self.city_at((x,y)):skipped_city=True;continue
                if self.tool.get()=='Erase patch':cells.pop((x,y),None)
                else:cells[x,y]=value
            set_patch(self.current_world(self.stroke),cells)
        self.last=p;self.draw()
        if skipped_city:self.city_skipped=True;self.info.set('City tiles were left unchanged. Double-click the city to paint its local map.')
    def finish(self):
        if self.stroke is None:return
        a=self.stroke
        try:
            if self.drag:assign_city(a,self.city,world_id=self.world_id)
        finally:self.stroke=None;self.drag=None
        self.owner.commit(a)
        if getattr(self,'city_skipped',False):self.info.set('City tiles were left unchanged. Double-click the city to paint its local map.')
    def cancel(self):self.stroke=None;self.drag=None;self.draw()


class RuntimeWorldPreview:
    """Read-only crop of a compiled draft, using the editor's tile artwork."""
    def __init__(self,owner):
        self.owner=owner
        self.window=view_window(self,owner,'compiled-world','Runtime terrain')
        bar=ttk.Frame(self.window,padding=8)
        bar.pack(fill='x')
        ttk.Button(bar,text='Refresh from world view',command=lambda:owner.guard(owner.preview)).pack(side='right')
        self.info=tk.StringVar()
        ttk.Label(bar,textvariable=self.info).pack(side='left')
        canvas=ttk.Frame(self.window,padding=(8,0,8,8))
        canvas.pack(fill='both',expand=True)
        self.canvas=tk.Canvas(canvas,background='#263842',highlightthickness=0)
        scrollbar=ttk.Scrollbar(canvas,command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right',fill='y')
        horizontal=ttk.Scrollbar(canvas,orient='horizontal',command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=horizontal.set)
        horizontal.pack(side='bottom',fill='x')
        self.canvas.pack(fill='both',expand=True)

    def show(self,draft,result):
        x,y=result['at']
        rows=result['rows']
        world=get_world(draft.adventure,result['world'])
        self.info.set(f"{world['name']} · tile {x}, {y} · compiled draft" + (" · minute 0 before events" if 'minute' in result else ""))
        tiles={tile['id']:tile for tile in draft.adventure['tiles']}
        side=16
        self.canvas.delete('all')
        self.canvas.configure(scrollregion=(0,0,side*len(rows[0]),side*len(rows)))
        self.canvas.xview_moveto(0);self.canvas.yview_moveto(0)
        self.images={}
        for yy,row in enumerate(rows):
            for xx,value in enumerate(row):
                tile=tiles[value]
                if value not in self.images:
                    self.images[value]=self.owner.owner.tile_image(tile['sheet'],tile['graphic'],side)
                image=self.images[value]
                px,py=xx*side,yy*side
                if image:self.canvas.create_image(px,py,image=image,anchor='nw')
                else:self.canvas.create_rectangle(px,py,px+side,py+side,fill='#558866',outline='')
        for door in result['entrances'] if self.owner.markers.get() else ():
            px,py=8*(door['at'][0]-2*x),8*(door['at'][1]-2*y)
            self.canvas.create_oval(px-4,py-4,px+4,py+4,fill='#80ddee',outline='#142029',tags='entrance')
        self.result=result


@recoverable_forms
class JigsawEditor:
    shared_art = True
    def __init__(self,owner,jigsaw):
        self.owner=owner;self.document=owner.document;self.original=copy.deepcopy(jigsaw);self.jigsaw=copy.deepcopy(jigsaw);self.history=[];self.future=[];self.before=None;self.before_flip=None;self.paint_base=None;self.last=None;self.clipboard=None;self.start=None
        self.window=view_window(self,owner,'jigsaw',jigsaw['name'],jigsaw['id']);self.window.geometry('760x620')
        bar=ttk.Frame(self.window,padding=8);bar.pack(fill='x');self.name=tk.StringVar(value=jigsaw['name']);ttk.Entry(bar,textvariable=self.name).pack(side='left',fill='x',expand=True)
        for label,cb in [('Undo',self.undo),('Redo',self.redo),('Apply',self.apply)]:ttk.Button(bar,text=label,command=lambda f=cb:owner.guard(f)).pack(side='left')
        controls=ttk.Frame(self.window,padding=8);controls.pack(fill='x')
        self.tile=ttk.Combobox(controls,state='readonly',values=[t['id'] for t in owner.adventure['tiles']],width=28);self.tile.pack(side='left');selected=owner.owner.brush.curselection();self.tile.current(min(selected[0] if selected else 0,len(owner.adventure['tiles'])-1))
        ttk.Button(controls,text='Choose tile...',command=lambda:guard(self,self.choose_tile)).pack(side='left',padx=3)
        self.tool=tk.StringVar(value='Paint')
        ttk.Button(controls,text='Patterns...',command=lambda:guard(self,self.patterns)).pack(side='left',padx=3)
        from editor_canvas import CanvasZoom,DrawingTools
        self.zoom=tk.StringVar(value='40');self.zoom_control=CanvasZoom(controls,self.zoom,self.draw,steps=(8,16,24,32,40,48,64,96));self.zoom_control.pack(side='left',padx=6)
        self.drawing_tools=DrawingTools(self.window,self.tool,[('Jigsaw',[
            ('Paint','Paint','Drag to paint tiles.'),('Line','Line','Drag a straight line of tiles.'),
            ('Rectangle','Rectangle','Drag a filled rectangle.'),('Fill','Fill','Fill a connected area.'),
            ('Eyedropper','Pick tile','Pick the tile under the pointer.'),('Paste','Paste','Place a pattern from the Pattern Library.')])],lambda _:guard(self,self.finish))
        self.drawing_tools.pack(fill='x')
        self.native=bool(self.document.adventure.get('chi_native'))
        if self.native:
            native_bar=ttk.Frame(self.window,padding=(8,2));native_bar.pack(fill='x')
            self.preview_level=tk.StringVar(value=getattr(owner,'level',tk.StringVar(value='32')).get())
            self.preview_flip=tk.StringVar(value=getattr(owner,'flip',tk.StringVar(value='0')).get())
            for label,var,values in [('Terrain level',self.preview_level,[str(n) for n in range(0,128,16)]),('Orientation',self.preview_flip,['0','1','2','3'])]:
                ttk.Label(native_bar,text=label).pack(side='left',padx=4)
                choice=ttk.Combobox(native_bar,textvariable=var,values=values,state='readonly',width=5);choice.pack(side='left');choice.bind('<<ComboboxSelected>>',lambda _:self.draw())
            ttk.Button(native_bar,text='Convert to exact tiles',command=lambda:guard(self,self.convert_exact)).pack(side='left',padx=8)
            self.native_note=tk.StringVar();ttk.Label(self.window,textvariable=self.native_note,wraplength=700,padding=8).pack(fill='x')
        from editor_ui import flow_toolbar
        flow_toolbar(bar);flow_toolbar(controls)
        ttk.Label(self.window,text='Drag to draw. Right-click a cell to choose, create, clone or edit its tile.\nJigsaws remain 8 × 8 tiles, matching the game’s world format.',padding=8,wraplength=650).pack(side='bottom',fill='x')
        shell=ttk.Frame(self.window);shell.pack(fill='both',expand=True)
        self.canvas=tk.Canvas(shell,width=320,height=320,highlightthickness=0,background='#273b45',scrollregion=(0,0,320,320))
        sx=ttk.Scrollbar(shell,orient='horizontal',command=self.canvas.xview);sy=ttk.Scrollbar(shell,command=self.canvas.yview);sx.pack(side='bottom',fill='x');sy.pack(side='right',fill='y');self.canvas.pack(fill='both',expand=True);self.canvas.configure(xscrollcommand=sx.set,yscrollcommand=sy.set)
        self.canvas.bind('<Button-1>',lambda e:guard(self,lambda:self.paint(e,True)));self.canvas.bind('<B1-Motion>',lambda e:guard(self,lambda:self.paint(e,False)));self.canvas.bind('<ButtonRelease-1>',lambda _:guard(self,self.finish))
        self.canvas.bind('<Double-Button-1>',lambda e:guard(self,lambda:self.paint(e,True)))
        self.canvas.bind('<Button-3>',lambda e:guard(self,lambda:self.context(e)));self.window.bind('<Escape>',lambda _:self.cancel())
        self.zoom_control.attach(self.canvas);self.draw()
        self.draft=register(self,pending=lambda:self.jigsaw!=self.original or self.name.get()!=self.original['name'],
            apply=self.apply_pending,capture=self.capture_draft,restore=self.restore_draft,accept=self.accept_draft,priority=50)
        self.window.protocol('WM_DELETE_WINDOW',lambda:guard(self,self.close))
    def capture_draft(self):return dict(jigsaw=copy.deepcopy(self.jigsaw),original=copy.deepcopy(self.original),name=self.name.get(),history=copy.deepcopy(self.history),future=copy.deepcopy(self.future))
    def restore_draft(self,state):
        self.jigsaw=state['jigsaw'];self.original=state['original'];self.name.set(state['name']);self.history=state['history'];self.future=state['future'];self.draw()
    def accept_draft(self):self.original=copy.deepcopy(self.jigsaw)
    def displayed_rows(self):
        if not self.native:return self.jigsaw['rows']
        from chi_spatial import data,resolved_jigsaw,find
        value=data(self.document);pieces=value['world']['jigsaws'];old=find(pieces,self.jigsaw['id']);pieces[pieces.index(old)]=self.jigsaw
        return resolved_jigsaw(value,self.jigsaw['id'],int(self.preview_level.get()),int(self.preview_flip.get()))
    def make_exact(self):
        # Native join cells are selectors relative to the terrain level. A
        # literal tile brush captures the displayed result first, so painting
        # the chosen artwork never turns it into a different runtime tile.
        if self.native and (self.jigsaw.get('mode','terrain')!='absolute' or self.preview_flip.get()!='0'):
            rows=self.displayed_rows();self.jigsaw['rows']=rows;self.jigsaw['mode']='absolute';self.preview_flip.set('0')
    def convert_exact(self):
        self.finish();self.before=copy.deepcopy(self.jigsaw);self.make_exact();self.finish();self.draw()
    def close(self):
        from tkinter import messagebox
        if self.draft and self.draft.pending():
            answer=messagebox.askyesnocancel('Unfinished jigsaw','Apply changes before closing?',parent=self.window)
            if answer is None:return
            if answer:apply_draft(self)
        self.window.destroy()
    def draw(self):
        self.canvas.delete('all');tiles={t['id']:t for t in self.owner.adventure['tiles']}
        z=int(self.zoom.get());self.canvas.configure(scrollregion=(0,0,8*z,8*z))
        self.tile.configure(values=list(tiles))
        if self.tile.get() not in tiles:self.tile.current(0)
        if self.native:self.native_note.set('Exact tiles: painting and stamping use this artwork at every terrain level.' if self.jigsaw.get('mode')=='absolute' else 'Original terrain-relative join: preview uses the chosen terrain level and orientation. Painting converts this piece to exact tiles. Clone first to keep the original join.')
        for y,row in enumerate(self.displayed_rows()):
            for x,value in enumerate(row):
                tile=tiles.get(value)
                if tile is None:continue
                im=self.owner.owner.tile_image(tile['sheet'],tile['graphic'],z)
                if im:self.canvas.create_image(x*z,y*z,image=im,anchor='nw')
                self.canvas.create_rectangle(x*z,y*z,(x+1)*z,(y+1)*z,outline='#999999')
    def paint(self,e,start):
        z=int(self.zoom.get());p=int(self.canvas.canvasx(e.x)//z),int(self.canvas.canvasy(e.y)//z)
        if not(0<=p[0]<8 and 0<=p[1]<8):return
        tool=self.tool.get()
        if tool=='Eyedropper':self.tile.set(self.displayed_rows()[p[1]][p[0]]);return
        if start:
            self.before=copy.deepcopy(self.jigsaw);self.before_flip=self.preview_flip.get() if self.native else None
            self.make_exact();self.last=self.start=p
            # Retain the converted orientation throughout a drag. Re-resolving
            # the original selectors after make_exact resets the flip twice.
            self.paint_base=copy.deepcopy(self.jigsaw)
        if self.before is None:return
        if tool in ('Line','Rectangle'):self.jigsaw=copy.deepcopy(self.paint_base)
        if tool=='Fill':
            from world_editing import flood
            flood(self.jigsaw['rows'],*p,self.tile.get())
        elif tool=='Paste':
            if start and self.clipboard:
                if p[0]+len(self.clipboard[0])>8 or p[1]+len(self.clipboard)>8:self.cancel();raise EditorError('The complete pattern must fit in this 8 × 8 jigsaw.')
                for y,row in enumerate(self.clipboard):
                    for x,value in enumerate(row):
                        if value!=' ':self.jigsaw['rows'][p[1]+y][p[0]+x]=value
        else:
            points=((x,y) for y in range(min(self.start[1],p[1]),max(self.start[1],p[1])+1) for x in range(min(self.start[0],p[0]),max(self.start[0],p[0])+1)) if tool=='Rectangle' else line(*(self.start if tool=='Line' else self.last),*p)
            for x,y in points:self.jigsaw['rows'][y][x]=self.tile.get()
        self.last=p;self.draw()
    def cancel(self):
        if self.before is not None:
            self.jigsaw=self.before;self.before=None;self.paint_base=None
            if self.native and self.before_flip is not None:self.preview_flip.set(self.before_flip)
            self.before_flip=None;self.draw()
        else:self.tool.set('Paint')
    def choose_tile(self):return self.owner.owner.graphic_picker(choose=self.tile.set,selected=self.tile.get())
    def context(self,e):
        z=int(self.zoom.get());x,y=int(self.canvas.canvasx(e.x)//z),int(self.canvas.canvasy(e.y)//z)
        if not(0<=x<8 and 0<=y<8):return
        from construction_editor import tile_menu
        def assign(value):
            self.before=copy.deepcopy(self.jigsaw);self.make_exact();self.jigsaw['rows'][y][x]=value;self.tile.set(value);self.finish();self.draw()
        self.finish()
        # Supply the resolved and still-unsaved neighbourhood, rather than the
        # stored offset indices or an older draft, to the seam editor.
        rows=copy.deepcopy(self.displayed_rows())
        tile_menu(self,self.owner.owner,rows[y][x],assign,e,lambda:dict(world_neighbourhood=rows,name=self.name.get(),at=[x,y]))
    def patterns(self):
        view=self.owner.owner.patterns();view.target=self;view.info.set('Save this jigsaw as a pattern, or use an existing pattern up to 8 × 8.');return view
    def use_pattern(self,rows,name='Pattern',overlay=False):
        from map_patterns import check_rows
        check_rows(self.document,rows)
        if len(rows)>8 or len(rows[0])>8:raise EditorError('Choose a pattern no larger than 8 × 8 tiles for a jigsaw.')
        self.clipboard=copy.deepcopy(rows);self.tool.set('Paste');self.window.lift()
    def save_pattern(self):
        from map_patterns import save_pattern
        self.finish();f=Form(self,'Save jigsaw pattern');f.field('name',self.name.get());f.submit(lambda v:save_pattern(self.document,self.displayed_rows(),v['name']));return f
    def finish(self):
        if self.before is not None and self.before!=self.jigsaw:self.history.append(self.before);self.future=[]
        self.before=None;self.before_flip=None;self.paint_base=None
        from editor_session import publish_art
        publish_art(self)
    def undo(self):
        if hasattr(self.window,'workspace'):return self.window.workspace.edit_history(False)
        self.finish()
        if self.history:self.future.append(self.jigsaw);self.jigsaw=self.history.pop();self.draw()
    def redo(self):
        if hasattr(self.window,'workspace'):return self.window.workspace.edit_history(True)
        if self.future:self.history.append(self.jigsaw);self.jigsaw=self.future.pop();self.draw()
    def apply_pending(self):
        a=copy.deepcopy(self.owner.document.adventure);old=next(j for j in a['jigsaws'] if j['id']==self.original['id'])
        if old!=self.original:raise EditorError('This jigsaw changed while the dialog was open. Reopen it.')
        self.jigsaw['name']=self.name.get();a['jigsaws'][a['jigsaws'].index(old)]=self.jigsaw;self.owner.owner.commit(a)
    def apply(self):apply_draft(self);self.window.destroy()
