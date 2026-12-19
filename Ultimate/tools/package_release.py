"""Package only the final hash-bound source/build/evidence, excluding diagnostics."""
import hashlib,json,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]
digest=lambda b:hashlib.sha256(b).hexdigest()
raw_hash=digest((R/'build/SpaceTaxi-Ultimate.prg').read_bytes())
packed_hash=digest((R/'build/SpaceTaxi-Ultimate.dali.prg').read_bytes())
verified=[]
for name in ['byte-verification.json','safety-tests.json','clean-rebuild.json','source-preservation.json']:
    data=json.loads((R/'build'/name).read_text());assert data['status']=='passed',name
    if name=='byte-verification.json':
        assert data['raw_prg_sha256']==raw_hash and data['dali_prg_sha256']==packed_hash
    elif name=='safety-tests.json':
        assert data['candidate_sha256']==raw_hash
    elif name=='clean-rebuild.json':
        assert data['source_sha256']==digest((R/'SpaceTaxi-Standalone.asm').read_bytes())
        assert data['no_include_or_binary_inputs']
        expected={'SpaceTaxi-Ultimate.prg':raw_hash,'SpaceTaxi-Ultimate.dali.prg':packed_hash}
        assert len(data['outputs'])==2
        assert all(row['byte_exact'] and row['sha256']==expected[row['file']] for row in data['outputs'])
    elif name=='source-preservation.json':
        assert data['files_compared']==665 and not data['changed_files']
    verified.append({'report':'build/'+name,'status':'passed'})
for stem in ['SpaceTaxi-Ultimate','SpaceTaxi-Ultimate.dali']:
    for model in ['pal','ntsc']:
        relative=f'tests/evidence/final/{stem}-{model}/qualification.json'
        data=json.loads((R/relative).read_text())
        assert data['status']=='passed' and len(data['levels'])==25,relative
        assert data['candidate_sha256']==(packed_hash if '.dali' in stem else raw_hash)
        assert all(level['pass'] for level in data['levels'])
        assert all(check['hits']==0 for check in data['kernal_disk_calls'])
        verified.append({'report':relative,'status':'passed','model':model,'levels':25,'game_loop_visits_per_level':32})
for folder in ['final-attract','final-trainers','final-skip-boundaries','final-ending']:
    relative=f'tests/evidence/{folder}/qualification.json';data=json.loads((R/relative).read_text())
    assert data['status']=='passed' and data['candidate_sha256']==packed_hash,relative
    if 'disk_guards' in data:assert all(check['hits']==0 for check in data['disk_guards'])
    if folder=='final-ending':assert data['highscore_prompt_seen'] and data['returned_to_title'],relative
    verified.append({'report':relative,'status':'passed'})
for model in ['pal','ntsc']:
    relative=f'evidence/keyboard-natural-{model}/keyboard_qualification.json'
    data=json.loads((R/relative).read_text())
    assert data['status']=='passed' and data['candidate_sha256']==packed_hash,relative
    assert data['no_getin_feed'] and data['no_kernal_input_variable_writes'],relative
    assert data['no_gameplay_or_checksum_injection'] and data['no_cpu_register_writes'],relative
    assert data['checks']['natural_menu_start_reaches_active_gameplay'],relative
    assert all(data['checks'].values()),relative
    assert all(check['hits']==0 for check in data['kernal_disk_calls']),relative
    verified.append({'report':relative,'status':'passed','model':model})
relative='tests/evidence/final-evidence-audit.json'
audit=json.loads((R/relative).read_text())
assert audit['status']=='passed' and audit['total_level_cases']==100
assert len(audit['native_reports'])==4 and len(audit['control_reports'])==2
for row in audit['native_reports']:
    assert row['pass'] and row['candidate_sha256']==(packed_hash if '.dali' in row['candidate'] else raw_hash)
