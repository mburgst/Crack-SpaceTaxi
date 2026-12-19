"""Read-only source, original asset, literal rebuild and rollback verification."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(r'C:/C64/Source/Space_Taxi')
HERE=Path(__file__).resolve().parent
GAME=ROOT/'UltimateStartupMenu'
BASE=ROOT/'UltimateDiskEdition'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
prg=GAME/'build/SpaceTaxi-Ultimate.dali.prg'
assert sha(prg)=='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
assert sha(GAME/'build/SpaceTaxi-Ultimate.d64')=='6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
protected={
 'UltimateDiskEdition/build/SpaceTaxi-Ultimate.dali.prg':'af72bdc61ecee981282f5873f232d10826a5f0f49cce926cfbba3c1e964150ce',
 'UltimateDiskEdition/build/SpaceTaxi-Ultimate.d64':'8559b4c67e43560ae8eaa2ccc7f79182af60676bdba211a7d874b77e08417ea8',
 'UltimateDiskEdition/SpaceTaxi-Standalone.asm':'69bed9f0cd9dbb31e8843222c2840b500e8e6e8a70ef790efbf99df3d8abda68',
 'SpaceTaxi-UltimateDiskEdition-full-playthrough-qualified-source-release.zip':'ea390580c583642620ebf8852de2cd20b26567c19abbd246160989e0c8b28706',
 'SpaceTaxi-UltimateDiskEdition-source-release.zip':'10f9b7826811dad149e2f2c50f2d1cab7b4a9f21240e3c136a53e036155155d9',
 'DocumentationReader/build/SpaceTaxi-Docs.dali.prg':'1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9',
}
for p,h in protected.items():assert sha(ROOT/p)==h,p
inventory=json.loads((ROOT/'Analysis/inventory.json').read_text())['inventory']
for row in inventory:assert sha(ROOT/row['file'])==row['sha256'],row['file']
old=json.loads((BASE/'build/provenance.json').read_text())
new=json.loads((GAME/'build/provenance.json').read_text())
sources={x['name']:x for x in old['sources']}
assert len(sources)==39 and new['sources']==old['sources']
for row in new['sources']:
 assert sha(GAME/'generated/packed'/row['name'].replace('.prg','.dali'))==row['packed_sha256']
levels=[]
for c in 'abcdefghijklmnopqrstuvwxy':
 name=f'generated/levels/taxi-mod-{c}.raw'
 assert (GAME/name).read_bytes()==(BASE/name).read_bytes(),name
 levels.append({'module':c,'sha256':sha(GAME/name)})
for name in ('loader.asm','trainers.asm','extras.asm','scores.asm','mini.asm','sidfix.asm','menu-stage.asm','SpaceTaxi.asm'):
 assert (GAME/name).read_bytes()==(BASE/name).read_bytes(),name
raw=(GAME/'build/SpaceTaxi-Ultimate.prg').read_bytes();origin=int.from_bytes(raw[:2],'little')
ram=bytearray(65536);ram[origin:origin+len(raw)-2]=raw[2:]
labels={m[2]:int(m[1],16) for line in (GAME/'build/SpaceTaxi.labels').read_text().splitlines()
 if (m:=re.fullmatch(r'al ([0-9a-f]+) \.(\w+)',line.strip()))}
assert ram[0x474d:0x4750]==b'\x20'+labels['TrainerStartupTitle'].to_bytes(2,'little')
assert ram[0x476a:0x476d]==b'\x20'+labels['TrainerMenuEntry'].to_bytes(2,'little')
assert ram[labels['TrainerStartupMenuState']]==0
assert labels['TrainerStartupTitle']==0x5e2f and labels['TrainerStartupRoutingEnd']==0x5e57
assert ram[labels['TrainerOriginalTitle']:labels['TrainerOriginalTitle']+3]==b'\x4c\x7a\x47'
assert ram[labels['TrainerBeginGame']:labels['TrainerBeginGame']+9]==(
 b'\x20'+labels['TrainerMenuCommit'].to_bytes(2,'little')+
 b'\x20'+labels['ScoreRunBegin'].to_bytes(2,'little')+b'\x4c\x95\x52')
rebuild=json.loads((GAME/'build/clean-rebuild.json').read_text())
assert rebuild['status']=='passed' and rebuild['source_sha256']==sha(GAME/'SpaceTaxi-Standalone.asm')
for row in rebuild['outputs']:assert row['sha256']==sha(GAME/'build'/row['file'])
byte=json.loads((GAME/'build/byte-verification.json').read_text())
assert byte['status']=='passed' and byte['dali_prg_sha256']==sha(prg)
r={'status':'passed','scope':__doc__,'candidate_sha256':sha(prg),
 'd64_sha256':sha(GAME/'build/SpaceTaxi-Ultimate.d64'),
 'literal_source_sha256':sha(GAME/'SpaceTaxi-Standalone.asm'),
 'literal_rebuild_byte_exact':True,'original_and_WIP_files_unchanged':len(inventory),
 'rollback_and_reader_unchanged':protected,'original_compressed_asset_streams_unchanged':39,
 'all25_level_payloads_unchanged':levels,'gameplay_trainer_score_loader_sources_unchanged':True,
 'startup_routing_bytes':40,'reclaimed_original_error_text_range':[0x5e2f,0x5e89],
 'packed_bytes':prg.stat().st_size,'packed_bytes_saved_vs_rollback':(BASE/'build/SpaceTaxi-Ultimate.dali.prg').stat().st_size-prg.stat().st_size,
 'scope_limit':'Startup successor qualification; old af72 full25 run is not asserted for this new PRG.',
 'producer_sha256':sha(__file__)}
(HERE/'source-and-rebuild-audit.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k not in ('all25_level_payloads_unchanged','rollback_and_reader_unchanged')}))
