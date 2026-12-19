"""Fresh full playthrough of a D64 rebuilt from the sealed final release ZIP with native score SAVE and fresh disk reload.

The old trajectory supplies ordinary joystick positions only. All game state,
25 level completions, secret level, ending and earned score are produced anew
by VICE. No C64 RAM/code/register/GETIN writes, gameplay restores or cheats.
Only physical-key matrix roundtrips are allowed during original name entry.
An exact writable copy of the newly rebuilt D64 preserves the clean build output.
The game PRG, disk, source and main labels all come from the clean ZIP extraction.
Startup alone uses the official emulator keyboard buffer to type BASIC
LOAD"SPACE TAXI",8,1 and RUN; no game input buffer is injected.
"""
from pathlib import Path
import argparse, hashlib, json, shutil, struct, sys, time, traceback

ROOT=Path(r'C:/C64/Source/Space_Taxi')
HERE=Path(__file__).resolve().parent
OLD=ROOT/'Analysis/full-playthrough-20261012'
sys.path.insert(0,str(OLD))
import pilot_live_menu_v10 as base
sys.path.insert(0,str(ROOT/'Analysis/score-disk-20261016/native-policy'))
from qualify_scores_native import disk_files

GAME=HERE/'clean extraction/SpaceTaxi-Ultimate-Final-2026-10-17'
RELEASE=ROOT/'SpaceTaxi-Ultimate-Final-2026-10-17.zip'
BUILD_RECEIPT=HERE/'extraction-and-build.json'
RELEASE_SHA='6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917'
PRG=GAME/'build/SpaceTaxi-Ultimate.dali.prg'
DISK=GAME/'build/SpaceTaxi-Ultimate.d64'
base.MAIN_LABELS=GAME/'build/SpaceTaxi.labels'
base.MENU_LABELS=GAME/'evidence/current/build/menu.labels'
TRACE=OLD/'menu-attempt-11/trajectory.jsonl'
PIN='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
DISK_PIN='6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
FIELDS=('module','level','cabbie','cabbies','demo','shift','x','y','vx','vy',
 'gear_down','gear_fire_latch','landed','takeoff_latch','crash','passenger',
 'requested_pad','pickup_pad','contact_grace','landing_bounce','used_pad_count',
 'passenger_pad_count','fuel_pad','fuel_tick','fuel_gauge_index','fuel_glyphs','lives','pads',
 'cash_screen','fare_screen','refill_pacing')
base.KEYS.update({'RETURN':(0,1),'C':(2,4),'O':(4,6),'D':(2,2),'E':(1,6),'X':(2,7)})

class DiskPlayVice(base.PlayVice):
 basic_loader_feed=False
 def request(self,command,body=b'',timeout=60):
  if command==0x72 and self.basic_loader_feed:
   return base.HiddenViceBinary.request(self,command,body,timeout)
  return super().request(command,body,timeout)
 def basic_command(self,text):
  encoded=text.encode('ascii');self.basic_loader_feed=True
  try:self.request(0x72,bytes([len(encoded)])+encoded)
  finally:self.basic_loader_feed=False

def resource(v,name):
 data=name.encode();r=v.request(0x51,bytes([len(data)])+data)
 assert r[0]==1,(name,r.hex())
 return int.from_bytes(r[2:2+r[1]],'little')

def disk_settings(v):
 return {k:resource(v,k) for k in ('Drive8TrueEmulation','TrapDevice8','Drive8Type')}

