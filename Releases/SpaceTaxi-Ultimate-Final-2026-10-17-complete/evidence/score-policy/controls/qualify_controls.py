"""Native controls for cross-game, multiplayer, denied-key and original-secret score policy.

Uses the frozen real-1541 updated-D64 harness. Only declared original cash,
lives and ground-contact pose fixtures accelerate game over. No code, PC,
trainer-state, eligibility latch, score-table or game-input-buffer writes.
"""
from pathlib import Path
import argparse,json,sys,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from policy_common import Harness,HOTKEYS,FLAGS,sha

def original_secret(h,option,pc):
 h.pins(2,'original title instructions');h.to(0x55aa);h.pins(0)
 h.keyto(['STAR'],0x5887,'original secret menu')
 h.keyto([option],pc,'original secret option '+option)
 h.v.resume_until(0x5887)
 h.keyto(['7'],0x5907,'original secret exit');h.v.resume_until(0x55aa)
 h.pins(16,'original instructions exit');h.to(0x445d);h.pins(0)
 h.v.resume_until(0x47e4)

def first_cabbie_tainted_crash(h):
 assert h.v.registers()['PC']==0x5f40 and h.b(0x7214)==0
 h.fixture(0x71cf,[1],'Cabbie1 original last life, before genuine ground crash')
 h.fixture(0x7c2,[0x66,0x66,0x6f,0x74,0x77,0x74,0x74],'Original qualifying $50.00 cash glyph fixture')
 for a,d in [(0x7d61,[0,170,0,0,225]),(0x714c,[0,0,0,0]),(0x7175,[170]),(0x717d,[225]),(0x7185,[0])]:h.fixture(a,d,'Taxi ground-contact pose only')
 h.state('before-cabbie1-genuine-last-life-crash')
 h.to(h.L['ScoreEntryGate'])
 assert h.b(h.L['ScoreTainted'])==1 and h.b(0x7214)==0
 h.state('cabbie1-original-score-entry-gate')
 pc=h.to(0x5f40)
 assert pc==0x5f40 and h.b(0x7214)==1 and h.b(h.L['ScoreTainted'])==1
 assert h.mem(0x4a89,0x4b82)==h.seed and h.save_hits()==0
 h.state('original-handover-to-cabbie2-taint-persisted')
 h.r['checks'].append({'genuine_cabbie1_last_life_crash':True,'original_score_entry_gate_returned_without_name_editor':True,'cabbie2_selected_by_original_handover':True,'taint_persisted_to_second_cabbie':True})

def reload_check(h,expected):
 h.close();h.verify_disk(expected);h.open(reload=True)
 assert h.mem(0x4a89,0x4b82)==expected
 h.r['checks'].append({'fresh_process_true1541_reload_250_bytes_exact':True})
 h.state('fresh-reload-original-score-table')

