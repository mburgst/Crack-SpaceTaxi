"""Independent receipt/disk/lifecycle audit of current-D64 score-policy controls."""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import policy_common as c
sha=c.sha
cases={'trained-clean':'trained-clean-01','multiplayer-tainted':'multiplayer-tainted-01','denied-keys-clean':'denied-keys-clean-01','original-secret':'original-secret-01','original-manual':'original-manual-01'}
out={'status':'running','producer_sha256':sha(__file__),'candidate_sha256':c.PIN,'final_d64_sha256':c.DISK_PIN,'scope':'Native component controls with explicit cash/lives/ground-pose fixtures, no gameplay code, PC, flag, latch or score-table writes. Every session boots actual updated PRG through a real1541 D64.','cases':[],'totals':{'cases':0,'sessions':0,'fresh_process_exact_250_reload':0,'KERNAL_SAVE_calls':0,'matrix_roundtrips':0},'production_files_changed':False}
for case,name in cases.items():
 folder=HERE/name;p=folder/'qualification.json';d=json.loads(p.read_text());assert d['status']=='passed' and d['case']==case
 assert d['candidate_sha256']==c.PIN and d['final_d64_sha256']==c.DISK_PIN
 assert d['bound_sources_unchanged'] and d['no_code_PC_register_flag_latch_table_writes'] and d['no_game_GETIN_feed'] and d['other_disk_files_unchanged']
 assert d['drive_before']==d['drive_reload']=={'Drive8TrueEmulation':1,'TrapDevice8':0,'Drive8Type':1541}
 assert d['all40008_BASIC_payload_bytes_verified']
 for source,pin in d['source_bindings'].items():assert sha(source)==pin
 assert all(all(z[k] for k in ('c64_ram_unchanged','pc_unchanged','other_snapshot_bytes_unchanged')) for z in d['matrix'])
 assert any(z.get('fresh_process_true1541_reload_250_bytes_exact') for z in d['checks'])
 files=c.old.disk_files(d['working_disk']);assert files[b'TAXI-HISCORES']==b'\x89\x4a'+bytes.fromhex(d['final_table'])
 assert sha(d['working_disk'])==d['after_disk_sha256']
 assert files[b'SPACE TAXI']==c.PRG.read_bytes()
 for i,close in enumerate(d['sessions']):
  assert close['process_closed'] and close['quit_acknowledged'] and close['returncode']==0 and not close['kill_used']
  journal=folder/('vice.lifecycle.jsonl' if i==0 else 'reload-vice.lifecycle.jsonl')
  events=[json.loads(x) for x in journal.read_text().splitlines()]
  assert events and all(x['owned_pid']==close['owned_pid'] for x in events)
  windows=[z for x in events if x['event']=='hidden_window_check' for z in x['windows']]
  assert windows and all(not z['visible_after'] for z in windows)
  launch=[x for x in events if x['event']=='launched'];assert len(launch)==1
  assert '-nativemonitor' in launch[0]['command_line'] and '+keepmonopen' in launch[0]['command_line']
 if case in ('multiplayer-tainted','original-manual'):
  assert d['before_disk_sha256']==d['after_disk_sha256'] and d['mapped_KERNAL_SAVE_calls']==0
  assert d['final_table']==d['seed_table']
 else:assert d['mapped_KERNAL_SAVE_calls']==1 and d['final_table']!=d['seed_table']
 if case=='trained-clean':
  assert d['native_call_counts']['ScoreRunBegin']==2 and d['native_call_counts']['ScoreEntryGate']==2
  assert any(z.get('cheat_enabled_then_OFF_stayed_ineligible') for z in d['checks'])
 if case=='multiplayer-tainted':
  assert d['native_call_counts']['ScoreRunBegin']==1 and d['native_call_counts']['ScoreEntryGate']==2
  assert any(z.get('two_cabbies_both_rejected_after_cheat_OFF') for z in d['checks'])
 if case=='denied-keys-clean':
  assert len([z for z in d['checks'] if z.get('ignored_without_taint')])==17
  assert d['native_call_counts']['ScoreMarkUsed']==0
 out['cases'].append({'case':case,'receipt':str(p.relative_to(c.ROOT)),'sha256':sha(p),'checks':d['checks'],'native_call_counts':d['native_call_counts'],'KERNAL_SAVE_calls':d['mapped_KERNAL_SAVE_calls'],'sessions':d['sessions'],'disk_sha256':d['after_disk_sha256'],'matrix_roundtrips':len(d['matrix'])})
 t=out['totals'];t['cases']+=1;t['sessions']+=len(d['sessions']);t['fresh_process_exact_250_reload']+=1;t['KERNAL_SAVE_calls']+=d['mapped_KERNAL_SAVE_calls'];t['matrix_roundtrips']+=len(d['matrix'])
