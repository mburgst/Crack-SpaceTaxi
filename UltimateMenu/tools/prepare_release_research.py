"""Copy own hash-bound comparison artifacts; never reference executable game bytes."""
from pathlib import Path
import shutil,json,hashlib
R=Path(__file__).resolve().parents[1];A=R.parent/'Analysis';B=A/'independent-bugfix-20261012'
sha=lambda b:hashlib.sha256(b).hexdigest()
proof=R/'research/original-fix-proof';proof.mkdir(parents=True,exist_ok=True)
for name in ['reset-inplace-cpu.json','RESET_BUS_AUDIT.txt','ORIGINAL_FIX_HYPOTHESES.txt','AUDIO_RECORDING_DIAGNOSIS.txt','original-mechanics.json','speech-entrypoints.json','SID_CARRIER_PROPOSAL.txt']:
 shutil.copyfile(B/name,proof/name)
for name in ['test_reset_inplace.py','executed_initial_audio_probe.py','probe_8580_carriers.py','probe_8580_two_pulse.py']:
 shutil.copyfile(B/name,proof/('executed_'+name if not name.startswith('executed_') else name))
for directory in ['rendered-cab-mask-comparison','sid-detector']:
 target=proof/directory;target.mkdir(exist_ok=True)
 for source in (B/directory).iterdir():
  if source.is_file() and source.suffix in ['.json','.txt','.asm','.py','.png']:
   shutil.copyfile(source,target/source.name)
for source,name in [(B/'original-audio/config-and-reset-diagnostic.json','original-reset-audio.json'),(B/'original-speech/original-word-baseline.json','original-speech-baseline.json'),(B/'8580-carriers/qualification.json','independent-carrier-experiments.json'),(B/'8580-two-pulse/qualification.json','independent-two-pulse-experiment.json')]:
 shutil.copyfile(source,proof/name)
close=R/'research/reference-close';close.mkdir(parents=True,exist_ok=True)
for source,name in [(A/'reference-runs/close-20261012/v1-v2/main-report.json','v1-v2-main-report.json'),(A/'reference-runs/close-20261012/v3-v4/comparison-summary.json','v3-v4-comparison-summary.json')]:
 shutil.copyfile(source,close/name)
selection=[('v1-v2/v1-deterministic',['02-trainer-defaults.png','04-original-title-wait.png','11-neutral-after-ready.png','12-controlled-up-right.png','16-left-gear-up-candidate.png','18-right-gear-down-candidate.png']),('v1-v2/v2-skip-poses',['05-confirmed-pose-trainers.png','06-original-title.png','11-cbm-skip-one.png','12-controlled-up-right.png']),('v3-v4/v3-uninterrupted',['v3-trainer-menu.png','v3-game-title.png','v3-live-q-neutral.png','v3-live-q-up-response.png']),('v3-v4/v4-controlled',['v4-trainer-actual.png','v4-title-before-start.png','v4-cabbies-right-one.png','v4-two-cabbie-live-q-neutral.png','v4-two-cabbie-live-q-up.png']),('v3-v4/v4-multiplayer-skip',['v4-trainer-final-settings.png','v4-cbm-skip-10-live.png'])]
files=[]
for folder,names in selection:
 target=close/Path(folder).name;target.mkdir(exist_ok=True)
 for name in names:
  source=A/'reference-runs/close-20261012'/folder/name
  shutil.copyfile(source,target/name)
  files.append({'source':str(source.relative_to(R.parent)),'file':str((target/name).relative_to(R)),'sha256':sha(source.read_bytes())})
(close/'selected-capture-manifest.json').write_text(json.dumps({'scope':'Rendered referencecomparison only; noforeigngamecodeorassets arebuildinputs.','captures':files},indent=2))
print('Copied own proof reports and',len(files),'rendered referencecomparison captures.')
