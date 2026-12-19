"""Package only the final hash-bound source/build/evidence, excluding diagnostics."""
import hashlib,json,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]
digest=lambda b:hashlib.sha256(b).hexdigest()
raw_hash=digest((R/'build/SpaceTaxi-Ultimate.prg').read_bytes())
packed_hash=digest((R/'build/SpaceTaxi-Ultimate.dali.prg').read_bytes())
verified=[]
required_snapshots=set()

def check_capture_refs(value,folder):
    if isinstance(value,dict):
        if all(key in value for key in ['before','after','before_sha256','after_sha256']):
            for key in ['before','after']:
                path=folder/value[key]
                assert digest(path.read_bytes())==value[key+'_sha256'],str(path)
                required_snapshots.add(path.relative_to(R).as_posix())
        if 'file' in value and 'sha256' in value:
            path=Path(value['file'])
            if not path.is_absolute(): path=folder/path
            assert digest(path.read_bytes())==value['sha256'],str(path)
        for nested in value.values(): check_capture_refs(nested,folder)
    elif isinstance(value,list):
        for nested in value: check_capture_refs(nested,folder)

for name in ['byte-verification.json','safety-tests.json','clean-rebuild.json','source-preservation.json','accepted-baseline-preservation.json']:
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
        assert {row['file'] for row in data['outputs']}==set(expected)
        assert all(row['byte_exact'] and row['sha256']==expected[row['file']] for row in data['outputs'])
    elif name=='source-preservation.json':
        assert data['files_compared']==665 and not data['changed_files']
    if name=='accepted-baseline-preservation.json':
        assert len(data['files'])==3
        assert all(row['unchanged'] and digest((R.parent/row['file']).read_bytes())==row['sha256'] for row in data['files'])
    verified.append({'report':'build/'+name,'status':'passed'})
for stem in ['SpaceTaxi-Ultimate','SpaceTaxi-Ultimate.dali']:
    for model in ['pal','ntsc']:
        relative=f'tests/evidence/final/{stem}-{model}/qualification.json'
        data=json.loads((R/relative).read_text())
        assert data['status']=='passed' and len(data['levels'])==25,relative
        assert {level['letter'] for level in data['levels']}==set('ABCDEFGHIJKLMNOPQRSTUVWXY'),relative
        assert data['machine']==model,relative
        assert data['candidate_sha256']==(packed_hash if '.dali' in stem else raw_hash)
        assert all(level['pass'] for level in data['levels'])
        assert all(level['native_game_loop_visits']==32 for level in data['levels']),relative
        assert len(data['demo_loaders'])==4 and all(demo['pass'] for demo in data['demo_loaders']),relative
        assert all(check['hits']==0 for check in data['kernal_disk_calls'])
        check_capture_refs(data,(R/relative).parent)
        verified.append({'report':relative,'status':'passed','model':model,'levels':25,'game_loop_visits_per_level':32})
for folder in ['final-attract','final-trainers','final-skip-boundaries','final-ending']:
    relative=f'tests/evidence/{folder}/qualification.json';data=json.loads((R/relative).read_text())
    assert data['status']=='passed' and data['candidate_sha256']==packed_hash,relative
    if 'disk_guards' in data:assert all(check['hits']==0 for check in data['disk_guards'])
    if folder=='final-ending':assert data['highscore_prompt_seen'] and data['returned_to_title'],relative
    check_capture_refs(data,(R/relative).parent)
    verified.append({'report':relative,'status':'passed'})
for model in ['pal','ntsc']:
    relative=f'evidence/keyboard-natural-{model}/keyboard_qualification.json'
    data=json.loads((R/relative).read_text())
    assert data['status']=='passed' and data['candidate_sha256']==packed_hash,relative
    assert data['machine']==model,relative
    assert data['no_getin_feed'] and data['no_kernal_input_variable_writes'],relative
    assert data['no_gameplay_or_checksum_injection'] and data['no_cpu_register_writes'],relative
    assert data['checks']['natural_menu_start_reaches_active_gameplay'],relative
    assert all(data['checks'].values()),relative
    assert all(check['hits']==0 for check in data['kernal_disk_calls']),relative
    check_capture_refs(data,(R/relative).parent)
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
# Mini CPU and native results are required for this successor, not predecessor issues.
relative='build/mini-semantics.json'
mini=json.loads((R/relative).read_text())
assert mini['status']=='passed' and mini['candidate_sha256']==raw_hash and mini['packed_candidate_sha256']==packed_hash
assert mini['test_script_sha256']==digest((R/'tools/test_mini_semantics.py').read_bytes())
assert mini['labels_sha256']==digest((R/'build/SpaceTaxi.labels').read_bytes())
assert mini['mini_payload_sha256']==digest((R/'generated/mini-taxi-sprites.bin').read_bytes())
for key in ['original_display_outputs_A_X_Y_P_SP_preserved','only_VIC_sprite0_and2_pointers_remapped','engine_pointers_other_sprite_channels_ZP_and_RAM_identical','attract_recording_and_crash_display_bypass','all_five_flags_initialized_and_independently_toggled','M_hold_release_repress_and_mode_resume_checked','sprite_region_and_guard_canaries_preserved']:
    assert mini[key],key
