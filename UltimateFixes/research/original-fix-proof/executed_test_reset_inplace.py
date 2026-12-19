"""Independent original CPU regression for the three in-place reset operands."""
from pathlib import Path
import hashlib,json
from py65.devices.mpu6502 import MPU

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
original=(ROOT/'D64/taxi-cmd.prg').read_bytes()
assert hashlib.sha256(original).hexdigest()=='8c3e6d225e25a28114fadf06cd67f9f56ad0851a3288b06c24126df345a86398'
memory=bytearray(65536)
lo=int.from_bytes(original[:2],'little');memory[lo:lo+len(original)-2]=original[2:]
patches={0x40a0:(0,5),0x40a2:(0x1d,0x18),0x40a4:(0,0xfb),0x40a5:(0xd4,0xd3)}
for address,(old,new) in patches.items():assert memory[address]==old

class SidMemory(bytearray):
    def __init__(self,source):
        super().__init__(source);self.cpu=None;self.writes=[]
    def __setitem__(self,address,value):
        if isinstance(address,int) and 0xd400<=address<=0xd41f and self.cpu:
            self.writes.append((address,value,self.cpu.processorCycles))
            # POTX/POTY/OSC3/ENV3 are read-only in hardware, unlike flat py65 RAM.
            if 0xd419<=address<=0xd41c:return
        super().__setitem__(address,value)

def run(mem,p,registers,sp):
    cpu=MPU(memory=mem);mem.cpu=cpu;cpu.pc=0x4092;cpu.p=p
    cpu.a,cpu.x,cpu.y=registers;cpu.sp=(sp-2)&255
    mem[0x100+sp]=2;mem[0x100+((sp-1)&255)]=0xfe
    for n in range(1000):
        if cpu.pc==0x2ff:
            assert cpu.sp==sp
            return (cpu.a,cpu.x,cpu.y,cpu.p,cpu.sp,cpu.processorCycles,n)
        cpu.step()
    raise AssertionError(hex(cpu.pc))

count=0;timings=set();examples=[]
stacks=(0,1,2,3,4,5,6,7,8,9,0x30,0xff)
registers=((0,0,0),(0xff,0xff,0xff),(0x37,0x49,0x93),(0x81,0x17,0xee))
for p in range(256):
    for sp in stacks:
        for entry in registers:
            old=SidMemory(memory);new=SidMemory(memory)
            old[0xd400:0xd420]=new[0xd400:0xd420]=bytes(range(0xa0,0xc0))
            old[0xd418]=new[0xd418]=15
            for address,(before,after) in patches.items():new[address]=after
            before=run(old,p,entry,sp);after=run(new,p,entry,sp)
            assert before[:5]==after[:5],(p,sp,entry,before,after)
            assert old[0xd400:0xd419]==new[0xd400:0xd419]
            assert old[0xd419:0xd41d]==new[0xd419:0xd41d]==bytes(range(0xb9,0xbd))
            expected=[(a,v) for a,v,c in old.writes if a!=0xd418 and not 0xd419<=a<=0xd41c]
            actual=[(a,v) for a,v,c in new.writes if a!=0xd418]
            assert actual==expected
            assert [(a,v) for a,v,c in new.writes if a==0xd418]==[(0xd418,15)]
            for address,(original_value,_) in patches.items():new[address]=original_value
            new[0x100:0x200]=old[0x100:0x200]
            assert new==old,(p,sp,entry)
            timings.add((before[5],after[5]));count+=1
            if p in (0x20,0x29,0xed) and sp==0xff and entry==registers[2]:
                examples.append({'entry_P':p,'entry_regs':entry,'entry_SP':sp,
                    'original_return':before,'candidate_return':after,
                    'original_volume_writes':[(v,c) for a,v,c in old.writes if a==0xd418],
                    'candidate_volume_writes':[(v,c) for a,v,c in new.writes if a==0xd418]})
assert timings=={(411,351)},timings
report={'status':'passed_CPU_only','original_main_sha256':hashlib.sha256(original).hexdigest(),
    'test_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'patch_operands':[{ 'address':f'{a:04X}','before':f'{b:02X}','after':f'{c:02X}'} for a,(b,c) in patches.items()],
    'cases':count,'entry_P_values':256,'entry_register_tuples':registers,'entry_SP_values':stacks,
    'same_A_X_Y_P_SP':True,'same_final_RAM_except_patch_bytes_stack_and_readonly_SID_hardware':True,
    'same_final_writable_SID_registers':True,'same_ordered_nonvolume_writable_SID_writes':True,
    'ignored_readonly_SID_writes_removed':4,'zero_volume_write_removed':True,
    'original_CPU_cycles':411,'candidate_CPU_cycles':351,'cycles_saved':60,'examples':examples,
    'limits':['Diagnostic RAM only; accepted ASM/PRGs unchanged.',
        'Pure CPU cycles omit IRQs/VIC bus stalls; audio waveform and natural title transitions need native capture.',
        'The original D418=0 dip is 93 CPU cycles, but other reset transitions can also generate clicks.']}
(HERE/'reset-inplace-cpu.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'status':report['status'],'cases':count,'cycles':list(timings),'cycles_saved':60},indent=2))
