"""Explicit migration of compatible project revisions; never edit an old save."""
import copy,hashlib,json,re,struct,subprocess,tempfile,zlib
from pathlib import Path
from chi_import import output_path,publish
from editor_model import EditorError,ProjectDocument,references,needs_original,run_validator

def native_dialogue_append(old,new):
    """One explicit native compatibility update, never a gameplay remap.
    v25 appends two terminal presentation strings. Existing text, font, all
    other runtime bytes and every serialized ordinal must remain unchanged.
    """
    files=references(old.manifest)
    if files!=references(new.manifest):raise EditorError('Native migration changes resource declarations.')
    for name in files:
        if name!='chi/talk-data.bin' and old.snapshot[name]!=new.snapshot[name]:raise EditorError('Native migration changes gameplay/project content: '+name)
    a,b=old.snapshot['chi/talk-data.bin'],new.snapshot['chi/talk-data.bin']
    if a[:4]!=b'BTTA' or b[:4]!=b'BTTA' or struct.unpack_from('<H',a,6)[0]!=373 or struct.unpack_from('<H',b,6)[0]!=375:
        raise EditorError('Native migration supports only the v24-to-v25 endgame text append.')
    old_base,new_base=72+4*373,72+4*375;old_size,new_size=struct.unpack_from('<H',a,4)[0],struct.unpack_from('<H',b,4)[0]
    if a[8:old_base]!=b[8:old_base] or a[old_base:old_base+old_size]!=b[new_base:new_base+old_size] or a[-2048:]!=b[-2048:] or new_size<=old_size:
        raise EditorError('Native dialogue append changes existing text, source tags or font.')
    return ['Only two endgame presentation strings appended; every earlier native string/font is unchanged.',
            'All maps, scripts, units, rules and other runtime files are byte-identical.']

def compatible(old,new):
    """Preserve every existing ordinal and rule; permit presentation edits and
    append-only definitions. Reject ambiguous remaps rather than guessing."""
    for key in ('package_id','requires','startup','rules_profile','gameplay','save_policy'):
        if old.manifest.get(key)!=new.manifest.get(key):raise EditorError(f'Migration changes {key}.')
    if old.manifest.get('requires')=='chi-local-dos-1.03':return native_dialogue_append(old,new)
    if old.adventure is None or new.adventure is None:raise EditorError('Migration currently supports authored adventures only.')
    if old.adventure.get('schema_version')!=new.adventure.get('schema_version'):
        raise EditorError('Campaign format upgrades require a new campaign. Keep the original package for this save; capacity and discovery state cannot be migrated by relabelling its fingerprint.')
    def equal(a,b,label):
        if a!=b:raise EditorError(f'Incompatible {label}; existing IDs, order and gameplay rules must be retained.')
    def strip(value,fields):return {k:v for k,v in value.items() if k not in fields}
    def prefix(a,b,label,fields=()):
        if len(b)<len(a):raise EditorError(f'Migration removes {label}.')
        for i,v in enumerate(a):equal(strip(v,fields) if isinstance(v,dict) else v,strip(b[i],fields) if isinstance(v,dict) else b[i],f'{label}[{i}]')
    for key in ('rules','services'):equal(old.content.get(key),new.content.get(key),key)
    # Presentation IDs may be changed, but weapon/ammo/equipment handles are
    # ordinal inside mutable instance records and therefore remain prefixes.
    for key in ('weapons','ammunition','equipment','mechs'):
        prefix(old.content.get(key,[]),new.content.get(key,[]),key,('name','presentation') if key=='mechs' else ('name',))
    a,b=copy.deepcopy(old.adventure),copy.deepcopy(new.adventure)
    # Unused objective slots in an old payload are zero (inactive). An
    # appended active assignment would silently disappear after migration.
    for objective in b.get('objectives',[])[len(a.get('objectives',[])):]:
        if objective.get('initial','inactive')!='inactive':
            raise EditorError('Appended objectives must start inactive to preserve saved progress.')
    for key,fields in (('people',('name','image')),('events',('text','labels','image','portrait')),('flags',()),('objectives',('title','text'))):
        prefix(a.pop(key,[]),b.pop(key,[]),key,fields)
    for tile in a.get('tiles',[]):
        for key in ('sheet','graphic','color'):tile.pop(key,None)
    for tile in b.get('tiles',[]):
        for key in ('sheet','graphic','color'):tile.pop(key,None)
    for doc in (a,b):
        for scene in doc.get('maps',[]):
            scene.pop('name',None)
            for door in scene.get('entrances',[]):door.pop('name',None);door.pop('image',None)
    equal(a,b,'map topology, encounters or starting party')
    equal(old.manifest.get('scripts',[]),new.manifest.get('scripts',[]),'script declarations')
    for script in old.manifest.get('scripts',[]):equal(old.snapshot[script['file']],new.snapshot[script['file']],'script source')
    if old.manifest.get('presentation'):
        a=json.loads(old.snapshot[old.manifest['presentation']]);b=json.loads(new.snapshot[new.manifest['presentation']])
        # Formation and combat inputs are gameplay. Indexed pixels/sounds are
        # replaceable presentation; the destination parser checks their limits.
        fields=('palette','font','tiles','sprites','portraits','sounds')
        equal(strip(a,fields),strip(b,fields),'independent rules/formation')
    return ['Existing unit, weapon, person, event and flag ordinals preserved.',
            'Map topology, encounters, rules and script source unchanged.',
            'Presentation changes and appended definitions accepted.']

