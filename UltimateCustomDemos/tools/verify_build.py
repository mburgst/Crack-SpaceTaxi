"""Bind emitted bytes, original-only cleanup and resident RAM placement."""
import hashlib,json,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT.parent/'D64'
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(ROOT/'build/SpaceTaxi-Ultimate.prg').read_bytes()
start=int.from_bytes(raw[:2],'little'); end=start+len(raw)-2
assert start==0x0801 and end<=0xfffa,(start,end)
ram=bytearray(65536);ram[start:end]=raw[2:]
labels={m[2]:int(m[1],16) for line in (ROOT/'build/SpaceTaxi.labels').read_text().splitlines()
        if (m:=re.match(r'al ([0-9a-f]+) \.(\w+)',line))}
prov=json.loads((ROOT/'build/provenance.json').read_text())
train=json.loads((ROOT/'tools/trainer_patches.json').read_text())
assert labels['ResidentTailEnd']<=0x73d0 and labels['ResidentCodeEnd']<=0x704e
assert labels['MiniTaxiCodeEnd']==labels['SidSpeechInit']==0x5dce
assert labels['SidSpeechCodeEnd']<=0x5e2f
assert labels['SidSpeechCodeEnd']-labels['SidSpeechInit']==96
assert labels['MiniTaxiCodeEnd']<=0x5e2f
assert labels['MiniTaxiSprites']==0x23c0 and labels['MiniTaxiSpritesEnd']==0x26c0
mini=(ROOT/'generated/mini-taxi-sprites.bin').read_bytes()
mini_info=json.loads((ROOT/'generated/mini-taxi.json').read_text())
assert len(mini)==768 and ram[0x23c0:0x26c0]==mini
assert sha(mini)==mini_info['sprite_payload_sha256']
assert sha((ROOT/'tools/generate_mini_taxi.py').read_bytes())==mini_info['generator_sha256']
assert sha((ORIGINAL/'taxi-spri.prg').read_bytes())==mini_info['source_sha256']
allowed=set()
for r in prov['ranges']:allowed.update(range(r['start'],r['end']))
allowed.update(range(0x5eb3,0x5ebc))
original_fixes=json.loads((ROOT/'tools/original_fixes.json').read_text())
for fix in original_fixes['fixes']:
    for patch in fix['patches']:
        a=patch['address'];before=bytes.fromhex(patch['expected_hex']);after=bytes.fromhex(patch['replacement_hex'])
        assert len(before)==len(after)
        original=(ORIGINAL/'taxi-cmd.prg').read_bytes()[2+a-0x4000:2+a-0x4000+len(before)]
        assert original==before and ram[a:a+len(after)]==after,patch
        allowed.update(range(a,a+len(after)))
for patch in train['patches']:
    a=patch['address'];target=labels[patch['target']]
    original=(ORIGINAL/'taxi-cmd.prg').read_bytes()[2+a-0x4000:2+a-0x4000+3]
    original=(ORIGINAL/'taxi-cmd.prg').read_bytes()[2+a-0x4000:2+a-0x4000+patch.get('size',3)]
    assert original.hex().upper()==patch['expected_hex']
    emitted=bytes([patch['opcode'],target&255,target>>8])+bytes.fromhex(patch.get('trailing_hex',''))
    assert ram[a:a+len(emitted)]==emitted,patch
    allowed.update(range(a,a+patch.get('size',3)))
for patch in json.loads((ROOT/'tools/score_patches.json').read_text())['patches']:
    a=patch['address'];target=labels[patch['target']]
    before=(ORIGINAL/'taxi-cmd.prg').read_bytes()[2+a-0x4000:2+a-0x4000+patch['size']]
    assert before.hex().upper()==patch['expected_hex']
    emitted=bytes([patch['opcode'],target&255,target>>8])+bytes.fromhex(patch.get('trailing_hex',''))
    assert ram[a:a+len(emitted)]==emitted,patch
    allowed.update(range(a,a+patch['size']))
core=(ORIGINAL/'taxi-cmd.prg').read_bytes()[2:]
unexpected=[0x4000+i for i,b in enumerate(core) if 0x4000+i not in allowed and ram[0x4000+i]!=b]
assert not unexpected, [hex(a) for a in unexpected[:20]]
for address,target in [(0x48f8,labels['DemoPlaybackFrame']),(0x621f,labels['MemoryLoadLevel']),(0x4924,labels['RecordingFrame']),(0x5f07,0x5f18)]:
    assert ram[address:address+3]==bytes([0x4c,target&255,target>>8]),hex(address)
