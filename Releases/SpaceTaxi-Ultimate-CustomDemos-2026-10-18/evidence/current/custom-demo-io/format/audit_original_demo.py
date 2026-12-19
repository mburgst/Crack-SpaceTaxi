from pathlib import Path
from collections import Counter
import hashlib,json
from py65.devices.mpu6502 import MPU
from py65.disassembler import Disassembler
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def raw(name):
 b=(ROOT/'D64'/name).read_bytes();return int.from_bytes(b[:2],'little'),b[2:]
origin,payload=raw('taxi-cmd.prg')
def memory():
 m=[0]*65536;m[origin:origin+len(payload)]=payload;return m

def call(m,a,control=0):
 cpu=MPU(memory=m);cpu.pc=a;cpu.a=control;cpu.sp=0xff;cpu.stPushWord(0x02ff)
 for n in range(1000):
  cpu.step()
  if cpu.pc==0x0300:return cpu,n+1
 raise AssertionError(hex(cpu.pc))

assets=[]
for p in sorted((ROOT/'D64').glob('demo-*.prg')):
 start,data=raw(p.name);pairs=list(zip(data[0::2],data[1::2]))
 assert start==0x0902 and len(data)%2==1
 assert all(0x80<=x<=0x9f and 1<=n<=200 for x,n in pairs)
 assets.append(dict(file=p.name,bytes=p.stat().st_size,sha256=sha(p),load_address='0902',payload_bytes=len(data),complete_pair_count=len(pairs),run_frame_total=sum(n for x,n in pairs),control_values=[f'{x:02x}' for x in sorted(set(x for x,n in pairs))],minimum_count=min(n for x,n in pairs),maximum_count=max(n for x,n in pairs),odd_trailing_byte=f'{data[-1]:02x}',tail_hex=data[-21:].hex()))

m=memory();m[0x721c]=m[0x5e9d]=1;m[0x3f]=0;m[0x40]=9;m[0x900]=0;m[0x901]=0xff
for x in [0x80]*3+[0x81]*2:call(m,0x48f2,x)
assert bytes(m[0x902:0x906])==bytes.fromhex('80038102') and m[0x3f]==4 and m[0x40]==9
record_fixture=dict(input_controls=[128,128,128,129,129],sentinel_hex='00ff',pairs_hex=bytes(m[0x902:0x906]).hex(),current_pair_pointer=f'{m[0x40]*256+m[0x3f]:04x}',original_save_exclusive_end=f'{m[0x40]*256+m[0x3f]+3:04x}',correct_even_pair_exclusive_end=f'{m[0x40]*256+m[0x3f]+2:04x}')
m[0x5e9d]=0;m[0x3f]=2;m[0x40]=9;m[0x4740]=m[0x903]
output=[]
for n in range(5):output.append(call(m,0x48f2)[0].a)
assert output==[128,128,128,129,129] and m[0x3f]==6
play_fixture=dict(output_controls=output,pointer_after_last_run='0906',next_count_read_from='0907',bounds_check_present_in_original=False)
m=memory();m[0x721c]=m[0x5e9d]=1;m[0x3f]=0;m[0x40]=0x16;m[0x1600]=0x81;m[0x1601]=1
call(m,0x48f2,0x80)
assert m[0x3f]==2 and bytes(m[0x1602:0x1604])==bytes([0,1])
original_limit_fixture=dict(initial_pointer='1600',result_pointer='1602',new_pair_hex=bytes(m[0x1602:0x1604]).hex(),meaning='Original high-byte check only changes input to neutral; it does not clamp pointer or terminate recording. Existing project RecordingFrame independently repairs this.')

m=memory();names={hex(a):bytes(m[a:a+n]).decode('ascii') for a,n in [(0x5e93,8),(0x5e95,6)]}
assert names=={'0x5e93':'@:DEMO/A','0x5e95':'DEMO/A'}

cpu=MPU(memory=memory());d=Disassembler(cpu)
def disasm(lo,hi):
 lines=[];p=lo
 while p<hi:
  n,s=d.instruction_at(p);lines.append(f'{p:04x} {bytes(cpu.memory[p:p+n]).hex():<6} {s}');p+=n
 return lines

