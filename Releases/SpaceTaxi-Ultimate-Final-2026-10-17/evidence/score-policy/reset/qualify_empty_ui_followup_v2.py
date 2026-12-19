"""Read-only fresh VICE UI capture for the already qualified tainted-menu reset.

The first native receipt's score bytes and screen RAM passed, but its screenshot
was black. Preserve that evidence and independently cold boot the actual reset
disk again. CLI +warp disables warp, with unlimited Speed only during loading;
restore normal Speed100 at the original UI to let native raster capture settle.
No game RAM, code, registers, flags or score writes are permitted.
"""
from pathlib import Path
import argparse,json,shutil,sys,traceback
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import policy_common as c

class ReadOnlyVice(c.GuardVice):
 def __init__(self,*args,**kwargs):
  kwargs['warp']=False
  kwargs['extra_cli']=list(kwargs.get('extra_cli',[]))+['-speed','0']
  super().__init__(*args,**kwargs)
 def request(self,cmd,body=b'',timeout=60):
  if cmd==2:raise AssertionError('Read-only UI proof forbids RAM writes')
  return super().request(cmd,body,timeout)
c.GuardVice=ReadOnlyVice

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--folder',type=Path,required=True)
 a=p.parse_args();native=HERE/'tainted-menu-01/qualification.json';q=c.load(native)
 assert q['status']=='passed' and q['candidate_sha256']==c.PIN and q['final_d64_sha256']==c.DISK_PIN
 source=Path(q['working_disk']);assert c.sha(source)==q['after_disk_sha256']
 expected=bytes.fromhex(q['expected_reset_table'])
 h=c.Harness(a.folder,'tainted-menu-reset-visible-UI-followup',__file__)
 shutil.copyfile(source,h.disk);h.before=c.old.disk_files(h.disk);h.seed=expected
 assert h.before[b'TAXI-HISCORES']==b'\x89\x4a'+expected
 h.r.update(scope=__doc__,source_reset_receipt=str(native),source_reset_receipt_sha256=c.sha(native),
   actual_tested_reset_disk=str(source),source_reset_disk_sha256=c.sha(source),
   before_disk_sha256=c.sha(h.disk),seed_table=expected.hex(),
   earlier_capture_limitation='Original tainted-menu-01 screenshot was black; screen RAM and reset/reload250 byte checks passed.',
   zero_game_RAM_writes=True,captures=[])
 h.r['source_bindings'].update({str(native):c.sha(native),str(source):c.sha(source)})
 try:
  h.open();h.v.screenshot(a.folder/'cold-auto-menu.png')
  h.pins(16,'accept allNO startup menu');h.to(h.L['MenuStart']);h.v.resume_until(0x445d)
  h.pins(0,'release startup menu FIRE');h.v.resume_until(0x47e4)
  h.pins(1,'original title UP');h.to(0x4c1f);h.pins(0,'release UP');h.v.resume_until(0x4cfd)
  c.resource_integer(h.v,'Speed',100)
  for index in range(1,6):
   h.v.run_instructions(150000);h.v.resume_until(0x4cfd)
   screen=h.mem(0x400,0x7e7)
   assert len(screen)==1000
   for row in range(4,24,2):assert screen[row*40+4:row*40+35]==b' '*31
   assert h.mem(0x4a89,0x4b82)==expected and h.save_hits()==0
   image=a.folder/('empty-highscores-capture-'+str(index)+'.png')
   h.v.screenshot(image)
   rgb=Image.open(image).convert('RGB');colors=rgb.getcolors(rgb.width*rgb.height)
   h.r['captures'].append({'path':str(image),'sha256':c.sha(image),'distinct_colors':len(colors),
     'nonblack_pixels':sum(count for count,color in colors if color!=(0,0,0)),
     'screen_sha256':__import__('hashlib').sha256(screen).hexdigest(),
     'VIC_D011_D021':h.v.memory(0xd011,0xd021,'cpu').hex()})
   h.save()
   if len(colors)>4:break
  assert len(colors)>4,'Native capture remained blank'
  h.v.run_instructions(150000);h.v.resume_until(0x4cfd)
  assert h.mem(0x400,0x7e7)==screen
  (a.folder/'empty-highscores-screen.bin').write_bytes(screen)
  h.r.update(all250_reloaded_bytes_exact=True,original_visible_highscore_UI_empty=True,
    stable_second_screen_sample=True,no_ROM_SAVE_calls=True)
  h.v.assert_hidden();h.close();h.verify_disk(expected)
  assert c.sha(h.disk)==q['after_disk_sha256'] and c.sha(source)==q['after_disk_sha256']
  assert not h.r['fixtures'];h.finish()
 except BaseException as e:
  h.r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
  print(h.r['traceback'],flush=True);h.close();h.save()
 print(json.dumps({'status':h.r['status'],'captures':h.r['captures'],'sessions':h.r['sessions'],'error':h.r.get('error')},indent=2),flush=True)
 return int(h.r['status']!='passed')

if __name__=='__main__':raise SystemExit(main())
