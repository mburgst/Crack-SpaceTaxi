from pathlib import Path
import hashlib,json,re
from py65.devices.mpu6502 import MPU
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;SRC=ROOT/'UltimateCustomDemos'
prg=SRC/'build/SpaceTaxi-Ultimate.prg';blob=prg.read_bytes();base=int.from_bytes(blob[:2],'little')
labels={m.group(2):int(m.group(1),16) for line in (SRC/'build/SpaceTaxi.labels').read_text().splitlines() if(m:=re.match(r'al ([0-9a-fA-F]+) \.(\w+)',line))}
provenance=json.loads((SRC/'build/provenance.json').read_text())

def call(m,address,a=0,x=0,stop=0x300,stub=None,limit=3000000):
 c=MPU(memory=m);c.pc=address;c.sp=0xff;c.p=0x39;c.a=a;c.x=x;c.stPushWord(0x02ff);seen=[]
 for n in range(limit):
  if c.pc==stop:return c,n,seen
  if c.pc==labels['DaliDepack']:
   assert m[1]==0x34,hex(m[1]);seen.append(dict(pc=f'{c.pc:04x}',bank='34'))
  if m[1]&2 and c.pc in [0xffba,0xffbd,0xffc0,0xffc6,0xffcf,0xffb7,0xffcc,0xffc3,0xffd8]:
   assert stub,hex(c.pc);stub(c,c.pc);c.pc=(c.stPopWord()+1)&65535
  elif m[c.pc]==0xa7:
   # Bitbreaker's depacker uses the NMOS6502 LAX zero-page instruction.
   c.a=m[m[(c.pc+1)&65535]];c.x=c.a;c.FlagsNZ(c.a);c.pc=(c.pc+2)&65535
  else:c.step()
 raise AssertionError((hex(c.pc),'step limit'))

class C64Memory(list):
 # CPU-visible I/O when CHAREN and either ROM-enable bit are set; RAM shadow
 # remains available to the all-RAM depacker. Slices intentionally inspect
 # physical RAM, matching the native harness's named RAM-bank reads.
 def __init__(self,values):super().__init__(values);self.io={}
 def mapped_io(self,address):return 0xd000<=address<=0xdfff and (list.__getitem__(self,1)&4)!=0 and (list.__getitem__(self,1)&3)!=0
 def __getitem__(self,key):
  if isinstance(key,int) and self.mapped_io(key):return self.io.get(key,0)
  return list.__getitem__(self,key)
 def __setitem__(self,key,value):
  if isinstance(key,int) and self.mapped_io(key):self.io[key]=value;return
  list.__setitem__(self,key,value)
 def copy(self):
  result=C64Memory(list.copy(self));result.io=self.io.copy();return result

def fresh():
 m=C64Memory([0xa5]*65536);m[base:base+len(blob)-2]=blob[2:]
 call(m,labels['ScoreInstall']);m[0xba]=0;call(m,labels['ScoreColdLoad']);m[1]=0x37
 return m

results=[]
chunks=provenance['chunks']
for source in provenance['sources']:
 name=source['name'];chunk=next(c for c in chunks if c['name']==name);stream=chunk['address'];m=fresh()
 original=(ROOT/'D64'/name).read_bytes();dest=int.from_bytes(original[:2],'little');expected=(SRC/'generated/packed'/name.replace('.prg','.raw')).read_bytes()
 assert hashlib.sha256(original).hexdigest()==source['original_sha256']
 assert hashlib.sha256(expected).hexdigest()==source['clean_payload_sha256']
 m[labels['PackedDestination']]=dest&255;m[labels['PackedDestination']+1]=dest>>8
 before=m.copy();c,n,seen=call(m,labels['DepackSafe'],a=stream>>8,x=stream&255)
 assert c.sp==0xff and c.p==0x39 and m[1]==0x37 and m[0xf0:0xf6]==before[0xf0:0xf6]
 assert bytes(m[dest:dest+len(expected)])==expected,name
 assert m[dest+len(expected)]==before[dest+len(expected)],name
 assert all(m[z['address']:z['address']+z['size']]==before[z['address']:z['address']+z['size']] for z in chunks),name
 assert bytes(m[0x33c:0x3fc])==bytes(before[0x33c:0x3fc]),name
 results.append(dict(name=name,status='passed',source=f'{stream:04x}',destination=f'{dest:04x}',payload_bytes=len(expected),payload_sha256=hashlib.sha256(expected).hexdigest(),instructions=n,dali_bank_observations=seen,all_51_packed_chunks_preserved=True,cassette_runtime_preserved=True))
assert len(results)==39 and sum(x['name'].startswith('taxi-mod-') for x in results)==25