assert ram[0x4962:0x4967]==bytes([0xa9,1,0x20,labels['DemoIO']&255,labels['DemoIO']>>8])
assert labels['DemoRuntimeStart']==0x033c and labels['DemoRuntimeEnd']<=labels['ScoreSave']==0x03b6
assert labels['ScoreColdLoad']==0x0a00 and labels['DemoInstallImageEnd']<0x0d00
assert ram[0x5eb6:0x5eb9]==bytes([0x20,labels['ScoreColdLoad']&255,labels['ScoreColdLoad']>>8])
fixed=[]
for name in ['taxi-end','taxi-char','taxi-spri','taxi-inst','taxi-title','taxi-voice','taxi-voc']:
    b=(ORIGINAL/(name+'.prg')).read_bytes();a=int.from_bytes(b[:2],'little')
    assert ram[a:a+len(b)-2]==b[2:],name
    fixed.append({'name':name,'payload_bytes':len(b)-2,'sha256':sha(b)})
scores=(ORIGINAL/'hiscores-taxi.prg').read_bytes()[2:]
assert ram[0x4a89:0x4a89+len(scores)]==scores
assert ram[0x4a6d:0x4a89]==b'TAXI-HISCORES@:TAXI-HISCORES'
assert labels['ScoreRuntimeStart']==0x033c and labels['ScoreRuntimeEnd']==0x03fc
assert labels['ScoreInstallImageEnd']-labels['ScoreInstallImage']==192
assert 0x0902<=labels['ScoreInstall']<labels['ScoreInstallImageEnd']<0x0d00
assert labels['ScoreGateEnd']<=0x4e35 and labels['ScoreReadValid']<0x7085
assert ram[0x5eb9:0x5ebc]==bytes([0x20,labels['StartupFixedResident']&255,labels['StartupFixedResident']>>8])
assert ram[0x4e11:0x4e14]==bytes([0x4c,labels['ScoreSave']&255,labels['ScoreSave']>>8])
for a,b in [(0xc160,0xc75b),(0xcb00,0xcfa5)]:
    music=(ORIGINAL/'taxi-music.prg').read_bytes()[2:]
    assert ram[a:b]==music[a-0xc000:b-0xc000]
used=[]
for chunk in prov['chunks']:
    b=(ROOT/chunk['file']).read_bytes();a=chunk['address']
    assert sha(b)==chunk['sha256'],chunk['name']
    assert a>=0x1604 or a+len(b)<=0x0900,chunk['name']
    assert ram[a:a+len(b)]==b,chunk['name']
    for c,d in used:assert a+len(b)<=c or a>=d
    assert a+len(b)<=0x70da or a>=0x7111
    assert a+len(b)<=0x80e8 or a>=0x8300
    assert a+len(b)<=0xfef4 or a>=0xfffa
    assert any(a>=s['start'] and a+len(b)<=s['end'] for s in prov['slabs'])
    used.append((a,a+len(b)))
for level in 'abcdefghijklmnopqrstuvwxy':
    name='taxi-mod-'+level
    original=(ORIGINAL/(name+'.prg')).read_bytes()[2:]
    cleaned=(ROOT/'generated'/('cleaned_taxi_mod_'+level+'.bin')).read_bytes()
    normalized=bytearray(original)
    for i in range(1000,2000):normalized[i]&=15
    assert bytes(normalized[:len(cleaned)])==cleaned,name
    reconstructed=(ROOT/'generated/levels'/(name+'.raw')).read_bytes()
    assert len(reconstructed)==3000 and reconstructed[:len(cleaned)]==cleaned
    assert not any(reconstructed[len(cleaned):])
report={'status':'passed','raw_prg_sha256':sha(raw),'load_address':start,'end_exclusive':end,
        'independently_derived_original_fixes':[fix['id'] for fix in original_fixes['fixes']],
        'fixed_original_components':fixed,'retained_main_byte_comparison':True,
        'trainer_opcode_and_target_assertions':True,'original_highscores':True,
        'independent_score_hooks_and_filename':True,
        'score_runtime_cassette_bytes':192,'score_runtime_cold_copy':True,
        'score_file_payload_bytes':250,'score_file_name':'TAXI-HISCORES',
        'resident_chunks':len(used),'packed_asset_bytes':sum(d-c for c,d in used),
        'allocated_slab_bytes':sum(s['end']-s['start'] for s in prov['slabs']),
        'unallocated_slab_bytes':sum(s['end']-s['start'] for s in prov['slabs'])-sum(d-c for c,d in used),
        'level_reconstructions':25,'trainer_end':labels['TrainerEnd'],'resident_code_end':labels['ResidentCodeEnd'],
        'mini_sprite_bytes':768,'mini_sprite_sha256':sha(mini),'mini_sprite_original_only':True,
        'mini_sprite_start':0x23c0,'mini_sprite_end_exclusive':0x26c0,'mini_code_end':labels['MiniTaxiCodeEnd'],'sid_init_start':labels['SidSpeechInit'],'sid_init_end_exclusive':labels['SidSpeechCodeEnd'],'sid_init_bytes':96}
packed=ROOT/'build/SpaceTaxi-Ultimate.dali.prg'
if packed.exists():report.update(dali_prg_sha256=sha(packed.read_bytes()),dali_prg_bytes=packed.stat().st_size)
(ROOT/'build/byte-verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