def configure(v):
 for k,n in [('Speed',0),('Drive8TrueEmulation',1),('TrapDevice8',0),
             ('AutostartHandleTrueDriveEmulation',0),('AutostartDelay',1),('AutostartDelayRandom',0)]:
  base.resource_integer(v,k,n)
 assert disk_settings(v)=={'Drive8TrueEmulation':1,'TrapDevice8':0,'Drive8Type':1541}

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--folder',type=Path,required=True)
 p.add_argument('--max-loops',type=int,default=100000)
 a=p.parse_args();a.folder.mkdir(parents=True,exist_ok=False)
 assert sha(PRG)==PIN and sha(DISK)==DISK_PIN
 assert sha(RELEASE)==RELEASE_SHA and json.loads(BUILD_RECEIPT.read_text())['status']=='passed'
 working=a.folder/'SpaceTaxi-Ultimate-played.d64';shutil.copyfile(DISK,working)
 assert sha(working)==DISK_PIN
 before_files=disk_files(working)
 assert before_files[b'SPACE TAXI']==PRG.read_bytes()
 L=base.load_labels(base.MAIN_LABELS);M=base.load_labels(base.MENU_LABELS)
 bindings={str(q):sha(q) for q in (Path(__file__),PRG,DISK,base.MAIN_LABELS,base.MENU_LABELS,TRACE,Path(base.__file__),RELEASE,BUILD_RECEIPT,GAME/'SpaceTaxi-Standalone.asm',GAME/'Build.cmd',GAME/'Assemble.cmd',GAME/'build/SpaceTaxi-Ultimate.prg')}
 r={'status':'running','scope':__doc__,'candidate_sha256':PIN,'final_d64_sha256':DISK_PIN,
    'working_disk':str(working),'source_bindings':bindings,'menu_inputs':[],
    'release_package_sha256':RELEASE_SHA,'extraction_and_build_sha256':sha(BUILD_RECEIPT),
    'freshly_rebuilt_disk_source':str(DISK),'new_full_playthrough_of_rebuilt_release':False,
    'levels':[],'events':[],'physical_keys':[],'sessions':[],
    'comparison_fields':FIELDS,'compared_values':0,'new_full_playthrough':False,
    'input_class':'Cold true1541 final D64. Official emulator keyboard buffer for BASIC LOAD/RUN startup only; recorded ordinary joystick gameplay; physical CIA matrix name entry. No game memory/register/input-buffer writes, cheats, skips or gameplay snapshot restores.',
    'startup_commands':['LOAD"SPACE TAXI",8,1\\r','RUN\\r']}
 began=time.monotonic();frame=-1;v=None;finished=False;last_level=None;last_action=None
 def save():
  r['elapsed_seconds']=round(time.monotonic()-began,2)
  (a.folder/'qualification.json').write_text(json.dumps(r,indent=2)+'\n')
 def b(address):return v.memory(address,address,'ram')[0]
 def clean():
  base.assert_normal_settings(v,L)
  assert b(L['ScoreTainted'])==0,'Clean run was marked trained'
  assert b(0x5569)==0,'Original secret kill cheat active'
 def pins(value,label):
  v.raw_pins(1,value);r['menu_inputs'].append({'label':label,'raw_pins':value})
 def prepare():
  configure(v);r['drive_before_boot']=disk_settings(v)
  v.resume_until(0xe5cd,timeout=90);v.basic_command('LOAD"SPACE TAXI",8,1\r')
  v.run_instructions(1);v.resume_until(0xa486,timeout=30)
  v.run_instructions(1);v.resume_until(0xe5cd,timeout=180)
  packed=PRG.read_bytes();origin=int.from_bytes(packed[:2],'little')
  assert v.memory(origin,origin+len(packed)-3,'ram')==packed[2:]
  r['ordinary_BASIC_disk_LOAD_all_payload_bytes_match']=True
  r['loaded_packed_payload_bytes']=len(packed)-2
  print('TRUE1541_BASIC_LOAD_COMPLETE_ALL_PAYLOAD_BYTES_MATCH',len(packed)-2,flush=True)
  shows=v.checkpoint(L['TrainerShowMenu'],stop=False)
  titles=v.checkpoint(0x477a,stop=False)
  v.basic_command('RUN\r');v.run_instructions(1);v.resume_until(M['MenuPoll'],timeout=240)
  base.resource_integer(v,'JoyPort2Device',37);pins(255,'Cold menu neutral')
  assert b(L['TrainerStartupMenuState'])==1
  assert v.checkpoint_info(shows)['hits']==1 and v.checkpoint_info(titles)['hits']==0
  v.run_instructions(50000);v.resume_until(M['MenuPoll'])
  assert v.memory(L['TrainerPermissions'],L['TrainerPermissions']+21,'ram')==bytes(22)
  clean();v.screenshot(a.folder/'trainer-menu.png')
  r['automatic_menu_before_original_title']=True
  r['cold_boot']={'ScoreReadValid':b(L['ScoreReadValid']),'ScoreDevice':b(L['ScoreDevice']),
      'drive':disk_settings(v),'table':v.memory(0x4a89,0x4b82,'ram').hex()}
  assert r['cold_boot']['ScoreReadValid']==1 and r['cold_boot']['ScoreDevice']==8
  assert bytes.fromhex(r['cold_boot']['table'])==before_files[b'TAXI-HISCORES'][2:]
  pins(239,'Accept cold all-NO trainers');v.resume_until(M['MenuStart']);v.resume_until(0x445d);pins(255,'Release trainer FIRE')
  v.resume_until(0x47e4,timeout=180);v.screenshot(a.folder/'title.png')
  pins(239,'Title FIRE');v.resume_until(0x445d);pins(255,'Release title FIRE')
  v.resume_until(0x52f7);clean()
  assert v.checkpoint_info(shows)['hits']==1 and b(L['TrainerStartupMenuState'])==2
  r['first_title_FIRE_direct_cabbies_no_duplicate_menu']=True
  v.delete_checkpoint(shows);v.delete_checkpoint(titles)
  pins(239,'One cabbie');v.resume_until(0x445d);pins(255,'Release cabbie FIRE');v.resume_until(0x54f8)
  for n in range(1,4):
   pins(253,'Standard shift down '+str(n));v.run_instructions(1);v.resume_until(0x54f3);pins(255,'Release shift down')
   assert b(0x7221)==n;v.resume_until(0x54f8)
  v.screenshot(a.folder/'standard-shift.png');pins(239,'Select standard shift');v.run_instructions(1)
  v.resume_until(0x5f18);pins(255,'Release game FIRE');v.joystick(1,0);v.resume_until(0x5f40)
  r['natural_start']=base.read_state(v);clean()
  assert r['natural_start']['module']=='Q' and r['natural_start']['shift']==4 and r['natural_start']['demo']==0
 def to(pc,timeout=180):
  v.run_instructions(1);v.resume_until(pc,timeout=timeout)
 def matrix(keys,label):
  z=base.matrix(v,a.folder,keys);z['label']=label;r['physical_keys'].append(z);save()
 def name_entry():
  base.resource_integer(v,'JoyPort2Device',1)
  v.joystick(1,0);v.screenshot(a.folder/'earned-highscore-entry.png')
  r['score_entry_table_before_name']=v.memory(0x4a89,0x4b82,'ram').hex()
  for char in 'CODEX':
   matrix([char],'name '+char+' down');to(0x4f25);matrix([],'name '+char+' up');to(0x4ed8)
   for _ in range(8):
    to(0x4ef3)
    if b(0xc5)==0x40:break
   else:raise AssertionError('Name key did not release')
  v.screenshot(a.folder/'earned-highscore-name.png')
  matrix(['RETURN'],'name RETURN down');to(0x4f72);matrix([],'name RETURN up')
  to(0x47e4,timeout=240)
  r['earned_table']=v.memory(0x4a89,0x4b82,'ram').hex()
  assert b'CODEX' in bytes.fromhex(r['earned_table'])
 try:
  v=DiskPlayVice(base.EXE,a.folder/'vice.log',warp=True,extra_cli=['-drive8type','1541','-8',str(working.resolve())],startup_timeout=90)
  with v:
   prepare();v.fast=True
   guards={name:v.checkpoint(addr,stop=False) for name,addr in [('LOAD',0xffd5),('SAVE',0xffd8)]}
   expression=b'(@cpu:$0001 & $02) != $00'
   for cp in guards.values():v.request(0x22,struct.pack('<IB',cp,len(expression))+expression)
   policy={name:v.checkpoint(L[name],stop=False) for name in ('ScoreEntryGate','ScoreSave','ScoreMarkUsed')}
   unlock=v.checkpoint(0x516f,stop=False) # ORIGINAL natural Mystery entry persists its unlock.
   with TRACE.open() as src,(a.folder/'trajectory.jsonl').open('w') as dest:
    for line in src:
     row=json.loads(line);frame=row['loop']
     if frame>=a.max_loops:break
     state=base.read_state(v)
     differences={k:{'expected':row['state'][k],'actual':state[k]} for k in FIELDS if state[k]!=row['state'][k]}
     if differences:
      r.update(status='replay_diverged',divergence={'loop':frame,'differences':differences,'state':state})
      v.snapshot(a.folder/'divergence.vsf');v.screenshot(a.folder/'divergence.png')
      print('REPLAY_DIVERGED',frame,json.dumps(differences)[:1500],flush=True);break
     r['compared_values']+=len(FIELDS)
     level=(state['module'],state['level'])
     if level!=last_level:
      r['levels'].append({'module':level[0],'counter':level[1],'first_loop':frame,'initial_state':state})
      last_level=level;v.screenshot(a.folder/f'level-{level[1]:02}-{level[0]}.png')
      print('LEVEL',level[1],level[0],'lives',state['lives'],flush=True)
      if level[0]=='Y':
       table=v.memory(0x4a89,0x4b82,'ram');seed=before_files[b'TAXI-HISCORES'][2:]
       assert table[:244]==seed[:244] and table[245:]==seed[245:] and table[244]==0x69
       r['natural_secret_unlock']={'original_516F_hits':v.checkpoint_info(unlock)['hits'],
          'table':table.hex(),'mapped_disk_calls':{k:v.checkpoint_info(cp)['hits'] for k,cp in guards.items()},
          'ScoreSave_hits':v.checkpoint_info(policy['ScoreSave'])['hits']}
       assert r['natural_secret_unlock']['original_516F_hits']==1
       assert r['natural_secret_unlock']['mapped_disk_calls']=={'LOAD':0,'SAVE':1}
       assert r['natural_secret_unlock']['ScoreSave_hits']==1
       save()
     if frame%500==0:
      clean();v.assert_hidden();assert sha(PRG)==PIN and sha(DISK)==DISK_PIN
      r['last_state']=state;r['loops']=frame;save()
      (a.folder/'latest.json').write_text(json.dumps({'loop':frame,'state':state,'seconds':time.monotonic()-began},indent=2))
      print('PROGRESS',frame,level,round(time.monotonic()-began,1),flush=True)
     action=row['buttons']
     if action!=last_action:v.joystick(1,action);last_action=action
     dest.write(json.dumps({'loop':frame,'buttons':action,'state':state},separators=(',',':'))+'\n')
     pc=v.resume_until_any([0x5f40,0x6bfd,0x5a67,0x4ef3,0x47e4],timeout=90)
     if pc==0x6bfd:
      exited=base.read_state(v);assert exited['y']<27,'Non-geometric level exit'
      clean();r['events'].append({'loop':frame,'normal_exit':exited})
      v.run_instructions(1);pc=v.resume_until_any([0x5f40,0x5a67,0x4ef3,0x47e4],timeout=90)
     if pc==0x5a67:
      v.snapshot(a.folder/'natural-ending-entry.vsf') # Diagnostic capture only; never restored.
      clean();r['ending_reached']=True;r['ending_state']=base.read_state(v)
      r['gameplay_disk_calls']={k:v.checkpoint_info(cp)['hits'] for k,cp in guards.items()}
      assert r['gameplay_disk_calls']=={'LOAD':0,'SAVE':1} # Original Mystery unlock metadata.
      v.joystick(1,0);v.resume_until(0x5b85,timeout=90);v.screenshot(a.folder/'natural-ending.png')
      v.resume_until(0x6bd0,timeout=180);pc=v.resume_until_any([0x4ef3,0x47e4],timeout=90)
     if pc==0x4ef3:
      r['highscore_prompt_reached']=True;name_entry();pc=0x47e4
     if pc==0x47e4:
      assert r.get('ending_reached') and r.get('highscore_prompt_reached')
      samples=[]
      for n in range(33):
       if n:v.resume_until(0x47e4,timeout=60)
       if n in (0,32):
        ram=v.memory(0,65535,'ram');samples.append({'index':n,'title_cells_equal_original':ram[0x400:0x7e8]==(ROOT/'D64/taxi-title.prg').read_bytes()[2:1002],'animation_state':ram[0x7148:0x71a7].hex()})
      assert all(x['title_cells_equal_original'] for x in samples) and samples[0]['animation_state']!=samples[1]['animation_state']
      r['title_samples']=samples;r['returned_to_title']=True;v.screenshot(a.folder/'final-title.png');finished=True;break
   r['mapped_disk_calls']={k:v.checkpoint_info(cp)['hits'] for k,cp in guards.items()}
   r['score_policy_calls']={k:v.checkpoint_info(cp)['hits'] for k,cp in policy.items()}
   r['observed_sequence']=''.join(x['module'] for x in r['levels'])
   if not finished:raise AssertionError('Full final D64 run did not complete: '+r['status'])
   assert r['observed_sequence']==base.EXPECTED and r['observed_sequence'].endswith('Y')
   assert r['mapped_disk_calls']=={'LOAD':0,'SAVE':2},r['mapped_disk_calls']
   assert r['score_policy_calls']=={'ScoreEntryGate':1,'ScoreSave':2,'ScoreMarkUsed':0},r['score_policy_calls']
   assert v.checkpoint_info(unlock)['hits']==1
   clean();r['drive_after_play']=disk_settings(v);v.assert_hidden()
  r['sessions'].append(v.close_report);save()
  after_files=disk_files(working)
  assert {k:x for k,x in before_files.items() if k!=b'TAXI-HISCORES'}=={k:x for k,x in after_files.items() if k!=b'TAXI-HISCORES'}
  assert after_files[b'TAXI-HISCORES']==b'\x89\x4a'+bytes.fromhex(r['earned_table'])
  assert after_files[b'TAXI-HISCORES']!=before_files[b'TAXI-HISCORES']
  r['score_file_matches_earned_table']=True;r['other_disk_files_unchanged']=True;r['played_disk_sha256']=sha(working)
  v=DiskPlayVice(base.EXE,a.folder/'reload-vice.log',warp=True,extra_cli=['-drive8type','1541','-8',str(working.resolve())],startup_timeout=90)
  with v:
   configure(v);v.resume_until(0xe5cd,timeout=90);v.basic_command('LOAD"SPACE TAXI",8,1\r')
   v.run_instructions(1);v.resume_until(0xa486,timeout=30)
   v.run_instructions(1);v.resume_until(0xe5cd,timeout=180)
   packed=PRG.read_bytes();origin=int.from_bytes(packed[:2],'little')
   assert v.memory(origin,origin+len(packed)-3,'ram')==packed[2:]
   v.basic_command('RUN\r');v.run_instructions(1);v.resume_until(M['MenuPoll'],timeout=240)
   base.resource_integer(v,'JoyPort2Device',37);pins(255,'Reload cold menu neutral')
   assert b(L['TrainerStartupMenuState'])==1
   assert v.memory(L['TrainerPermissions'],L['TrainerPermissions']+21,'ram')==bytes(22)
   r['reload']={'ScoreReadValid':b(L['ScoreReadValid']),'ScoreDevice':b(L['ScoreDevice']),
      'drive':disk_settings(v),'table':v.memory(0x4a89,0x4b82,'ram').hex()}
   assert r['reload']['ScoreReadValid']==1 and r['reload']['ScoreDevice']==8
   assert r['reload']['table']==r['earned_table']
   v.run_instructions(50000);v.resume_until(M['MenuPoll']);v.screenshot(a.folder/'cold-reload-menu.png')
   pins(239,'Accept reload all-NO menu');v.resume_until(M['MenuStart']);v.resume_until(0x445d);pins(255,'Release reload menu FIRE')
   v.resume_until(0x47e4,timeout=180);v.screenshot(a.folder/'cold-reload-title.png');v.assert_hidden()
   r['fresh_process_disk_reload_equal_earned_table']=True
  r['sessions'].append(v.close_report)
  assert all(x['process_closed'] and x['returncode']==0 and not x['kill_used'] for x in r['sessions'])
  r.update(status='passed',new_full_playthrough=True,secret_level_naturally_completed=True,new_full_playthrough_of_rebuilt_release=True)
 except BaseException as e:
  r.update(status='failed',error=str(e),traceback=traceback.format_exc());print(r['traceback'],flush=True)
 finally:
  if v:
   v.close()
   if v.close_report not in r['sessions']:r['sessions'].append(v.close_report)
  r['loops']=frame+1;r['sources_unchanged']=all(sha(q)==h for q,h in bindings.items())
  if not r['sources_unchanged']:r.update(status='failed',error='Bound source artifact changed during qualification')
  save();print(json.dumps({'status':r['status'],'loops':frame+1,'seconds':r['elapsed_seconds'],'sessions':r['sessions']}),flush=True)
 return 0 if r['status']=='passed' else 1

if __name__=='__main__':raise SystemExit(main())
