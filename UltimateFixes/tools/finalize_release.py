"""Wait for owned qualification queues, audit and package the frozen candidate."""
from pathlib import Path
import json,subprocess,sys,time,hashlib
R=Path(__file__).resolve().parents[1]
started=time.monotonic();report={'status':'waiting','stages':[]}
receipt=R/'build/finalization.json'
while True:
 queues=[]
 for name in ['native','supplement','audio']:
  try:row=json.loads((R/f'build/{name}-queue-exit.json').read_text())
  except (FileNotFoundError,json.JSONDecodeError):row={'status':'waiting'}
  queues.append({'name':name,**row})
 if any('code' in x and x['code']!=0 for x in queues):
  report.update(status='failed-qualification',queues=queues);receipt.write_text(json.dumps(report,indent=2));raise SystemExit(1)
 if all(x.get('code')==0 for x in queues):break
 if time.monotonic()-started>1800:raise TimeoutError('Qualification queues did not complete')
 time.sleep(2)
frozen=json.loads((R/'build/frozen-candidate.json').read_text())
for name,key in [('SpaceTaxi-Ultimate.prg','raw_sha256'),('SpaceTaxi-Ultimate.dali.prg','packed_sha256')]:
 assert hashlib.sha256((R/'build'/name).read_bytes()).hexdigest()==frozen[key]
assert hashlib.sha256((R/'SpaceTaxi-Standalone.asm').read_bytes()).hexdigest()==frozen['standalone_sha256']
for args in [['tools/audit_bug_evidence.py'],['tools/package_release.py']]:
 print('RUN',args,flush=True);code=subprocess.call([sys.executable,'-u',*args],cwd=R)
 report['stages'].append({'command':args,'code':code});report['status']='running' if code==0 else 'failed'
 receipt.write_text(json.dumps(report,indent=2))
 if code:raise SystemExit(code)
report.update(status='passed',qualification_queues=queues,seconds=round(time.monotonic()-started,2));receipt.write_text(json.dumps(report,indent=2))
print('FINALIZATION PASS',flush=True)