verified.append({'report':relative,'status':'passed','counts':mini['counts']})

for model in ['pal','ntsc']:
    relative=f'tests/evidence/final-mini-{model}/qualification.json'
    data=json.loads((R/relative).read_text())
    assert data['status']=='passed' and data['candidate_sha256']==packed_hash and data['raw_sha256']==raw_hash,relative
    assert data['machine']==model.upper()+' VICE3.10',relative
    assert data['test_script_sha256']==digest((R/'tests/qualify_mini.py').read_bytes()),relative
    assert len(data['tests'])>=53 and all(test['pass'] for test in data['tests']),relative
    assert all(guard['hits']==0 for guard in data['disk_guards']),relative
    assert data['natural_start'] and data['matrix_inputs'],relative
    assert all(change['other_snapshot_bytes_unchanged'] and change['c64_ram_unchanged'] and change['pc_unchanged'] for change in data['matrix_inputs']),relative
    raw=(R/'build/SpaceTaxi-Ultimate.prg').read_bytes()
    load_address=int.from_bytes(raw[:2],'little')
    for block in data['resident_image_binding']:
        first=block['start']-load_address+2
        last=block['end']-load_address+3
        assert digest(raw[first:last])==block['sha256'],relative
    check_capture_refs(data,R/relative.rsplit('/',1)[0])
    verified.append({'report':relative,'status':'passed','model':model,'tests':len(data['tests'])})

# The smaller taxi must also survive every original level's loader/callbacks.
for model in ['pal','ntsc']:
    relative=f'tests/evidence/final-mini-levels/SpaceTaxi-Ultimate.dali-{model}/qualification.json'
    data=json.loads((R/relative).read_text())
    assert data['status']=='passed' and data['candidate_sha256']==packed_hash,relative
    assert data['machine']==model and data['mini_enabled'] is True,relative
    assert data['test_script_sha256']==digest((R/'tests/qualify_native.py').read_bytes()),relative
    assert len(data['levels'])==25 and {level['letter'] for level in data['levels']}==set('ABCDEFGHIJKLMNOPQRSTUVWXY'),relative
    for level in data['levels']:
        assert level['pass'] and level['native_game_loop_visits']==32,relative
        assert level['mini_renderer']['hits']>0,relative
        for key in ['mini_payload_after_load','mini_flag_after_load','mini_payload_after_callbacks','mini_flag_after_callbacks']:
            assert level['checks'][key]['pass'],(relative,level['letter'],key)
        if not any(level['mini_mode_gates'].values()):
            assert level['checks']['mini_pointer_0x7f8']['pass'] and level['checks']['mini_pointer_0x7fa']['pass'],relative
    assert len(data['demo_loaders'])==4 and all(demo['pass'] for demo in data['demo_loaders']),relative
    assert all(guard['hits']==0 for guard in data['kernal_disk_calls']),relative
    check_capture_refs(data,(R/relative).parent)
    verified.append({'report':relative,'status':'passed','model':model,'mini_enabled':True,'levels':25,'game_loop_visits_per_level':32})

relative='tests/evidence/final-mini-level-audit.json'
level_audit=json.loads((R/relative).read_text())
assert level_audit['status']=='passed' and level_audit['candidate_sha256']==packed_hash and level_audit['raw_sha256']==raw_hash,relative
for key,path in [('native_test_script_sha256','tests/qualify_native.py'),('audit_script_sha256','tests/audit_mini_levels.py'),('labels_sha256','build/SpaceTaxi.labels'),('provenance_sha256','build/provenance.json'),('mini_payload_sha256','generated/mini-taxi-sprites.bin')]:
    assert level_audit[key]==digest((R/path).read_bytes()),relative
assert level_audit['counts']['levels']==50 and level_audit['counts']['native_game_loop_visits']==1600,relative
assert level_audit['counts']['ram_snapshots']==104 and level_audit['counts']['png_captures']==54,relative
assert level_audit['counts']['packed_stream_comparisons']==4056,relative
assert {row['machine'] for row in level_audit['models']}=={'pal','ntsc'},relative
for row in level_audit['models']:
    assert row['report_sha256']==digest((R/row['report']).read_bytes()),relative
    assert row['level_count']==25 and all(guard['hits']==0 for guard in row['kernal_disk_calls']),relative
