"""Fresh true1541 saved-score UI proof for the freshly extracted-and-rebuilt release D64.

Requires a passed current full-playthrough receipt and copies that actual
earned-score disk. A fresh hidden VICE performs ordinary BASIC LOAD/RUN, then
the automatic all-NO trainer menu is accepted by ordinary joystick FIRE.
The original title UP command opens the original highscore table. All250
persisted bytes and the rendered earned score/name cells must match the run.
No game RAM/code/register writes, game GETIN feed or snapshot restores occur.
The owned VICE process is normally closed and both source/copy disks must stay
unchanged throughout this read-only UI check. No previous evidence is edited.
"""
from pathlib import Path
import argparse, hashlib, json, shutil, struct, sys, traceback

ROOT=Path(r'C:/C64/Source/Space_Taxi')
HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
sys.path.insert(0,str(ROOT/'Analysis/final-d64-playthrough-20261016'))
import play_final_disk_v3 as helpers

# Reuse the guarded input-only emulator/true1541 transport, with current labels.
# No previous game binary, disk, snapshot, score or gameplay state is loaded.
GAME=PARENT/'clean extraction/SpaceTaxi-Ultimate-Final-2026-10-17'
PRG=GAME/'build/SpaceTaxi-Ultimate.dali.prg'
DISK=GAME/'build/SpaceTaxi-Ultimate.d64'
PIN='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
DISK_PIN='6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
MAIN_LABELS=GAME/'build/SpaceTaxi.labels'
MENU_LABELS=GAME/'evidence/current/build/menu.labels'
RAW=GAME/'build/SpaceTaxi-Ultimate.prg'
EXTRACTION_RECEIPT=PARENT/'extraction-and-build.json'
ZIP_PIN='6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917'
helpers.base.MAIN_LABELS=MAIN_LABELS
helpers.base.MENU_LABELS=MENU_LABELS
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def emitted_menu_image(raw_path,L,M):
 # Run only the fresh raw PRG's emitted stage and Dali decoder in an isolated
 # host CPU. This independently derives the menu expectation from this build;
 # no workspace-generated menu raw, old game, or saved emulator state is used.
 from py65.devices.mpu6502 import MPU
 class NMOS(MPU):
  def step(self):
   if self.memory[self.pc]==0xA7:
    val=self.memory[self.memory[(self.pc+1)&65535]]
    self.a=self.x=val
    self.p=(self.p&~0x82)|(0x80 if val&128 else 0)|(2 if val==0 else 0)
    self.pc=(self.pc+2)&65535;self.processorCycles+=3;return self
   return super().step()
 raw=raw_path.read_bytes();ram=bytearray(65536)
 origin=int.from_bytes(raw[:2],'little');ram[origin:origin+len(raw)-2]=raw[2:]
 ram[1]=0x37
 steps={}
 def call(label,source=None):
  cpu=NMOS(memory=ram);cpu.pc=L[label];cpu.sp=0xfd;cpu.p=0x39
  cpu.a=(source>>8)&255 if source is not None else 0x53
  cpu.x=source&255 if source is not None else 0xa6
  ram[0x1fe:0x200]=bytes([0xfe,0x02])
  for n in range(1000000):
   if cpu.pc==0x2ff:
    assert cpu.sp==0xff and ram[1]==0x37
    steps[label]=n;return
   cpu.step()
  raise AssertionError('Host CPU decode exceeded bound at '+hex(cpu.pc))
 call('TrainerStageMenu')
 dest=L['PackedDestination'];ram[dest:dest+2]=(0x0d00).to_bytes(2,'little')
 call('DepackSafe',source=0x0902)
 start=M['MenuImage'];image=bytes(ram[start:start+1000]);assert len(image)==1000
 assert image[:10]==bytes([19,16,1,3,5,32,20,1,24,9])
 return image,{'method':'fresh emitted stage plus real emitted Dali decoder in isolated host CPU',
  'raw_sha256':sha(raw_path),'instructions':steps,'image_sha256':hashlib.sha256(image).hexdigest()}


