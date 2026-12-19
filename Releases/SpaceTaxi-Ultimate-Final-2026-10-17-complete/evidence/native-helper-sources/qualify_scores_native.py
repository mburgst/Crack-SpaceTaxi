"""Native disk score persistence/policy, original game flows and physical keys.

Cold D64 boot, original last-life crash, original score/name entry and original
reset menus. Cash/life/taxi fixtures accelerate a controlled game-over; no
code/PC/trainer-state/score-table/input-buffer writes are allowed. Test disk
score-file seeds are original-format data. This is component qualification.
"""
from pathlib import Path
import argparse,hashlib,json,stat,struct,subprocess,sys,traceback
ROOT=Path(r'C:/C64/Source/Space_Taxi')
sys.path[:0]=[str(ROOT/'Analysis/trainer-menu-20261012/native-menu'),str(ROOT/'UltimateFixes/tests')]
from candidate_paths_v1 import add_candidate_arguments,bind_candidate,digest
from hidden_vice import HiddenViceBinary
from qualify_keyboard import resource_integer,set_matrix,KEYS
KEYS.update({'RETURN':(0,1),'SHIFT':(1,7),'STAR':(6,1),'STOP':(7,7),'CBM':(7,5),'LEFTARROW':(7,1),'2':(7,3),'3':(1,0),'4':(1,3),'5':(2,0),'7':(3,0),'Q':(7,6),'C':(2,4),'O':(4,6),'D':(2,2),'E':(1,6),'X':(2,7),'A':(1,2),'P':(5,1)})
VICE=Path(r'C:/C64/Tools/GTK3VICE-3.10-win64/bin/x64sc.exe')
C1541=VICE.with_name('c1541.exe')
COUNTS=[0]+[21]*17+[19]*7+[18]*6+[17]*5
def sector(data,t,s):
 assert 1<=t<=35 and 0<=s<COUNTS[t]
 o=256*(sum(COUNTS[:t])+s);return data[o:o+256]
def disk_files(path):
 data=Path(path).read_bytes();t,s=18,1;out={};seen=set()
 while t:
  assert (t,s) not in seen;seen.add((t,s));d=sector(data,t,s)
  for i in range(8):
   z=32*i
   if not d[z+2]&0x80:continue
   name=d[z+5:z+21].rstrip(b'\xa0');ft,fs=d[z+3:z+5];payload=bytearray();visited=set()
   while ft:
    assert (ft,fs) not in visited;visited.add((ft,fs));f=sector(data,ft,fs)
    payload+=f[2:] if f[0] else f[2:1+f[1]];ft,fs=f[:2]
   assert name not in out;out[name]=bytes(payload)
  t,s=d[:2]
 return out
