"""Independently bind the emitted custom-demo overlays and packed allocations."""
from pathlib import Path
import hashlib
import json
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
NEW=ROOT/'UltimateCustomDemos'
OLD=ROOT/'UltimateStartupMenu'
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(folder):
    raw=(folder/'build/SpaceTaxi-Ultimate.prg').read_bytes()
    mem=bytearray(65536); start=int.from_bytes(raw[:2],'little');mem[start:start+len(raw)-2]=raw[2:]
    symbols={m[2]:int(m[1],16) for line in (folder/'build/SpaceTaxi.labels').read_text().splitlines()
             if (m:=re.match(r'al ([\da-f]+) \.(\w+)',line))}
    return raw,mem,symbols
raw,mem,labels=load(NEW)
oldraw,old,oldsym=load(OLD)
assert labels['ScoreLoad']==labels['DemoRuntimeStart']==labels['DemoIO']==0x33c
assert labels['DemoRuntimeEnd']<=labels['ScoreSave']==0x3b6
assert labels['DemoRuntimeEnd']-labels['DemoRuntimeStart']<=128
assert labels['ScoreColdLoad']==0xa00
assert labels['DemoInstallImage']>=0xa00 and labels['DemoInstallImageEnd']<=0xd00
assert labels['DemoPlaybackFrame']==0x7111
assert labels['ResidentCodeEnd']<=0x704e
assert mem[0x5eb6:0x5eb9]==bytes([0x20,0x00,0x0a])
assert mem[0x5eb9:0x5ebc]==bytes([0x20,0x03,0x4c])
assert mem[0xa00:0xa03]==bytes([0x20,0x3c,0x03])
# Initial score runtime remains byte-identical, before the cold-only reader dies.
assert labels['ScoreInstallImageEnd']-labels['ScoreInstallImage']==192
assert mem[labels['ScoreInstallImage']:labels['ScoreInstallImageEnd']]==old[oldsym['ScoreInstallImage']:oldsym['ScoreInstallImageEnd']]
count=labels['DemoRuntimeEnd']-labels['DemoRuntimeStart']
physical=labels['DemoInstallImage']
runtime=mem[physical:physical+count]
candidate=(HERE/'compact-original-text-v2.bin').read_bytes()
draw_ranges=[(0x4e55,0x4e65),(0x545e,0x546e),(0x5642,0x56c5),(0x57ea,0x57fa)]
for a,b in draw_ranges:
    assert mem[a:b]==candidate[a-0x4e55:b-0x4e55],hex(a)
provenance=json.loads((NEW/'build/provenance.json').read_bytes())
used=[]
for chunk in provenance['chunks']:
    a=chunk['address'];b=a+chunk['size'];data=(NEW/chunk['file']).read_bytes()
    assert sha(data)==chunk['sha256'] and len(data)==chunk['size'] and mem[a:b]==data
    assert any(a>=s['start'] and b<=s['end'] for s in provenance['slabs'])
    assert all(b<=c or a>=d for c,d in used)
    used.append((a,b))
    for c,d in [(0x900,0x1604),(0x2000,0x26c0),(0x7530,0x8300),
                (0x70da,0x7138),(0x6f55,labels['ResidentCodeEnd']),
                (0x496a,0x4986),(0x5f0a,0x5f16)]+draw_ranges:
        assert b<=c or a>=d,(chunk['name'],hex(a),hex(b),hex(c),hex(d))
parts=sorted((NEW/'generated/packed').glob('demo-io-part*.bin'))
assert len(parts)==8
joined=b''.join(p.read_bytes() for p in parts)
packed=(NEW/'generated/packed/demo-io.dali').read_bytes()
assert joined[:len(packed)]==packed and not any(joined[len(packed):])
assert 0x600+len(joined)<=0x7f8
overlay=(NEW/'generated/packed/demo-io.raw').read_bytes()
assert 0x400+len(overlay)<=0x700
assert len(overlay)<=0x200, 'Output must finish before the $0600 packed source.'
assert bytes.fromhex('ad11d0297f4829ef8d11d0') in overlay
assert labels['DemoBuiltinEnd']==0x496a and labels['DemoBuiltinLetters']==0x5f0a
assert mem[0x5f0a:0x5f0e]==b'HMST'
builtin_ends={}
for i,letter in enumerate('hmst'):
    data=(ROOT/('D64/demo-'+letter+'.prg')).read_bytes()
    end=0x902+((len(data)-2)//2)*2
    assert mem[0x5f0e+i] | mem[0x5f12+i]<<8 == end
    builtin_ends[letter.upper()]=hex(end)
record=labels['RecordingWithinBuffer']
assert mem[record:record+7]==bytes.fromhex('291f09804c2c49')
# Stage source bank must be all RAM; IRQ/$01 are restored on the only exit.
stage=labels['DemoStageIO']-labels['DemoRuntimeStart']
code=runtime[stage:]
assert code[:10]==bytes.fromhex('0878a50148a9348501a2')
assert code[-5:]==bytes.fromhex('6885012860')
report={'status':'passed','raw_prg_sha256':sha(raw),'accepted_raw_baseline_sha256':sha(oldraw),
        'score_initial_runtime_bytes':192,'score_initial_runtime_byte_identical':True,
        'cold_reader_overlay_start':hex(labels['DemoRuntimeStart']),
        'cold_reader_overlay_end_exclusive':hex(labels['DemoRuntimeEnd']),
        'cold_reader_overlay_bytes':count,'live_score_save_start':hex(labels['ScoreSave']),
        'cold_installer_end_exclusive':hex(labels['DemoInstallImageEnd']),
        'cold_score_read_occurs_before_demo_install_and_startup_asset_load':True,
        'stage_bank_and_irq_save_restore_verified':True,'demo_io_staging_bytes':len(joined),
        'D011_live_raster_MSB_cleared_before_saving_display_state':True,
        'builtin_demo_bounds_match_original_complete_pairs':builtin_ends,
        'recorded_controls_normalized_before_original_encoder':True,
        'demo_io_output_bytes':len(overlay),'all_eight_stage_fragments_match_packed_overlay':True,
        'compact_ui_bytes_match_independently_qualified_v2':True,
        'packed_chunks':len(used),'packed_bytes':sum(b-a for a,b in used),
        'slab_capacity':sum(s['end']-s['start'] for s in provenance['slabs']),
        'all_chunks_match_emitted_bytes_and_exclude_live_regions':True,
        'limits':'Static emitted-byte/layout audit. Native KERNAL/media behavior is separately qualified.'}
(HERE/'CURRENT_LAYOUT_AUDIT.json').write_bytes(json.dumps(report,indent=2).encode())
print(json.dumps(report,indent=2))