report=dict(status='passed',scope='Read-only original extracted D64 assets and original baseline assembly; no crack/group code, assets or implementation inspected or reused.',original_inputs={name:dict(bytes=(ROOT/'D64'/name).stat().st_size,sha256=sha(ROOT/'D64'/name)) for name in ['taxi-cmd.prg','taxi-music.prg']},assets=assets,record_fixture=record_fixture,play_fixture=play_fixture,original_limit_fixture=original_limit_fixture,original_filenames=names,format=dict(load_address='0902',payload='Repeated control, frame-count byte pairs; original SAVE appends one unrelated trailing byte.',control='Joystick port2 inverted byte. Bits0..4 meaningful: up/down/left/right/fire; neutral normally80. All original builtins use controls80..99, but live CIA keyboard scans can change raw high bits. New recordings normalize to80 OR(raw AND1f), preserving all meaningful original input.',duration='Recorder creates1..200 frames per pair. Decoder decrements an8-bit counter, so malformed zero count lasts256 frames.',termination='No sentinel or terminator exists in original demo files. Decoder advances by2 forever and assumes normal crash ends demo.',record_initialization='48ad sets pointer0900; 48e4 writes00ff sentinel at0900/0901. First real input appends at0902.',save_range='Original4962..4989 saves0902 through(pointer+3 exclusive), including the current complete pair and one unused byte.',recommended_new_range='0902 through(pointer+2 exclusive), complete even pairs only, no old trailing junk.',recording_bound='Existing project guard clamps pointer1600 and writes00ff at1600/1601. Maximum even stream is3328 bytes, 1664 pairs; nextasset starts1604.',recommended_load='Bounded channel reader validates0902 PRG header, even nonzero payload<=3328bytes, controlsandcounts; anyfailure restores builtin fallback. Never execute unbounded KERNALLOAD on untrustedoptionalfile.'),hooks=dict(load='Original62cd..62ee / currentMemoryDemo, only721c!=0 and5e9d==0; loads streambefore original62f0 screen rebuild.',record_finish='Original4955silencesSID,4962..4989SAVE,498c clears5e9dandreturns5ec4. Replacecurrent4962bypass.',record_mode='Secret option1at58ae sets5e9d=721c=1 then4750/5ec4/48ad, then5010->505arequestsH/M/S/T selector.509dstoreschosenletter716b.',screen_overlay='0400..07e7 can be reused during load before MemoryLoadLevel returns:61fbjump62f0 copies1000 level screenbytes and restoresHUD. Recordfinish5ec4clears screenbeforetitlecopy477a. Keep07f8..07ffspritepointers untouched.',end_guard='Recommended guard route at48f8: oncustomptr>=exclusiveend set7164=3 and7165=1, returnneutral80. Theordinaryframe skipsphysicsandoriginal6966->6b4c->6b52removesitsownreturnandsafelyjumps5ec4.',stack='5ec4doesnotresetSP. Do notjump5ec4outofnestedguardwithpendingJSRreturns. 4741capturesitsowncallerSPand4750restoresit; cannotrepairanextraearlystackdepth.',reset='Originalhasnoresetdemofilesmenuitem. CurrenttrainerMenuStartclears5e9d,5564,5565only; itneverdeletedfilesbeforethisfeature.',irq='OriginalCC00installsCF52IRQandchainsoldvectorEA31storedinCFA3/CFA4. CF52selfmodifiesA/X/YsaveandpreservesFC/FDduringmusicplayer. I/Omustrestoreflags/bankandrecordpointer3f40. NoevidencethismusicIRQisthecauseofpriorlateCHINstall.'),original_record_disassembly=disasm(0x48ad,0x4994),original_death_disassembly=disasm(0x6b4c,0x6b64))
OUT.joinpath('ORIGINAL_DEMO_FORMAT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
text='ORIGINAL SPACE TAXI DEMO FORMAT AUDIT\n\nStatus: passed. Read-only analysis of original D64 assets and baseline assembly.\nNo other group code/assets/patches were used.\n\n'
for k,v in report['format'].items():text+=k+': '+v+'\n'
text+='\nIntegration observations\n'
for k,v in report['hooks'].items():text+=k+': '+v+'\n'
text+='\nOriginal assets\n'
for a in assets:text+=json.dumps(a)+'\n'
text+='\nSynthetic original6502 format fixtures (not VICE qualification)\n'+json.dumps(dict(record=record_fixture,play=play_fixture,original_limit=original_limit_fixture),indent=2)+'\n'
OUT.joinpath('ORIGINAL_DEMO_FORMAT.txt').write_text(text,encoding='utf-8')
print(json.dumps(dict(status=report['status'],assets=len(assets),output=str(OUT/'ORIGINAL_DEMO_FORMAT.json'),sha256=sha(OUT/'ORIGINAL_DEMO_FORMAT.json')),indent=2))
