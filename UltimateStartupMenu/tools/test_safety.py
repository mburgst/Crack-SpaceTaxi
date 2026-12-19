"""Regression tests for the recorder limit and banked-out NMI wrapper."""
import hashlib,json,re
from pathlib import Path
from py65.devices.mpu6502 import MPU
R=Path(__file__).resolve().parents[1]
raw=(R/'build/SpaceTaxi-Ultimate.prg').read_bytes()
ram=bytearray(65536);begin=int.from_bytes(raw[:2],'little');ram[begin:begin+len(raw)-2]=raw[2:]
labels={m[2]:int(m[1],16) for line in (R/'build/SpaceTaxi.labels').read_text().splitlines()
        if (m:=re.match(r'al ([0-9a-f]+) \.(\w+)',line))}

def call(cpu,address,maxsteps=10000):
    cpu.pc=address;cpu.sp=0xfd
    cpu.memory[0x1fe]=0xfe;cpu.memory[0x1ff]=2 # RTS -> $02FF
    for _ in range(maxsteps):
        if cpu.pc==0x02ff:return
        cpu.step()
    raise AssertionError('Call did not return: '+hex(cpu.pc))

cases=[]
for pointer in [0x900,0x15fc,0x15fe,0x1600,0x1602,0x16fe]:
    memory=bytearray(ram);memory[0x3f]=pointer&255;memory[0x40]=pointer>>8
    before=bytes(memory[0x1604:]);cpu=MPU(memory=memory);cpu.a=0x15
    for _ in range(450):call(cpu,0x4924)
    assert bytes(memory[0x1604:])==before,hex(pointer)
    actual=memory[0x3f]|memory[0x40]<<8
    assert actual<=0x1600,hex(actual)
    cases.append({'initial_pointer':pointer,'iterations':450,'final_pointer':actual,'protected_RAM_identical':True})
# Demonstrate that this test detects the original unbounded neutral appends.
memory=bytearray(ram)
original=(R.parent/'D64/taxi-cmd.prg').read_bytes()[2:]
memory[0x4924:0x492c]=original[0x924:0x92c]
memory[0x3f]=0;memory[0x40]=0x16
before=bytes(memory[0x1604:]);cpu=MPU(memory=memory);cpu.a=0x15
for _ in range(450):call(cpu,0x4924)
assert bytes(memory[0x1604:])!=before,'Negative original-recorder fixture did not expose overwrite'

memory=bytearray(ram);memory[0x5e9d]=1;cpu=MPU(memory=memory);cpu.pc=0x4962
for _ in range(4):cpu.step()
assert cpu.pc==0x5ec4 and memory[0x5e9d]==0

# Isolate wrapper control flow from Dali's separately native-tested algorithm.
# The depacker stub deliberately destroys its six ZP workspace bytes.
memory=bytearray(ram);addr=labels['DaliDepack']
stub=bytes([0xa9,0xa5,0xa2,5,0x95,0xf0,0xca,0x10,0xfb,0x60])
memory[addr:addr+len(stub)]=stub
memory[0x01]=0x37
saved=bytes([0x13,0x25,0x37,0x49,0x5b,0x6d]);memory[0xf0:0xf6]=saved
cpu=MPU(memory=memory);cpu.p=0x39;cpu.a=0xd0;cpu.x=0
cpu.pc=labels['DepackSafe'];cpu.sp=0xfd;memory[0x1fe]=0xfe;memory[0x1ff]=2
injected=False
for _ in range(300):
    if memory[1]==0x34 and not injected:
        interrupted=cpu.pc;status=cpu.p
        cpu.nmi()
        assert cpu.pc==labels['ResidentNMI']
        cpu.step()
        assert cpu.pc==interrupted and cpu.p==status
        injected=True
    if cpu.pc==0x02ff:break
    cpu.step()
assert cpu.pc==0x02ff and injected
assert memory[1]==0x37 and memory[0xf0:0xf6]==saved and cpu.p==0x39
report={'status':'passed','candidate_sha256':hashlib.sha256(raw).hexdigest(),
        'recording_cases':cases,'original_recorder_negative_fixture_detected':True,
        'recording_completion_without_disk':True,'banked_NMI_return_and_ZP_P_01_restore':True,
        'scope':'py65 CPU semantics; Dali stubbed only for wrapper isolation; native Dali/keyboard/game tests separate'}
(R/'build/safety-tests.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
