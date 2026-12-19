"""Current candidate supplementary regression gates; isolated native processes."""
import json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1]
commands=[['tools/test_safety.py'],['tools/test_mini_semantics.py'],['tools/verify_preservation.py'],['tools/rebuild_release.py'],['tests/qualify_mini.py','--machine','pal'],['tests/qualify_mini.py','--machine','ntsc'],['tests/audit_mini_captures.py'],['tests/qualify_multiplayer_endings.py','--players','2'],['tests/qualify_multiplayer_endings.py','--players','4'],['tests/qualify_cabbie_intros.py']]
start_at=int(sys.argv[1]) if len(sys.argv)>1 else 0
results=json.loads((R/'build/supplement-queue.json').read_text())['results'][:start_at] if start_at else []
for args in commands[start_at:]:
 print('RUN',args,flush=True);start=time.monotonic();code=subprocess.call([sys.executable,'-u',*args],cwd=R)
 results.append({'command':args,'exit_code':code,'seconds':round(time.monotonic()-start,2)})
 (R/'build/supplement-queue.json').write_text(json.dumps({'status':'running','results':results},indent=2))
 if code:sys.exit(code)
(R/'build/supplement-queue.json').write_text(json.dumps({'status':'passed','results':results},indent=2))
