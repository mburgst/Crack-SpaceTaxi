from pathlib import Path
import hashlib,json,re,subprocess
from py65.devices.mpu6502 import MPU
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
SRC=ROOT/'UltimateCustomDemos'
TASS=Path(r'C:/C64/Tools/64tass-1.60.3243/64tass.exe')
raw=OUT/'component-demo-io.raw';labelsfile=OUT/'component-demo-io.labels'
cmd=[str(TASS),'-i','-b','-o',str(raw),'-l',str(labelsfile),'--vice-labels','DemoIO-Build.asm']
p=subprocess.run(cmd,cwd=str(SRC),capture_output=True,text=True)
OUT.joinpath('component-assembly.log').write_text(p.stdout+p.stderr,encoding='utf-8')
assert p.returncode==0,p.stdout+p.stderr
labels={m.group(2):int(m.group(1),16) for line in labelsfile.read_text().splitlines() if(m:=re.match(r'al ([0-9a-fA-F]+) \.(\w+)',line))}
imports={m.group(1):int(m.group(2),16) for line in (SRC/'generated/menu-imports.asm').read_text().splitlines() if(m:=re.match(r'(\w+) = \$([0-9a-fA-F]+)',line))}
labels.update(imports)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def run_case(name,data=b'',operation=0,expected_valid=False,expected_end=None,open_error=False,chkin_error=False,never_eoi=False,serial_error_at=None,save_error=False,save_status=0,ptr=0x0904,raster_msb=1):
 memory=[(i*73+(i>>8)*19+0x35)&255 for i in range(65536)]
 overlay=raw.read_bytes();memory[0x400:0x400+len(overlay)]=overlay
 memory[labels['DemoOperation']]=operation;memory[labels['DemoReadValid']]=0
 memory[labels['DemoStatus']]=0x55;memory[labels['DemoEnd']]=2;memory[labels['DemoEnd']+1]=0x16
 memory[labels['ScoreDevice']]=8;memory[0x716b]=ord('H');memory[0x3f]=ptr&255;memory[0x40]=ptr>>8
 if operation==1:
  memory[0x902:0x906]=[0x80,3,0x81,2]
  if ptr==0x1600:memory[0x902:0x1602]=[0x80,200]*1664
 memory[1]=0x35;memory[0xd011]=0x1b|(raster_msb<<7);memory[0xd012]=0xfc;memory[0xd015]=0xaf;memory[0x0314]=0x52;memory[0x0315]=0xcf
 before=memory.copy();cpu=MPU(memory=memory);cpu.pc=0x400;cpu.p=0x39;cpu.sp=0xff;cpu.stPushWord(0x02ff)
 state=dict(pos=0,status=0,filename='',lfs=None,calls={},opened=[],saved=None)
 def kernal(address):
  state['calls'][f'{address:04x}']=state['calls'].get(f'{address:04x}',0)+1
  # Deliberately clobber every backed-up ZP byte except the caller-owned
  # FB/FC stream pointer. This is adversarial preservation coverage, not
  # a claim that the real KERNAL modifies all these bytes.
  for i in list(range(2,0xfb))+[0xfd,0xfe,0xff]:memory[i]=(i+state['calls'][f'{address:04x}'])&255
  if address==0xffba:state['lfs']=(cpu.a,cpu.x,cpu.y)
  elif address==0xffbd:state['filename']=bytes(memory[cpu.x+256*cpu.y:cpu.x+256*cpu.y+cpu.a]).decode('ascii')
  elif address==0xffc0:
   state['opened'].append(state['filename']);cpu.p=(cpu.p&~1)|int(open_error)
   if open_error:cpu.a=5;state['status']=0x80
  elif address==0xffc6:cpu.p=(cpu.p&~1)|int(chkin_error)
  elif address==0xffcf:
   pos=state['pos'];cpu.a=data[pos] if pos<len(data) else 0
   state['pos']+=1
   state['status']=0 if never_eoi else (0x40 if state['pos']>=len(data) else 0)
   if serial_error_at==state['pos']:state['status']=2
  elif address==0xffb7:cpu.a=state['status']
  elif address==0xffd8:
   start=memory[cpu.a]+256*memory[(cpu.a+1)&255];end=cpu.x+256*cpu.y
   state['saved']=bytes([start&255,start>>8]+memory[start:end]).hex()
   state['save_start']=f'{start:04x}';state['save_end']=f'{end:04x}'
   cpu.p=(cpu.p&~1)|int(save_error);cpu.a=5 if save_error else 0;state['status']=save_status
  elif address not in [0xffcc,0xffc3]:raise AssertionError(hex(address))
  cpu.pc=(cpu.stPopWord()+1)&65535
 for step in range(300000):
  if cpu.pc==0x0300:break
  if cpu.pc in [0xffba,0xffbd,0xffc0,0xffc6,0xffcf,0xffb7,0xffcc,0xffc3,0xffd8]:kernal(cpu.pc)
  else:cpu.step()
 else:raise AssertionError((name,'step limit',hex(cpu.pc)))
 valid=bool(memory[labels['DemoReadValid']])
 end=memory[labels['DemoEnd']]+256*memory[labels['DemoEnd']+1]
 invariants={
  'all_zero_page_02_ff_restored':memory[2:256]==before[2:256],
  'bank_restored':memory[1]==before[1],
  'irq_vector_restored':memory[0x314:0x316]==before[0x314:0x316],
  'display_bits_0_6_restored':memory[0xd011]==(before[0xd011]&0x7f),
  'raster_compare_252_restored':memory[0xd012]==0xfc and ((memory[0xd011]&0x80)<<1|memory[0xd012])==252,
  'sprites_enable_restored':memory[0xd015]==before[0xd015],
  'sprite_pointers_preserved':memory[0x7f8:0x800]==before[0x7f8:0x800],
  'asset_boundary_1602_176f_preserved':memory[0x1602:0x1770]==before[0x1602:0x1770],
  'stack_balanced':cpu.sp==0xff,
  'flags_restored':cpu.p==0x39,
 }
 assert all(invariants.values()),(name,invariants)
 if operation==0:
  assert valid==expected_valid,(name,'valid',valid)
  if expected_valid:
   assert end==expected_end,(name,'end',hex(end))
   assert bytes(memory[0x902:end])==data[2:],(name,'payload')
  assert state['pos']<=3330,(name,'read bound',state['pos'])
 elif operation==1:
  assert state['save_start']=='0902' and state['save_end']==f'{ptr+2:04x}'
  assert state['saved']==bytes([2,9]+before[0x902:ptr+2]).hex(),(name,'save bytes')
  assert memory[labels['DemoStatus']]==(5 if save_error else save_status)
 elif operation==2:
  assert state['opened']==['S:TAXI-DEMO-T','S:TAXI-DEMO-S','S:TAXI-DEMO-M','S:TAXI-DEMO-H'],state['opened']
  assert state['calls'].get('ffc3')==4
 result=dict(name=name,status='passed',operation=operation,input_bytes=len(data),d011_live_raster_msb=raster_msb,restored_compare_line=252,input_sha256=hashlib.sha256(data).hexdigest(),steps=step,read_bytes=state['pos'],read_valid=valid,end=f'{end:04x}',file_operations=state['calls'],opened=state['opened'],invariants=invariants)
 if state['saved'] is not None:result.update(saved_bytes=len(bytes.fromhex(state['saved'])),saved_sha256=hashlib.sha256(bytes.fromhex(state['saved'])).hexdigest())
 return result

