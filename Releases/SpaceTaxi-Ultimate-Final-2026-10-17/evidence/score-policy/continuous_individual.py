"""Each continuous trainer YES then OFF, plus each one-shot, blocks real score entry.

Seventeen independent games in one newly booted updated D64 session. The only
fixtures set qualifying cash, last life and ground-contact pose; actual game
code performs the crash, game-over, score eligibility and return to title.
No trainer flag, score table, code, PC or eligibility latch is written.
"""
from pathlib import Path
import argparse,json,traceback
from policy_common import Harness,FLAGS,HOTKEYS,sha

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--folder',required=True,type=Path);a=p.parse_args()
 h=Harness(a.folder,'individual-continuous-and-oneshot',__file__);h.r['producer_sha256']=sha(__file__)
 h.r['cases']=[]
 try:
  h.open()
  for index,key in enumerate(HOTKEYS):
   label=FLAGS[index];before=h.counts();save_before=h.save_hits()
   h.menu({index:1});h.choose_game();start=h.state(label+'-YES-starts-active')
   assert start['tainted']==1 and start['flags']==[int(i==index) for i in range(14)]
   assert start['table']==h.seed.hex()
   h.live_key([key],lambda:h.b(h.L[label])==0,label+'-OFF')
   off=h.state(label+'-OFF-before-gameover')
   assert off['flags']==[0]*14 and off['tainted']==1
   if index in (0,6,13):h.v.screenshot(h.folder/(label+'-OFF-still-ineligible.png'))
   h.crash_game(False)
   end=h.state(label+'-gameover-blocked');after=h.counts()
   assert end['tainted']==1 and end['table']==h.seed.hex() and end['flags']==[0]*14
   assert h.save_hits()==save_before==0
   assert after['ScoreEntryGate']==before['ScoreEntryGate']+1 and after['ScoreSave']==0
   assert after['ScoreRunBegin']==before['ScoreRunBegin']+1 and after['ScoreMarkUsed']>before['ScoreMarkUsed']
   h.r['cases'].append({'trainer':label,'key':key,'menu_row':index,'start_active':True,
    'switched_OFF_through_physical_hotkey':True,'all14_effects_OFF_before_gameover':True,
    'taint_remains_after_OFF':True,'qualifying_original_gameover_rejected':True,
    'score_table_unchanged':True,'real_KERNAL_SAVE_delta':h.save_hits()-save_before,
    'counts_before':before,'counts_after':after})
   h.save();print('PASSED_CONTINUOUS',index,label,key,flush=True)
  for key,row in [('CBM',14),('F7',14),('LEFTARROW',15)]:
   before=h.counts();save_before=h.save_hits();h.menu({row:1});h.choose_game()
   ready=h.state(key+'-armed-unused-clean');assert ready['tainted']==0 and ready['flags']==[0]*14
   if key=='LEFTARROW':
    h.keyto([key],0x6bfd,'one-shot-LEFTARROW');h.v.resume_until(0x5f40,timeout=180)
   else:h.live_key([key],lambda:h.b(h.L['ScoreTainted'])!=0,'one-shot-'+key)
   used=h.state(key+'-used');assert used['tainted']==1 and used['flags']==[0]*14
   h.crash_game(False);end=h.state(key+'-gameover-blocked');after=h.counts()
   assert end['tainted']==1 and end['table']==h.seed.hex() and end['flags']==[0]*14
   assert h.save_hits()==save_before==0 and after['ScoreSave']==0
   assert after['ScoreEntryGate']==before['ScoreEntryGate']+1 and after['ScoreMarkUsed']>before['ScoreMarkUsed']
   h.r['cases'].append({'trainer':key,'menu_row':row,'unused_one_shot_starts_clean':True,
    'actual_physical_one_shot_latches_taint':True,'qualifying_original_gameover_rejected':True,
    'score_table_unchanged':True,'real_KERNAL_SAVE_delta':0,'counts_before':before,'counts_after':after})
   h.save();print('PASSED_ONESHOT',key,flush=True)
  h.r['final_counts']=h.counts();h.r['real_KERNAL_SAVE_calls']=h.save_hits();assert h.save_hits()==0
  h.r['final_table']=h.mem(0x4a89,0x4b82).hex();h.v.assert_hidden();h.close()
  h.verify_disk(h.seed);assert h.r['before_disk_sha256']==h.r['after_disk_sha256']
  h.open(reload=True);assert h.mem(0x4a89,0x4b82)==h.seed
  h.r['fresh_process_reload_original_earned_scores_unchanged']=True
  h.r['all17_games_blocked_before_original_score_insertion']=True
  h.r['all14_trainers_OFF_after_use_stay_ineligible']=True
  h.finish();h.verify_disk(h.seed);h.save()
 except BaseException as e:
  h.r.update(status='failed',error=str(e),traceback=traceback.format_exc());print(h.r['traceback'],flush=True)
  try:h.v.screenshot(h.folder/'failure.png')
  except Exception:pass
  h.close();h.save()
 print(json.dumps({'status':h.r['status'],'passed_cases':len(h.r['cases']),'error':h.r.get('error'),'sessions':h.r['sessions']}),flush=True)
 return 0 if h.r['status']=='passed' else 1

if __name__=='__main__':raise SystemExit(main())
