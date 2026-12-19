"""Serial qualification runner; each suite owns and closes its VICE process."""
import json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1]
commands=[
 ['tests/qualify_native.py','--machine','pal','--machine','ntsc','--jobs','4','--output','tests/evidence/final'],
 ['tests/qualify_native.py','--prg','build/SpaceTaxi-Ultimate.dali.prg','--machine','pal','--machine','ntsc','--mini-enabled','--jobs','2','--output','tests/evidence/final-mini-levels'],
 ['tests/audit_mini_levels.py'],
 ['tests/qualify_trainers.py','--output','tests/evidence/final-trainers'],
 ['tests/qualify_skip_boundaries.py','--output','tests/evidence/final-skip-boundaries'],
 ['tests/qualify_ending.py','--output','tests/evidence/final-ending'],
 ['tests/qualify_attract.py','--cycles','8','--output','tests/evidence/final-attract'],
 ['tests/qualify_keyboard.py','--machine','pal','--output','evidence/keyboard-natural-pal'],
 ['tests/qualify_keyboard.py','--machine','ntsc','--output','evidence/keyboard-natural-ntsc'],
 ['tests/audit_evidence.py']]
results=[]
for args in commands:
 print('RUN',args,flush=True)
 start=time.monotonic();code=subprocess.call([sys.executable,'-u',*args],cwd=R)
 results.append({'command':args,'exit_code':code,'seconds':round(time.monotonic()-start,2)})
 (R/'build/native-queue.json').write_text(json.dumps({'status':'running','results':results},indent=2))
 if code: print('STOP failed gate',args,flush=True);sys.exit(code)
(R/'build/native-queue.json').write_text(json.dumps({'status':'passed','results':results},indent=2))
