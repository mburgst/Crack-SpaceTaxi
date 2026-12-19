"""Frozen native score-policy component harness for the updated D64.

Real1541 BASIC LOAD/RUN of a copy of the previous actually earned-score D64.
Only input changes plus declared cash/lives/ground-pose fixtures are allowed.
Code, PC, trainer flags, eligibility latch and score-table writes are denied.
"""
from pathlib import Path
import hashlib,json,shutil,struct,sys

ROOT=Path(r'C:/C64/Source/Space_Taxi')
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'Analysis/score-disk-20261016/native-policy')]
import qualify_scores_native_v3 as old
from hidden_vice import HiddenViceBinary
from qualify_keyboard import resource_integer,set_matrix,KEYS
GAME=ROOT/'UltimateStartupMenu'
PRG=GAME/'build/SpaceTaxi-Ultimate.dali.prg'
DISK=GAME/'build/SpaceTaxi-Ultimate.d64'
PIN='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
DISK_PIN='6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
FULL=ROOT/'Analysis/updated-d64-playthrough-20261017/full-d64-01/qualification.json'
FLAGS=('TrainerNoGravity','TrainerUnlimitedFuel','TrainerFreezeFare','TrainerUnlimitedLives',
 'TrainerSmallTaxi','ExtrasFreeFuel','ExtrasNoCollisions','ExtrasOneFare','ExtrasNoFarePenalties',
 'ExtrasCannotKillFares','ExtrasNoControl','ExtrasNoEnvironment','ExtrasNoSpeed','ExtrasNoMovingEnvironment')
HOTKEYS=('F1','F3','F5','L','M','F','C','1','P','K','I','E','S','V')
KEYS.update({'M':(4,4),'F':(2,5),'1':(7,0),'P':(5,1),'K':(4,5),'I':(4,1),
 'E':(1,6),'S':(1,5),'V':(3,7),'A':(1,2),'T':(2,6),'N':(4,7),
 'Y':(3,1),'B':(3,4),'G':(3,2),'H':(3,5),'J':(4,2),'R':(2,1),
 'U':(3,6),'W':(1,1),'Z':(1,4)})
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def labels(p):
 import re
 out={}
 for line in Path(p).read_text().splitlines():
  m=re.fullmatch(r'al\s+(?:C:)?([0-9a-fA-F]+)\s+\.(\w+)',line.strip())
  if m:out[m[2]]=int(m[1],16)
 return out
def drive(v):
 out={}
 for name in ('Drive8TrueEmulation','TrapDevice8','Drive8Type'):
  b=name.encode();z=v.request(0x51,bytes([len(b)])+b);assert z[0]==1
  out[name]=int.from_bytes(z[2:2+z[1]],'little')
 assert out=={'Drive8TrueEmulation':1,'TrapDevice8':0,'Drive8Type':1541},out
 return out

class GuardVice(old.ScoreVice):
 basic=False
 allowed=tuple(x for x in old.ScoreVice.allowed if x!=(0xba,0xba))
 def request(self,cmd,body=b'',timeout=60):
  if cmd==0x72 and self.basic:return HiddenViceBinary.request(self,cmd,body,timeout)
  return super().request(cmd,body,timeout)
 def basic_command(self,s):
  assert s in ('LOAD"SPACE TAXI",8,1\r','RUN\r')
  self.basic=True
  try:
   b=s.encode();self.request(0x72,bytes([len(b)])+b)
  finally:self.basic=False

