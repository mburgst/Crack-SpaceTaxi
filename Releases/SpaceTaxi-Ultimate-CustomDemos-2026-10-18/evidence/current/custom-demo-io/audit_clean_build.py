"""Compare the isolated literal-source Build.cmd outputs to the tested candidate."""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SRC=ROOT/'UltimateCustomDemos'
CLEAN=HERE/'clean-build-03'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
pairs=[('build/SpaceTaxi-Ultimate.prg','build/SpaceTaxi-Ultimate.prg'),
       ('build/SpaceTaxi-Ultimate.dali.prg','build/SpaceTaxi-Ultimate.dali.prg'),
       ('build/SpaceTaxi-Ultimate.d64','build/SpaceTaxi-Ultimate.d64'),
       ('DocumentationReader/build/SpaceTaxi-Docs.prg','DocumentationReader/build/SpaceTaxi-Docs.prg'),
       ('DocumentationReader/build/SpaceTaxi-Docs.dali.prg','DocumentationReader/build/SpaceTaxi-Docs.dali.prg')]
rows=[]
for a,b in pairs:
    x,y=SRC/a,CLEAN/b
    assert x.read_bytes()==y.read_bytes(),(a,b)
    rows.append({'candidate':str(x),'clean_output':str(y),'bytes':x.stat().st_size,'sha256':sha(x),'byte_identical':True})
for name in ['SpaceTaxi-Standalone.asm','DocumentationReader/SpaceTaxi-Docs.asm']:
    assert not re.search(r'^\s*\.(include|binary)\b',(CLEAN/name).read_text(encoding='utf-8'),re.M)
    assert (SRC/name).read_bytes()==(CLEAN/name).read_bytes()
assert sha(ROOT/'SpaceTaxi-Ultimate-Final-2026-10-17-complete.zip')=='bb2e9225845d37fce5ff8ca73aeabebdf188145c29815f6be8d712d57149b57f'
r={'status':'passed','producer_sha256':sha(__file__),'command':'cmd /c Analysis\\custom-demo-io-20261018\\clean-build-03\\Build.cmd','exit_code':0,
   'scope':'Fresh directory containing only literal ASM, Build/Assemble/Run scripts and blank score seed; original D64, Python and Node are not build dependencies.',
   'tools':{str(p):sha(p) for p in [Path(r'C:/C64/Tools/64tass-1.60.3243/64tass.exe'),Path(r'C:/C64/Tools/dali035-win_x64/dali035.exe'),Path(r'C:/C64/Tools/GTK3VICE-3.10-win64/bin/c1541.exe')]},
   'inputs':{str(p.relative_to(CLEAN)):sha(p) for p in CLEAN.rglob('*') if p.is_file() and 'build' not in p.relative_to(CLEAN).parts},
   'outputs':rows,'previous_release_archive_unchanged':True,'native_playthrough_claim':False}
(HERE/'CLEAN_BUILD_QUALIFICATION.json').write_bytes((json.dumps(r,indent=2)+'\n').encode())
(HERE/'CLEAN_BUILD_QUALIFICATION.txt').write_bytes(('PASSED - isolated literal-source rebuild\n\n'+r['scope']+'\n\n'+'\n'.join(x['candidate']+'\n  '+x['sha256'] for x in rows)+'\n\nAll five outputs match the candidate byte for byte. The accepted predecessor ZIP is unchanged.\n').encode())
print(json.dumps({'status':r['status'],'outputs':len(rows),'disk_sha256':sha(SRC/'build/SpaceTaxi-Ultimate.d64')},indent=2))
