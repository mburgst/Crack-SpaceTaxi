"""Input-only native reset routes on the updated D64 with actual earned scores.

Each case copies the actual current full-playthrough score disk. All reset
actions are physical menu/keyboard input. Zero C64 RAM, code, registers,
trainer/latch or score-table writes are allowed. A new true1541 VICE boot
reloads all250 reset bytes and displays the original empty highscore screen.
"""
from pathlib import Path
import argparse,json,sys,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import policy_common as c

class InputOnlyResetVice(c.GuardVice):
 def request(self,cmd,body=b'',timeout=60):
  if cmd==2:raise AssertionError('Reset qualification forbids all C64 RAM writes')
  return super().request(cmd,body,timeout)
c.GuardVice=InputOnlyResetVice

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('case',choices=('cold-menu','tainted-menu','tainted-original'))
 p.add_argument('--folder',type=Path,required=True)
 a=p.parse_args();h=c.Harness(a.folder,a.case,__file__)
 reset_record=b' '*7+b'\0'+b' '*15+b'\0'
 expected=reset_record*10+h.seed[240:]
 assert len(expected)==250 and h.seed[244]==0x69
 h.r.update(scope=__doc__,all_game_RAM_writes_forbidden=True,
  expected_reset_table=expected.hex(),natural_secret_unlock_metadata=h.seed[240:].hex(),
  native_reset_routine='original $4F9C, patched only to force explicit reset persistence')
 def save():h.save()
 def tap(bits,tag):
  h.pins(bits,tag);h.to(h.L['MenuRedraw']);h.pins(0,tag+' release')
  h.v.resume_until(h.L['MenuPoll']);h.to(h.L['MenuPoll'])
 def select_reset_row():
  for _ in range(23):
   if h.b(h.L['MenuRow'])==19:break
   tap(2,'select reset scores DOWN')
  assert h.b(h.L['MenuRow'])==19
  assert h.b(h.L['TrainerPermissions']+19)==0
  tap(8,'set RESET SCORES YES')
  assert h.b(h.L['TrainerPermissions']+19)==1
  h.v.screenshot(a.folder/'reset-scores-YES.png')
 def accept_until_save(cold):
  h.pins(16,'accept trainer RESET SCORES')
  h.to(h.L['MenuStart']);h.v.resume_until(0x445d)
  h.pins(0,'release RESET SCORES menu FIRE')
  h.v.resume_until(h.L['ScoreSave'],timeout=180)
 def verify_reset_at_save(tainted):
  z=h.state('original-reset-at-ScoreSave-before-ROM-SAVE')
  assert z['tainted']==int(tainted) and z['force_reset']==1
  assert bytes.fromhex(z['table'])==expected
  assert z['read_valid']==1 and z['device']==8
  assert h.save_hits()==0 and h.counts()['ScoreResetBegin']==1
  h.r['reset_before_persistence']={'tainted':z['tainted'],'force_reset':1,
    'all10_records_cleared':True,'metadata_bytes240_249_preserved':True,
    'original_secret_unlock_byte244_still_105':True}
  save()
 def visible_empty_scores():
  # Fresh automatic menu defaults remain allNO. Accept without entering a game.
  assert h.mem(h.L['TrainerPermissions'],h.L['TrainerPermissions']+21)==bytes(22)
  h.pins(16,'accept fresh allNO menu');h.to(h.L['MenuStart'])
  h.v.resume_until(0x445d);h.pins(0,'release fresh menu FIRE')
  h.v.resume_until(0x47e4,timeout=180)
  h.pins(1,'original title UP opens highscore UI');h.to(0x4c1f)
  h.pins(0,'release original title UP');h.v.resume_until(0x4cfd)
  h.v.run_instructions(50000);h.v.resume_until(0x4cfd)
  screen=h.mem(0x400,0x7e7)
  h.v.run_instructions(50000);h.v.resume_until(0x4cfd)
  assert h.mem(0x400,0x7e7)==screen
  for row in range(4,24,2):assert screen[row*40+4:row*40+35]==b' '*31
  assert b'CODEX' not in screen and b'1032.82' not in screen
  title=bytes((x&h.b(0x71bb))|h.b(0x71bc) for x in b'THE IMMORTAL CABBIES')
  assert title in screen
  (a.folder/'cold-reloaded-empty-highscores.bin').write_bytes(screen)
  (a.folder/'cold-reloaded-empty-highscores.txt').write_text('\n'.join(
    ''.join(chr(x+64) if 1<=x<=26 else chr(x) if 32<=x<96 else '?' for x in screen[i:i+40])
    for i in range(0,1000,40))+'\n')
  h.v.screenshot(a.folder/'cold-reloaded-empty-highscores.png')
  assert h.mem(0x4a89,0x4b82)==expected and h.save_hits()==0
  h.r['fresh_reloaded_original_UI']={'all10_score_and_name_rows_blank':True,
    'CODEX_and_1032_82_absent':True,'stable_second_screen_sample':True,
    'all250_reloaded_bytes_exact':True,'no_SAVE_during_reload_or_UI':True}
  save()
 try:
  h.open()
  assert h.mem(0x4a89,0x4b82)==h.seed
  h.v.screenshot(a.folder/'earned-table-loaded-at-automatic-menu.png')
  tainted=a.case!='cold-menu'
  if tainted:
   h.menu({0:1});h.choose_game()
   assert h.b(h.L['TrainerNoGravity'])==1 and h.b(h.L['ScoreTainted'])==1
   h.live_key(['F1'],lambda:h.b(h.L['TrainerNoGravity'])==0,'enabled F1 gravity cheat OFF')
   z=h.state('cheat-switched-OFF-before-abort')
   assert z['tainted']==1 and z['flags']==[0]*14
   h.abort();z=h.state('tainted-original-title-after-abort')
   assert z['tainted']==1 and z['flags']==[0]*14
   assert h.mem(0x4a89,0x4b82)==h.seed and h.save_hits()==0
   h.r['cheat_enabled_then_physically_switched_OFF_stays_tainted']=True
  if a.case=='tainted-original':
   h.pins(2,'original title DOWN to instructions');h.to(0x55aa);h.pins(0,'release title DOWN')
   h.keyto(['SHIFT','F7'],0x561e,'original F8 reset scores')
   h.to(h.L['ScoreSave'],timeout=180);verify_reset_at_save(True)
   h.to(0x55aa,timeout=240)
   h.v.screenshot(a.folder/'original-instructions-after-F8-reset.png')
  else:
   if tainted:
    h.pins(16,'later original title FIRE opens menu');h.to(0x445d)
    h.pins(0,'release title FIRE');h.v.resume_until(h.L['MenuPoll'])
   select_reset_row();accept_until_save(not tainted);verify_reset_at_save(tainted)
   h.to(0x47e4 if not tainted else 0x52f7,timeout=240)
   h.v.screenshot(a.folder/'menu-reset-return.png')
  after=h.state('after-original-reset-and-forced-disk-save')
  assert bytes.fromhex(after['table'])==expected and after['force_reset']==0
  assert after['tainted']==int(tainted)
  assert h.counts()['ScoreResetBegin']==1 and h.save_hits()==1
  h.r['first_session_counts']=h.counts()
  h.r['first_session_ROM_SAVE_calls']=h.save_hits()
  h.r['forced_explicit_reset_SAVE_despite_taint']=tainted
  h.r['drive_after_reset']=c.drive(h.v)
  h.v.assert_hidden();h.close();h.verify_disk(expected)
  reset_disk_hash=c.sha(h.disk)
  h.open(reload=True)
  assert h.mem(0x4a89,0x4b82)==expected
  assert h.b(h.L['ScoreTainted'])==0 and h.b(h.L['ScoreReadValid'])==1
  visible_empty_scores();h.r['drive_after_reload']=c.drive(h.v)
  h.v.assert_hidden();h.close();h.verify_disk(expected)
  assert c.sha(h.disk)==reset_disk_hash and not h.r['fixtures']
  h.r['reload_disk_unchanged']=True
  h.r['zero_game_RAM_fixtures']=True
  h.finish()
 except BaseException as e:
  h.r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
  print(h.r['traceback'],flush=True)
  h.close();h.save()
 print(json.dumps({'status':h.r['status'],'case':a.case,'error':h.r.get('error'),
  'sessions':h.r['sessions'],'qualification':str(a.folder/'qualification.json')},indent=2),flush=True)
 return int(h.r['status']!='passed')

if __name__=='__main__':raise SystemExit(main())
