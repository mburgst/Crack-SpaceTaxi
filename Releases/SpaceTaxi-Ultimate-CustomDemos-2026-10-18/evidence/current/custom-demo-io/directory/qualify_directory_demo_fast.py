"""Real BASIC LOAD/RUN and original custom recording on VICE filesystem device8.

No D64 is attached. This is a standard filename-I/O compatibility component,
not a physical sd2iec qualification. It uses the original secret menu option1
and H screen, real joystick recording/crash, and a fresh emulator for reload.
No game code, data, CPU register or GETIN writes are permitted. Keyboard-only
snapshot roundtrips preserve all RAM, CPU and other snapshot bytes.
"""
from pathlib import Path
import argparse,hashlib,json,struct,sys,time,traceback
ROOT=Path(r'C:/C64/Source/Space_Taxi');HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'Analysis/custom-demo-io-20261018/native'))
import qualify_custom_demo_native as common

class DirectoryTest(common.Test):
 def __init__(self,a):
  super().__init__(a)
  self.r.update(scope=__doc__,no_D64_attached=True,physical_sd2iec_qualification=False,execution_time_scale='VICE Speed10000; C64 PAL cycles simulated, no human realtime cadence claim')
  self.r['bindings'][str(Path(__file__))]=common.sha(Path(__file__))
  self.save()
 def matrix(self,keys,tag):
  super().matrix(keys,tag)
  common.resource_integer(self.v,'Speed',10000)
  assert self.resource('Speed')==10000
 def prepare(self):
  self.disk=None;self.host=self.folder/'host-files';self.host.mkdir()
  (self.host/'space taxi').write_bytes(self.prg.read_bytes())
  self.before={p.name:p.read_bytes() for p in self.host.iterdir()}
  self.r['initial_host_files']=[dict(name=p.name,bytes=p.stat().st_size,sha256=common.sha(p)) for p in self.host.iterdir()]
  self.save()
 def resource(self,name):
  data=name.encode();res=self.v.request(0x51,bytes([len(data)])+data)
  return int.from_bytes(res[2:2+res[1]],'little') if res[0]==1 else res[2:2+res[1]].decode()
 def string(self,name,value):
  n=name.encode();s=value.encode();assert len(n)<256 and len(s)<256
  self.v.request(0x52,bytes([0,len(n)])+n+bytes([len(s)])+s)
 def open(self,tag,fresh=False):
  self.v=common.DemoVice(common.VICE,self.folder/(tag+'-vice.log'),extra_cli=['-drive8type','0'],startup_timeout=90)
  self.v.__enter__()
  common.resource_integer(self.v,'Speed',10000)
  for name,value in [('Drive8TrueEmulation',0),('Drive8Type',0),('TrapDevice8',1),('FileSystemDevice8',1),('FSDevice8SaveP00',0),('FSDevice8HideCBMFiles',0),('FSDeviceOverwrite',0)]:common.resource_integer(self.v,name,value)
  self.string('FSDevice8Dir',str(self.host.resolve()))
  config={name:self.resource(name) for name in ['Drive8TrueEmulation','Drive8Type','TrapDevice8','FileSystemDevice8','FSDevice8SaveP00','FSDevice8HideCBMFiles','FSDeviceOverwrite','FSDevice8Dir','Speed']}
  assert config['Drive8TrueEmulation']==0 and config['Drive8Type']==0 and config['TrapDevice8']==1
  self.r.setdefault('configuration',[]).append(config)
  self.v.resume_until(0xe5cd,timeout=90);self.v.basic_command('LOAD"SPACE TAXI",8,1\r');self.to(0xa486);self.to(0xe5cd,timeout=240)
  data=self.prg.read_bytes();origin=int.from_bytes(data[:2],'little');assert self.mem(origin,origin+len(data)-3)==data[2:]
  self.r.setdefault('basic_packed_loads',[]).append(dict(tag=tag,exact_payload_bytes=len(data)-2,sha256=hashlib.sha256(data[2:]).hexdigest()))
  self.v.basic_command('RUN\r');self.v.run_instructions(1);self.v.resume_until(self.L['MenuPoll'],timeout=240)
  common.resource_integer(self.v,'Speed',10000)
  self.pins(0,'FS cold menu neutral')
  assert self.b(self.L['ScoreDevice'])==8 and self.b(self.L['ScoreReadValid'])==0
  assert self.mem(self.L['TrainerPermissions'],self.L['TrainerPermissions']+21)==bytes(22)
  self.cp={name:self.v.checkpoint(address,stop=False) for name,address in [('OPEN',0xffc0),('LOAD',0xffd5),('SAVE',0xffd8)]}
  for cp in self.cp.values():
   expression=b'(@cpu:$0001 & $02) != $00';self.v.request(0x22,struct.pack('<IB',cp,len(expression))+expression)
  self.protected=self.mem(0x1604,0x176f);self.state(tag+'-cold-menu');self.v.screenshot(self.folder/(tag+'-automatic-menu.png'))
 def host_files(self):return {p.name:p.read_bytes() for p in self.host.iterdir() if p.is_file()}
 def run(self):
  try:
   self.prepare();self.open('initial');self.record();self.close()
   after=self.host_files();found=[n for n in after if n.casefold()=='taxi-demo-h'];assert len(found)==1,list(after)
   name=found[0];saved=after[name];assert saved[:2]==bytes.fromhex('0209') and 4<=len(saved)<=3330 and len(saved)%2==0
   assert saved[2:]==bytes.fromhex(self.r['recording_finish_buffer'])[:len(saved)-2]
   assert all(0x80<=control<=0x9f and 1<=duration<=200 for control,duration in zip(saved[2::2],saved[3::2]))
   for old,data in self.before.items():assert after[old]==data
   assert len(after)==2,list(after)
   self.r['saved_demo']=dict(name=name,bytes=len(saved),sha256=hashlib.sha256(saved).hexdigest(),hex=saved.hex())
   self.open('fresh',fresh=True);self.attract({'H':saved});self.close()
   assert self.host_files()==after
   self.r['checks'].append('Ordinary BASIC filename loads from an image-free filesystem device; original recording created a raw optional PRG; fresh process exactly loaded customH and three original fallbacks.')
   assert all(common.sha(path)==digest for path,digest in self.r['bindings'].items())
   self.r['final_host_files']=[dict(name=n,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()) for n,data in after.items()]
   self.r['status']='passed'
  except BaseException as e:
   self.r.update(status='failed',error=repr(e),traceback=traceback.format_exc());print(self.r['traceback'],flush=True)
  finally:
   if self.v:
    try:self.close()
    except BaseException as e:self.r['closing_error']=repr(e)
   self.r['capture_hashes']={p.name:common.sha(p) for p in self.folder.glob('*.png')};self.save()
  print(json.dumps({key:self.r.get(key) for key in ['status','error','elapsed_seconds','saved_demo','sessions']},indent=2),flush=True)
  return int(self.r['status']!='passed')

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--game',type=Path,default=ROOT/'UltimateCustomDemos');parser.add_argument('--folder',type=Path,required=True);a=parser.parse_args();a.case='loose-directory-roundtrip';a.demo_prefix='TAXI-DEMO-';return DirectoryTest(a).run()
if __name__=='__main__':raise SystemExit(main())
