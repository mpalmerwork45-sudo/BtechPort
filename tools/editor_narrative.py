"""Browse and edit story connections, then run selected scenes in the player."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk
import uuid

from app_runtime import binary, prepare_original
from authoring_contract import read_json
from authoring_service import revision
from campaign_routes import REPORT, run_routes, validate
from editor_model import EditorError, needs_original
from editor_problems import navigate
from editor_session import guard, scope_of
from editor_tasks import signature, snapshot
from editor_ui import flow_toolbar
from editor_workspace import open_view, view_window, workspace_of
from editor_recovery import recoverable_forms
from event_editing import connect, edges
from narrative_context import NarrativeContext, STORY, branch_title


@recoverable_forms
class Narrative:
    def __init__(self, owner):
        self.owner = owner
        self.scope = scope_of(owner)
        self.workspace = workspace_of(owner)
        self.window = view_window(self, owner, 'narrative', 'Narrative')
        self.status = tk.StringVar()
        self.search = tk.StringVar()
        self.selected = None
        self.plan = None
        self.job = None
        self.result = None
        self.result_stamp = None
        self.record_rows = {}
        self.connected_rows = {}
        self.result_rows = {}

        self.tabs = ttk.Notebook(self.window)
        self.tabs.pack(fill='both', expand=True, padx=6, pady=(4, 0))
        self.story_tab = ttk.Frame(self.tabs, padding=5)
        self.routes_tab = ttk.Frame(self.tabs, padding=5)
        self.tabs.add(self.story_tab, text='Story and links')
        self.tabs.add(self.routes_tab, text='Route checks')

        top = ttk.Frame(self.story_tab)
        top.pack(fill='x')
        ttk.Label(top, text='Find').pack(side='left', padx=(0, 4))
        self.search_box = ttk.Entry(top, textvariable=self.search, width=22)
        self.search_box.pack(side='left', padx=(0, 6))
        self.search.trace_add('write', lambda *_: self.draw_records())
        self.button(top, 'Edit', self.edit)
        self.button(top, 'Change branch…', self.change_branch)
        self.button(top, 'Graph', self.graph)
        self.button(top, 'Test routes', self.select_event_routes)
        flow_toolbar(top)

        panes = ttk.Panedwindow(self.story_tab, orient='horizontal')
        panes.pack(fill='both', expand=True, pady=(4, 0))
        listing = ttk.Frame(panes)
        right = ttk.Frame(panes, padding=(6, 0, 0, 0))
        panes.add(listing, weight=2)
        panes.add(right, weight=3)
        self.records = self.table(listing, ('id',), ('ID',), heading='Story record', widths=(132, 118))
        self.records.bind('<<TreeviewSelect>>', self.select_row)
        self.records.bind('<Double-1>', lambda _: guard(self, self.edit))

        self.story = self.text_panel(right, height=8)
        self.connected = self.table(right, ('relation',), ('Connection',),
                                    heading='Linked object ID', widths=(155, 135))
        self.connected.bind('<Double-1>', lambda _: guard(self, self.open_connected))
        self.connected.bind('<Return>', lambda _: guard(self, self.open_connected))
        self.connected.bind('<<TreeviewSelect>>', self.describe_link)
        self.make_routes()
        note = ttk.Label(self.window, textvariable=self.status, padding=(8, 4))
        note.pack(fill='x')
        note.bind('<Configure>', lambda event: note.configure(wraplength=max(200, event.width - 16)))
        self.window.bind('<Destroy>', self.on_destroy, add='+')
        self.refresh()

    def button(self, parent, title, action):
        result = ttk.Button(parent, text=title, command=lambda: guard(self, action, publish=False))
        result.pack(side='left', padx=(0, 5), pady=2)
        return result

    def table(self, parent, columns, headings, *, heading, widths, select='browse', height=7):
        frame = ttk.Frame(parent)
        frame.pack(fill='both', expand=True)
        table = ttk.Treeview(frame, columns=columns, show='tree headings', selectmode=select, height=height)
        for key, title, width in zip(('#0', *columns), (heading, *headings), widths):
            table.heading(key, text=title)
            table.column(key, width=width, minwidth=55)
        y = ttk.Scrollbar(frame, command=table.yview)
        x = ttk.Scrollbar(frame, orient='horizontal', command=table.xview)
        y.pack(side='right', fill='y')
        x.pack(side='bottom', fill='x')
        table.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        table.pack(fill='both', expand=True)
        return table

    def text_panel(self, parent, height):
        frame = ttk.Frame(parent)
        frame.pack(fill='x', pady=(0, 5))
        panel = tk.Text(frame, height=height, width=21, wrap='word', state='disabled', font='TkDefaultFont', padx=6, pady=5)
        scroll = ttk.Scrollbar(frame, command=panel.yview)
        scroll.pack(side='right', fill='y')
        panel.configure(yscrollcommand=scroll.set)
        panel.pack(fill='both', expand=True)
        return panel

    def text(self, panel, text):
        panel.configure(state='normal')
        panel.delete('1.0', 'end')
        panel.insert('1.0', text)
        panel.configure(state='disabled')

    @property
    def document(self):
        return self.scope.document

    def show_error(self, error):
        self.status.set(str(error))

    def refresh(self):
        self.context = NarrativeContext(self.document)
        if self.selected not in self.context.records:
            self.selected = ('events', self.document.adventure['start']['event'])
        self.draw_records()
        self.draw_story()
        self.draw_results()

    def draw_records(self):
        query = self.search.get().casefold().split()
        self.records.delete(*self.records.get_children())
        self.record_rows = {}
        for key, row in sorted(self.context.records.items(), key=lambda pair: (pair[0][0], pair[1]['title'].casefold(), pair[0][1])):
            if row['collection'] not in STORY:
                continue
            kind = STORY[row['collection']]
            match = f"{row['id']} {kind} {row['title']} {row['value'].get('text', '')}".casefold()
            if not all(word in match for word in query):
                continue
            item = self.records.insert('', 'end', text=row['title'], values=(row['id'],))
            self.record_rows[item] = key
            if key == self.selected:
                self.records.selection_set(item)
                self.records.see(item)

    def select_row(self, _):
        selected = self.records.selection()
        if selected and selected[0] in self.record_rows:
            self.selected = self.record_rows[selected[0]]
            self.draw_story()

    def select_object(self, collection, identity):
        key = (collection, identity)
        if key not in self.context.records:
            raise EditorError('This story record is absent from the current draft.')
        self.selected = key
        self.search.set('')
        self.draw_story()
        self.tabs.select(self.story_tab)

    def draw_story(self):
        self.connected.delete(*self.connected.get_children())
        self.connected_rows = {}
        if self.selected not in self.context.records:
            self.text(self.story, 'Select a story record.')
            return
        self.text(self.story, self.context.describe(self.selected))
        for direction, field, key in self.context.links[self.selected]:
            item = self.connected.insert('', 'end', text=key[1], values=(f'{direction} {field}',))
            self.connected_rows[item] = key

    def open_connected(self):
        selected = self.connected.selection()
        if selected:
            self.select_object(*self.connected_rows[selected[0]])

    def describe_link(self, _):
        selected = self.connected.selection()
        if selected and selected[0] in self.connected_rows:
            key = self.connected_rows[selected[0]]
            self.status.set(f"{key[1]} · {self.context.records[key]['title']}")

    def edit(self):
        row = self.context.records.get(self.selected)
        if not row:
            return
        collection, identity = self.selected
        if collection in ('objectives', 'world_events'):
            self.owner.edit_adventure()
            maps = self.owner.map_editor
            if collection == 'objectives':
                editor = maps.event_graph().objectives()
                index = next(i for i, obj in enumerate(self.document.adventure['objectives']) if obj['id'] == identity)
                editor.listing.selection_clear(0, 'end')
                editor.listing.selection_set(index)
                editor.listing.see(index)
                return editor.edit(False)
            editor = maps.missions()
            editor.select_page('world_events')
            return editor.edit('world_events', identity=identity)
        self.locate(dict(object_id=identity, field_path=f'$.{collection}[{identity}]', message=row['title']))

    def graph(self):
        if self.selected and self.selected[0] == 'events':
            return self.edit()
        self.owner.edit_adventure()
        return self.owner.map_editor.event_graph()

    def change_branch(self):
        if not self.selected or self.selected[0] != 'events':
            raise EditorError('Select an event with an outgoing branch.')
        return self.branch_form(self.selected[1])

    def branch_form(self, event_id):
        from adventure_editor import Form

        self.scope.apply_pending()
        self.refresh()
        self.select_object('events', event_id)
        source = event_id
        event = self.context.records[self.selected]['value']
        outputs = dict(edges(event))
        if not outputs:
            raise EditorError('This event has no outgoing branch.')
        branches = {f'{branch_title(event, key)} [{key}]': key for key in outputs}
        destinations = {}
        for (kind, identity), row in self.context.records.items():
            if kind == 'events':
                title = row['title'].split('\n')[0][:52]
                destinations[f'{identity}  ·  {title}'] = identity
        labels = {identity: name for name, identity in destinations.items()}
        branch = next((name for name, key in branches.items() if key == 'choice 1'), next(iter(branches)))
        form = Form(self, 'Change event branch')
        form.field('branch', branch, list(branches), label='Output')
        form.field('destination', labels[outputs[branches[branch]]], sorted(destinations), label='Destination event')

        def show_destination(*_):
            key = branches.get(form.values['branch'].get())
            if key is not None:
                form.values['destination'].set(labels[outputs[key]])

        form.values['branch'].trace_add('write', show_destination)

        def apply(values):
            if values['branch'] not in branches or values['destination'] not in destinations:
                raise EditorError('Select an existing output and destination event.')
            with self.document.command('Change event branch'):
                connect(self.document, source, branches[values['branch']], destinations[values['destination']])
                self.document.validate()
            self.refresh()
            self.status.set('Branch updated. Select its routes to play the revised scene.')

        form.submit(apply)
        return form

    def make_routes(self):
        bar = ttk.Frame(self.routes_tab)
        bar.pack(fill='x')
        self.button(bar, 'Open plan…', self.open_plan)
        self.button(bar, 'Run selected', self.run_selected)
        self.button(bar, 'Compare from start', lambda: self.run_selected(compare=True))
        self.button(bar, 'Cancel', self.cancel)
        flow_toolbar(bar)
        self.plan_label = tk.StringVar(value='Open a campaign route plan to test a scene.')
        note = ttk.Label(self.routes_tab, textvariable=self.plan_label, padding=(0, 4))
        note.pack(fill='x')
        self.cases = self.table(self.routes_tab, ('checkpoint', 'status'), ('Checkpoint', 'Result'),
                                heading='Route', widths=(240, 112, 105), select='extended', height=6)
        self.cases.bind('<Double-1>', lambda _: guard(self, self.open_case))
        actions = ttk.Frame(self.routes_tab)
        actions.pack(fill='x', pady=(4, 2))
        self.button(actions, 'Open finding', self.open_finding)
        self.button(actions, 'Play from checkpoint', self.play_checkpoint)
        flow_toolbar(actions)
        self.findings = self.table(self.routes_tab, ('message',), ('First failure or difference',),
                                   heading='Route', widths=(100, 250), height=4)
        self.findings.bind('<Double-1>', lambda _: guard(self, self.open_finding))
        self.findings.bind('<Return>', lambda _: guard(self, self.open_finding))

    def open_plan(self, path=None):
        if self.job:
            raise EditorError('Wait for the campaign route run to finish.')
        path = path or filedialog.askopenfilename(parent=self.workspace.window, title='Open campaign route plan',
                                                  filetypes=[('JSON', '*.json')])
        if not path:
            return
        path = Path(path)
        plan = read_json(path)
        validate(plan)
        self.plan = plan
        self.result = None
        self.result_stamp = None
        self.plan_label.set(path.name + ' · Ctrl or Shift to select multiple routes')
        self.draw_results()
        self.tabs.select(self.routes_tab)

    def select_event_routes(self):
        if not self.plan or not self.selected or self.selected[0] != 'events':
            raise EditorError('Open a route plan and select its starting event.')
        keys = [case['id'] for case in self.plan['cases'] if case.get('event') == self.selected[1]]
        if not keys:
            raise EditorError('The plan has no routes assigned to this event.')
        self.cases.selection_set(keys)
        self.cases.see(keys[0])
        self.tabs.select(self.routes_tab)

    def draw_results(self):
        if self.plan is None:
            return
        selected = self.cases.selection()
        self.cases.delete(*self.cases.get_children())
        self.findings.delete(*self.findings.get_children())
        self.result_rows = {}
        results = {case['id']: case for case in (self.result or {}).get('cases', [])}
        older = self.result is not None and self.result_stamp != signature(self.scope)
        for case in self.plan['cases']:
            key = case['id']
            result = results.get(key, {})
            status = result.get('status', 'not_run').replace('_', ' ').capitalize()
            if result and older:
                status += ' (earlier draft)'
            elif status == 'Passed' and result.get('comparison', {}).get('status') == 'matched':
                status = 'Matched'
            self.cases.insert('', 'end', iid=key, text=case.get('name', key), values=(case['checkpoint'], status))
            if key in selected:
                self.cases.selection_add(key)
            diagnostic = result.get('comparison', {}).get('first_difference') or next(iter(result.get('diagnostics', [])), None)
            if diagnostic:
                item = self.findings.insert('', 'end', text=key, values=(diagnostic['message'],))
                self.result_rows[item] = diagnostic

    def run_selected(self, compare=False):
        if self.job:
            raise EditorError('A campaign route run is already in progress.')
        ids = self.cases.selection()
        if self.plan is None or not ids:
            raise EditorError('Open a plan and select one or more routes.')
        candidate = snapshot(self.scope)
        stamp = signature(self.scope)
        plan = self.plan
        output = self.workspace.state_dir / 'campaign-runs' / uuid.uuid4().hex
        settings = dict(self.owner.settings)
        self.status.set('Playing the selected routes…')

        def work(cancelled):
            if needs_original(candidate.manifest):
                prepare_original(settings)
            resources = {key: settings[key] for key in ('data', 'dialogue-data', 'combat-data', 'world-data') if settings.get(key)}
            runner = candidate.validator.with_name('btp-author-playtest' + candidate.validator.suffix)
            if not runner.is_file():
                runner = binary('btp-author-playtest')
            return run_routes(candidate, plan, output, runner, resources,
                              case_ids=ids, compare=compare, cancelled=cancelled.is_set)

        def done(report):
            self.job = None
            self.result = report
            self.result_stamp = stamp
            self.draw_results()
            previous = ' Results describe an earlier draft.' if stamp != signature(self.scope) else ''
            self.status.set(f"Route checks {report['status']} ({len(ids)} selected).{previous}")
            self.workspace.log('Campaign route report ' + str(output / 'report.json'))

        def failed(error):
            if output.joinpath('report.json').is_file():
                retained = read_json(output / 'report.json')
                if retained.get('format') == REPORT:
                    done(retained)
                    return
            self.job = None
            self.show_error(error)

        self.job = self.workspace.tasks.submit('Run campaign routes', self, work, done, failed)
        return self.job

    def open_case(self):
        selected = self.cases.selection()
        if len(selected) == 1 and self.plan:
            case = next(case for case in self.plan['cases'] if case['id'] == selected[0])
            if case.get('event'):
                self.select_object('events', case['event'])

    def open_finding(self):
        selected = self.findings.selection()
        if selected:
            if revision(snapshot(self.scope)) != self.result['revision']:
                raise EditorError('The report is from an earlier draft. Run the selected routes again.')
            self.locate(self.result_rows[selected[0]])

    def locate(self, detail):
        problem = dict(detail, owner=self.owner, scope=self.scope, document=self.document)
        if not navigate(self.workspace, problem):
            self.status.set('No editor location is available for this record.')

    def play_checkpoint(self):
        cases = self.cases.selection()
        if not self.result or len(cases) != 1:
            raise EditorError('Run a route, then select one route to play its checkpoint.')
        if revision(snapshot(self.scope)) != self.result['revision']:
            raise EditorError('The checkpoint is from an earlier draft. Run this route again.')
        record = next((case for case in self.result['cases'] if case['id'] == cases[0]), None)
        checkpoint = self.result['checkpoints'].get(record['checkpoint'], {}) if record else {}
        save = checkpoint.get('save')
        if not save:
            raise EditorError('The route has no retained checkpoint yet.')
        return self.workspace.play_session.start(self.scope, checkpoint=Path(save['file']))

    def cancel(self):
        if self.job:
            self.job.cancelled.set()
            self.status.set('Stopping route checks…')

    def on_destroy(self, event):
        if event.widget == self.window:
            self.cancel()


def open_narrative(owner, event=None):
    view = open_view(owner, 'narrative', lambda: Narrative(owner))
    if event:
        view.select_object('events', event)
    return view
