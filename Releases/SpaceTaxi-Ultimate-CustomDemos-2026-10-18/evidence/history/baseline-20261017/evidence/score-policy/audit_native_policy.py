"""Read-only independent audit of updated-D64 score-policy native receipts.

Recomputes every keyboard snapshot comparison, emitted/source binding, native
disk payload/BAM chain and owned VICE shutdown. Does not launch VICE, write a
game/disk or infer a universal gameplay proof from finite component scenarios.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys

ROOT = Path(r'C:/C64/Source/Space_Taxi')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'Analysis/final-d64-playthrough-20261016'))
from audit_disk_persistence import inspect_disk

PIN = 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
DPIN = '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
COMMON = '65da451a011f5001dd459bcfdb1882f327098fba66d12e6ebc9a09f86a40fd8d'
CONTINUOUS = '5b4a26d8807c7caa04bf78afef1872d14bb75855432aca6686a6e8c7160203e0'
DRIVE = {'Drive8TrueEmulation': 1, 'TrapDevice8': 0, 'Drive8Type': 1541}
FLAGS = ('TrainerNoGravity','TrainerUnlimitedFuel','TrainerFreezeFare','TrainerUnlimitedLives',
         'TrainerSmallTaxi','ExtrasFreeFuel','ExtrasNoCollisions','ExtrasOneFare','ExtrasNoFarePenalties',
         'ExtrasCannotKillFares','ExtrasNoControl','ExtrasNoEnvironment','ExtrasNoSpeed','ExtrasNoMovingEnvironment')
HOTKEYS = ('F1','F3','F5','L','M','F','C','1','P','K','I','E','S','V')
ALLOWED = ((0x7c2,0x7c8),(0x71cf,0x71d2),(0x714c,0x714f),(0x7d61,0x7d65),
           (0x7175,0x7175),(0x717d,0x717d),(0x7185,0x7185))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resolve(path):
    path = Path(path)
    return path if path.is_absolute() else ROOT/path


def load(path):
    return json.loads(Path(path).read_text())


def snapshot_modules(data):
    assert data.startswith(b'VICE Snapshot File\x1a')
    offset = 37
    if data[offset:offset+13] == b'VICE Version\x1a': offset += 21
    modules = {}
    while offset < len(data):
        assert offset+22 <= len(data)
        name = data[offset:offset+16].split(b'\0',1)[0].decode('ascii')
        size = struct.unpack_from('<I', data, offset+18)[0]
        assert 22 <= size <= len(data)-offset and name not in modules
        modules[name] = (offset, size, data[offset+16], data[offset+17])
        offset += size
    assert offset == len(data)
    return modules


def audit_matrix(folder, record):
    before = (folder/record['before']).read_bytes()
    after = (folder/record['after']).read_bytes()
    assert hashlib.sha256(before).hexdigest() == record['before_sha256']
    assert hashlib.sha256(after).hexdigest() == record['after_sha256']
    assert snapshot_modules(before) == snapshot_modules(after)
    offset, size, major, minor = snapshot_modules(before)['KEYBOARD']
    assert (size, major, minor) == (118,1,1)
    start = offset+22
    assert len(before) == len(after)
    assert before[:start] == after[:start] and before[start+96:] == after[start+96:]
    expected = struct.pack('<24I', *(record['keyarr']+record['rev_keyarr']))
    assert after[start:start+96] == expected
    changed = [i for i,(a,b) in enumerate(zip(before,after)) if a != b]
    assert changed == record['changed_byte_offsets']
    assert all(record[k] for k in ('c64_ram_unchanged','pc_unchanged','other_snapshot_bytes_unchanged'))
    # C64 RAM, MAINCPU registers, CIA state and every other module are proven
    # byte-identical by the outside-keyboard-payload comparison above.
    return len(changed)


def audit_lifecycle(folder, sessions, expected_sessions=2):
    result = []
    assert len(sessions) == expected_sessions, ('Unexpected owned session count', folder)
    for index, session in enumerate(sessions):
        path = folder/('vice.lifecycle.jsonl' if index == 0 else 'reload-vice.lifecycle.jsonl')
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        launched = [x for x in rows if x['event']=='launched']
        closed = [x for x in rows if x['event']=='closed']
        hidden = [x for x in rows if x['event']=='hidden_window_check']
        assert len(launched)==len(closed)==1 and hidden
        pid = launched[0]['owned_pid']
        assert pid == session['owned_pid'] == closed[0]['owned_pid']
        cmd = launched[0]['command_line']
        assert Path(cmd[0]) == Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe')
        assert '-pal' in cmd and '-binarymonitor' in cmd
        assert cmd[cmd.index('-sidenginemodel')+1]=='256'
        assert cmd[cmd.index('-sounddev')+1]=='dummy'
        assert sha(cmd[0])==launched[0]['exe_sha256']
        for check in hidden:
            assert check['owned_pid']==pid
            assert all(x['owner_pid']==pid and not x['visible_after'] for x in check['windows'])
        for x in rows:
            if x['event']=='owned_window':
                assert x['owner_pid']==pid and not x['visible_after']
        for obj in (session,closed[0]):
            assert obj['process_closed'] and obj['returncode']==0
            assert obj['quit_attempted'] and obj['quit_acknowledged'] and not obj['kill_used']
        result.append({'owned_pid':pid,'hidden_checks':len(hidden),'normal_quit':True,
                       'lifecycle_sha256':sha(path)})
    return result


def audit_supplement(path, q):
    """A rendered-UI-only followup uses one fresh, read-only VICE process."""
    from PIL import Image
    folder=path.parent
    assert q['status']=='passed' and q['candidate_sha256']==PIN and q['final_d64_sha256']==DPIN
    assert q['zero_game_RAM_writes'] and not q['fixtures']
    assert q['no_code_PC_register_flag_latch_table_writes'] and q['no_game_GETIN_feed']
    assert q['bound_sources_unchanged'] and q['all40008_BASIC_payload_bytes_verified']
    for source,pin in q['source_bindings'].items(): assert sha(resolve(source))==pin, source
    assert sha(HERE/'policy_common.py')==COMMON and q['drive_before']==DRIVE
    native=resolve(q['source_reset_receipt'])
    assert sha(native)==q['source_reset_receipt_sha256']
    reset=load(native); assert reset['status']=='passed' and reset['case']=='tainted-menu'
    expected=bytes.fromhex(reset['expected_reset_table'])
    source=inspect_disk(resolve(q['actual_tested_reset_disk']))
    working=inspect_disk(resolve(q['working_disk']))
    assert source['sha256']==working['sha256']==q['before_disk_sha256']==q['after_disk_sha256']
    assert source['sha256']==q['source_reset_disk_sha256']==reset['after_disk_sha256']
    assert source['files']==working['files'] and source['files'][b'TAXI-HISCORES']==b'\x89\x4a'+expected
    assert bytes.fromhex(q['seed_table'])==expected and expected[244]==0x69
    screen=(folder/'empty-highscores-screen.bin').read_bytes(); assert len(screen)==1000
    for row in range(4,24,2): assert screen[row*40+4:row*40+35]==b' '*31
    assert q['all250_reloaded_bytes_exact'] and q['stable_second_screen_sample']
    assert q['original_visible_highscore_UI_empty'] and q['no_ROM_SAVE_calls']
    colors=[]
    for capture in q['captures']:
        cp=resolve(capture['path']); assert sha(cp)==capture['sha256']
        image=Image.open(cp).convert('RGB')
        counts=image.getcolors(image.width*image.height)
        assert len(counts)==capture['distinct_colors']
        nonblack=sum(n for n,color in counts if color!=(0,0,0))
        assert nonblack==capture['nonblack_pixels']
        assert hashlib.sha256(screen).hexdigest()==capture['screen_sha256']
        colors.append(len(counts))
    assert colors and max(colors)>4, 'Supplement still has no nonblank native capture'
    for name,pin in q['capture_hashes'].items(): assert sha(folder/name)==pin
    for item in q['matrix']: audit_matrix(folder,item)
    sessions=audit_lifecycle(folder,q['sessions'],expected_sessions=1)
    return {'case':q['case'],'receipt':str(path.relative_to(ROOT)),'receipt_sha256':sha(path),
            'fixtures':0,'keyboard_roundtrips_recomputed':len(q['matrix']),
            'BAM_chains_and_non_score_files_valid':True,'sessions':sessions,
            'fresh_native_nonblank_capture_matches_stable_empty_score_framebuffer':True,
            'actual_previously_reset_disk_reused_byte_exact':True,
            'note':'Pixel statistics and empty framebuffer verified. Human-readable appearance is inspected separately by root.'}


def audit_receipt(path):
    path=path.resolve(); folder=path.parent; q=load(path)
    if q.get('case')=='tainted-menu-reset-visible-UI-followup': return audit_supplement(path,q)
    assert q['status']=='passed', (str(path),q['status'],q.get('error'))
    assert q['candidate_sha256']==PIN and q['final_d64_sha256']==DPIN
    assert q['no_code_PC_register_flag_latch_table_writes'] and q['no_game_GETIN_feed']
    assert q['component_qualification_only'] and q['bound_sources_unchanged']
    assert q['all40008_BASIC_payload_bytes_verified'] and q['other_disk_files_unchanged']
    for source, expected in q['source_bindings'].items(): assert sha(resolve(source))==expected, source
    assert sha(HERE/'policy_common.py')==COMMON
    assert q['source_bindings'][str(HERE/'policy_common.py')]==COMMON
    for name in ('drive_before','drive_reload'):
        assert q[name]==DRIVE
    for key in ('drive_after_reset','drive_after_reload'):
        if key in q: assert q[key]==DRIVE
    seed=bytes.fromhex(q['seed_table']); assert len(seed)==250
    direct=q['case']=='original-unlock-direct-SAVE-guard'
    source=inspect_disk(resolve(q['clean_release_disk_source'] if direct else q['actual_earned_score_source']))
    assert source['sha256']==q['before_disk_sha256']
    assert source['files'][b'TAXI-HISCORES']==b'\x89\x4a'+seed
    if direct:
        assert source['sha256']==DPIN and q['clean_release_disk_sha256']==DPIN
        assert seed[244]==0 and b'CODEX' not in seed
    else:
        assert b'CODEX' in seed and seed[:7]==b'1032.82' and seed[244]==0x69
    working=inspect_disk(resolve(q['working_disk']))
    assert working['sha256']==q['after_disk_sha256']
    assert set(source['files'])==set(working['files'])=={b'SPACE TAXI',b'TAXI DOCS',b'TAXI-HISCORES'}
    for name in (b'SPACE TAXI',b'TAXI DOCS'):
        assert source['files'][name]==working['files'][name]
    assert hashlib.sha256(working['files'][b'SPACE TAXI']).hexdigest()==PIN
    final=seed if direct else bytes.fromhex(q.get('final_table',q.get('expected_reset_table','')))
    assert len(final)==250 and working['files'][b'TAXI-HISCORES']==b'\x89\x4a'+final
    for fixture in q['fixtures']:
        ad=int(fixture['address'],16); data=bytes.fromhex(fixture['hex'])
        assert data and any(lo<=ad<=ad+len(data)-1<=hi for lo,hi in ALLOWED)
        assert fixture['PC_preserved']
    changed=sum(audit_matrix(folder,x) for x in q['matrix'])
    sessions=audit_lifecycle(folder,q['sessions'])
    for name,pin in q.get('capture_hashes',{}).items(): assert sha(folder/name)==pin
    assert all(len(bytes.fromhex(x['table']))==250 for x in q['states'])
    result={'case':q['case'],'receipt':str(path.relative_to(ROOT)),'receipt_sha256':sha(path),
            'fixtures':len(q['fixtures']),'keyboard_roundtrips_recomputed':len(q['matrix']),
            'keyboard_byte_changes':changed,'BAM_chains_and_non_score_files_valid':True,
            'original_CODEX_seed_verified':not direct,'sessions':sessions}
    if q['case']=='individual-continuous-and-oneshot':
        assert sha(HERE/'continuous_individual.py')==CONTINUOUS
        assert q['producer_sha256']==CONTINUOUS and len(q['cases'])==17
        assert q['final_counts']=={'ScoreRunBegin':17,'ScoreEntryGate':17,'ScoreSave':0,'ScoreResetBegin':0,'ScoreMarkUsed':18}
        assert q['real_KERNAL_SAVE_calls']==0 and q['before_disk_sha256']==q['after_disk_sha256']
        assert q['fresh_process_reload_original_earned_scores_unchanged']
        assert q['all17_games_blocked_before_original_score_insertion']
        assert q['all14_trainers_OFF_after_use_stay_ineligible'] and final==seed
        states={s['tag']:s for s in q['states']}
        for index,(label,key) in enumerate(zip(FLAGS,HOTKEYS)):
            case=q['cases'][index]
            assert case['trainer']==label and case['key']==key and case['menu_row']==index
            before=states[label+'-YES-starts-active']; off=states[label+'-OFF-before-gameover']
            end=states[label+'-gameover-blocked']
            assert before['flags']==[int(i==index) for i in range(14)] and before['tainted']==1
            assert off['flags']==end['flags']==[0]*14 and off['tainted']==end['tainted']==1
            assert before['table']==off['table']==end['table']==seed.hex()
            assert case['real_KERNAL_SAVE_delta']==0 and case['qualifying_original_gameover_rejected']
        for offset,key in enumerate(('CBM','F7','LEFTARROW'),14):
            assert q['cases'][offset]['trainer']==key
            assert states[key+'-armed-unused-clean']['tainted']==0
            assert states[key+'-used']['tainted']==states[key+'-gameover-blocked']['tainted']==1
        result['all17_negative_gameovers_rejected_and_bit_exact_disk_unchanged']=True
    elif direct:
        assert q['no_game_RAM_fixtures'] and not q['fixtures']
        assert q['mapped_KERNAL_SAVE_calls']==0
        assert q['native_call_counts']['ScoreSave']==1 and q['native_call_counts']['ScoreRunBegin']==1
        assert q['native_call_counts']['ScoreMarkUsed']==24 and q['native_call_counts']['ScoreResetBegin']==0
        assert ''.join(q['observed_level_sequence'])=='QOIAXEWMCFLGVNBPKDJSRUHTY'
        assert working['sha256']==source['sha256']==DPIN
        at=next(x for x in q['states'] if x['tag']=='original516f-unlock-called-ScoreSave-with-taint1-force0')
        changed=bytes.fromhex(at['table'])
        assert at['tainted']==1 and at['force_reset']==0 and changed[244]==0x69
        assert [i for i,(x,y) in enumerate(zip(seed,changed)) if x!=y]==[244]
        last=next(x for x in q['states'] if x['tag']=='fresh-reload-confirms-no-unlock-metadata-was-saved')
        assert last['table']==seed.hex() and last['tainted']==0 and last['read_valid']==1
        result['original_Y_unlock_reached_real_ScoreSave_but_taint_guard_prevented_ROM_SAVE']=True
        result['exact_clean_release_D64_unchanged_after24_physical_skips_and_reload']=True
    elif q['case'] in ('cold-menu','tainted-menu','tainted-original'):
        from PIL import Image
        assert q['all_game_RAM_writes_forbidden'] and q['zero_game_RAM_fixtures'] and not q['fixtures']
        assert q['first_session_ROM_SAVE_calls']==1 and q['first_session_counts']['ScoreResetBegin']==1
        assert q['first_session_counts']['ScoreSave']==1
        record=b' '*7+b'\0'+b' '*15+b'\0'
        assert final==record*10+seed[240:] and final[244]==0x69
        assert q['fresh_reloaded_original_UI']['all10_score_and_name_rows_blank']
        assert q['fresh_reloaded_original_UI']['all250_reloaded_bytes_exact']
        assert q['fresh_reloaded_original_UI']['no_SAVE_during_reload_or_UI']
        assert q['reload_disk_unchanged']
        states={s['tag']:s for s in q['states']}
        reset=states['original-reset-at-ScoreSave-before-ROM-SAVE']
        after=states['after-original-reset-and-forced-disk-save']
        assert reset['force_reset']==1 and after['force_reset']==0
        assert reset['tainted']==after['tainted']==int(q['case']!='cold-menu')
        image_path=folder/'cold-reloaded-empty-highscores.png'
        image=Image.open(image_path).convert('RGB')
        counts=image.getcolors(image.width*image.height)
        rgb_sha=hashlib.sha256(image.tobytes()).hexdigest()
        assert sha(image_path)=='1b4c14432127fd1c2b98df4e4f151552224875ec7c7eb98c8ebf97b800119301'
        assert rgb_sha=='3e7e8f4c5d8fa015377e4ec088eca50836febff0f0b916640a8001a76949771d'
        assert image.size==(504,312) and len(counts)==6
        nonblack=sum(n for n,color in counts if color!=(0,0,0))
        assert nonblack==118872
        screen=(folder/'cold-reloaded-empty-highscores.bin').read_bytes()
        assert len(screen)==1000
        for row in range(4,24,2): assert screen[row*40+4:row*40+35]==b' '*31
        result['native_empty_UI_capture']={'png_sha256':sha(image_path),'raw_RGB_sha256':rgb_sha,
                                          'size':list(image.size),'distinct_colors':len(counts),
                                          'nonblack_pixels':nonblack,'all3_reset_captures_byte_identical':True}
        result['all10_records_cleared_metadata_retained_and_fresh_UI_empty']=True
    elif q['case']=='multiplayer-tainted':
        assert q['native_call_counts']['ScoreRunBegin']==1 and q['native_call_counts']['ScoreEntryGate']==2
        assert q['mapped_KERNAL_SAVE_calls']==0 and final==seed
        handover=next(x for x in q['states'] if x['tag']=='original-handover-to-cabbie2-taint-persisted')
        assert handover['cabbie']==1 and handover['tainted']==1 and handover['flags']==[0]*14
        result['one_game_latch_denies_both_cabbies_after_effect_OFF']=True
    elif q['case']=='denied-keys-clean':
        denied=[x['disabled_hotkey'] for x in q['checks'] if 'disabled_hotkey' in x]
        assert denied==list(HOTKEYS)+['F7','CBM','LEFTARROW']
        assert q['native_call_counts']['ScoreMarkUsed']==0 and q['mapped_KERNAL_SAVE_calls']==1
        assert b'DENIED' in final and final!=seed
        result['all17_denied_keys_did_not_taint_clean_saved_run']=True
    elif q['case']=='trained-clean':
        assert q['native_call_counts']['ScoreRunBegin']==2 and q['native_call_counts']['ScoreEntryGate']==2
        assert q['mapped_KERNAL_SAVE_calls']==1 and b'TAXI' in final and final!=seed
        assert any(x.get('cheat_enabled_then_OFF_stayed_ineligible') for x in q['checks'])
        result['used_then_OFF_rejected_and_separate_clean_new_game_saves']=True
    elif q['case']=='original-secret':
        assert q['mapped_KERNAL_SAVE_calls']==1 and b'SECRET' in final and final!=seed
        assert any(x.get('original_secret_sprite_kill_cheat_tainted_and_rejected') for x in q['checks'])
        result['original_secret_cheat_denied_then_new_clean_game_saved']=True
    elif q['case']=='original-manual':
        assert q['mapped_KERNAL_SAVE_calls']==0 and final==seed
        assert any(x.get('original_manual_random_shift_selector_tainted_and_rejected') for x in q['checks'])
        result['original_manual_selector_used_denies_save']=True
    else: raise AssertionError(('Unexpected case',q['case']))
    return result


def audit_diagnostic(path):
    """Failed redundant capture helpers are excluded from game qualification."""
    path=path.resolve(); q=load(path); folder=path.parent
    assert q['status']=='failed' and q['case']=='tainted-menu-reset-visible-UI-followup'
    assert q['candidate_sha256']==PIN and q['final_d64_sha256']==DPIN
    assert q['zero_game_RAM_writes'] and not q['fixtures'] and not q['captures']
    for source,pin in q['source_bindings'].items(): assert sha(resolve(source))==pin, source
    assert q['drive_before']==DRIVE
    before=inspect_disk(resolve(q['actual_tested_reset_disk']))
    after=inspect_disk(resolve(q['working_disk']))
    assert before['sha256']==after['sha256']==q['before_disk_sha256']==q['source_reset_disk_sha256']
    for item in q['matrix']: audit_matrix(folder,item)
    sessions=audit_lifecycle(folder,q['sessions'],expected_sessions=1)
    assert ('$52 error $8F' in q['error']) or ('ushort format requires' in q['error'])
    return {'receipt':str(path.relative_to(ROOT)),'receipt_sha256':sha(path),
            'status':'failed_capture_harness_only_excluded_from_game_qualification',
            'stored_error':q['error'],'disk_unchanged':True,'sources_unchanged':True,
            'keyboard_roundtrips_recomputed':len(q['matrix']),'sessions':sessions,
            'corrected_diagnosis':'The original three reset PNGs were valid, nonblank and byte-identical. A black image preview was a presentation artifact; these extra capture runs were unnecessary.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipts',nargs='+',type=Path)
    p.add_argument('--diagnostics',nargs='*',type=Path,default=[])
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    assert sha(ROOT/'UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg')==PIN
    assert sha(ROOT/'UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64')==DPIN
    result={'status':'passed_independent_read_only_native_policy_audit',
            'scope':__doc__,'producer_sha256':sha(__file__),
            'candidate_sha256':PIN,'final_d64_sha256':DPIN,
            'receipts':[audit_receipt(x) for x in a.receipts],
            'excluded_diagnostics':[audit_diagnostic(x) for x in a.diagnostics]}
    result['native_sessions']=sum(len(x['sessions']) for x in result['receipts'])
    result['diagnostic_sessions']=sum(len(x['sessions']) for x in result['excluded_diagnostics'])
    result['all_owned_sessions_closed_normally']=result['native_sessions']+result['diagnostic_sessions']
    pids=[s['owned_pid'] for q in result['receipts']+result['excluded_diagnostics'] for s in q['sessions']]
    assert len(pids)==len(set(pids))
    result['keyboard_roundtrips_recomputed']=sum(x['keyboard_roundtrips_recomputed'] for x in result['receipts'])
    result['diagnostic_keyboard_roundtrips_recomputed']=sum(x['keyboard_roundtrips_recomputed'] for x in result['excluded_diagnostics'])
    emitted=HERE/'emitted-score-policy-audit.json'; er=load(emitted)
    assert er['status']=='passed_read_only_emitted_score_policy_audit'
    assert er['producer_sha256']==sha(HERE/'audit_emitted_score_policy.py')
    assert er['candidate_sha256']==PIN and er['d64_sha256']==DPIN
    result['complementary_emitted_code_audit']={'path':str(emitted.relative_to(ROOT)),
                                               'sha256':sha(emitted),'checks':len(er['checks'])}
    a.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'receipts':len(result['receipts']),
                      'sessions':result['native_sessions'],'out':str(a.out)}))


if __name__=='__main__': main()