assert all(row['pass'] and row['candidate_sha256']==packed_hash for row in audit['control_reports'])
assert audit['ending_report']['pass'] and audit['ending_report']['candidate_sha256']==packed_hash
assert audit['ending_report']['highscore_prompt_seen'] and audit['ending_report']['returned_to_title']
verified.append({'report':relative,'status':'passed'})
relative='tests/evidence/bug-issue-evidence-audit.json'
issues=json.loads((R/relative).read_text())
assert issues['status']=='passed' and issues['candidate_sha256']==packed_hash
assert issues['accepted_prg_unchanged'] and issues['complete_player_endings']==12
for row in issues['multiplayer']+[issues['cabbie_intros']]:
    assert digest((R/row['report']).read_bytes())==row['sha256'],row['report']
assert issues['sid']['status']=='incomplete_unproven_no_pcm'
assert not issues['sid']['production_patch_applied']
assert digest((R/issues['sid']['report']).read_bytes())==issues['sid']['sha256']
for file,expected in issues['ram_captures'].items():
    assert digest((R/file).read_bytes())==expected,file
for row in issues['framebuffers']:
    assert digest((R/row['file']).read_bytes())==row['sha256'],row['file']
verified.append({'report':relative,'status':'passed','complete_player_endings':12,'sid_audio':'unproven'})
summary={'status':'passed','original_only':True,'raw_prg_sha256':raw_hash,'runnable_prg_sha256':packed_hash,
 'runnable_prg_bytes':(R/'build/SpaceTaxi-Ultimate.dali.prg').stat().st_size,
 'removed_level_bytes':12770,'removed_main_residue_bytes':887,'removed_music_bytes':1375,
 'resident_stream_bytes':19756,'unallocated_safe_slab_bytes':1852,'verified_reports':verified,
 'scope':'Native VICE PAL/NTSC, original joystick menus from cold boot, CIA keyboard press/hold/release, 25 original-derived level fixtures/32 game loops each, natural demos, trainers and skip boundaries; PAL seeded single-, two- and four-player complete ending/high-score prompt/return to title, including standard-to-secret transitions; original cabbie intro display; CPU safety regressions; source-only clean rebuild',
 'limitations':['Physical C64 hardware was not tested.','A complete human-played game with every rare callback state was not tested.','Complete ending trajectories use seeded selections and GETIN input.','The SID recorder produced no PCM; clicking and 8580 audio corrections remain unproven.','The public sprite-correction note identifies no reproducible symptom; original sprite bytes remain.','High scores and recordings have no disk persistence.']}
(R/'build/release-summary.json').write_text(json.dumps(summary,indent=2))
paths=[]
for file in R.rglob('*'):
    if not file.is_file():continue
    relative=file.relative_to(R).as_posix()
    if '__pycache__' in relative or relative.startswith('build/rebuild/'):continue
    if relative in ['build/release-manifest.json','build/archive-verification.json']:continue
    if relative.startswith('tests/evidence/bug-audit-multiplayer/intro-charset-probe-pal/'):continue
    if relative.startswith('tests/evidence/') and not any(relative.startswith('tests/evidence/'+x) for x in ['final/','final-attract/','final-trainers/','final-skip-boundaries/','final-ending/','final-evidence-audit.json','bug-audit-multiplayer/','bug-audit-sid/','bug-issue-evidence-audit.json']):continue
    if relative.startswith('evidence/') and not any(relative.startswith('evidence/'+x) for x in ['keyboard-natural-pal/','keyboard-natural-ntsc/']):continue
    if relative.endswith(('.vsf','.stdout','.stderr')):continue
    paths.append(file)
manifest=[{'file':x.relative_to(R).as_posix(),'bytes':x.stat().st_size,'sha256':digest(x.read_bytes())} for x in sorted(paths)]
(R/'build/release-manifest.json').write_text(json.dumps(manifest,indent=2))
archive=R.parent/'SpaceTaxi-original-only-source-release.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as out:
    for file in paths+[R/'build/release-manifest.json']:
        out.write(file,'Ultimate/'+file.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as check:
    assert check.testzip() is None
    for row in manifest:assert digest(check.read('Ultimate/'+row['file']))==row['sha256']
receipt={'status':'passed','file':str(archive),'bytes':archive.stat().st_size,'sha256':digest(archive.read_bytes()),'manifest_files':len(manifest),'archive_entries_verified':True}
(R/'build/archive-verification.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt,indent=2))
