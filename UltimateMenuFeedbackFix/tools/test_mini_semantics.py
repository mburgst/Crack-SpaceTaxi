"""Hash-bound py65 regressions for the emitted mini cab wrapper and M control.

Original $4293 is the independent disabled-path reference. KERNAL GETIN and
the unrelated extra-life callback are stubbed only in keyboard CPU fixtures.
Native CIA keyboard, VIC collision, rendering and gameplay remain separate.
"""
from pathlib import Path
import hashlib
import json
import re
from py65.devices.mpu6502 import MPU

R=Path(__file__).resolve().parents[1]
RAW=R/'build/SpaceTaxi-Ultimate.prg'
PACKED=R/'build/SpaceTaxi-Ultimate.dali.prg'
EXPECTED_RAW='2c51770446b9f6ea65290c335e54c55b2d47735d508c8753b60a6366f3d4bdcc'
EXPECTED_PACKED='13051251fd6b84ee324f84639e9a1272aff5dac48d2650af42ba68bd2ac5ba61'
EXPECTED_MINI='4bee2acd388bc7213d844c0df66e894bbe8efe99f1421ceea20b787a9a07cf1a'
ORIGINAL_POINTERS=(0xc0,0xc1,0xdc,0xdd,0xd1,0xd2,0xd3,0xd4,0xd5,0xd6,0xd7,0xd8)
MAPPING=dict(zip(ORIGINAL_POINTERS,range(0x8f,0x9b)))

def sha(data):
    return hashlib.sha256(data).hexdigest()

raw=RAW.read_bytes()
packed=PACKED.read_bytes()
assert sha(raw)==EXPECTED_RAW,'Candidate changed: update binding only after reviewing the new build'
assert sha(packed)==EXPECTED_PACKED,'Packed candidate changed'
ram=bytearray(65536)
start=int.from_bytes(raw[:2],'little')
ram[start:start+len(raw)-2]=raw[2:]
labels={m[2]:int(m[1],16) for line in (R/'build/SpaceTaxi.labels').read_text().splitlines()
    if (m:=re.match(r'al ([0-9a-f]+) \.(\w+)',line))}
original=(R.parent/'D64/taxi-cmd.prg').read_bytes()
original_start=int.from_bytes(original[:2],'little')
original_display=original[2+0x4293-original_start:2+0x42bc-original_start]
assert ram[0x4293:0x42bc]==original_display,'Original display routine changed'
assert labels['MiniTaxiDisplay']==0x5d3d
assert labels['MiniTaxiCodeEnd']<=0x5e2f
original_display_call_sites=(0x4594,0x46aa,0x4738,0x47ed,0x49f4,0x5baf,0x5f97,0x691a,0x6c82)
gameplay_display_call_sites=(0x5f97,0x691a,0x6c82)
for address in original_display_call_sites:
    assert original[2+address-original_start:5+address-original_start]==bytes([0x20,0x93,0x42])
    expected_call=bytes([0x20,labels['MiniTaxiDisplay']&255,labels['MiniTaxiDisplay']>>8]) \
        if address in gameplay_display_call_sites else bytes([0x20,0x93,0x42])
    assert ram[address:address+3]==expected_call,('Incorrect display hook',hex(address))
assert ram[labels['MiniTaxiOriginalPointers']:labels['MiniTaxiOriginalPointers']+12]==bytes(ORIGINAL_POINTERS)
assert ram[labels['MiniTaxiSmallPointers']:labels['MiniTaxiSmallPointers']+12]==bytes(range(0x8f,0x9b))

def cpu_state(cpu):
    # B is not a physical stored status bit; py65 PLP materializes PHP's B bit.
    return (cpu.a,cpu.x,cpu.y,cpu.p&0xef,cpu.sp)

