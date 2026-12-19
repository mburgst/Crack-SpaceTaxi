"""Cold packed startup menu using ordinary port-2 FIRE, including debounce."""
from pathlib import Path
import hashlib,json,sys,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from qualify_startup_native import ROOT,GAME,EXE,InputOnlyVice,symbols,resource_integer
PIN='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
PRG=GAME/'build/SpaceTaxi-Ultimate.dali.prg'
OUT=HERE/'native-FIRE-01';OUT.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(PRG)==PIN
L=symbols(GAME/'build/SpaceTaxi.labels');L.update(symbols(GAME/'build/menu.labels'))
r={'status':'running','scope':__doc__,'candidate_sha256':PIN,'producer_sha256':sha(__file__),
 'no_memory_code_register_GETIN_writes':True,'no_snapshot_restores':True,'ordinary_joystick_only':True,'inputs':[]}
v=InputOnlyVice(EXE,OUT/'vice.log',startup_timeout=90)
def pins(bits,tag):
 v.joystick(1,255^bits);r['inputs'].append({'buttons':bits,'tag':tag,'PC':v.registers()['PC']})
try:
 with v:
  shows=v.checkpoint(L['TrainerShowMenu'],stop=False);title=v.checkpoint(0x477a,stop=False)
  v.autostart(PRG);v.resume_until(L['MenuPoll'],timeout=180)
  resource_integer(v,'JoyPort2Device',37);pins(0,'neutral');pins(16,'cold menu FIRE held')
  v.run_instructions(1);v.resume_until(L['MenuStart']);v.run_instructions(50000)
  assert v.checkpoint_info(title)['hits']==0 and v.checkpoint_info(shows)['hits']==1
  v.screenshot(OUT/'menu-held-FIRE.png')
  r['cold_FIRE_waits_for_release_before_title']=True
  pins(0,'cold FIRE release');v.resume_until(0x47e4,timeout=90)
  assert v.memory(0x400,0x7e7,'ram')==(ROOT/'D64/taxi-title.prg').read_bytes()[2:1002]
  r['release_enters_original_title']=True;v.screenshot(OUT/'title-after-FIRE-release.png')
  pins(16,'first title FIRE');v.run_instructions(1);v.resume_until(0x445d);pins(0,'release title FIRE');v.resume_until(0x52f7)
  assert v.checkpoint_info(shows)['hits']==1
  assert v.memory(L['TrainerStartupMenuState'],L['TrainerStartupMenuState'],'ram')==b'\x02'
  assert v.memory(L['ScoreTainted'],L['ScoreTainted'],'ram')==b'\0'
  r['first_title_FIRE_direct_original_cabbies_no_duplicate_menu']=True
  v.screenshot(OUT/'original-cabbies.png');v.assert_hidden();r['status']='passed'
except BaseException as e:
 r.update(status='failed',error=repr(e),traceback=traceback.format_exc());print(r['traceback'])
finally:
 v.close();r['close']=v.close_report;r['candidate_unchanged']=sha(PRG)==PIN
 r['capture_hashes']={p.name:sha(p) for p in OUT.glob('*.png')}
 (OUT/'qualification.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
if r['status']!='passed':raise SystemExit(1)