check_capture_refs(level_audit,R)
verified.append({'report':relative,'status':'passed','counts':level_audit['counts']})

relative='tests/evidence/final-mini-capture-audit.json'
capture_audit=json.loads((R/relative).read_text())
assert capture_audit['status']=='passed' and capture_audit['checks']==106,relative
assert capture_audit['candidate_sha256']==packed_hash and capture_audit['raw_sha256']==raw_hash,relative
assert capture_audit['audit_script_sha256']==digest((R/'tests/audit_mini_captures.py').read_bytes()),relative
assert capture_audit['ram_captures']==48 and capture_audit['png_captures']==48,relative
assert capture_audit['verified_matrix_snapshots']==16 and capture_audit['native_pointer_stores']==192,relative
assert {row['machine'] for row in capture_audit['models']}=={'pal','ntsc'},relative
for row in capture_audit['models']:
    report=R/f"tests/evidence/final-mini-{row['machine']}/qualification.json"
    assert row['report_sha256']==digest(report.read_bytes()),relative
    assert row['candidate_sha256']==packed_hash and row['raw_sha256']==raw_hash,relative
    assert row['source_sha256']==digest((R/'tests/qualify_mini.py').read_bytes()),relative
verified.append({'report':relative,'status':'passed'})
relative='tests/evidence/bug-issue-evidence-audit.json'
issues=json.loads((R/relative).read_text())
assert issues['status']=='passed' and issues['candidate_sha256']==packed_hash
assert issues['producer_sha256']==digest((R/'tools/audit_bug_evidence.py').read_bytes())
assert issues['complete_player_endings']==12 and issues['cabbie_intros']['players']==4
assert issues['sid']['status']=='passed' and issues['sid']['model_cases']==4
for row in issues['multiplayer']+[issues['cabbie_intros'],issues['sid']]:
 assert digest((R/row['report']).read_bytes())==row['sha256']
for rel,expected in issues['ram_captures'].items():assert digest((R/rel).read_bytes())==expected
for row in issues['framebuffers']:assert digest((R/row['file']).read_bytes())==row['sha256']
verified.append({'report':relative,'status':'passed','complete_player_endings':12,'cabbie_numbers':4,'native_audio_model_cases':4})
relative='tests/evidence/final-audio/qualification.json'
audio=json.loads((R/relative).read_text())
assert audio['status']=='passed' and audio['candidate_sha256']==packed_hash and audio['raw_sha256']==raw_hash
assert audio['script_sha256']==digest((R/'tests/qualify_audio.py').read_bytes())
assert audio['audio_client_sha256']==digest((R/'tests/audio_vice.py').read_bytes())
assert len(audio['cases'])==4
assert {(row['machine'],row['sid_model']) for row in audio['cases']}=={('pal',0),('pal',1),('ntsc',0),('ntsc',1)}
for row in audio['cases']:
 assert row['status']=='passed' and row['natural_attract_reached'] and row['clipped_samples']==0
 assert row['frames']>44100 and row['channels']==1 and row['rate']==44100
 assert len(row['segments'])==4 and all(x['pcm']['peak']>100 for x in row['segments'])
 assert row['automatic_speech_sustain']==(0x60 if row['sid_model']==0 else 0xf0)
 assert len(row['original_fragment_traversals'])==15 and row['reset_pcm']['peak']<150
 assert all(g['hits']==0 for g in row['disk_guards'])
 assert digest((R/'tests/evidence/final-audio'/row['wav']).read_bytes())==row['sha256']
 assert digest((R/'tests/evidence/final-audio'/row['natural_title_capture']['file']).read_bytes())==row['natural_title_capture']['sha256']
verified.append({'report':relative,'status':'passed','model_cases':4,'original_fragment_traversals':60,'original_phrases':16,'real_primary_wav_pcm':True})

relative='tests/evidence/sid-startup/qualification.json'
sid_init=json.loads((R/relative).read_text())
assert sid_init['status']=='passed' and sid_init['integrated_raw_sha256']==raw_hash
assert sid_init['source_sha256']==digest((R/'sidfix.asm').read_bytes())
assert sid_init['script_sha256']==digest((R/'tools/test_sidfix_semantics.py').read_bytes())
assert sid_init['code_bytes']==96 and sid_init['start']==0x5dce and sid_init['end_exclusive']==0x5e2e
raw=(R/'build/SpaceTaxi-Ultimate.prg').read_bytes();base=int.from_bytes(raw[:2],'little')
assert sid_init['code_sha256']==digest(raw[2+0x5dce-base:2+0x5e2e-base])
assert sid_init['cpu']['abi_cases']==16384
assert len(sid_init['native'])==4 and all(x['status']=='passed' for x in sid_init['native'])
assert {x['case'] for x in sid_init['native']}=={'pal-6581','pal-8580','ntsc-6581','ntsc-8580'}
verified.append({'report':relative,'status':'passed','cpu_abi_cases':16384,'native_model_cases':4})

