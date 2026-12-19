"""Cold packed-reader navigation through actual C64 CIA/KERNAL keyboard scans.

No RAM/CPU register/GETIN-buffer writes. Same-session KEYBOARD-only input
snapshot roundtrips preserve every other byte, RAM and PC. Screen cells from
the native reader are checked against its assembled literal document bytes.
"""
from pathlib import Path
import argparse,hashlib,json,re,struct,sys,time,traceback
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'Analysis/full-playthrough-20261012/lifecycle'),str(ROOT/'UltimateFixes/tests')]
from hidden_vice import HiddenViceBinary
from qualify_keyboard import set_matrix,KEYS
HERE=Path(__file__).resolve().parent;GAME=ROOT/'UltimateCustomDemos/DocumentationReader';EXE=Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe')
KEYS.update({'0':(4,3),'1':(7,0),'2':(7,3),'3':(1,0),'4':(1,3),'5':(2,0),
 '6':(2,3),'7':(3,0),'8':(3,3),'9':(4,0),'SHIFT':(1,7),'RIGHT':(0,2),'DOWN':(0,7),
 'HOME':(6,3),'Q':(7,6),'C':(2,4),'RETURN':(0,1),'SPACE':(7,4),'STOP':(7,7)})
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
class ReadVice(HiddenViceBinary):
 matrix_input=False
 def request(self,command,body=b'',timeout=60):
  if command in (2,0x32,0x72):raise AssertionError('No RAM/register/GETIN injection')
  if command==0x42 and not self.matrix_input:raise AssertionError('Only keyboard matrix snapshots allowed')
  return super().request(command,body,timeout)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--folder',type=Path,required=True);ap.add_argument('--raw',action='store_true');ap.add_argument('--stop-exit',action='store_true');ap.add_argument('--topics',default='0,1,2,3,4,5,6,7,8,9');a=ap.parse_args();a.folder.mkdir(parents=True,exist_ok=False)
 topics=[int(x) for x in a.topics.split(',')];assert topics and len(set(topics))==len(topics) and all(0<=x<10 for x in topics)
 raw=GAME/'build/SpaceTaxi-Docs.prg';prg=raw if a.raw else GAME/'build/SpaceTaxi-Docs.dali.prg';asm=GAME/'SpaceTaxi-Docs.asm';lp=GAME/'build/SpaceTaxi-Docs.labels'
 labels={m[2]:int(m[1],16) for line in lp.read_text().splitlines() if (m:=re.fullmatch(r'al\s+([a-fA-F0-9]+)\s+\.(\w+)',line))}
 payload=raw.read_bytes();origin=int.from_bytes(payload[:2],'little');payload=payload[2:]
 def literal(address,size):return payload[address-origin:address-origin+size]
 lengths=list(literal(labels['TopicLines'],10));visited=[set() for _ in lengths]
 report={'status':'running','scope':__doc__,'bindings':{str(p):sha(p) for p in(prg,raw,asm,lp,Path(__file__))},'matrix':[],'screens':[],'checks':[],'required_topics':topics,'hardware_claim':False}
 v=ReadVice(EXE,a.folder/'vice.log',warp=True);began=time.monotonic()
 def save():
  report['seconds']=round(time.monotonic()-began,2);(a.folder/'qualification.json').write_text(json.dumps(report,indent=2)+'\n')
 def state():
  m=v.memory(labels['ReaderTopic'],labels['ReaderMaximum']);return {'topic':m[0],'top':m[1],'length':m[2],'maximum':m[3]}
 def tick(count=10000):v.run_instructions(count);v.resume_until(labels['ReaderPoll'],timeout=30)
 def matrix(keys,tag):
  v.matrix_input=True
  try:rec=set_matrix(v,a.folder,f'{len(report["matrix"]):03d}-{tag}',keys)
  finally:v.matrix_input=False
  assert rec['c64_ram_unchanged'] and rec['pc_unchanged'] and rec['other_snapshot_bytes_unchanged'];report['matrix'].append(rec)
 def check(tag,topic,top):
  s=state();assert s=={'topic':topic,'top':top,'length':lengths[topic],'maximum':max(0,lengths[topic]-20)},(tag,s,topic,top)
  screen=v.memory(0x400,0x7e7);body=literal(labels['Doc'+str(topic)]+40*top,800)
  assert screen[80:880]==body,(tag,'body mismatch')
  assert screen[:40]==literal(labels['Title'+str(topic)],40),(tag,'title mismatch')
  assert screen[40:80]==bytes([0x40])*40,(tag,'divider mismatch')
  expected=bytearray(literal(labels['ReaderStatusText'],40));expected[7]=48+topic;expected[20:23]=f'{top+1:03d}'.encode();expected[24:27]=f'{lengths[topic]:03d}'.encode()
  assert screen[880:920]==expected,(tag,'status',screen[880:920],expected)
  assert screen[920:960]==literal(labels['ReaderFooter1'],40) and screen[960:1000]==literal(labels['ReaderFooter2'],40)
  visited[topic].update(range(top,min(top+20,lengths[topic])));report['screens'].append({'tag':tag,**s,'all_1000_cells_matched':True});save()
 def key(keys,topic,top,tag):
  matrix(keys,tag+'-down')
  for n in range(20):
   tick()
   if state()['topic']==topic and state()['top']==top:break
  else:raise AssertionError((tag,'key not acted',state()))
  matrix([],tag+'-up')
  for n in range(12):
   tick()
   if v.memory(0xc5,0xc5)[0]==64:break
  else:raise AssertionError((tag,'release not scanned'))
  check(tag,topic,top)
 try:
  with v:
   report['command_line']=v.command_line;report['pid']=v.owned_pid
   v.autostart(prg);v.resume_until(labels['ReaderPoll'],timeout=90);check('cold-packed-contents',0,0)
   guards=[v.checkpoint(x,stop=False) for x in(0xffd5,0xffd8)]
   for cp in guards:
    expression=b'(@cpu:$0001 & $02) != $00';v.request(0x22,struct.pack('<IB',cp,len(expression))+expression)
   tick(40000);v.screenshot(a.folder/'contents.png')
   for topic in topics:
    key([str(topic)],topic,0,'topic-'+str(topic))
    key(['SHIFT','DOWN'],topic,0,'up-top-clamp-'+str(topic))
    maximum=max(0,lengths[topic]-20);top=0
    while top<maximum:
     top=min(maximum,top+20);key(['F3'],topic,top,f'page-{topic}-{top}')
     if topic in(4,6) and (top%40==0 or top==maximum):tick(40000);v.screenshot(a.folder/f'custom-demos-topic-{topic}-line-{top+1}.png')
    key(['DOWN'],topic,maximum,'down-bottom-clamp-'+str(topic))
    key(['F3'],topic,maximum,'page-bottom-clamp-'+str(topic))
    key(['HOME'],topic,0,'home-'+str(topic))
    key(['SHIFT','HOME'],topic,maximum,'end-'+str(topic))
    if topic in(1,3,5,9):tick(40000);v.screenshot(a.folder/f'topic-{topic}-last-page.png')
   # Each distinct character key route and one-line behavior, not just F-keys.
   key(['3'],3,0,'trainer-topic-for-aliases')
   key(['DOWN'],3,1,'cursor-down-one-line')
   key(['SHIFT','DOWN'],3,0,'cursor-up-one-line')
   key(['RIGHT'],3,20,'cursor-right-page')
   key(['SHIFT','RIGHT'],3,0,'cursor-left-page')
   key(['SPACE'],3,20,'space-page')
   key(['F1'],3,0,'F1-back-page')
   # Normal cursor repeat is generated by KERNAL while the physical matrix stays held.
   matrix(['DOWN'],'held-cursor-down')
   for n in range(20):tick(40000)
   held=state();assert held['topic']==3 and 2<held['top']<=held['maximum'],held
   report['checks'].append({'cursor_repeat':held})
   matrix([],'held-cursor-release')
   for n in range(3):tick()
   stable=state();tick(40000);assert state()==stable
   check('released-cursor-stable',3,stable['top'])
   key(['C'],0,0,'C-contents')
   key(['9'],9,0,'last-topic')
   key(['RETURN'],0,0,'RETURN-wraps-to-contents')
   key(['RETURN'],1,0,'RETURN-next-topic')
   # Repeated unknown letters do not accidentally select a topic or scroll.
   matrix(['L'],'ignored-key-down');tick(40000);matrix([],'ignored-key-up');tick(20000);check('unknown-key-ignored',1,0)
   # Observe a settled native framebuffer after all keys are released.
   tick(40000);v.screenshot(a.folder/'pilot-guide.png')
   assert all(len(visited[n])==lengths[n] for n in topics)
   report['document_line_coverage']=[{'topic':n,'observed':len(s),'total':lengths[n]} for n,s in enumerate(visited)]
   report['full_collection_covered']=all(len(s)==lengths[n] for n,s in enumerate(visited))
   report['disk_guards']=[v.checkpoint_info(cp) for cp in guards];assert all(d['hits']==0 for d in report['disk_guards'])
   v.assert_hidden()
   exitkey='STOP' if a.stop_exit else 'Q';matrix([exitkey],exitkey+'-exit');v.resume_until(0xa474,timeout=30);matrix([],exitkey+'-release');v.run_instructions(40000)
   assert v.memory(1,1,'cpu')[0]==55
   report['exit_key']=exitkey
   report['returned_normally_to_BASIC']=True;v.screenshot(a.folder/'exit-basic.png')
   report['sources_unchanged']=all(sha(p)==h for p,h in report['bindings'].items());assert report['sources_unchanged']
   report['status']='passed'
 except BaseException as e:
  report['status']='failed';report['error']=repr(e);report['traceback']=traceback.format_exc();print(report['traceback'],flush=True)
 finally:
  v.close();report['close']=v.close_report;save();print(json.dumps({'status':report['status'],'screens':len(report['screens']),'matrix_changes':len(report['matrix']),'close':report['close']}),flush=True)
 return 0 if report['status']=='passed' else 1
if __name__=='__main__':raise SystemExit(main())