class TraceMemory(bytearray):
    """Observe the actual CPU store sequence, including transient VIC pointers."""
    def __init__(self,data):
        super().__init__(data)
        self.hardware_writes=[]

    def __setitem__(self,address,value):
        if isinstance(address,int) and (0x07f8<=address<0x0800 or 0xd000<=address<=0xd02e):
            self.hardware_writes.append((address,value))
        super().__setitem__(address,value)

def call(cpu,address,status=0x39,a=0x56,x=0x73,y=0xa4,stack_top=0xff,getin=None):
    cpu.a,cpu.x,cpu.y,cpu.p=a,x,y,status
    cpu.pc=address
    cpu.sp=(stack_top-2)&255
    cpu.memory[0x100+stack_top]=2
    cpu.memory[0x100+((stack_top-1)&255)]=0xfe
    start_cycles=cpu.processorCycles
    count=0
    for steps in range(10000):
        if cpu.pc==0x02ff:
            assert cpu.sp==stack_top,'Unbalanced stack'
            return {'steps':steps,'cycles':cpu.processorCycles-start_cycles,'getin_calls':count,'state':cpu_state(cpu)}
        if cpu.pc==0xffe4:
            assert getin is not None,'Unexpected KERNAL call'
            count+=1
            cpu.a=getin()
            cpu.p=(cpu.p&~0x82)|(cpu.a&0x80)|(2 if cpu.a==0 else 0)
        cpu.step()
    raise AssertionError('CPU call failed to return at '+hex(cpu.pc))

def fixture(body=0xc0,flame=0xd1,flag=0,gate=None):
    memory=bytearray(ram)
    for index in range(16):
        memory[0x71a7+index]=(0x25+index*13)&255
    # Other channels intentionally share remappable IDs: they must stay original.
    pointers=[body,0xc1,flame,0xdc,0xdd,0xd2,0xd3,0xe2]
    memory[0x7197:0x719f]=bytes(pointers)
    memory[0x719f:0x71a7]=bytes([3,5,7,9,11,13,15,1])
    memory[0x718d]=0xa5
    memory[0x7196]=0xff
    memory[labels['TrainerSmallTaxi']]=flag
    memory[0x721c]=memory[0x5e9d]=memory[0x7164]=0
    if gate:
        memory[gate[0]]=gate[1]
    # Canaries outside the complete mini data span, plus stack red zone.
    memory[0x23bf]=0xa6
    memory[0x26c0]=0x59
    memory[0x1c0:0x1c8]=b'CABGUARD'
    return memory

checked_write_traces=0
max_extra_display_cycles=0

def compare_display(body,flame,flag=0,gate=None,status=0x39,stack_top=0xff,hook=None):
    global checked_write_traces,max_extra_display_cycles
    test_memory=TraceMemory(fixture(body,flame,flag,gate))
    reference_memory=TraceMemory(test_memory)
    reference_memory[0x4293:0x42bc]=original_display
    test_entry=labels['MiniTaxiDisplay']
    reference_entry=0x4293
    if hook is not None:
        # Keep each emitted JSR intact; a fixture RTS returns after that caller.
        assert hook in gameplay_display_call_sites
        test_memory[hook+3]=reference_memory[hook+3]=0x60
        reference_memory[hook:hook+3]=bytes([0x20,0x93,0x42])
        test_entry=reference_entry=hook
    test=MPU(memory=test_memory)
    reference=MPU(memory=reference_memory)
    expected=call(reference,reference_entry,status=status,stack_top=stack_top)
    actual=call(test,test_entry,status=status,stack_top=stack_top)
    assert actual['state']==expected['state'],(body,flame,flag,gate,status,actual,expected)
    active=bool(flag) and not gate
    if active:
        reference_memory[0x07f8]=MAPPING.get(body,body)
        reference_memory[0x07fa]=MAPPING.get(flame,flame)
    # Inspect the original reference trace before the expected final-RAM edits.
    reference_trace=reference_memory.hardware_writes[:-2] if active else reference_memory.hardware_writes
    expected_trace=[(address,MAPPING.get(value,value) if active and address in (0x07f8,0x07fa) else value)
        for address,value in reference_trace]
    assert len(expected_trace)==34
    assert test_memory.hardware_writes==expected_trace,('Transient or reordered hardware write',body,flame,flag,gate,status,stack_top)
    checked_write_traces+=1
    max_extra_display_cycles=max(max_extra_display_cycles,actual['cycles']-expected['cycles'])
    if hook is not None:
        reference_memory[hook:hook+3]=test_memory[hook:hook+3]
    # Full RAM equality outside the hardware-only remaps and transient stack.
    assert test_memory[:0x100]==reference_memory[:0x100]
    assert test_memory[0x200:]==reference_memory[0x200:],(body,flame,flag,gate,status)
    assert test_memory[0x1c0:0x1c8]==b'CABGUARD'
    assert test_memory[0x23bf]==0xa6 and test_memory[0x26c0]==0x59
    assert test_memory[0x23c0:0x26c0]==ram[0x23c0:0x26c0]
    assert test_memory[0x07f9]==0xc1
    assert test_memory[0x07fb:0x0800]==bytes([0xdc,0xdd,0xd2,0xd3,0xe2])
    return actual['steps']

