"""Regenerate, assemble, Dali-pack and verify the original-derived build."""
import os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
node=os.environ.get('SPACETAXI_NODE',r'C:\Users\Markus\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe')
tass=os.environ.get('SPACETAXI_64TASS',r'C:\C64\Tools\64tass-1.60.3243\64tass.exe')
dali=os.environ.get('SPACETAXI_DALI',r'C:\C64\Tools\dali035-win_x64\dali035.exe')
commands=[[sys.executable,'tools/clean_original.py'],[node,'tools/build_original.mjs'],[tass,'-i','--cbm-prg','-o','build/SpaceTaxi-Ultimate.prg','-l','build/SpaceTaxi.labels','--vice-labels','-L','build/SpaceTaxi.listing','--line-numbers','--map','build/SpaceTaxi.map','SpaceTaxi.asm'],[dali,'--sfx','2064','--01','55','--cli','-o','build/SpaceTaxi-Ultimate.dali.prg','build/SpaceTaxi-Ultimate.prg'],[sys.executable,'tools/verify_build.py']]
for args in commands: subprocess.run(args,cwd=R,check=True)