def original_printed_codes(petscii,mask,overlay):
 # Original $41EB printer uses its AND/OR operands directly, including the
 # game's original custom font. Do not substitute PETSCII screen conversion.
 return bytes((x&mask)|overlay for x in petscii)

def screen_text(data):
 return [''.join(chr(x+64) if 1<=x<=26 else chr(x) if 32<=x<96 else '?' for x in data[i:i+40]) for i in range(0,1000,40)]

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--main-receipt',type=Path,required=True)
 p.add_argument('--folder',type=Path,required=True)
 a=p.parse_args()
 extraction=json.loads(EXTRACTION_RECEIPT.read_text())
 assert extraction['status']=='passed' and extraction['release_zip_sha256']==ZIP_PIN
 assert Path(extraction['extraction_folder']).resolve()==GAME.resolve()
 assert extraction['uses_only_packaged_sources_and_installed_tools']
 assert extraction['clean_new_folder'] and extraction['no_preexisting_game_build_directory']
 qualified=json.loads(a.main_receipt.read_text())
 assert qualified['status']=='passed' and qualified['new_full_playthrough'] is True,'Current full run must pass before VICE is launched'
 assert qualified['candidate_sha256']==PIN and qualified['final_d64_sha256']==DISK_PIN
 assert qualified['secret_level_naturally_completed'] and qualified['ending_reached']
 assert qualified['observed_sequence']=='QOIAXEWMCFLGVNBPKDJSRUHTY'
 source=Path(qualified['working_disk'])
 assert source.is_file() and sha(source)==qualified['played_disk_sha256']
 assert sha(PRG)==PIN and sha(DISK)==DISK_PIN
 earned=bytes.fromhex(qualified['earned_table']);assert len(earned)==250 and b'CODEX' in earned
 before_files=helpers.disk_files(source)
 assert before_files[b'TAXI-HISCORES']==b'\x89\x4a'+earned
 assert before_files[b'SPACE TAXI']==PRG.read_bytes()
 a.folder.mkdir(parents=True,exist_ok=False)
 working=a.folder/'SpaceTaxi-saved-score-ui.d64';shutil.copyfile(source,working)
 initial=sha(working)
 L=helpers.base.load_labels(MAIN_LABELS)
 M=helpers.base.load_labels(MENU_LABELS)
 menu_image,menu_image_derivation=emitted_menu_image(RAW,L,M)
 bindings={str(q):sha(q) for q in (Path(__file__),PRG,DISK,MAIN_LABELS,MENU_LABELS,Path(helpers.__file__),Path(helpers.base.__file__),RAW,GAME/'SpaceTaxi-Standalone.asm',GAME/'Build.cmd',EXTRACTION_RECEIPT)}
 r={'status':'running','scope':__doc__,'candidate_sha256':PIN,'final_d64_sha256':DISK_PIN,'played_disk_sha256':initial,
    'release_zip_sha256':ZIP_PIN,'fresh_extraction_and_build_receipt':str(EXTRACTION_RECEIPT.resolve()),
    'expected_menu_image_derivation':menu_image_derivation,
    'fresh_extracted_build_used':True,
    'main_receipt':str(a.main_receipt.resolve()),'main_receipt_sha256':sha(a.main_receipt),
    'main_full_run_observed_sequence':qualified['observed_sequence'],
    'source_played_disk':str(source.resolve()),'working_disk':str(working.resolve()),
    'source_bindings':bindings,'producer_sha256':sha(__file__),'joystick_inputs':[],'startup_commands':[],
    'score_rows':[],'no_game_ram_code_PC_register_writes':True,'no_game_GETIN_feeding':True,
    'no_snapshot_restores':True,'full_playthrough_claim':False,'scores_from_actual_full_run':True}
 receipt=a.folder/'qualification.json'
 def save():receipt.write_text(json.dumps(r,indent=2)+'\n')
 v=helpers.DiskPlayVice(helpers.base.EXE,a.folder/'vice.log',warp=True,
     extra_cli=['-drive8type','1541','-8',str(working.resolve())],startup_timeout=90)
 def b(addr):return v.memory(addr,addr,'ram')[0]
 def pins(value,label):
  v.raw_pins(1,value);r['joystick_inputs'].append({'label':label,'port':2,'active_low':value});save()
 def command(text):
  assert text in ('LOAD"SPACE TAXI",8,1\r','RUN\r')
  r['startup_commands'].append(text);v.basic_command(text)
 def settled(pc):
  v.run_instructions(50000);v.resume_until(pc,timeout=60)
  first=v.memory(0x400,0x7e7,'ram')
  v.run_instructions(50000);v.resume_until(pc,timeout=60)
  assert v.memory(0x400,0x7e7,'ram')==first
  return first
 def clean_ui():
  helpers.base.assert_normal_settings(v,L)
  assert b(L['ScoreTainted'])==0 and b(0x5569)==0
 try:
  save()
  with v:
   helpers.configure(v);r['drive_before_load']=helpers.disk_settings(v)
   assert r['drive_before_load']=={'Drive8TrueEmulation':1,'TrapDevice8':0,'Drive8Type':1541}
   shows=v.checkpoint(L['TrainerShowMenu'],stop=False)
   titles=v.checkpoint(0x477a,stop=False)
   cabbies=v.checkpoint(0x5295,stop=False)
   v.resume_until(0xe5cd,timeout=90)
   command('LOAD"SPACE TAXI",8,1\r');v.run_instructions(1);v.resume_until(0xa486,timeout=30)
   v.run_instructions(1);v.resume_until(0xe5cd,timeout=240)
   packed=PRG.read_bytes();origin=int.from_bytes(packed[:2],'little')
   assert v.memory(origin,origin+len(packed)-3,'ram')==packed[2:]
   r['ordinary_BASIC_disk_LOAD_payload_bytes_exact']=len(packed)-2
   command('RUN\r');v.run_instructions(1);v.resume_until(M['MenuPoll'],timeout=240)
   r['cold_loaded_table']=v.memory(0x4a89,0x4b82,'ram').hex()
   assert b(L['ScoreReadValid'])==1 and b(L['ScoreDevice'])==8
   assert bytes.fromhex(r['cold_loaded_table'])==earned
   r['all250_loaded_bytes_equal_actual_earned_table']=True
   assert b(L['TrainerStartupMenuState'])==1
   assert v.checkpoint_info(shows)['hits']==1 and v.checkpoint_info(titles)['hits']==0 and v.checkpoint_info(cabbies)['hits']==0
   r['automatic_menu_before_any_original_title_or_cabbies']=True
   clean_ui()
   guards={name:v.checkpoint(addr,stop=False) for name,addr in [('LOAD',0xffd5),('SAVE',0xffd8)]}
   expression=b'(@cpu:$0001 & $02) != $00'
   for cp in guards.values():v.request(0x22,struct.pack('<IB',cp,len(expression))+expression)
   helpers.base.resource_integer(v,'JoyPort2Device',37)
   pins(255,'cold trainer menu neutral')
   menu=settled(M['MenuPoll'])
   image=bytearray(menu_image)
   for i in range(22):
    at=114+40*(i+(i>=16));image[at:at+3]=bytes([1,21,20] if i==21 else [14,15,32])
   assert menu==bytes(image)
   colors=bytes(x&15 for x in v.memory(0xd800,0xdbe7,'cpu'))
   wanted_colors=bytearray([12]*1000);wanted_colors[40:80]=bytes([7])*40;wanted_colors[720:760]=bytes([7])*40;wanted_colors[80:120]=bytes([5])*40
   assert colors==wanted_colors
   v.screenshot(a.folder/'automatic-trainer-menu-from-earned-D64-stable.png')
   r['automatic_menu_all1000_screen_and_color_cells_match']=True
   pins(239,'accept all-NO startup trainer menu FIRE');v.run_instructions(1)
   v.resume_until(M['MenuStart'],timeout=60);v.resume_until(0x445d,timeout=60)
   pins(255,'release startup trainer menu FIRE');v.resume_until(0x47e4,timeout=90)
   assert b(L['TrainerStartupMenuState'])==1 and v.checkpoint_info(titles)['hits']==1
   clean_ui();v.screenshot(a.folder/'original-title-after-startup-menu.png')
   pins(254,'original title UP opens original highscore table')
   v.run_instructions(1);v.resume_until(0x4c1f,timeout=60);pins(255,'release title UP')
   v.resume_until(0x4cfd,timeout=60)
   screen=settled(0x4cfd)
   (a.folder/'reloaded-highscores-screen.bin').write_bytes(screen)
   (a.folder/'reloaded-highscores-screen.txt').write_text('\n'.join(screen_text(screen))+'\n')
   v.screenshot(a.folder/'reloaded-highscores-stable.png')
   printer_mask=b(0x71bb);printer_overlay=b(0x71bc)
   assert printer_mask==255 and printer_overlay==0
   r['original_score_printer']={'AND_71BB':printer_mask,'OR_71BC':printer_overlay}
   rows=[]
   for i in range(10):
    rec=earned[i*24:(i+1)*24]
    if rec[6]<0x30:break
    row=4+2*i
    wanted_score=original_printed_codes(rec[:7],printer_mask,printer_overlay)
    raw_name=rec[8:23].split(b'\0',1)[0]
    wanted_name=original_printed_codes(raw_name,printer_mask,printer_overlay)
    assert screen[row*40+4]==0x24
    assert screen[row*40+5:row*40+12]==wanted_score
    assert screen[row*40+15:row*40+15+len(wanted_name)]==wanted_name
    assert screen[row*40+34]==rec[23]+0x30
    rows.append({'record':i,'row':row,'cash_ascii':rec[:7].decode('ascii'),
       'name_ascii':raw_name.decode('ascii').strip(),'name_field_ascii':raw_name.decode('ascii'),
       'shift':rec[23],
       'actual_screen_score_hex':screen[row*40+5:row*40+12].hex(),
       'actual_screen_name_hex':screen[row*40+15:row*40+15+len(wanted_name)].hex()})
   assert any(x['name_ascii']=='CODEX' and x['cash_ascii']=='1032.82' and x['shift']==4 for x in rows),rows
   r['score_rows']=rows;r['earned_CODEX_name_and_score_visible_in_original_UI']=True
   assert v.memory(0x4a89,0x4b82,'ram')==earned
   clean_ui()
   pins(239,'highscores FIRE returns to original title');v.run_instructions(1)
   v.resume_until(0x445d,timeout=60);pins(255,'release highscore FIRE')
   v.resume_until(0x47e4,timeout=60)
   assert v.checkpoint_info(shows)['hits']==1 and v.checkpoint_info(cabbies)['hits']==0
   assert v.memory(0x4a89,0x4b82,'ram')==earned
   clean_ui();v.screenshot(a.folder/'original-title-after-reloaded-highscores.png')
   r['drive_after_UI']=helpers.disk_settings(v)
   assert r['drive_after_UI']==r['drive_before_load']
   r['mapped_ROM_calls_during_UI']={name:v.checkpoint_info(cp)['hits'] for name,cp in guards.items()}
   assert r['mapped_ROM_calls_during_UI']=={'LOAD':0,'SAVE':0}
   v.assert_hidden()
  r['close']=v.close_report
  assert r['close']['process_closed'] and r['close']['returncode']==0 and not r['close']['kill_used']
  assert sha(working)==initial and sha(source)==initial
  assert helpers.disk_files(working)==before_files
  assert all(sha(q)==h for q,h in bindings.items())
  r.update(status='passed',source_and_copy_D64_unchanged=True,all_disk_file_payloads_unchanged=True,bound_sources_unchanged=True)
 except BaseException as e:
  r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
 finally:
  v.close();r['close']=v.close_report
  r['capture_hashes']={q.name:sha(q) for q in a.folder.glob('*.png')};save()
  print(json.dumps({'status':r['status'],'score_rows':r['score_rows'],'close':r['close'],'error':r.get('error')},indent=2))
 return 0 if r['status']=='passed' else 1

if __name__=='__main__':raise SystemExit(main())