cases=[
 ('valid-one-pair-raster-high',bytes.fromhex('02098001'),dict(expected_valid=True,expected_end=0x904,raster_msb=1)),
 ('valid-one-pair-raster-low',bytes.fromhex('02098001'),dict(expected_valid=True,expected_end=0x904,raster_msb=0)),
 ('valid-maximum',bytes.fromhex('0209')+bytes([0x9f,200])*1664,dict(expected_valid=True,expected_end=0x1602)),
 ('empty-file',b'',{}),('header-only',bytes.fromhex('0209'),{}),('short-header',b'\x02',{}),
 ('bad-load-header-low',bytes.fromhex('03098001'),{}),('bad-load-header-high',bytes.fromhex('020a8001'),{}),
 ('odd-truncated-pair',bytes.fromhex('0209800181'),{}),
 ('illegal-control-low',bytes.fromhex('02090001'),{}),('illegal-control-high',bytes.fromhex('0209a001'),{}),
 ('zero-duration',bytes.fromhex('02098000'),{}),('duration201',bytes.fromhex('020980c9'),{}),
 ('oversize3330-payload',bytes.fromhex('0209')+bytes([0x80,1])*1665,{}),
 ('oversize-without-eoi',bytes.fromhex('0209')+bytes([0x80,1])*1665,dict(never_eoi=True)),
 ('serial-error-on-control',bytes.fromhex('02098001'),dict(serial_error_at=3)),
 ('serial-error-on-count',bytes.fromhex('02098001'),dict(serial_error_at=4)),
 ('open-failure',bytes.fromhex('02098001'),dict(open_error=True)),
 ('chkin-failure',bytes.fromhex('02098001'),dict(chkin_error=True)),
]
results=[run_case(name,data,**kwargs) for name,data,kwargs in cases]
for p in sorted((ROOT/'D64').glob('demo-*.prg')):
 data=p.read_bytes()[:-1]
 results.append(run_case('original-'+p.stem+'-even-normalized',data,expected_valid=True,expected_end=0x902+len(data)-2))