assert out['totals']['cases']==5 and out['totals']['sessions']==10 and out['totals']['KERNAL_SAVE_calls']==3
folder=HERE/'original-unlock-guard-01';p=folder/'qualification.json';d=json.loads(p.read_text())
assert d['status']=='passed' and d['candidate_sha256']==c.PIN and d['final_d64_sha256']==c.DISK_PIN
assert d['bound_sources_unchanged'] and d['no_game_RAM_fixtures'] and not d['fixtures']
assert d['no_code_PC_register_flag_latch_table_writes'] and d['no_game_GETIN_feed']
assert d['before_disk_sha256']==d['after_disk_sha256']==c.DISK_PIN==sha(d['working_disk'])
assert d['native_call_counts']['ScoreSave']==1 and d['mapped_KERNAL_SAVE_calls']==0
assert ''.join(d['observed_level_sequence'])=='QOIAXEWMCFLGVNBPKDJSRUHTY'
assert len(d['matrix'])==48
assert all(all(z[k] for k in ('c64_ram_unchanged','pc_unchanged','other_snapshot_bytes_unchanged')) for z in d['matrix'])
for source,pin in d['source_bindings'].items():assert sha(source)==pin
guard=[s for s in d['states'] if s['tag']=='original516f-unlock-called-ScoreSave-with-taint1-force0'];assert len(guard)==1
assert guard[0]['tainted']==1 and guard[0]['force_reset']==0 and bytes.fromhex(guard[0]['table'])[244]==0x69
assert bytes.fromhex(d['states'][-1]['table'])==bytes.fromhex(d['seed_table']) and bytes.fromhex(d['seed_table'])[244]==0
assert d['drive_before']==d['drive_reload']=={'Drive8TrueEmulation':1,'TrapDevice8':0,'Drive8Type':1541}
for i,close in enumerate(d['sessions']):
 assert close['process_closed'] and close['quit_acknowledged'] and close['returncode']==0 and not close['kill_used']
 journal=folder/('vice.lifecycle.jsonl' if i==0 else 'reload-vice.lifecycle.jsonl');events=[json.loads(x) for x in journal.read_text().splitlines()]
 assert events and all(x['owned_pid']==close['owned_pid'] for x in events)
 windows=[z for x in events if x['event']=='hidden_window_check' for z in x['windows']];assert windows and all(not z['visible_after'] for z in windows)
 launch=[x for x in events if x['event']=='launched'];assert len(launch)==1 and '-nativemonitor' in launch[0]['command_line'] and '+keepmonopen' in launch[0]['command_line']
out['cases'].append({'case':d['case'],'receipt':str(p.relative_to(c.ROOT)),'sha256':sha(p),'checks':d['checks'],'native_call_counts':d['native_call_counts'],'KERNAL_SAVE_calls':0,'sessions':d['sessions'],'disk_sha256':d['after_disk_sha256'],'matrix_roundtrips':len(d['matrix'])})
out['totals']['cases']+=1;out['totals']['sessions']+=len(d['sessions']);out['totals']['fresh_process_exact_250_reload']+=1;out['totals']['matrix_roundtrips']+=len(d['matrix'])
assert out['totals']['cases']==6 and out['totals']['sessions']==12
out['status']='passed_six_native_controls_twelve_hidden_normally_closed_sessions'
dest=HERE/'controls-summary.json';dest.write_bytes((json.dumps(out,indent=2)+'\n').encode())
print(json.dumps({'status':out['status'],'totals':out['totals'],'summary_sha256':sha(dest)}))