class ScoreVice(HiddenViceBinary):
 keyboard_roundtrip=False
 allowed=((0x7c2,0x7c8),(0x71cf,0x71d2),(0x714c,0x714f),(0x7d61,0x7d65),(0x7175,0x7175),(0x717d,0x717d),(0x7185,0x7185))
 def request(self,cmd,body=b'',timeout=60):
  if cmd in (0x32,0x72):raise AssertionError('No register/GETIN writes')
  if cmd==0x42 and not self.keyboard_roundtrip:raise AssertionError('Only keyboard matrix snapshots')
  if cmd==2:
   lo,hi=struct.unpack_from('<HH',body,1);assert any(x<=lo<=hi<=y for x,y in self.allowed),(hex(lo),hex(hi))
  return super().request(cmd,body,timeout)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('case',choices=('clean','trained-clean','options','commodore','f7','skip','secret-kill','manual','reset-menu','reset-original','missing','short','long','header','absent','readonly'));p.add_argument('folder',type=Path);p.add_argument('--score-name',default='TAXI-HISCORES');add_candidate_arguments(p);a=p.parse_args()
 prg,lps,L,pin=bind_candidate(a);a.folder.mkdir(parents=True,exist_ok=False)
 seed=bytearray((ROOT/'D64/hiscores-taxi.prg').read_bytes());seed[2:9]=b'  10.00';seed[11:25]=b'BEFORE NATIVE '.ljust(14,b' ');expected_seed=bytes(seed[2:]);original=(ROOT/'D64/hiscores-taxi.prg').read_bytes()[2:]
 score=bytes(seed)
 if a.case=='short':score=score[:-1]
 if a.case=='long':score+=b'X'
 if a.case=='header':score=b'\x00\x40'+score[2:]
 score_path=a.folder/'seed-score.prg';score_path.write_bytes(score);sentinel=a.folder/'sentinel.prg';sentinel.write_bytes(b'\x01\x08SCORE TEST SENTINEL: DO NOT MODIFY\x00')
 disk=a.folder/'scores-test.d64';args=[str(C1541),'-format','SPACE TAXI,ST','d64',str(disk),'-write',str(prg),'space taxi','-write',str(sentinel),'sentinel']
 if a.case!='missing':args+=['-write',str(score_path),a.score_name.lower()]
 (a.folder/'c1541.log').write_bytes(subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True).stdout)
 before_files=disk_files(disk);assert before_files[b'SPACE TAXI']==prg.read_bytes() and before_files[b'SENTINEL']==sentinel.read_bytes()
 if a.case!='missing':assert before_files[a.score_name.encode()]==score
 r={'status':'running','case':a.case,'scope':__doc__,'candidate_sha256':pin,'candidate_path':str(prg),'labels':{str(x):digest(x) for x in lps},'producer_sha256':digest(__file__),'score_filename':a.score_name,'original_payload_sha256':hashlib.sha256(original).hexdigest(),'seed_payload_sha256':hashlib.sha256(expected_seed).hexdigest(),'before_disk_sha256':digest(disk),'raw_directory_names_hex':[x.hex() for x in before_files],'fixtures':[],'matrix':[],'inputs':[],'states':[],'checks':[],'no_code_writes':True,'no_register_writes':True,'no_trainer_flag_writes':True,'no_score_table_writes':True,'no_GETIN_feed':True,'sessions':[]}
 def save():(a.folder/'qualification.json').write_text(json.dumps(r,indent=2)+'\n')
 v=ScoreVice(VICE,a.folder/'vice.log',extra_cli=['-drive8type','1541'],startup_timeout=90)
 def b(ad):return v.memory(ad,ad)[0]
 def to(pc,timeout=180):v.run_instructions(1);v.resume_until(pc,timeout=timeout)
 def frame():to(0x5f40)
 def pins(bits,tag='joystick'):
  resource_integer(v,'JoyPort2Device',37);v.joystick(1,255^bits);r['inputs'].append({'tag':tag,'bits':bits,'PC':v.registers()['PC']})
 def matrix(keys,tag):
  resource_integer(v,'JoyPort2Device',1);v.keyboard_roundtrip=True
  try:z=set_matrix(v,a.folder,str(len(r['matrix'])).zfill(3)+'-'+tag,keys)
  finally:v.keyboard_roundtrip=False
  assert z['c64_ram_unchanged'] and z['pc_unchanged'] and z['other_snapshot_bytes_unchanged'];r['matrix'].append(z);save()
 def keyto(keys,pc,tag):matrix(keys,tag+'-down');to(pc);matrix([],tag+'-up')
 def fixture(ad,data,why):
  pc=v.registers()['PC'];v.write(ad,data);assert pc==v.registers()['PC'];r['fixtures'].append({'address':hex(ad),'hex':bytes(data).hex(),'reason':why,'PC_preserved':True});save()
 def state(tag):
  z={'tag':tag,'PC':v.registers()['PC'],'tainted':b(L['ScoreTainted']),'force_reset':b(L['ScoreForceReset']),'device':b(L['ScoreDevice']),'read_valid':b(L['ScoreReadValid']),'table':v.memory(0x4a89,0x4b82).hex(),'permissions':list(v.memory(L['TrainerPermissions'],L['TrainerPermissions']+21)),'secret_kill_disabled':b(0x5569),'manual_selector':b(0x5568)};r['states'].append(z);save();return z
 def title_menu(wanted):
  pins(16,'title FIRE');to(0x445d);pins(0);v.resume_until(L['MenuPoll'],timeout=90)
  def tap(bits):pins(bits,'trainer menu');to(L['MenuRedraw']);pins(0);v.resume_until(L['MenuPoll']);to(L['MenuPoll'])
  for row in range(22):
   target=wanted.get(row,0)
   while b(L['MenuRow'])!=row:tap(2)
   for _ in range(3):
    if b(L['TrainerPermissions']+row)==target:break
    tap(8)
   assert b(L['TrainerPermissions']+row)==target
  pins(16,'commit menu');to(0x445d);pins(0);v.resume_until(0x52f7,timeout=180)
 def choose_game(shift=0,manual=False):
  pins(16,'one cabbie');to(0x445d);pins(0);v.resume_until(0x54f8)
  for _ in range(shift):pins(2,'shift down');to(0x54f3);pins(0);v.resume_until(0x54f8)
  pins(16,'choose shift');v.run_instructions(1)
  if manual:v.resume_until(0x51f9);pins(0);keyto(['Q'],0x5f40,'original manual selector Q')
  else:v.resume_until(0x5f18);pins(0);v.resume_until(0x5f40)
  assert not b(0x721c);resource_integer(v,'JoyPort2Device',1)
 def live_key(keys,predicate,tag):
  matrix(keys,tag+'-down')
  for _ in range(32):
   frame()
   if predicate():break
  else:raise AssertionError('Physical key phase failed '+tag)
  matrix([],tag+'-up')
  for _ in range(32):
   frame()
   if b(0xc5)==0x40 and not b(0x28d)&2:break
 def crash_game(expect_entry,name='CODEX'):
  assert v.registers()['PC']==0x5f40 and not b(0x7164)
  player=b(0x7214);fixture(0x71cf+player,[1],'Selected original cabbie last life, before genuine original ground crash')
  fixture(0x7c2,[0x66,0x66,0x6f,0x74,0x77,0x74,0x74],'Original $50.00 score glyphs, sufficient for original qualification threshold')
  for ad,data in [(0x7d61,[0,170,0,0,225]),(0x714c,[0,0,0,0]),(0x7175,[170]),(0x717d,[225]),(0x7185,[0])]:fixture(ad,data,'Taxi ground-contact pose only')
  before=state('before-real-last-life-crash');v.run_instructions(1);pc=v.resume_until_any([0x4ef3,0x47e4],timeout=180)
  assert (pc==0x4ef3)==expect_entry,('original score entry mismatch',before,pc)
  if expect_entry:
   for char in name:
    keyto([char],0x4f25,'original-name-'+char);to(0x4ed8)
    for _ in range(8):
     to(0x4ef3)
     if b(0xc5)==0x40:break
   keyto(['RETURN'],0x4f72,'original-name-RETURN');to(0x47e4,timeout=240)
   assert name.encode() in v.memory(0x4a89,0x4b82),'Physical original name not in score table'
  state('after-real-last-life-original-highscore-flow');r['checks'].append({'original_last_life_crash':True,'highscore_prompt':expect_entry,'physical_name':name if expect_entry else None});save()
 def instructions_secret(number,pc):
  pins(2,'original instructions');to(0x55aa);pins(0);keyto(['STAR'],0x5887,'original secret menu');keyto([number],pc,'original secret option '+number);v.resume_until(0x5887);keyto(['7'],0x5907,'secret exit');v.resume_until(0x55aa);pins(16,'instructions exit');to(0x445d);pins(0);v.resume_until(0x47e4)
 try:
  if a.case=='readonly':disk.chmod(stat.S_IREAD)
  with v:
   calls={n:v.checkpoint(L[n],stop=False) for n in ('ScoreRunBegin','ScoreEntryGate','ScoreSave','ScoreResetBegin','ScoreMarkUsed')}
   saves=v.checkpoint(0xffd8,stop=False);expr='(@cpu:$0001 & $02) != $00'.encode();v.request(0x22,struct.pack('<IB',saves,len(expr))+expr)
   v.autostart(disk);v.resume_until(0x47e4,timeout=240);initial=state('cold-d64-title');assert initial['device']==8
   valid=a.case not in ('missing','short','long','header');assert initial['read_valid']==int(valid)
   assert bytes.fromhex(initial['table'])==(expected_seed if valid else original)
   r['checks'].append({'cold_read_valid':valid,'original_fallback':not valid,'raw_PETSCII_filename_verified':True})
   if a.case in ('missing','short','long','header'):pass
   elif a.case in ('reset-menu','reset-original'):
    title_menu({0:1,16:1,19:int(a.case=='reset-menu')});state('reset-trained-menu')
    if a.case=='reset-original':
     choose_game();keyto(['STOP'],0x5ec4,'abort trained game');v.resume_until(0x47e4);pins(2,'instructions reset route');to(0x55aa);pins(0);keyto(['SHIFT','F7'],0x561e,'original F8 reset scores');to(0x55aa,timeout=240)
    after=state('after-original-score-reset');assert after['tainted']==1 and bytes.fromhex(after['table'])==original and after['force_reset']==0
    assert v.checkpoint_info(calls['ScoreResetBegin'])['hits']==1 and v.checkpoint_info(saves)['hits']==1
    r['checks'].append({'actual_reset_route':a.case,'RAM_reset':True,'forced_save_despite_tainted':True})
   elif a.case=='secret-kill':
    title_menu({16:1});choose_game();keyto(['STOP'],0x5ec4,'abort for original secret');v.resume_until(0x47e4);instructions_secret('2',0x58b9)
    title_menu({16:1});choose_game();assert b(0x5569) and b(L['ScoreTainted'])==1;crash_game(False);assert v.memory(0x4a89,0x4b82)==expected_seed
   elif a.case=='manual':
    title_menu({16:1});choose_game();keyto(['STOP'],0x5ec4,'abort for manual selector');v.resume_until(0x47e4);instructions_secret('4',0x58dd)
    title_menu({16:1});choose_game(4,True);assert b(L['ScoreTainted'])!=0;crash_game(False);assert v.memory(0x4a89,0x4b82)==expected_seed
   elif a.case=='trained-clean':
    title_menu({0:1});choose_game();assert b(L['TrainerNoGravity'])==1 and b(L['ScoreTainted'])==1
    live_key(['F1'],lambda:b(L['TrainerNoGravity'])==0,'allowed F1 OFF');assert b(L['ScoreTainted'])==1
    crash_game(False);assert v.memory(0x4a89,0x4b82)==expected_seed and v.checkpoint_info(saves)['hits']==0
    title_menu({});choose_game();assert b(L['ScoreTainted'])==0;crash_game(True)
    r['checks'].append({'trained_then_OFF_stays_ineligible':True,'new_clean_game_same_session_eligible':True})
   else:
    wanted={14:1,15:1,16:1,17:1,20:1,21:1} if a.case=='options' else ({14:1,15:1} if a.case in ('commodore','f7','skip') else {})
    title_menu(wanted);choose_game();assert b(L['ScoreTainted'])==0
    if a.case=='clean':
     for key in ('F1','F7','LEFTARROW'):
      live_key([key],lambda:b(0xc5)!=0x40,'denied '+key);assert b(L['ScoreTainted'])==0
    if a.case in ('commodore','f7'):live_key(['CBM' if a.case=='commodore' else 'F7'],lambda:b(L['ScoreTainted'])!=0,'allowed one-shot '+a.case)
    if a.case=='skip':
     keyto(['LEFTARROW'],0x6bfd,'allowed original level skip');v.resume_until(0x5f40,timeout=180);assert b(L['ScoreTainted'])!=0
    if a.case=='absent':resource_integer(v,'Drive8Type',0)
    crash_game(a.case not in ('commodore','f7','skip'))
    if a.case in ('commodore','f7','skip'):assert v.memory(0x4a89,0x4b82)==expected_seed and v.checkpoint_info(saves)['hits']==0
    r['checks'].append({'policy_case':a.case,'tainted_after_game':b(L['ScoreTainted'])})
   r['native_call_counts']={n:v.checkpoint_info(cp)['hits'] for n,cp in calls.items()};r['mapped_KERNAL_SAVE_calls']=v.checkpoint_info(saves)['hits'];r['final_table']=v.memory(0x4a89,0x4b82).hex();v.assert_hidden()
  r['sessions'].append(v.close_report)
  disk.chmod(stat.S_IWRITE|stat.S_IREAD);after_files=disk_files(disk)
  assert {k:hashlib.sha256(x).hexdigest() for k,x in before_files.items() if k!=a.score_name.encode()}=={k:hashlib.sha256(x).hexdigest() for k,x in after_files.items() if k!=a.score_name.encode()}
  r['other_disk_files_unchanged']=True;r['after_disk_sha256']=digest(disk)
  expected_disk=(bytes.fromhex(r['final_table']) if a.case not in ('readonly','absent','missing','short','long','header') else (score[2:] if a.case!='missing' else None))
  if expected_disk is not None:assert after_files[a.score_name.encode()]==(b'\x89\x4a'+expected_disk if a.case not in ('short','long','header') else score)
  else:assert a.score_name.encode() not in after_files
  r['disk_score_matches_expected']=True
  # A true second emulator cold boot verifies on-disk persistence, never a snapshot.
  if a.case not in ('missing','short','long','header','absent','readonly'):
   v=ScoreVice(VICE,a.folder/'reload-vice.log',extra_cli=['-drive8type','1541'],startup_timeout=90)
   with v:
    v.autostart(disk);v.resume_until(0x47e4,timeout=240);assert b(L['ScoreReadValid'])==1 and v.memory(0x4a89,0x4b82)==bytes.fromhex(r['final_table']);v.assert_hidden();r['cold_reload_equal_saved_RAM']=True
   r['sessions'].append(v.close_report)
  r['status']='passed_native_original_score_flows_disk_and_policy'
 except BaseException as e:r.update(status='failed',error=str(e),traceback=traceback.format_exc())
 finally:
  v.close()
  if v.close_report not in r['sessions']:r['sessions'].append(v.close_report)
  disk.chmod(stat.S_IWRITE|stat.S_IREAD);r['candidate_after_sha256']=digest(prg);assert digest(prg)==pin
  copy=a.folder/'qualify_scores_native.py';copy.write_bytes(Path(__file__).read_bytes());r['producer_snapshot_sha256']=digest(copy);save();print(json.dumps({'status':r['status'],'case':a.case,'error':r.get('error'),'sessions':r['sessions']}),flush=True)
 return r['status']=='failed'
if __name__=='__main__':raise SystemExit(main())
