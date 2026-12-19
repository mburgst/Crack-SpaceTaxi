from pathlib import Path
import hashlib,json,re
from py65.devices.mpu6502 import MPU
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;SRC=ROOT/'UltimateCustomDemos'
prg=SRC/'build/preflight.prg';blob=prg.read_bytes();base=int.from_bytes(blob[:2],'little')
labels={m.group(2):int(m.group(1),16) for line in (SRC/'build/preflight.labels').read_text().splitlines() if(m:=re.match(r'al ([0-9a-fA-F]+) \.(\w+)',line))}

def fresh():
 m=[0xa5]*65536;m[base:base+len(blob)-2]=blob[2:]
 if 'ScoreColdLoad' in labels:
  call(m,labels['ScoreInstall']);m[0xba]=0;call(m,labels['ScoreColdLoad'])
 m[0x721c]=1;m[0x5e9d]=0;m[0x3f]=2;m[0x40]=9;m[labels['DemoEnd']]=6;m[labels['DemoEnd']+1]=9;m[0x4740]=3;m[0x7164]=0;m[0x7165]=0x37;m[0x902:0x908]=[0x80,3,0x81,1,0xa5,0x5a];return m

def call(m,address,a=0x9f,stop=0x300):
 c=MPU(memory=m);c.sp=0xff;c.stPushWord(0x02ff);c.pc=address;c.a=a
 for n in range(1000):
  c.step()
  if c.pc==stop:return c,n+1
 raise AssertionError((hex(c.pc),'step-limit'))

results=[]
m=fresh();c,n=call(m,0x48f2);assert c.a==0x80 and m[0x4740]==2 and m[0x3f]==2 and c.sp==0xff
results.append(dict(name='ordinary-pair-original-playback',status='passed',steps=n))
m=fresh();m[0x3f]=4;m[0x4740]=1;c,n=call(m,0x48f2);assert c.a==0x81 and m[0x3f]==6 and m[0x4740]==0x5a and c.sp==0xff
results.append(dict(name='last-pair-prefetch-safe',status='passed',steps=n,unused_prefetch_value='5a'))
c,n=call(m,0x48f2);assert c.a==0x80 and m[0x3f]==6 and m[0x7164]==3 and m[0x7165]==1 and c.sp==0xff
results.append(dict(name='exclusive-end-schedules-original-dispatch',status='passed',steps=n))
m[0xd01e]=m[0xd01f]=0;c,n=call(m,0x6966,stop=0x5ec4);assert c.sp==0xff
results.append(dict(name='original-death-dispatch-balanced-title-return',status='passed',steps=n,pc='5ec4',sp='ff'))
m=fresh();m[0x721c]=0;before=m.copy();c,n=call(m,0x48f2,a=0x95);assert c.a==0x95 and m[0x3f]==2 and m[0x4740]==3 and m[0x7164]==0 and c.sp==0xff
results.append(dict(name='normal-game-input-unchanged',status='passed',steps=n))
m=fresh();m[0x5e9d]=1;m[0x3f]=0;m[0x900:0x902]=[0,255];c,n=call(m,0x48f2,a=0x89);assert c.a==0x89 and m[0x902:0x904]==[0x89,1] and m[0x3f]==2 and c.sp==0xff
results.append(dict(name='original-recording-first-pair',status='passed',steps=n))
for pointer in [0x1600,0x16fe,0x1700]:
 m=fresh();m[0x5e9d]=1;m[0x3f]=pointer&255;m[0x40]=pointer>>8;before=m.copy();c,n=call(m,0x48f2,a=0x9f)
 # Only processor stack may change. The guard must touch no RAM at all.
 changes=[x for x in range(65536) if before[x]!=m[x] and not 0x100<=x<0x200]
 assert c.a==0x80 and c.sp==0xff and changes==[],(hex(pointer),changes)
 results.append(dict(name='record-full-neutral-'+hex(pointer),status='passed',steps=n))
m=fresh();m[0x3f]=0;m[0x40]=0x16;m[labels['DemoEnd']]=2;m[labels['DemoEnd']+1]=0x16;m[0x1600:0x1604]=[0x9f,1,0xcc,0xdd];m[0x4740]=1;c,n=call(m,0x48f2);assert c.a==0x9f and m[0x3f]==2 and m[0x40]==0x16 and m[0x4740]==0xdd
c,n2=call(m,0x48f2);assert c.a==0x80 and m[0x7164]==3 and m[0x7165]==1 and c.sp==0xff
results.append(dict(name='maximum-buffer-final-pair-and-end',status='passed',steps=n+n2,read_ahead='1603',endpoint='1602'))
for control in range(256):
 m=fresh();m[0x5e9d]=1;m[0x3f]=0;m[0x900:0x902]=[0,255];c,n=call(m,0x48f2,a=control)
 expected=0x80|(control&0x1f)
 assert c.a==expected and m[0x902:0x904]==[expected,1] and c.sp==0xff,(control,c.a,m[0x902:0x904])
results.append(dict(name='all256-raw-CIA-controls-normalized-preserving-low5',status='passed',raw_values=256))
for letter in 'HMSTZ':
 m=fresh();m[0x716b]=ord(letter);c,n=call(m,labels['DemoBuiltinEnd'])
 actual=m[labels['DemoEnd']]+256*m[labels['DemoEnd']+1]
 source_letter=letter if letter in 'HMST' else 'H'
 expected=0x902+len((ROOT/('D64/demo-'+source_letter.lower()+'.prg')).read_bytes())-3
 assert actual==expected and c.sp==0xff,(letter,hex(actual),hex(expected))
 m[0x3f]=actual&255;m[0x40]=actual>>8;c,n2=call(m,0x48f2)
 assert c.a==0x80 and m[0x7164]==3 and m[0x7165]==1 and c.sp==0xff
 m[0xd01e]=m[0xd01f]=0;c,n3=call(m,0x6966,stop=0x5ec4);assert c.sp==0xff
 results.append(dict(name='builtin-exact-pair-bound-'+letter,status='passed',bound=f'{actual:04x}',source_complete_pair_bytes=expected-0x902,steps=n+n2+n3))
report=dict(status='passed',scope='py65 originalengine plus candidate preflight binary; no VIC/CIA hardware timing simulated.',preflight=dict(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()),labels={k:f'{labels[k]:04x}' for k in ['DemoPlaybackFrame','DemoEnd','RecordingFrame']},case_count=len(results),cases=results)
OUT.joinpath('DEMO_PLAYBACK_COMPONENT_REVIEW.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='passed',case_count=len(results),report_sha256=hashlib.sha256((OUT/'DEMO_PLAYBACK_COMPONENT_REVIEW.json').read_bytes()).hexdigest()),indent=2))