class Harness:
 def __init__(self,folder,case,producer):
  self.folder=Path(folder);self.folder.mkdir(parents=True,exist_ok=False)
  self.L={}
  for p in (GAME/'build/SpaceTaxi.labels',GAME/'build/menu.labels'):self.L.update(labels(p))
  q=load(FULL);assert q['status']=='passed' and q['candidate_sha256']==PIN and q['final_d64_sha256']==DISK_PIN
  assert sha(PRG)==PIN and sha(DISK)==DISK_PIN
  source=Path(q['working_disk']);assert sha(source)==q['played_disk_sha256']
  self.disk=self.folder/'SpaceTaxi-policy-test.d64';shutil.copyfile(source,self.disk)
  self.before=old.disk_files(self.disk)
  assert self.before[b'SPACE TAXI']==PRG.read_bytes()
  assert self.before[b'TAXI-HISCORES']==b'\x89\x4a'+bytes.fromhex(q['earned_table'])
  assert b'CODEX' in self.before[b'TAXI-HISCORES']
  self.seed=self.before[b'TAXI-HISCORES'][2:]
  self.v=None
  self.r={'status':'running','case':case,'scope':__doc__,'candidate_sha256':PIN,'final_d64_sha256':DISK_PIN,
   'actual_earned_score_source':str(source),'actual_full_receipt_sha256':sha(FULL),'working_disk':str(self.disk),
   'before_disk_sha256':sha(self.disk),'seed_table':self.seed.hex(),
   'source_bindings':{str(p):sha(p) for p in (Path(producer),Path(__file__),Path(old.__file__),PRG,DISK,GAME/'build/SpaceTaxi.labels',GAME/'build/menu.labels',FULL)},
   'fixtures':[],'matrix':[],'inputs':[],'states':[],'checks':[],'sessions':[],
   'no_code_PC_register_flag_latch_table_writes':True,'no_game_GETIN_feed':True,'component_qualification_only':True}
  self.save()
 def save(self):
  (self.folder/'qualification.json').write_bytes((json.dumps(self.r,indent=2)+'\n').encode())
 def b(self,a):return self.v.memory(a,a,'ram')[0]
 def mem(self,a,b):return self.v.memory(a,b,'ram')
 def to(self,pc,timeout=180):self.v.run_instructions(1);return self.v.resume_until(pc,timeout=timeout)
 def frame(self):return self.to(0x5f40)
 def pins(self,bits,tag='joystick'):
  resource_integer(self.v,'JoyPort2Device',37);self.v.joystick(1,255^bits)
  self.r['inputs'].append({'tag':tag,'bits':bits,'PC':self.v.registers()['PC']})
 def matrix(self,keys,tag):
  resource_integer(self.v,'JoyPort2Device',1);self.v.keyboard_roundtrip=True
  try:z=set_matrix(self.v,self.folder,str(len(self.r['matrix'])).zfill(3)+'-'+tag,keys)
  finally:self.v.keyboard_roundtrip=False
  assert all(z[k] for k in ('c64_ram_unchanged','pc_unchanged','other_snapshot_bytes_unchanged'))
  z['tag']=tag;self.r['matrix'].append(z);self.save()
 def keyto(self,keys,pc,tag):self.matrix(keys,tag+'-down');self.to(pc);self.matrix([],tag+'-up')
 def live_key(self,keys,predicate,tag):
  self.matrix(keys,tag+'-down')
  for _ in range(32):
   self.frame()
   if predicate():break
  else:raise AssertionError('Physical key phase failed: '+tag)
  self.matrix([],tag+'-up')
  for _ in range(32):
   self.frame()
   if self.b(0xc5)==0x40 and not self.b(0x28d)&2:break
  else:raise AssertionError('Physical key release failed: '+tag)
 def state(self,tag):
  d={'tag':tag,'PC':self.v.registers()['PC'],'tainted':self.b(self.L['ScoreTainted']),
   'force_reset':self.b(self.L['ScoreForceReset']),'read_valid':self.b(self.L['ScoreReadValid']),
   'device':self.b(self.L['ScoreDevice']),'flags':[self.b(self.L[n]) for n in FLAGS],
   'permissions':list(self.mem(self.L['TrainerPermissions'],self.L['TrainerPermissions']+21)),
   'table':self.mem(0x4a89,0x4b82).hex(),'cabbie':self.b(0x7214),'cabbies':self.b(0x7213),
   'secret_kill':self.b(0x5569),'manual_selector':self.b(0x5568)}
  self.r['states'].append(d);self.save();return d
 def open(self,reload=False):
  assert self.v is None or self.v.process.poll() is not None
  self.v=GuardVice(old.VICE,self.folder/('reload-vice.log' if reload else 'vice.log'),warp=True,
    extra_cli=['-drive8type','1541','-8',str(self.disk.resolve())],startup_timeout=90)
  self.v.__enter__()
  for k,n in [('Drive8TrueEmulation',1),('TrapDevice8',0),('AutostartHandleTrueDriveEmulation',0)]:resource_integer(self.v,k,n)
  self.r['drive_reload' if reload else 'drive_before']=drive(self.v)
  self.calls={n:self.v.checkpoint(self.L[n],stop=False) for n in ('ScoreRunBegin','ScoreEntryGate','ScoreSave','ScoreResetBegin','ScoreMarkUsed')}
  self.saves=self.v.checkpoint(0xffd8,stop=False);expr=b'(@cpu:$0001 & $02) != $00'
  self.v.request(0x22,struct.pack('<IB',self.saves,len(expr))+expr)
  self.v.resume_until(0xe5cd,timeout=90);self.v.basic_command('LOAD"SPACE TAXI",8,1\r')
  self.to(0xa486);self.to(0xe5cd,timeout=240)
  packed=PRG.read_bytes();a=int.from_bytes(packed[:2],'little');assert self.mem(a,a+len(packed)-3)==packed[2:]
  self.v.basic_command('RUN\r');self.v.run_instructions(1);self.v.resume_until(self.L['MenuPoll'],timeout=240)
  self.pins(0,'cold menu neutral');assert self.b(self.L['TrainerStartupMenuState'])==1
  assert self.b(self.L['ScoreReadValid'])==1 and self.b(self.L['ScoreDevice'])==8
  expected=old.disk_files(self.disk)[b'TAXI-HISCORES'][2:];assert self.mem(0x4a89,0x4b82)==expected
  self.state('fresh-reload-menu' if reload else 'cold-automatic-menu')
  self.r['all40008_BASIC_payload_bytes_verified']=True
  return self
 def counts(self):return {n:self.v.checkpoint_info(cp)['hits'] for n,cp in self.calls.items()}
 def save_hits(self):return self.v.checkpoint_info(self.saves)['hits']
 def menu(self,wanted):
  cold=self.b(self.L['TrainerStartupMenuState'])==1
  if not cold:
   self.pins(16,'later title FIRE');self.to(0x445d);self.pins(0,'release title FIRE');self.v.resume_until(self.L['MenuPoll'])
  def tap(bits):
   self.pins(bits,'menu selection');self.to(self.L['MenuRedraw']);self.pins(0);self.v.resume_until(self.L['MenuPoll']);self.to(self.L['MenuPoll'])
  for row in range(22):
   while self.b(self.L['MenuRow'])!=row:tap(2)
   target=wanted.get(row,0)
   for _ in range(3):
    if self.b(self.L['TrainerPermissions']+row)==target:break
    tap(8)
   assert self.b(self.L['TrainerPermissions']+row)==target
  self.pins(16,'accept menu');self.to(self.L['MenuStart']);self.v.resume_until(0x445d);self.pins(0,'release menu FIRE')
  if cold:
   self.v.resume_until(0x47e4,timeout=240);self.pins(16,'first title FIRE');self.to(0x445d);self.pins(0,'release first title FIRE')
  self.v.resume_until(0x52f7,timeout=240)
  self.state('after-menu-original-cabbie-setup')
 def choose_game(self,shift=0,manual=False,cabbies=1):
  for index in range(1,cabbies):
   self.pins(8,'select another cabbie');self.to(0x52f7);self.pins(0);assert self.b(0x7213)==index;self.to(0x52f7)
  self.pins(16,'accept cabbies');self.to(0x445d);self.pins(0);self.v.resume_until(0x54f8)
  for _ in range(shift):self.pins(2,'shift down');self.to(0x54f3);self.pins(0);self.v.resume_until(0x54f8)
  self.pins(16,'accept shift');self.v.run_instructions(1)
  if manual:
   self.v.resume_until(0x51f9);self.pins(0);self.keyto(['Q'],0x5f40,'manual selector Q')
  else:self.v.resume_until(0x5f18);self.pins(0);self.v.resume_until(0x5f40)
  resource_integer(self.v,'JoyPort2Device',1);assert not self.b(0x721c)
 def fixture(self,a,data,why):
  pc=self.v.registers()['PC'];self.v.write(a,data);assert pc==self.v.registers()['PC']
  self.r['fixtures'].append({'address':hex(a),'hex':bytes(data).hex(),'reason':why,'PC_preserved':True});self.save()
 def crash_game(self,expect_entry,name='POLICY',return_pc=0x47e4,cash_tens=5):
  assert self.v.registers()['PC']==0x5f40 and not self.b(0x7164)
  player=self.b(0x7214)
  self.fixture(0x71cf+player,[1],'Selected cabbie last life before genuine original ground crash')
  self.fixture(0x7c2,[0x66,0x66,0x6a+cash_tens,0x74,0x77,0x74,0x74],'Qualifying cash fixture; original score comparison/insertion stays untouched')
  for a,d in [(0x7d61,[0,170,0,0,225]),(0x714c,[0,0,0,0]),(0x7175,[170]),(0x717d,[225]),(0x7185,[0])]:self.fixture(a,d,'Taxi ground-contact pose only')
  self.state('before-genuine-last-life-crash');self.v.run_instructions(1)
  pc=self.v.resume_until_any([0x4ef3,return_pc],timeout=180)
  assert (pc==0x4ef3)==expect_entry,('Original score-entry policy mismatch',hex(pc),expect_entry)
  if expect_entry:
   for char in name:
    self.keyto([char],0x4f25,'name-'+char);self.to(0x4ed8)
    for _ in range(8):
     self.to(0x4ef3)
     if self.b(0xc5)==0x40:break
   self.keyto(['RETURN'],0x4f72,'name-RETURN');self.to(return_pc,timeout=240)
   assert name.encode() in self.mem(0x4a89,0x4b82)
  self.state('after-original-gameover');self.r['checks'].append({'genuine_last_life_crash':True,'score_entry':expect_entry,'player':player,'name':name if expect_entry else None});self.save()
 def abort(self):
  self.keyto(['STOP'],0x5ec4,'abort-RUNSTOP');self.v.resume_until(0x47e4)
 def close(self):
  if self.v:
   self.v.close()
   if self.v.close_report not in self.r['sessions']:self.r['sessions'].append(self.v.close_report)
   self.save()
 def verify_disk(self,expected=None):
  files=old.disk_files(self.disk)
  assert {k:v for k,v in files.items() if k!=b'TAXI-HISCORES'}=={k:v for k,v in self.before.items() if k!=b'TAXI-HISCORES'}
  if expected is not None:assert files[b'TAXI-HISCORES']==b'\x89\x4a'+expected
  self.r['other_disk_files_unchanged']=True;self.r['after_disk_sha256']=sha(self.disk);return files
 def finish(self):
  self.close()
  assert all(x['process_closed'] and x['returncode']==0 and not x['kill_used'] and x['quit_acknowledged'] for x in self.r['sessions'])
  assert all(sha(p)==h for p,h in self.r['source_bindings'].items())
  self.r['bound_sources_unchanged']=True;self.r['status']='passed';self.r['capture_hashes']={p.name:sha(p) for p in self.folder.glob('*.png')};self.save()
