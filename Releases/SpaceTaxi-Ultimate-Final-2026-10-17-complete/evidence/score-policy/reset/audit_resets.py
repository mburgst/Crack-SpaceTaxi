"""Independent frozen-output audit of the three current native reset cases."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import policy_common as c

def main():
 out={'status':'running','producer_sha256':c.sha(__file__),
  'candidate_sha256':c.sha(c.PRG),'final_d64_sha256':c.sha(c.DISK),'cases':[]}
 assert out['candidate_sha256']==c.PIN and out['final_d64_sha256']==c.DISK_PIN
 prod=c.old.disk_files(c.DISK)
 original=c.load(c.FULL)
 source=Path(original['working_disk'])
 assert c.sha(source)==original['played_disk_sha256']
 before=c.old.disk_files(source)
 assert set(before)==set(prod)
 assert {k:v for k,v in before.items() if k!=b'TAXI-HISCORES'}=={k:v for k,v in prod.items() if k!=b'TAXI-HISCORES'}
 earned=before[b'TAXI-HISCORES'][2:]
 expected=(b' '*7+b'\0'+b' '*15+b'\0')*10+earned[240:]
 for name in ('cold-menu','tainted-menu','tainted-original'):
  folder=HERE/(name+'-01');path=folder/'qualification.json';q=c.load(path)
  assert q['status']=='passed' and q['case']==name
  assert q['candidate_sha256']==c.PIN and q['final_d64_sha256']==c.DISK_PIN
  assert q['before_disk_sha256']==c.sha(source)
  assert q['seed_table']==earned.hex() and q['expected_reset_table']==expected.hex()
  assert q['all_game_RAM_writes_forbidden'] and q['zero_game_RAM_fixtures'] and not q['fixtures']
  assert q['bound_sources_unchanged'] and q['reload_disk_unchanged'] and q['other_disk_files_unchanged']
  assert all(c.sha(p)==h for p,h in q['source_bindings'].items())
  assert all(c.sha(folder/p)==h for p,h in q['capture_hashes'].items())
  assert q['first_session_ROM_SAVE_calls']==1
  assert q['first_session_counts']['ScoreResetBegin']==1 and q['first_session_counts']['ScoreSave']==1
  s=q['reset_before_persistence'];assert s['tainted']==int(name!='cold-menu') and s['force_reset']==1
  assert s['all10_records_cleared'] and s['metadata_bytes240_249_preserved'] and s['original_secret_unlock_byte244_still_105']
  if name!='cold-menu':
   assert q['cheat_enabled_then_physically_switched_OFF_stays_tainted'] and q['forced_explicit_reset_SAVE_despite_taint']
   off=next(x for x in q['states'] if x['tag']=='cheat-switched-OFF-before-abort')
   assert off['tainted']==1 and off['flags']==[0]*14
  assert all(q['fresh_reloaded_original_UI'].values())
  screen=(folder/'cold-reloaded-empty-highscores.bin').read_bytes();assert len(screen)==1000
  for row in range(4,24,2):assert screen[row*40+4:row*40+35]==b' '*31
  assert b'CODEX' not in screen and b'1032.82' not in screen
  image=folder/'cold-reloaded-empty-highscores.png'
  colors=Image.open(image).convert('RGB').getcolors(1000000)
  visual={'image':str(image),'sha256':c.sha(image),'distinct_colors':len(colors)}
  assert len(colors)==6
  assert c.sha(image)=='1b4c14432127fd1c2b98df4e4f151552224875ec7c7eb98c8ebf97b800119301'
  disk=c.old.disk_files(q['working_disk'])
  assert {k:v for k,v in disk.items() if k!=b'TAXI-HISCORES'}=={k:v for k,v in prod.items() if k!=b'TAXI-HISCORES'}
  assert disk[b'TAXI-HISCORES']==b'\x89\x4a'+expected
  assert c.sha(q['working_disk'])==q['after_disk_sha256']
  assert len(q['sessions'])==2
  assert all(x['process_closed'] and x['returncode']==0 and x['quit_acknowledged'] and not x['kill_used'] for x in q['sessions'])
  lifecycle=[]
  for log in folder.glob('*.lifecycle.jsonl'):
   events=[json.loads(x) for x in log.read_text().splitlines()]
   hidden=[x for x in events if x['event']=='hidden_window_check'];assert hidden
   assert all(not w['visible_after'] for e in hidden for w in e['windows'])
   assert any(x['event']=='closed' and x['process_closed'] and not x['kill_used'] and x['returncode']==0 for x in events)
   lifecycle.append({'path':str(log),'sha256':c.sha(log)})
  assert len(lifecycle)==2
  out['cases'].append({'case':name,'status':'passed','receipt':str(path),
   'receipt_sha256':c.sha(path),'sessions':q['sessions'],'lifecycle':lifecycle,
   'tainted_before_reset':name!='cold-menu','all250_reset_and_reloaded_bytes_exact':True,
   'original_visible_highscore_UI_empty':True,'zero_game_RAM_writes':True,
   'visual_proof':visual,
   'non_score_GAME_and_DOCS_payloads_equal_current_release':True,
   'score_metadata_preserved':expected[240:].hex()})
 assert c.sha(source)==original['played_disk_sha256']
 routes=HERE/'original-reset-routes.json';visual=HERE/'visual-inspection.json'
 assert c.load(routes)['status']=='passed' and c.load(visual)['status']=='passed'
 out.update(status='passed',original_earned_disk_unchanged=True,
  current_production_PRG_and_D64_unchanged=True,
  original_secret_unlock_byte244_preserved_as_105=True,
  original_reset_routes_receipt={'path':str(routes),'sha256':c.sha(routes)},
  visual_inspection_receipt={'path':str(visual),'sha256':c.sha(visual)})
 (HERE/'reset-audit.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out,indent=2))
 return 0

if __name__=='__main__':raise SystemExit(main())