def stage_project(doc,folder):
    # SOURCE.json is an editor format. Give the validator and the player
    # the same compiled bytes, even when the source changes during a check.
    if doc.dirty:raise EditorError('Save project edits before migrating a save.')
    doc.unchanged_on_disk()
    folder.mkdir()
    doc.stage(folder)
    match=re.search(r'SHA-256 ([0-9a-f]{64})',run_validator(doc.validator,folder))
    if not match:raise EditorError('Validator did not return a content digest.')
    return bytes.fromhex(match[1])

def check_save(doc,folder,settings,path):
    command=[str(Path(settings['player']).resolve()),'--headless','--project',str(folder),'--load',str(path)]
    if needs_original(doc.manifest):
        for key in ('data','dialogue-data','combat-data','world-data'):
            if not settings.get(key):raise EditorError('Configure original resources in Player setup for this game.')
            command.extend(['--'+key,str(Path(settings[key]).resolve())])
    result=subprocess.run(command,capture_output=True,text=True,timeout=30)
    if result.returncode:raise EditorError(result.stderr.strip() or 'Player rejected the save.')
    return json.loads(result.stdout)

def migrate(old,new,source,target,settings):
    source,target=Path(source),output_path(target)
    if target.exists() or target.is_symlink():raise EditorError('Choose a new save filename; migration never overwrites saves.')
    if source.is_symlink() or not source.is_file():raise EditorError('Choose a regular saved-game file.')
    # Use the catalogue's 64 KiB ceiling and read once. A quicksave can be
    # replaced while the player is validating it. Never repair a bad CRC or
    # report the hash of a different generation of that slot.
    with source.open('rb') as file:original=file.read(65537)
    if not 184<=len(original)<=65536 or original[:4]!=b'BTG1':raise EditorError('Expected a project save (BTG1).')
    with tempfile.TemporaryDirectory(prefix='btp-migrate-') as tmp:
        root=Path(tmp)
        old_digest=stage_project(old,root/'old')
        if original[80:112]!=old_digest:raise EditorError('The supplied old project does not match this save.')
        new_digest=stage_project(new,root/'new')
        checks=compatible(old,new)
        seed=root/'source.btp';seed.write_bytes(original)
        before=check_save(old,root/'old',settings,seed)
        data=bytearray(original)
        data[48:80]=new.manifest['content_version'].encode('ascii').ljust(32,b'\0')
        data[80:112]=new_digest
        struct.pack_into('<I',data,8,zlib.crc32(data[16:]))
        candidate=root/'candidate.btp';candidate.write_bytes(data)
        after=check_save(new,root/'new',settings,candidate)
        if any(before[k]!=after[k] for k in ('state_digest','tick','credits')):
            raise EditorError('Migration changed progress unexpectedly.')
        old.unchanged_on_disk()
        new.unchanged_on_disk()
    report=dict(source=str(source.resolve()),destination=str(target.resolve()),
                source_sha256=hashlib.sha256(original).hexdigest(),
                target_sha256=hashlib.sha256(data).hexdigest(),checks=checks,
                tick=after['tick'],credits=after['credits'])
    # Publish only a complete copy, never replacing a slot created mid-check.
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.btp-save-',dir=target.parent) as tmp:
        candidate=Path(tmp)/'checked.btp';candidate.write_bytes(data)
        publish(candidate,target)
    return report

def dialog(editor):
    from tkinter import filedialog,messagebox
    editor.apply_form();editor.document.save()
    root=filedialog.askdirectory(title='Old project snapshot used by the save',parent=editor.window)
    if not root:return
    source=filedialog.askopenfilename(title='Old project save',filetypes=[('Project save','*.btp')],parent=editor.window)
    if not source:return
    target=filedialog.asksaveasfilename(title='New migrated save copy',defaultextension='.btp',parent=editor.window)
    if not target:return
    report=migrate(ProjectDocument(Path(root),editor.validator),editor.document,source,target,editor.settings)
    editor.status.set('Migrated save copy: '+str(target))
    messagebox.showinfo('Save migrated','Saved a validated copy.\n'+ '\n'.join(report['checks']),parent=editor.window)

if __name__=='__main__':
    import argparse
    from app_runtime import settings,binary
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('old-project','new-project','save','output'):p.add_argument('--'+arg,required=True,type=Path)
    args=p.parse_args()
    try:print(json.dumps(migrate(ProjectDocument(args.old_project,binary('btp-project')),ProjectDocument(args.new_project,binary('btp-project')),args.save,args.output,settings()),indent=2))
    except (EditorError,OSError,ValueError) as exc:p.exit(1,str(exc)+'\n')