statuses=(0x20,0x21,0x28,0x29,0x64,0x69,0xa8,0xed)
disabled=0
for p in statuses:
    for stack in (0xff,0x30):
        compare_display(0xc0,0xd1,status=p,stack_top=stack)
        disabled+=1
active=0
max_steps=0
for body in ORIGINAL_POINTERS[:4]:
    for flame in ORIGINAL_POINTERS[4:]:
        for p in statuses:
            max_steps=max(max_steps,compare_display(body,flame,1,status=p))
            active+=1
exhaustive=0
for pointer in range(256):
    compare_display(pointer,0xd4,1)
    compare_display(0xdc,pointer,1)
    exhaustive+=2
gated=0
for address in (0x721c,0x5e9d,0x7164):
    for value in (1,0x80,0xff):
        for p in statuses:
            compare_display(0xc1,0xd6,1,(address,value),p)
            gated+=1

# Exercise the saved-pointer scratch and return address across page-1 wrap.
stack_wrap_cases=0
for stack in range(10):
    for p in statuses:
        compare_display(0xc0,0,1,status=p,stack_top=stack)
        compare_display(0xc1,0xd1,0,status=p,stack_top=stack)
        stack_wrap_cases+=2

hook_cases=0
for hook in gameplay_display_call_sites:
    for flag in (0,1):
        for p in statuses:
            compare_display(0xdd,0xd6,flag,status=p,hook=hook)
            hook_cases+=1

# Directly test helper P/X/Y preservation, which the renderer's final LDA could
# otherwise conceal, on every pointer/channel and multiple wrapped stacks.
helper_cases=0
for channel in range(8):
    for pointer in range(256):
        for status in statuses:
            stack=(0,3,7,0xff)[(pointer+channel)%4]
            helper_memory=bytearray(ram)
            helper_cpu=MPU(memory=helper_memory)
            outcome=call(helper_cpu,labels['MiniTaxiDisplayPointer'],status=status,
                a=pointer,x=channel,y=0x93,stack_top=stack)
            mapped=MAPPING.get(pointer,pointer) if channel in (0,2) else pointer
            assert outcome['state']==(mapped,channel,0x93,status&0xef,stack),('Pointer helper contract',pointer,channel,status,stack)
            assert helper_memory[:0x100]==ram[:0x100] and helper_memory[0x200:]==ram[0x200:]
            helper_cases+=1

# Independently inspect actual emitted pixels and original colour-code subsets.
def decode_sprite(data):
    return [[(int.from_bytes(data[y*3:y*3+3],'big')>>(22-x*2))&3
        for x in range(12)] for y in range(21)]

