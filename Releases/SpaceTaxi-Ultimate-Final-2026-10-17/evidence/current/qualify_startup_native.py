"""Cold native startup menu, original title, later games, preview and disk boot.

No gameplay RAM/code/register writes, no gameplay restores and no GETIN feed.
The only snapshot changes are same-session CIA KEYBOARD matrix input with all
RAM and the PC verified unchanged. BASIC LOAD/RUN feed is permitted only for
the actual D64 startup. This is component qualification, not a full playthrough.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,sys,time,traceback

ROOT=Path(r'C:/C64/Source/Space_Taxi')
sys.path[:0]=[str(ROOT/'Analysis/trainer-menu-20261012/native-menu'),str(ROOT/'UltimateFixes/tests'),str(ROOT/'Analysis/score-disk-20261016/native-policy')]
from candidate_paths_v1 import InputOnlyVice
from hidden_vice import HiddenViceBinary
from qualify_keyboard import resource_integer,set_matrix,KEYS
from qualify_native import symbols
from qualify_scores_native import disk_files

EXE=Path(r'C:/C64/Tools/GTK3VICE-3.10-win64/bin/x64sc.exe')
GAME=ROOT/'UltimateStartupMenu'
FLAGS=('TrainerNoGravity','TrainerUnlimitedFuel','TrainerFreezeFare','TrainerUnlimitedLives',
 'TrainerSmallTaxi','ExtrasFreeFuel','ExtrasNoCollisions','ExtrasOneFare','ExtrasNoFarePenalties',
 'ExtrasCannotKillFares','ExtrasNoControl','ExtrasNoEnvironment','ExtrasNoSpeed','ExtrasNoMovingEnvironment')
KEYNAMES=('F1','F3','F5','L','M','F','C','1','P','K','I','E','S','V','CBM','LEFTARROW','F7')
KEYS.update({'M':(4,4),'F':(2,5),'C':(2,4),'1':(7,0),'P':(5,1),'K':(4,5),'I':(4,1),
 'E':(1,6),'S':(1,5),'V':(3,7),'LEFTARROW':(7,1),'CBM':(7,5),'RETURN':(0,1),'STOP':(7,7)})
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

class BootVice(InputOnlyVice):
 basic_loader=False
 def request(self,cmd,body=b'',timeout=60):
  if cmd==0x72 and self.basic_loader:
   return HiddenViceBinary.request(self,cmd,body,timeout)
  return super().request(cmd,body,timeout)
 def basic_command(self,text):
  data=text.encode('ascii');self.basic_loader=True
  try:self.request(0x72,bytes([len(data)])+data)
  finally:self.basic_loader=False

def resource(v,name):
 data=name.encode('ascii');z=v.request(0x51,bytes([len(data)])+data)
 assert z[0]==1,(name,z.hex())
 return int.from_bytes(z[2:2+z[1]],'little')

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('case',choices=('core','preview','disk'))
 p.add_argument('--folder',required=True,type=Path)
 p.add_argument('--prg-sha',required=True)
 p.add_argument('--disk-sha')
 a=p.parse_args();a.folder.mkdir(parents=True,exist_ok=False)
 prg=GAME/'build/SpaceTaxi-Ultimate.dali.prg';assert sha(prg)==a.prg_sha
 labelpaths=[GAME/'build/SpaceTaxi.labels',GAME/'build/menu.labels']
 L={};[L.update(symbols(q)) for q in labelpaths]
 raw=(GAME/'generated/packed/trainer-menu.raw').read_bytes();image=raw[L['MenuImage']-0xd00:L['MenuImage']-0xd00+1000];assert len(image)==1000
 r={'status':'running','case':a.case,'scope':__doc__,'candidate_sha256':a.prg_sha,
 'producer_sha256':sha(__file__),'labels':{str(q):sha(q) for q in labelpaths},
 'inputs':[],'matrix':[],'checks':[],'states':[],'screens':[],
 'no_gameplay_RAM_code_register_writes':True,'no_gameplay_snapshot_restores':True,'no_game_GETIN_feed':True,
 'full_playthrough_claim':False,'sessions':[]}
 disk=GAME/'build/SpaceTaxi-Ultimate.d64';working=None
 extra=[]
 if a.case=='disk':
  assert a.disk_sha and sha(disk)==a.disk_sha
  working=a.folder/'SpaceTaxi-Ultimate-test.d64';shutil.copyfile(disk,working)
  before_files=disk_files(working);assert before_files[b'SPACE TAXI']==prg.read_bytes()
  r.update(final_d64_sha256=a.disk_sha,working_disk=str(working))
  extra=['-drive8type','1541','-8',str(working.resolve())]
 v=BootVice(EXE,a.folder/'vice.log',extra_cli=extra,startup_timeout=90)
 began=time.monotonic()
 def save():
  r['elapsed_seconds']=round(time.monotonic()-began,2)
  (a.folder/'qualification.json').write_text(json.dumps(r,indent=2)+'\n')
 def b(ad):return v.memory(ad,ad,'ram')[0]
 def flags():return [b(L[n]) for n in FLAGS]
 def perms():return list(v.memory(L['TrainerPermissions'],L['TrainerPermissions']+21,'ram'))
 def to(pc,timeout=90):v.run_instructions(1);return v.resume_until(pc,timeout=timeout)
 def state(tag):
  z={'tag':tag,'PC':v.registers()['PC'],'SP':v.registers()['SP'],'startup_state':b(L['TrainerStartupMenuState']),
   'permissions':perms(),'flags':flags(),'tainted':b(L['ScoreTainted']),'demo':b(0x721c),
   'module':chr(b(0x716b)),'menu_shows':v.checkpoint_info(shows)['hits'],
   'title_entries':v.checkpoint_info(titles)['hits'],'cabbie_entries':v.checkpoint_info(cabbies)['hits']}
  r['states'].append(z);save();return z
 def pins(bits,tag):
  resource_integer(v,'JoyPort2Device',37);v.joystick(1,255^bits)
  r['inputs'].append({'tag':tag,'buttons':bits,'active_low_pins':255^bits,'PC':v.registers()['PC']})
 def matrix(keys,tag):
  resource_integer(v,'JoyPort2Device',1);v.keyboard_roundtrip=True
  try:z=set_matrix(v,a.folder,str(len(r['matrix'])).zfill(3)+'-'+tag,keys)
  finally:v.keyboard_roundtrip=False
  assert z['c64_ram_unchanged'] and z['pc_unchanged'] and z['other_snapshot_bytes_unchanged'];r['matrix'].append(z);save()
 def menu_tap(bits,tag):
  pins(bits,tag);to(L['MenuRedraw']);pins(0,tag+' release');v.resume_until(L['MenuPoll']);to(L['MenuPoll'])
 def menu_set(row,wanted):
  for _ in range(23):
   if b(L['MenuRow'])==row:break
   menu_tap(2,'Menu DOWN')
  else:raise AssertionError('Could not select row')
  if perms()[row]!=wanted:menu_tap(8,'Menu RIGHT row '+str(row))
  assert perms()[row]==wanted
 def settle(tag,row,permissions):
  v.run_instructions(50000);v.resume_until(L['MenuPoll']);before=v.memory(0x400,0x7e7,'ram')
  colors=bytes(x&15 for x in v.memory(0xd800,0xdbe7,'cpu'));expected=bytearray(image)
  for i,value in enumerate(permissions):
   at=114+40*(i+(i>=16));expected[at:at+3]=bytes([1,21,20]) if i==21 else bytes([25,5,19] if value else [14,15,32])
  wanted=bytearray([12]*1000);wanted[40:80]=bytes([7])*40;wanted[720:760]=bytes([7])*40
  start=80+40*(row+(row>=16));wanted[start:start+40]=bytes([5])*40
  assert before==expected,[(i,x,y) for i,(x,y) in enumerate(zip(before,expected)) if x!=y][:10]
  assert colors==wanted
  v.run_instructions(50000);v.resume_until(L['MenuPoll']);assert v.memory(0x400,0x7e7,'ram')==before
  v.screenshot(a.folder/(tag+'.png'));(a.folder/(tag+'-screen.bin')).write_bytes(before);(a.folder/(tag+'-color.bin')).write_bytes(colors)
  r['screens'].append({'tag':tag,'row':row,'all_1000_screen_cells_match':True,'all_1000_color_cells_match':True,'stable_second_sample':True});save()
 def finish_menu(nextpc):
  matrix(['RETURN'],'menu-RETURN-down');to(L['MenuStart']);matrix([],'menu-RETURN-up');v.resume_until(nextpc,timeout=180)
 def title_fire():
  pins(16,'Original title FIRE');to(0x445d);pins(0,'Release title FIRE');v.resume_until(0x52f7,timeout=90)
 def start_game():
  pins(16,'Original one cabbie');to(0x445d);pins(0,'Release cabbie FIRE');v.resume_until(0x54f8)
  assert b(0x7221)==0
  pins(16,'Original morning shift');v.run_instructions(1);v.resume_until(0x5f18);pins(0,'Release game FIRE');v.resume_until(0x5f40)
  assert b(0x721c)==0 and b(0x716b)==ord('Q')
 def frame():to(0x5f40)
 def keyphase(key,on,predicate=None):
  matrix([key] if on else [],key+('-down' if on else '-up'))
  for _ in range(32):
   frame();scanned=bool(b(0x28d)&2) if key=='CBM' else b(0xc5)!=0x40
   if predicate() if predicate else scanned==on:return
  raise AssertionError('CIA input scan timeout '+key+' '+str(on))
 try:
  with v:
   shows=v.checkpoint(L['TrainerShowMenu'],stop=False);titles=v.checkpoint(0x477a,stop=False);cabbies=v.checkpoint(0x5295,stop=False)
   if a.case=='disk':
    for name,value in [('Speed',0),('Drive8TrueEmulation',1),('TrapDevice8',0),('AutostartHandleTrueDriveEmulation',0)]:resource_integer(v,name,value)
    r['drive_before']={k:resource(v,k) for k in ('Drive8TrueEmulation','TrapDevice8','Drive8Type')};assert r['drive_before']=={'Drive8TrueEmulation':1,'TrapDevice8':0,'Drive8Type':1541}
    v.resume_until(0xe5cd,timeout=90);v.basic_command('LOAD"SPACE TAXI",8,1\r');to(0xa486);to(0xe5cd,timeout=240)
    packed=prg.read_bytes();origin=int.from_bytes(packed[:2],'little');assert v.memory(origin,origin+len(packed)-3,'ram')==packed[2:]
    r['full_BASIC_LOAD_payload_exact']=True;v.basic_command('RUN\r');v.run_instructions(1)
   else:v.autostart(prg)
   v.resume_until(L['MenuPoll'],timeout=240);pins(0,'Cold menu neutral')
   initial=state('cold-menu-before-original-title');assert initial['startup_state']==1 and initial['menu_shows']==1 and initial['title_entries']==0 and initial['cabbie_entries']==0
   assert initial['permissions']==[0]*22 and initial['flags']==[0]*14 and initial['tainted']==0
   settle('cold-menu',0,[0]*22)
   if a.case=='disk':
    assert b(L['ScoreReadValid'])==1 and b(L['ScoreDevice'])==8
    assert v.memory(0x4a89,0x4b82,'ram')==before_files[b'TAXI-HISCORES'][2:]
    r['cold_disk_scores_valid_at_menu']=True
   if a.case=='core':
    for row in range(16):menu_set(row,1)
    settle('cold-menu-all-trainers-yes',15,[1]*16+[0]*6)
    assert flags()==[0]*14 and b(L['ScoreTainted'])==0
    finish_menu(0x47e4);v.run_instructions(50000);v.resume_until(0x47e4);v.screenshot(a.folder/'original-title-after-RETURN.png')
    assert v.memory(0x400,0x7e7,'ram')==(ROOT/'D64/taxi-title.prg').read_bytes()[2:1002]
    assert flags()==[0]*14 and b(L['TrainerStartupMenuState'])==1 and b(L['ScoreTainted'])==0
    demos=[]
    for cycle in range(4):
     v.resume_until(0x621f,timeout=90);letter=chr(b(0x716b));v.resume_until(0x5f40,timeout=90)
     original=(ROOT/f'D64/demo-{letter.lower()}.prg').read_bytes();origin=int.from_bytes(original[:2],'little')
     assert v.memory(origin,origin+len(original)-3,'ram')==original[2:]
     assert b(0x721c)!=0 and flags()==[0]*14 and perms()==[1]*16+[0]*6 and b(L['ScoreTainted'])==0
     demos.append({'module':letter,'original_demo_payload_match':True,'flags':flags(),'tainted':b(L['ScoreTainted'])})
    assert sorted(x['module'] for x in demos)==list('HMST');r['original_attract_demos_unchanged_with_selected_YES']=demos
    v.resume_until(0x47e4,timeout=90);title_fire();z=state('first-title-FIRE-original-cabbies')
    assert z['startup_state']==2 and z['menu_shows']==1 and z['flags']==[1]*14 and z['tainted']==1
    start_game();state('first-game-all-YES-active')
    for index,key in enumerate(KEYNAMES[:14]):
     keyphase(key,True,lambda:flags()[index]==0)
     for _ in range(3):frame()
     assert flags()[index]==0
     keyphase(key,False);keyphase(key,True,lambda:flags()[index]==1);keyphase(key,False)
     assert flags()==[1]*14
    r['all_14_enabled_keys_toggle_off_on_after_startup_menu']=True
    matrix(['STOP'],'abort-RUNSTOP-down');to(0x5ec4);matrix([],'abort-RUNSTOP-up');v.resume_until(0x47e4,timeout=90)
    assert b(L['ScoreTainted'])==1
    pins(16,'Later game title FIRE');to(0x445d);pins(0,'Release later title FIRE');v.resume_until(L['MenuPoll'])
    assert v.checkpoint_info(shows)['hits']==2 and b(L['ScoreTainted'])==1
    for row in range(16):menu_set(row,0)
    settle('later-menu-all-no',15,[0]*22)
    finish_menu(0x52f7);z=state('later-game-new-clean-cabbies');assert z['flags']==[0]*14 and z['tainted']==0 and z['menu_shows']==2
    start_game();state('second-game-all-NO')
    refill=v.checkpoint(L['TrainerRefill'],stop=False);exitcp=v.checkpoint(0x6bfd,stop=False);level=b(0x7215)
    for key in KEYNAMES:
     keyphase(key,True)
     for _ in range(3):frame()
     assert flags()==[0]*14 and perms()==[0]*22 and b(L['ScoreTainted'])==0 and b(0x7215)==level and b(L['TrainerSkipPending'])==0
     assert v.checkpoint_info(refill)['hits']==0 and v.checkpoint_info(exitcp)['hits']==0
     keyphase(key,False)
    r['all_17_disabled_hotkeys_ignored_after_later_clean_game']=True
    v.screenshot(a.folder/'second-game-clean.png')
   elif a.case=='preview':
    menu_set(18,1);settle('cold-menu-ending-preview-yes',18,[0]*18+[1]+[0]*3)
    matrix(['RETURN'],'preview-RETURN-down');to(L['MenuStart']);matrix([],'preview-RETURN-up');v.resume_until(0x5a67,timeout=120)
    start=state('cold-ending-preview-entry');assert b(L['TrainerPreview'])==1
    guards=[v.checkpoint(0x5cf2,stop=False),v.checkpoint(0x6bd0,stop=False)]
    v.resume_until(0x5b85,timeout=90);v.screenshot(a.folder/'cold-original-ending-preview.png')
    v.resume_until(L['TrainerEndingFinish'],timeout=180);v.resume_until(L['MenuFinish'],timeout=90)
    assert b(L['TrainerPreview'])==0 and v.registers()['SP']==((start['SP']+2)&255)
    assert [v.checkpoint_info(cp)['hits'] for cp in guards]==[0,0]
    for cp in guards:v.delete_checkpoint(cp)
    v.resume_until(0x47e4,timeout=90);state('preview-return-original-title');v.screenshot(a.folder/'preview-return-title.png')
    title_fire();assert v.checkpoint_info(shows)['hits']==1 and flags()==[0]*14 and b(L['ScoreTainted'])==0
    start_game();state('normal-game-after-cold-preview');r['preview_original_ending_returns_to_title_and_game']=True
   else:
    finish_menu(0x47e4);v.screenshot(a.folder/'true1541-original-title.png')
    title_fire();assert v.checkpoint_info(shows)['hits']==1 and flags()==[0]*14 and b(L['ScoreTainted'])==0
    start_game();state('true1541-clean-game');v.screenshot(a.folder/'true1541-clean-game.png')
    r['drive_after']={k:resource(v,k) for k in ('Drive8TrueEmulation','TrapDevice8','Drive8Type')};assert r['drive_before']==r['drive_after']
   assert sha(prg)==a.prg_sha and all(sha(q)==r['labels'][str(q)] for q in labelpaths)
   v.assert_hidden();r['status']='passed'
 except BaseException as e:
  r.update(status='failed',error=repr(e),traceback=traceback.format_exc());print(r['traceback'],flush=True)
  if v.process and v.process.poll() is None:
   try:v.screenshot(a.folder/'failure.png');(a.folder/'failure-registers.json').write_text(json.dumps(v.registers(),indent=2))
   except Exception:pass
 finally:
  v.close();r['sessions'].append(v.close_report)
  r['candidate_unchanged']=sha(prg)==a.prg_sha;r['labels_unchanged']=all(sha(q)==r['labels'][str(q)] for q in labelpaths)
  if a.case=='disk':
   r['working_and_release_disk_unchanged']=sha(working)==sha(disk)==a.disk_sha
   assert r['working_and_release_disk_unchanged']
  r['capture_hashes']={q.name:sha(q) for q in a.folder.glob('*.png')};save()
 print(json.dumps({'status':r['status'],'case':a.case,'elapsed_seconds':r['elapsed_seconds'],'close':r['sessions'],'error':r.get('error')},indent=2),flush=True)
 return 0 if r['status']=='passed' else 1

if __name__=='__main__':sys.exit(main())
