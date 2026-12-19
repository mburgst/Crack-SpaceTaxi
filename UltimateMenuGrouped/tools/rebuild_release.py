"""Clean assembly from the single ASM file; exact tested-image comparison."""
import hashlib,json,os,re,shutil,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
folder=R/'build/rebuild'
folder.mkdir(parents=True,exist_ok=True)
source=(R/'SpaceTaxi-Standalone.asm').read_bytes()
assert not re.search(rb'^\s*\.(?:include|binary)\b',source,re.MULTILINE|re.IGNORECASE)
shutil.copyfile(R/'SpaceTaxi-Standalone.asm',folder/'SpaceTaxi.asm')
tass=os.environ.get('SPACETAXI_64TASS',r'C:\C64\Tools\64tass-1.60.3243\64tass.exe')
dali=os.environ.get('SPACETAXI_DALI',r'C:\C64\Tools\dali035-win_x64\dali035.exe')
subprocess.run([tass,'-q','-i','--cbm-prg','-o','SpaceTaxi-Ultimate.prg','SpaceTaxi.asm'],cwd=folder,check=True)
subprocess.run([dali,'--sfx','2064','--01','55','--cli','-o','SpaceTaxi-Ultimate.dali.prg','SpaceTaxi-Ultimate.prg'],cwd=folder,check=True)
report={'status':'passed','source':'SpaceTaxi-Standalone.asm','source_sha256':hashlib.sha256(source).hexdigest(),'no_include_or_binary_inputs':True,'outputs':[]}
for name in ['SpaceTaxi-Ultimate.prg','SpaceTaxi-Ultimate.dali.prg']:
    built=(folder/name).read_bytes();tested=(R/'build'/name).read_bytes()
    assert built==tested,name
    report['outputs'].append({'file':name,'bytes':len(built),'sha256':hashlib.sha256(built).hexdigest(),'byte_exact':True})
(R/'build/clean-rebuild.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