m=fresh();m[labels['ScoreDevice']]=8;m[0x716b]=ord('H');m[0x314]=0x52;m[0x315]=0xcf;m[0xd011]=0x9b;m[0xd012]=0xfc;m[0xd015]=0xaf
before=m.copy();c,n,seen=call(m,labels['DemoIO'],a=0,stop=0x400)
expected_overlay=(SRC/'generated/packed/demo-io.raw').read_bytes();packed=(SRC/'generated/packed/demo-io.dali').read_bytes();parts=b''.join((SRC/f'generated/packed/demo-io-part{i}.bin').read_bytes() for i in range(8))
assert len(parts)%8==0 and len(packed)<=len(parts) and parts[:len(packed)]==packed
assert bytes(m[0x400:0x400+len(expected_overlay)])==expected_overlay
assert bytes(m[0x600:0x600+len(parts)])==parts
assert len(expected_overlay)<=0x200 and 0x600+len(parts)<=0x7f8
assert m[0x7f8:0x800]==before[0x7f8:0x800] and m[1]==0x37 and m[2:256]==before[2:256] and c.sp==0xfd
assert all(m[z['address']:z['address']+z['size']]==before[z['address']:z['address']+z['size']] for z in chunks)
state=dict(pos=0,status=0)
data=bytes.fromhex('02098001')
def stub(c,address):
 # Exercise the actual complete staged-overlay call, including the temporal
 # reuse of0700..0767 after the compressed source has been consumed.
 if address in [0xffc0,0xffc6]:c.p&=~1
 elif address==0xffcf:
  c.a=data[state['pos']];state['pos']+=1;state['status']=0x40 if state['pos']==len(data) else 0
 elif address==0xffb7:c.a=state['status'];c.FlagsNZ(c.a)
 elif address not in [0xffba,0xffbd,0xffcc,0xffc3]:raise AssertionError(hex(address))
 # Do not alter liveFB/FC pointer or suppliedA/X/Y semantics.
 for z in list(range(2,0xfb))+[0xfd,0xfe,0xff]:m[z]=(z+state['pos'])&255
# Continue with original outer JSR frame, not a second synthetic functioncall.
for step in range(100000):
 if c.pc==0x300:break
 if c.pc in [0xffba,0xffbd,0xffc0,0xffc6,0xffcf,0xffb7,0xffcc,0xffc3]:stub(c,c.pc);c.pc=(c.stPopWord()+1)&65535
 else:c.step()
else:raise AssertionError('overlay completion step limit')
assert c.sp==0xff and m[1]==0x37 and m[2:256]==before[2:256]
assert m[0x314:0x316]==before[0x314:0x316] and m[0xd011]==(before[0xd011]&0x7f) and m[0xd015]==before[0xd015]
assert m[labels['DemoReadValid']]==1 and bytes(m[0x902:0x904])==bytes([0x80,1])
assert m[labels['DemoEnd']]+256*m[labels['DemoEnd']+1]==0x904
assert m[0xd012]==0xfc and ((m[0xd011]&0x80)<<1|m[0xd012])==252
assert m[0x7f8:0x800]==before[0x7f8:0x800]
assert all(m[z['address']:z['address']+z['size']]==before[z['address']:z['address']+z['size']] for z in chunks)
overlay=dict(status='passed',compressed_bytes=len(packed),staged_padded_bytes=len(parts),staging_range=f'0600..{0x600+len(parts)-1:04x}',overlay_bytes=len(expected_overlay),overlay_range=f'0400..{0x400+len(expected_overlay)-1:04x}',depack_instructions=n,dali_bank_observations=seen,complete_valid_read_and_return=True,temporal_staging_zp_reuse_safe=True,all_51_packed_chunks_preserved=True,zp_bank_irq_display_sprites_stack_restored=True,live_raster_read_msb_masked=True,restored_raster_compare_line=252)
report=dict(status='passed',scope='Actual6502 Dali decompressor/dispatcher/overlay in py65 with declared KERNAL file stubs, NMOSLAX and bank-aware D000IO/RAM shadow mapping. No native VIC/CIA hardware or IEC timing is simulated.',main_prg=dict(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()),main_labels_sha256=hashlib.sha256((SRC/'build/SpaceTaxi.labels').read_bytes()).hexdigest(),case_count=len(results)+1,asset_results=results,overlay_result=overlay)
OUT.joinpath('FINAL_DALI_RECONSTRUCTION_REVIEW.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='passed',assets=len(results),overlay=overlay,report_sha256=hashlib.sha256((OUT/'FINAL_DALI_RECONSTRUCTION_REVIEW.json').read_bytes()).hexdigest()),indent=2))