def run(case,folder):
 h=Harness(folder,case,__file__)
 try:
  h.open()
  if case=='trained-clean':
   h.menu({0:1});h.choose_game()
   assert h.b(h.L['TrainerNoGravity'])==1 and h.b(h.L['ScoreTainted'])==1
   h.live_key(['F1'],lambda:h.b(h.L['TrainerNoGravity'])==0,'allowed F1 OFF')
   assert h.b(h.L['ScoreTainted'])==1
   h.crash_game(False)
   assert h.mem(0x4a89,0x4b82)==h.seed and h.save_hits()==0
   h.r['checks'].append({'cheat_enabled_then_OFF_stayed_ineligible':True,'rejected_original_gameover_no_SAVE':True})
   h.menu({});h.choose_game()
   assert h.b(h.L['ScoreTainted'])==0 and not any(h.b(h.L[n]) for n in FLAGS)
   h.crash_game(True,'TAXI')
   expected=h.mem(0x4a89,0x4b82)
   assert expected!=h.seed and h.save_hits()==1 and h.counts()['ScoreRunBegin']==2
   h.r['checks'].append({'same_process_new_all_NO_game_cleared_latch':True,'clean_original_name_entry_and_one_KERNAL_SAVE':True})
   h.r['native_call_counts']=h.counts();h.r['mapped_KERNAL_SAVE_calls']=h.save_hits()
   reload_check(h,expected)
  elif case=='multiplayer-tainted':
   h.menu({0:1});h.choose_game(cabbies=2)
   assert h.b(0x7213)==2 and h.b(0x7214)==0
   h.live_key(['F1'],lambda:h.b(h.L['TrainerNoGravity'])==0,'cabbie1 F1 OFF')
   assert h.b(h.L['ScoreTainted'])==1
   first_cabbie_tainted_crash(h)
   h.crash_game(False)
   assert h.mem(0x4a89,0x4b82)==h.seed and h.save_hits()==0
   assert h.counts()['ScoreRunBegin']==1 and h.counts()['ScoreEntryGate']==2
   h.r['checks'].append({'two_cabbies_both_rejected_after_cheat_OFF':True,'one_eligibility_latch_for_entire_two_cabbie_game':True})
   h.r['native_call_counts']=h.counts();h.r['mapped_KERNAL_SAVE_calls']=h.save_hits()
   reload_check(h,h.seed)
  elif case=='denied-keys-clean':
   h.menu({});h.choose_game()
   for key in (*HOTKEYS,'F7','CBM','LEFTARROW'):
    h.live_key([key],lambda:h.b(0xc5)!=0x40 or bool(h.b(0x28d)&2),'menu-disabled '+key)
    assert h.b(h.L['ScoreTainted'])==0 and not any(h.b(h.L[n]) for n in FLAGS)
    assert h.counts()['ScoreMarkUsed']==0
    h.r['checks'].append({'disabled_hotkey':key,'ignored_without_taint':True})
   h.crash_game(True,'DENIED')
   expected=h.mem(0x4a89,0x4b82)
   assert expected!=h.seed and h.save_hits()==1
   h.r['native_call_counts']=h.counts();h.r['mapped_KERNAL_SAVE_calls']=h.save_hits()
   reload_check(h,expected)
  elif case in ('original-secret','original-manual'):
   h.menu({16:1});h.choose_game();h.abort()
   if case=='original-secret':
    original_secret(h,'2',0x58b9)
    assert h.b(0x5569)==1
    h.menu({16:1});h.choose_game()
    assert h.b(h.L['ScoreTainted'])==1
    h.crash_game(False)
    assert h.mem(0x4a89,0x4b82)==h.seed and h.save_hits()==0
    original_secret(h,'3',0x58cb)
    assert h.b(0x5569)==0
    h.menu({16:1});h.choose_game()
    assert h.b(h.L['ScoreTainted'])==0
    h.crash_game(True,'SECRET')
    expected=h.mem(0x4a89,0x4b82)
    assert expected!=h.seed and h.save_hits()==1
    h.r['checks'].append({'original_secret_sprite_kill_cheat_tainted_and_rejected':True,'title_only_option_OFF_before_new_game_permitted_clean_SAVE':True,'same_running_game_OFF_not_reachable_through_original_UI':True})
   else:
    original_secret(h,'4',0x58dd)
    h.menu({16:1});h.choose_game(4,True)
    assert h.b(0x5568)==1 and h.b(h.L['ScoreTainted'])!=0
    h.crash_game(False)
    assert h.mem(0x4a89,0x4b82)==h.seed and h.save_hits()==0
    expected=h.seed
    h.r['checks'].append({'original_manual_random_shift_selector_tainted_and_rejected':True})
   h.r['native_call_counts']=h.counts();h.r['mapped_KERNAL_SAVE_calls']=h.save_hits()
   reload_check(h,expected)
  else:raise AssertionError(case)
  h.r['final_table']=h.mem(0x4a89,0x4b82).hex()
  h.v.assert_hidden();h.finish()
 except BaseException as e:
  h.r.update(status='failed',error=str(e),traceback=traceback.format_exc());h.close();h.save()
  print(json.dumps({'status':'failed','case':case,'error':str(e),'traceback':traceback.format_exc()}),flush=True)
  return 1
 print(json.dumps({'status':h.r['status'],'case':case,'sessions':h.r['sessions'],'receipt':str(folder)}),flush=True)
 return 0

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('case',choices=('trained-clean','multiplayer-tainted','denied-keys-clean','original-secret','original-manual'));p.add_argument('folder',type=Path);a=p.parse_args()
 raise SystemExit(run(a.case,a.folder))
