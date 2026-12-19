from pathlib import Path
import hashlib,json,re
from py65.devices.mpu6502 import MPU
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;SRC=ROOT/'UltimateCustomDemos'
prg=SRC/'build/preflight.prg';blob=prg.read_bytes();base=int.from_bytes(blob[:2],'little')
labels={m.group(2):int(m.group(1),16) for line in (SRC/'build/preflight.labels').read_text().splitlines() if(m:=re.match(r'al ([0-9a-fA-F]+) \.(\w+)',line))}
assert labels['ScoreLoad']==0x33c and labels['DemoRuntimeStart']==0x33c and labels['DemoRuntimeEnd']<=labels['ScoreSave']==0x3b6
assert labels['DemoRuntimeEnd']-labels['DemoRuntimeStart']<=128
assert labels['DemoInstallImage']==0xa0f and labels['DemoInstallImageEnd']<0xd00
assert labels['ScoreInstallImageEnd']==0x9d5

def routine(m,address,stub=None):
 c=MPU(memory=m);c.sp=0xff;c.stPushWord(0x02ff);c.pc=address
 for n in range(100000):
  if c.pc==0x300:return c,n
  if 0xffb7<=c.pc<=0xffd8:
   assert stub,hex(c.pc);stub(c,c.pc);c.pc=(c.stPopWord()+1)&65535
  else:c.step()
 raise AssertionError((hex(c.pc),'steps'))

def run_case(name,data=b'',device=8,open_error=False,chkin_error=False,serial_error_at=None):
 m=[0xa5]*65536;m[base:base+len(blob)-2]=blob[2:]
 original=m.copy()
 assert m[0x5eb6:0x5eb9]==[0x20,labels['ScoreColdLoad']&255,labels['ScoreColdLoad']>>8]
 assert m[0x5eb9:0x5ebc]==[0x20,labels['StartupFixedResident']&255,labels['StartupFixedResident']>>8]
 c,n=routine(m,labels['ScoreInstall']);assert c.sp==0xff
 installed=bytes(m[0x33c:0x3fc]);expected=bytes(original[labels['ScoreInstallImage']:labels['ScoreInstallImageEnd']]);assert installed==expected
 score_save=bytes(m[labels['ScoreSave']:0x3fc]);coldimage=bytes(m[0xa00:labels['DemoInstallImageEnd']]);scores=bytes(m[0x4a89:0x4b83]);sprite=bytes(m[0x7f8:0x800]);m[0xba]=device
 state=dict(pos=0,status=0,calls=[])
 def stub(c,address):
  state['calls'].append(f'{address:04x}')
  if address==0xffba:state['lfs']=[c.a,c.x,c.y]
  elif address==0xffbd:state['filename']=bytes(m[c.x+256*c.y:c.x+256*c.y+c.a]).decode('ascii')
  elif address==0xffc0:c.p=(c.p&~1)|int(open_error)
  elif address==0xffc6:c.p=(c.p&~1)|int(chkin_error)
  elif address==0xffcf:
   pos=state['pos'];c.a=data[pos] if pos<len(data) else 0;state['pos']+=1
   state['status']=0x40 if state['pos']>=len(data) else 0
   if state['pos']==serial_error_at:state['status']=2
  elif address==0xffb7:c.a=state['status'];c.FlagsNZ(c.a)
  elif address not in [0xffcc,0xffc3]:raise AssertionError(hex(address))
 c,n=routine(m,labels['ScoreColdLoad'],stub)
 valid=(8<=device<=30 and not open_error and not chkin_error and len(data)==252 and data[:2]==bytes.fromhex('894a') and serial_error_at is None)
 invariants=dict(runtime_exact_copy=bytes(m[labels['DemoRuntimeStart']:labels['DemoRuntimeEnd']])==bytes(original[labels['DemoInstallImage']:labels['DemoInstallImageEnd']]),live_score_save_intact=bytes(m[0x3b6:0x3fc])==score_save,cold_installer_image_intact=bytes(m[0xa00:labels['DemoInstallImageEnd']])==coldimage,sprite_pointers_preserved=bytes(m[0x7f8:0x800])==sprite,stack_balanced=c.sp==0xff,bounded_score_read=state['pos']<=252,score_device=m[labels['ScoreDevice']]==(device if 8<=device<=30 else 0),score_valid=m[labels['ScoreReadValid']]==int(valid),score_table_matches=(bytes(m[0x4a89:0x4b83])== (data[2:] if valid else scores)))
 assert all(invariants.values()),(name,invariants)
 if device==0:assert state['calls']==[]
 return dict(name=name,status='passed',input_length=len(data),device=device,read_bytes=state['pos'],valid=valid,steps=n,calls=len(state['calls']),invariants=invariants)

valid=bytes.fromhex('894a')+bytes((i*11+7)&255 for i in range(250))
cases=[run_case('no-boot-device',device=0),run_case('valid-score-file',valid),run_case('valid-device30',valid,device=30),run_case('invalid-device31',valid,device=31),run_case('missing-file-open-error',open_error=True),run_case('missing-file-empty',b''),run_case('bad-header',bytes.fromhex('894b')+valid[2:]),run_case('short251-bytes',valid[:-1]),run_case('overlong253-bytes',valid+b'X'),run_case('open-failure',valid,open_error=True),run_case('chkin-failure',valid,chkin_error=True),run_case('serial-read-failure',valid,serial_error_at=110)]
report=dict(status='passed',scope='py65 cold score-read/install component with KERNAL stubs; actual IEC behavior is outside this report.',preflight=dict(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()),memory=dict(cold_score_reader='033c..03b5',live_score_save_and_eligibility='03b6..03fb',new_demo_runtime=f"033c..{labels['DemoRuntimeEnd']-1:04x}",untouched_gap=f"{labels['DemoRuntimeEnd']:04x}..03b5",cold_source=f"0a00..{labels['DemoInstallImageEnd']-1:04x}",score_input_write_maximum='09fd',old_score_install_source='0915..09d4'),case_count=len(cases),cases=cases,conclusion='Cold score read returns before demo-helper bytes overwrite dead ScoreLoad; all70 live score SAVE/eligibility bytes remain intact. First resident demo occurs only after this copy by hookorder5eb6/5eb9.')
OUT.joinpath('DEMO_COLD_INSTALL_COMPONENT_REVIEW.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='passed',case_count=len(cases),report_sha256=hashlib.sha256((OUT/'DEMO_COLD_INSTALL_COMPONENT_REVIEW.json').read_bytes()).hexdigest()),indent=2))