summary={'status':'passed','original_only':True,'raw_prg_sha256':raw_hash,'runnable_prg_sha256':packed_hash,
 'runnable_prg_bytes':(R/'build/SpaceTaxi-Ultimate.dali.prg').stat().st_size,
 'removed_level_bytes':12770,'removed_main_residue_bytes':887,'removed_music_bytes':1375,
 'resident_stream_bytes':19756,'unallocated_safe_slab_bytes':1084,'mini_sprite_bytes':768,'mini_key':'M','independent_fixes':['reset-volume-click','automatic-8580-speech-sustain'],'sid_adapter_bytes':96,'current_multiplayer_ending_cases':12,'audio_model_cases':4,'verified_reports':verified,
 'native_level_cases':150,'targeted_native_mini_checks':106,
 'sid_cpu_abi_cases':16384,'reset_cpu_contract_cases':12288,'original_sample_fragment_traversals':60,'scope':'Current-candidate native VICE PAL/NTSC raw/Dali coldboot, all25 original-derived level fixtures with32 game loops (100 default cases plus50 packed Mini ON cases), original demos, runtime controls, natural CIA keyboard, mini VIC collision/landing/render/speech/start fixtures, seeded12multiplayer endings and fourcabbie digit pixel checks;4native audio/SID model cases; CPU safety and standalone ASM rebuild',
 'limitations':['No physical C64 hardware was tested.','No complete human-played game through all rare states was tested.','Some native collision/landing/ending selections are explicitly seeded fixtures.','Current12multiplayer endings and four cabbie display checks use explicitly seeded game state.','PCM and native SID selection checks are emulator evidence; physical SID sound and subjective intelligibility remain unqualified.','All four reference versions reached real gameplay; complete reference endings and some trainer-specific fixes were not reproduced.','Scores and recordings have no disk persistence.']}
(R/'build/release-summary.json').write_text(json.dumps(summary,indent=2))
paths=[]
for file in R.rglob('*'):
    if not file.is_file():continue
    relative=file.relative_to(R).as_posix()
    if '__pycache__' in relative or relative.startswith('build/rebuild/'):continue
    if relative in ['build/release-manifest.json','build/archive-verification.json','build/native-queue.json','build/native-queue-exit.json','build/revised-build-exit.json','build/supplement-cli-diagnostic.json','build/finalization.json']:continue
    if relative.endswith('-exit.json'):continue
    if relative in ['tests/inspect_intro_charset.py','tests/scratch_small_taxi_audit.py','tests/keyboard_research.json']:continue
    if relative in ['tests/probe_mini_bottom.py','tests/debug_autostart.py','tests/client_selftest.py']:continue
    if relative.startswith('research/smaller-taxi-original/'):continue
    if relative.startswith('tests/evidence/') and not any(relative.startswith('tests/evidence/'+x) for x in ['final/','final-attract/','final-trainers/','final-skip-boundaries/','final-ending/','final-evidence-audit.json','final-mini-pal/','final-mini-ntsc/','final-mini-levels/','final-mini-capture-audit.json','final-mini-level-audit.json','final-audio/','bug-audit-multiplayer/','bug-issue-evidence-audit.json','final-sid-init.json','sid-startup/']):continue
    if relative.startswith('evidence/') and not any(relative.startswith('evidence/'+x) for x in ['keyboard-natural-pal/','keyboard-natural-ntsc/']):continue
    if relative.endswith('.vsf') and relative not in required_snapshots:continue
    if relative.endswith(('.stdout','.stderr','.log')):continue
    paths.append(file)
manifest=[{'file':x.relative_to(R).as_posix(),'bytes':x.stat().st_size,'sha256':digest(x.read_bytes())} for x in sorted(paths)]
(R/'build/release-manifest.json').write_text(json.dumps(manifest,indent=2))
archive=R.parent/'SpaceTaxi-independent-fixes-source-release.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as out:
    for file in paths+[R/'build/release-manifest.json']:
        out.write(file,'UltimateFixes/'+file.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as check:
    assert check.testzip() is None
    for row in manifest:assert digest(check.read('UltimateFixes/'+row['file']))==row['sha256']
receipt={'status':'passed','file':str(archive),'bytes':archive.stat().st_size,'sha256':digest(archive.read_bytes()),'manifest_files':len(manifest),'archive_entries_verified':True}
(R/'build/archive-verification.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt,indent=2))