results.extend([
 run_case('save-two-pairs',operation=1),run_case('save-full-buffer',operation=1,ptr=0x1600),
 run_case('save-carry-failure',operation=1,save_error=True),run_case('save-status-failure',operation=1,save_status=2),
 run_case('scratch-four-files',operation=2),run_case('scratch-open-failures',operation=2,open_error=True),
])
report=dict(status='passed',scope='py65 component tests with explicit KERNAL stubs; native VICE media tests remain required.',sources={str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in [SRC/'demo-io.asm',SRC/'demo-resident.asm',SRC/'loader.asm',SRC/'generated/menu-imports.asm',raw]},assembly_command=cmd,case_count=len(results),cases=results,review_findings=[
 'No out-of-buffer file store is reachable from the bounded reader: header2bytes plus3328payloadbytes is the maximum consumed.',
 'EOI is accepted only after a complete count byte; header-only, odd-length, invalidcontrol and count0/201 are rejected.',
 'All original files require the final odd junkbyte removed before they match the new even-pair custom format.',
 'All248low ZP bytes plus6high ZP bytes, flags, bank, IRQvector, displaybits0..6 andspriteenable restored under adversarialstubclobbering. LiveD011rasterbit7 is masked, preserving original compare252 with D012FC; explicit raster-high/raster-low fixtures pass.',
 '0400..06ffoverlay cannotreach07f8spritepointers; ZPbackupends07f7.',
 'RecordingFrame freezesa validlastpairatfullbuffer, returnsneutral80, andSAVEendpointer+2remainsvalid.',
 'Finalpairprefetchloads countfromend+1(up to1603)beforeadvancingpointertoend; nextguardendsplaybackbeforeusingit. PhysicalRAMreadsafe, nofilebyteexecuted.',
 '5ec4doesnotrepairSP: DemoPlaybackEnd correctly returnsneutralandusesoriginal7164=3/7165=1deathdispatch ratherthan jumpingoutofnestedframes.',
 'KERNALtimeout/nativeIEC behavior, actualoverlaydepack, realIRQinteraction, realDISKFULL/read-only errors, actualredraw andnaturalrecordflow areoutsidecomponentstubs andmustbecheckedinVICE.',
])
OUT.joinpath('DEMO_IO_COMPONENT_REVIEW.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
OUT.joinpath('DEMO_IO_COMPONENT_REVIEW.txt').write_text('OPTIONAL CUSTOM DEMO I/O COMPONENT REVIEW\n\nPassed '+str(len(results))+' cases. py65 and KERNAL stubs; this is not native VICE qualification.\n\n'+'\n'.join(report['review_findings'])+'\n\n'+'\n'.join(x['name']+': passed' for x in results)+'\n',encoding='utf-8')
print(json.dumps(dict(status='passed',case_count=len(results),report_sha256=sha(OUT/'DEMO_IO_COMPONENT_REVIEW.json')),indent=2))
