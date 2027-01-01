"""Campaign settings are ordinary project edits, never launcher preferences."""
import tkinter as tk
from tkinter import ttk

from editor_model import EditorError
from editor_session import guard, scope_of
from editor_tasks import snapshot, signature
from editor_workspace import open_view, view_window, workspace_of
from gameplay import LEGACY, UPDATED, configure, profile


def open_gameplay(owner):
    return open_view(owner, 'gameplay', lambda: Gameplay(owner))


# Values follow the Space menu order. Display strings do not enter the package.
OPTIONS = (
    ('rules_profile', 'Available rules', {LEGACY: 'Legacy', UPDATED: 'Legacy and Enhanced'}),
    ('combat_default', 'Starting combat rules', {'legacy': 'Legacy', 'enhanced': 'Enhanced'}),
    ('allow_combat_change', 'Switch in Settings', {1: 'Allowed', 0: 'Locked'}),
    ('movement_steps', 'Walking distance', {1: 'One step', 2: 'Two steps', 4: 'Four steps'}),
    ('combat_speed', 'Combat speed', dict(enumerate(('Fastest', 'Faster', 'Normal', 'Slower', 'Slowest', 'Keypress')))),
    ('outtakes', 'Combat outtakes', dict(enumerate(('Very frequently', 'Frequently', 'Infrequently'))))
)


class Gameplay:
    def __init__(self, owner):
        from chi_editor import wrap_labels
        self.owner = owner
        self.scope = scope_of(owner)
        self.workspace = workspace_of(owner)
        self.window = view_window(self, owner, 'gameplay', 'Campaign rules')
        self.status, self.heading = tk.StringVar(), tk.StringVar()
        self.controls = {}
        ttk.Label(self.window, text='Campaign rules', style='Title.TLabel', padding=(14, 10)).pack(anchor='w')
        header = ttk.Label(self.window, textvariable=self.heading, padding=(14, 0), wraplength=480)
        header.pack(fill='x')
        bar = ttk.Frame(self.window, padding=(14, 10))
        bar.pack(side='bottom', fill='x')
        self.reset_button = ttk.Button(bar, text='Inherit game defaults', command=lambda: self.change('inherit'))
        self.reset_button.pack(side='left')
        ttk.Button(bar, text='Check draft', command=lambda: guard(self, self.inspect)).pack(side='left', padx=8)
        status = ttk.Label(self.window, textvariable=self.status, padding=(14, 4), wraplength=480)
        status.pack(side='bottom', fill='x')
        form = ttk.Frame(self.window, padding=14)
        form.pack(fill='x')
        form.columnconfigure(1, weight=1)
        for i, (key, title, labels) in enumerate(OPTIONS):
            ttk.Label(form, text=title).grid(row=i, column=0, sticky='w', padx=(0, 14), pady=4)
            control = ttk.Combobox(form, values=list(labels.values()), width=23, state='readonly')
            control.grid(row=i, column=1, sticky='ew', pady=4)
            control.bind('<<ComboboxSelected>>', lambda _, k=key, c=control, v=labels:
                         self.change(k, list(v)[c.current()]) if c.current() >= 0 else None)
            self.controls[key] = control
        hint = ttk.Label(self.window, padding=(14, 0), wraplength=480,
                         text='Selections update the draft immediately. Undo reverses each change. '
                              'Keep the previous package to play its saves. Loading keeps saved settings.')
        hint.pack(fill='x')
        wrap_labels(self.window, [header, status, hint])
        self.refresh()
        self.inspect()

    def show_error(self, error):
        self.status.set(str(error))

    def refresh(self):
        self.document = self.scope.document
        manifest = self.document.manifest
        imported = manifest['startup'] == 'chi-import-v1'
        updated = manifest['rules_profile'] == UPDATED
        settings = dict(rules_profile=manifest['rules_profile'], movement_steps=1, combat_speed=2, outtakes=0,
                        combat_default='enhanced' if updated else 'legacy', allow_combat_change=int(updated))
        settings.update(manifest.get('gameplay', {}))
        for key, _, labels in OPTIONS:
            control = self.controls[key]
            locked = (key == 'rules_profile' and imported) or (key in ('combat_default', 'allow_combat_change') and not updated)
            control.configure(state='disabled' if locked else 'readonly')
            control.set(labels[settings[key]])
        self.reset_button.configure(state='normal' if 'gameplay' in manifest else 'disabled')
        self.heading.set(manifest['title'] + ('   /   Imported edition fixes the available rules.' if imported else '') +
                         ('\nCustom new-game settings' if 'gameplay' in manifest else '\nUsing game defaults'))
        self.status.set('Check draft to see the engine’s resolved settings.')

    def change(self, key, value=None):
        def edit():
            if key == 'inherit':
                changes = dict(gameplay='inherit')
            elif key == 'rules_profile':
                if value == self.document.manifest[key]:
                    return
                changes = dict(rules_profile=value)
                if value == LEGACY and 'gameplay' in self.document.manifest:
                    changes['gameplay'] = dict(combat_default='legacy', allow_combat_change=0)
            else:
                changes = dict(gameplay={key: value})
            with self.document.command('Change campaign rules'):
                configure(self.document, changes)
            self.refresh()
            self.status.set('Draft updated. Save or Play to use these settings.')
        guard(self, edit, publish=False)

    def inspect(self):
        candidate, stamp = snapshot(self.scope), signature(self.scope)

        def done(result):
            if stamp != signature(self.scope):
                return
            self.status.set('Checked by the player loader. ' + result['combat_default'].title() +
                            ' combat, ' + ('switchable' if result['allow_combat_change'] else 'locked') +
                            '. ' + ('Native BLD scripts. ' if result['native_bld'] else '') +
                            ('Quest bridge enabled. ' if result['bridge'] else '') +
                            f"{result['lua_scripts']} Lua scripts. Saves require this exact revision.")

        def failed(error):
            if stamp == signature(self.scope):
                raise EditorError(str(error))
        self.workspace.tasks.submit('Check campaign rules', self, lambda cancel: profile(candidate, cancel),
                                    done, failed, quiet=True)
