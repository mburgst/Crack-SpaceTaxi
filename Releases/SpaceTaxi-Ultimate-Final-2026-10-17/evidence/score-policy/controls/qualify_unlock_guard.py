"""Direct native ScoreSave guard via original 24-hour Mystery unlock after cheats.

Boot an exact copy of the distributed clean updated D64 (original blank table,
unlock metadata0), then physically skip24 levels. The original $516f..$5179
unlock code changes RAM byte244 to$69 and calls ScoreSave. Its taint guard must
prevent any KERNAL SAVE. No game RAM, code, register, latch, flag or table writes.
"""
from pathlib import Path
import argparse,json,shutil,sys,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from policy_common import Harness,DISK,DISK_PIN,sha,old

def main(folder):
 h=Harness(folder,'original-unlock-direct-SAVE-guard',__file__)
 # Replace the unbooted common helper's default earned-score test-disk copy
 # with the *exact* clean distributed D64. This is disk preparation only;
 # no artificial score seed and no game-memory mutation is involved.
 shutil.copyfile(DISK,h.disk)
 assert sha(h.disk)==DISK_PIN
 h.before=old.disk_files(h.disk);h.seed=h.before[b'TAXI-HISCORES'][2:]
 assert len(h.seed)==250 and h.seed[244]==0
 h.r.pop('actual_earned_score_source');h.r.pop('actual_full_receipt_sha256')
 h.r.update(scope=__doc__,clean_release_disk_source=str(DISK),clean_release_disk_sha256=sha(DISK),
  disk_preparation='Before launching VICE, replace default unbooted earned-score copy with exact distributed6ff clean D64; no synthetic seed.',
  before_disk_sha256=sha(h.disk),seed_table=h.seed.hex(),no_game_RAM_fixtures=True)
 h.save()
 try:
  h.open();h.menu({15:1});h.choose_game(3)
  assert h.b(0x7221)==4 and h.b(0x716b)==ord('Q') and h.b(h.L['ScoreTainted'])==0
  unlock_cp=h.v.checkpoint(0x516f,stop=False)
  h.r['observed_level_sequence']=[chr(h.b(0x716b))];h.save()
  for index in range(24):
   h.keyto(['LEFTARROW'],0x6bfd,'physical level skip '+str(index+1))
   if index==23:
    h.v.resume_until(h.L['ScoreSave'])
    assert h.b(h.L['ScoreTainted'])==1 and h.b(h.L['ScoreForceReset'])==0
    assert h.mem(0x4a89,0x4b82)[244]==0x69 and h.save_hits()==0
    assert h.v.checkpoint_info(unlock_cp)['hits']==1
    h.state('original516f-unlock-called-ScoreSave-with-taint1-force0')
   h.v.resume_until(0x5f40,timeout=240)
   assert h.b(h.L['ScoreTainted'])==1 and h.save_hits()==0
   h.r['observed_level_sequence'].append(chr(h.b(0x716b)))
   for _ in range(32):
    h.frame()
    if h.b(0xc5)==0x40:break
   else:raise AssertionError('LEFTARROW key did not release')
   h.state('after-physical-skip-'+str(index+1))
  assert ''.join(h.r['observed_level_sequence'])=='QOIAXEWMCFLGVNBPKDJSRUHTY'
  assert h.counts()['ScoreSave']==1 and h.save_hits()==0
  assert h.mem(0x4a89,0x4b82)[244]==0x69 and h.seed[244]==0
  h.r['native_call_counts']=h.counts();h.r['mapped_KERNAL_SAVE_calls']=h.save_hits()
  h.r['checks'].append({'physical_level_skips':24,'original_secret_Mystery_Y_loaded':True,'original_unlock_516f_executed':True,'RAM_unlock_metadata244_became_0x69':True,'ScoreSave_called_while_tainted':True,'ScoreForceReset_zero':True,'mapped_ROM_KERNAL_SAVE_calls':0,'no_game_memory_fixtures':True})
  h.close();h.verify_disk(h.seed)
  assert sha(h.disk)==DISK_PIN
  h.open(reload=True)
  assert h.mem(0x4a89,0x4b82)==h.seed and h.mem(0x4a89,0x4b82)[244]==0
  assert not h.b(h.L['ScoreTainted'])
  h.r['checks'].append({'fresh_true1541_reload_all250_original_seed_bytes_exact':True,'unlock_byte244_reloaded_zero':True,'entire_test_D64_unchanged_from_clean_release':True})
  h.state('fresh-reload-confirms-no-unlock-metadata-was-saved')
  assert not h.r['fixtures']
  h.v.assert_hidden();h.finish()
 except BaseException as e:
  h.r.update(status='failed',error=str(e),traceback=traceback.format_exc());h.close();h.save()
  print(json.dumps({'status':'failed','error':str(e),'traceback':traceback.format_exc()}),flush=True);return 1
 print(json.dumps({'status':'passed','sessions':h.r['sessions'],'receipt':str(folder)}),flush=True);return 0

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);a=p.parse_args();raise SystemExit(main(a.folder))