def opaque_bounds(rows):
    points=[(x*2,y) for y,row in enumerate(rows) for x,v in enumerate(row) if v]
    return (min(x for x,y in points),max(x for x,y in points)+1,
            min(y for x,y in points),max(y for x,y in points))

sprite_original=(R.parent/'D64/taxi-spri.prg').read_bytes()
assert sha(sprite_original)=='4b59e43f63ff6b52c5786551a933f59585a90eb5275cc9119b0bb7b81847a663'
assert sha(ram[0x23c0:0x26c0])==EXPECTED_MINI
sprite_bounds=[]
for index,pointer in enumerate(ORIGINAL_POINTERS):
    old=sprite_original[2+pointer*64-0x3000:2+(pointer+1)*64-0x3000]
    small=ram[0x23c0+index*64:0x2400+index*64]
    old_rows,new_rows=decode_sprite(old),decode_sprite(small)
    assert {v for row in new_rows for v in row if v}<={v for row in old_rows for v in row if v}
    assert small[63]==old[63]
    bounds=opaque_bounds(new_rows)
    if index<4:
        assert bounds==(4,15,7,13) if pointer&1 else bounds==(4,15,6,10)
    sprite_bounds.append({'original_pointer':pointer,'mini_pointer':0x8f+index,'opaque_bounds':bounds})

provenance=json.loads((R/'build/provenance.json').read_text())
for slab in provenance['slabs']:
    assert not(slab['start']<0x26c0 and slab['end']>0x23c0),slab
streams=[item for value in provenance.values() if isinstance(value,list) for item in value
    if isinstance(item,dict) and str(item.get('label','')).startswith('Stream_')]
assert len(streams)==39,len(streams)
for stream in streams:
    assert not(stream['address']<0x26c0 and stream['address']+stream['size']>0x23c0),stream
for overlay in (R.parent/'D64').glob('sprites-*.prg'):
    asset=overlay.read_bytes()
    assert int.from_bytes(asset[:2],'little')==0x2000 and 0x2000+len(asset)-2<=0x23c0

# Initialize every new/old flag from stale RAM; protect neighboring state bytes.
memory=bytearray(ram)
first,last=labels['TrainerState'],labels['TrainerStateEnd']
memory[first:last]=b'\xa5'*(last-first)
memory[first-1]=0x42
memory[last]=0x24
cpu=MPU(memory=memory)
initialized=call(cpu,labels['TrainerInitialize'],status=0xed,a=0x81,x=0x37,y=0x93)
assert cpu_state(cpu)==(0x81,0x37,0x93,0xed&0xef,0xff)
assert list(memory[labels['TrainerFlags']:labels['TrainerFlags']+5])==[0]*5
assert memory[labels['TrainerPhysicalKey']]==0x40
assert all(memory[i]==0 for i in range(first,last) if i!=labels['TrainerPhysicalKey'])
assert memory[first-1]==0x42 and memory[last]==0x24
assert memory[0x028a]==0

# CPU-only KERNAL GETIN return and unrelated extra-life RTS fixtures.
memory[0xffe4]=0x60
memory[0x70b1]=0x60
memory[0x721c]=memory[0x5e9d]=memory[0x7164]=0
memory[0xd020]=6
total_key_frames=0
def frame(key=0,physical=0x40,gate=None,status=0xe9):
    global total_key_frames
    memory[0xc5]=physical
    memory[0x721c]=memory[0x5e9d]=0
    if gate:
        memory[gate]=1
    before=bytes(memory[0x23c0:0x26c0])
    event=[key]
    outcome=call(cpu,labels['TrainerFrame'],status=status,a=0x91,x=0x42,y=0x83,
        getin=lambda:event.pop(0) if event else 0)
    assert outcome['state']==(0x91,0x42,0x83,status&0xef,0xff)
    assert memory[0x23c0:0x26c0]==before
    total_key_frames+=1
    return outcome

