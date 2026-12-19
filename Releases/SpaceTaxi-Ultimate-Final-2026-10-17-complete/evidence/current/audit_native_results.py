"""Bind the startup component receipts to exact frozen runnable outputs."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GAME=ROOT/'UltimateStartupMenu'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
PIN='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
DISK='6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
assert sha(GAME/'build/SpaceTaxi-Ultimate.dali.prg')==PIN
assert sha(GAME/'build/SpaceTaxi-Ultimate.d64')==DISK
paths=[HERE/q/'qualification.json' for q in ('native-core-01','native-preview-01','native-true1541-01','native-FIRE-01')]
out={'status':'passed','scope':'Startup routing and native component regression; no new full playthrough claimed.',
 'candidate_sha256':PIN,'final_d64_sha256':DISK,'auditor_sha256':sha(__file__),
 'receipts':[],'physical_CIA_keyboard_roundtrips':0,'owned_processes':[],
 'limits':['Native emulator qualification; no physical C64 hardware tested.',
 'Historical full 25-level playthrough belongs to af72 D64 edition; these receipts qualify the c77 startup successor.']}
for p in paths:
 r=json.loads(p.read_text());assert r['status']=='passed' and r['candidate_sha256']==PIN
 assert r['candidate_unchanged']
 if 'labels' in r:
  assert r['labels_unchanged']
  for q,h in r['labels'].items():assert sha(q)==h
 driver=HERE/('qualify_fire_startup.py' if p.parent.name=='native-FIRE-01' else 'qualify_startup_native.py')
 assert sha(driver)==r['producer_sha256']
 for name,h in r['capture_hashes'].items():assert sha(p.parent/name)==h
 sessions=r.get('sessions',[r.get('close')])
 for s in sessions:
  assert s and s['process_closed'] and s['returncode']==0 and not s['kill_used'] and s['quit_acknowledged']
  out['owned_processes'].append(s)
 out['physical_CIA_keyboard_roundtrips']+=len(r.get('matrix',[]))
 out['receipts'].append({'path':str(p.relative_to(ROOT)),'sha256':sha(p),'screens':len(r.get('screens',[])),
  'matrix_roundtrips':len(r.get('matrix',[])),'status':'passed'})
core=json.loads(paths[0].read_text());assert core['all_14_enabled_keys_toggle_off_on_after_startup_menu'] and core['all_17_disabled_hotkeys_ignored_after_later_clean_game']
assert sorted(q['module'] for q in core['original_attract_demos_unchanged_with_selected_YES'])==list('HMST')
disk=json.loads(paths[2].read_text());assert disk['final_d64_sha256']==DISK and disk['working_and_release_disk_unchanged'] and disk['cold_disk_scores_valid_at_menu'] and disk['full_BASIC_LOAD_payload_exact']
preview=json.loads(paths[1].read_text());assert preview['preview_original_ending_returns_to_title_and_game']
fire=json.loads(paths[3].read_text());assert fire['cold_FIRE_waits_for_release_before_title'] and fire['release_enters_original_title'] and fire['first_title_FIRE_direct_original_cabbies_no_duplicate_menu']
(HERE/'native-qualification-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