flag_names=('TrainerNoGravity','TrainerUnlimitedFuel','TrainerFreezeFare','TrainerUnlimitedLives','TrainerSmallTaxi')
for index,(key,physical) in enumerate(((0x85,4),(0x86,5),(0x87,6),(0x4c,0x2d),(0x4d,0x24))):
    frame(0,0x40)
    before=list(memory[labels['TrainerFlags']:labels['TrainerFlags']+5])
    frame(key,physical)
    after=list(before)
    after[index]^=1
    assert list(memory[labels['TrainerFlags']:labels['TrainerFlags']+5])==after
    for _ in range(12):
        frame(key,physical)
        assert list(memory[labels['TrainerFlags']:labels['TrainerFlags']+5])==after
assert all(memory[labels[name]]==1 for name in flag_names)

# Held M survives a bypassed interval, then resumes without a duplicate toggle.
for gate in (0x721c,0x5e9d):
    for _ in range(5):
        result=frame(0x4d,0x24,gate)
        assert result['getin_calls']==0 and memory[labels['TrainerSmallTaxi']]==1
    frame(0x4d,0x24)
    assert memory[labels['TrainerSmallTaxi']]==1
frame(0,0x40)
assert memory[labels['TrainerLastPetKey']]==0
frame(0x4d,0x24)
assert memory[labels['TrainerSmallTaxi']]==0
assert all(memory[labels[name]]==1 for name in flag_names[:4])
for _ in range(16):
    frame(0x4d,0x24)
    assert memory[labels['TrainerSmallTaxi']]==0
frame(0,0x40)
frame(0x4d,0x24)
assert memory[labels['TrainerSmallTaxi']]==1

report={'status':'passed','candidate_sha256':sha(raw),'packed_candidate_sha256':sha(packed),
    'test_script_sha256':sha(Path(__file__).read_bytes()),
    'labels_sha256':sha((R/'build/SpaceTaxi.labels').read_bytes()),
    'mini_payload_sha256':EXPECTED_MINI,
    'original_display_sha256':sha(original_display),
    'counts':{'disabled_original_comparisons':disabled,'active_body_flame_status_combinations':active,
        'exhaustive_pointer_domain_cases':exhaustive,'mode_status_bypass_cases':gated,
        'ordered_hardware_write_traces':checked_write_traces,'page1_wrap_display_cases':stack_wrap_cases,
        'emitted_gameplay_hook_call_cases':hook_cases,'pointer_helper_contract_cases':helper_cases,
        'key_frames':total_key_frames,'packed_streams_reserved_region_checked':len(streams)},
    'original_display_outputs_A_X_Y_P_SP_preserved':True,
    'decimal_and_carry_states_checked':True,'only_VIC_sprite0_and2_pointers_remapped':True,
    'pointer_mapped_before_single_hardware_store':True,
    'ordered_hardware_writes_match_original_with_mapped_values':True,
    'all_three_gameplay_display_hooks_and_six_original_display_calls_checked':True,
    'page1_scratch_wrap_and_helper_P_X_Y_preservation_checked':True,
    'engine_pointers_other_sprite_channels_ZP_and_RAM_identical':True,
    'attract_recording_and_crash_display_bypass':True,
    'all_five_flags_initialized_and_independently_toggled':True,
    'M_hold_release_repress_and_mode_resume_checked':True,
    'sprite_region_and_guard_canaries_preserved':True,
    'original_palette_codes_only_and_geared_bottoms_preserved':True,
    'code_end_hex':'%04X'%labels['MiniTaxiCodeEnd'],'max_wrapper_steps':max_steps,
    'max_extra_display_CPU_cycles':max_extra_display_cycles,
    'sprite_bounds':sprite_bounds,
    'scope':'Emitted6502 CPU regressions in py65; original4293 independent reference. '
        'GETIN and extra-life callback stubbed in keyboard fixtures only. '
        'No native keyboard, VIC pixels/collisions, landing, rendering or hardware qualification claimed.'}
(R/'build/mini-semantics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
