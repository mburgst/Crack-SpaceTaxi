"""Reproducible original-only game/independent-reader/score-seed D64 builder.

The final disk remains a CANDIDATE until separate game, trainer and persistence
qualification completes. This tool verifies packaging only, not gameplay.
"""
from pathlib import Path
import argparse,hashlib,json,math,shutil,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'UltimateStartupMenu/build'
TOOL=Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\c1541.exe')
GAME=ROOT/'UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg'
READER=ROOT/'DocumentationReader/build/SpaceTaxi-Docs.dali.prg'
SCORES=ROOT/'D64/hiscores-taxi.prg'
GAME_SHA='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
READER_SHA='1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sectors(t):return 21 if t<=17 else 19 if t<=24 else 18 if t<=30 else 17
def offset(t,s):
 assert 1<=t<=35 and 0<=s<sectors(t),(t,s)
 return (sum(sectors(x) for x in range(1,t))+s)*256
def inspect(image,sources):
 assert len(image)==174848
 def block(t,s):p=offset(t,s);return image[p:p+256]
 bam=block(18,0);assert bam[:3]==bytes([18,1,0x41])
 allocated=set();free_by_track=[]
 for t in range(1,36):
  count=bam[4*t];bits=int.from_bytes(bam[4*t+1:4*t+4],'little');assert bits>>sectors(t)==0
  free=sum(bool(bits&(1<<s)) for s in range(sectors(t)));assert free==count,(t,free,count)
  free_by_track.append(free)
  allocated.update((t,s) for s in range(sectors(t)) if not(bits&(1<<s)))
 directory=[];dsectors=set();t,s=18,1
 while t:
  assert (t,s) not in dsectors;dsectors.add((t,s));b=block(t,s)
  for n in range(8):
   e=b[n*32:(n+1)*32]
   if not e[2]:continue
   assert e[2]==0x82,('not closed PRG',e[2]);name=e[5:21].rstrip(b'\xa0')
   directory.append({'name':name.decode('ascii'),'name_bytes_hex':e[5:21].hex(),'start':(e[3],e[4]),'blocks':int.from_bytes(e[30:32],'little')})
  t,s=b[:2]
 assert len(directory)==len(sources)==3
 used={(18,0)}|dsectors;result=[]
 for e,(expected_name,path) in zip(directory,sources):
  expected=expected_name.upper().encode('ascii');assert bytes.fromhex(e['name_bytes_hex'])==expected.ljust(16,b'\xa0')
  assert e['name']==expected_name.upper();t,s=e['start'];data=bytearray();chain=[]
  while t:
   assert (t,s) not in used,('sector overlap/cycle',t,s);used.add((t,s));chain.append((t,s));b=block(t,s);t,s=b[:2]
   if not t:assert 2<=s<=255
   data+=b[2:] if t else b[2:s+1]
  assert len(chain)==e['blocks']==math.ceil(len(data)/254)
  assert bytes(data)==path.read_bytes(),e['name']
  result.append({**e,'source_path':str(path.relative_to(ROOT)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),
                 'all_extracted_bytes_match_source':True,'sectors':chain})
 assert allocated==used,{'unaccounted_allocated':sorted(allocated-used),'used_marked_free':sorted(used-allocated)}
 return {'directory':result,'all_raw_directory_names_ASCII_uppercase_PETSCII':True,'BAM_valid_and_complete':True,
         'used_sectors':len(used),'free_sectors_all_tracks':sum(free_by_track),'blocks_free_excluding_directory_track':sum(f for i,f in enumerate(free_by_track,1) if i!=18),
         'no_crosslinked_or_orphan_allocated_sectors':True}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64');args=ap.parse_args()
 output=args.output.resolve();output.parent.mkdir(parents=True,exist_ok=True)
 assert output.is_relative_to(ROOT.resolve())
 assert sha(GAME)==GAME_SHA and sha(READER)==READER_SHA
 assert SCORES.read_bytes()[:2]==b'\x89\x4a' and SCORES.stat().st_size==252
 sources=[('space taxi',GAME),('taxi docs',READER),('taxi-hiscores',SCORES)]
 bindings={str(p):sha(p) for _,p in sources};runs=[]
 with tempfile.TemporaryDirectory(prefix='taxi-d64-',dir=HERE) as tmp:
  tmp=Path(tmp);images=[]
  for n in range(2):
   target=tmp/('repro'+str(n)+'.d64')
   command=[str(TOOL),'-format','space taxi,st','d64',str(target)]
   for name,path in sources:command+=['-write',str(path),name]
   command+=['-list']
   r=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
   (HERE/('candidate-d64-build-'+str(n)+'.log')).write_bytes(r.stdout);assert r.returncode==0,r.stdout.decode(errors='replace')
   image=target.read_bytes();details=inspect(image,sources);images.append(image)
   runs.append({'command':command,'returncode':r.returncode,'sha256':hashlib.sha256(image).hexdigest(),'verification':details})
  assert images[0]==images[1],'Two independent c1541 formats/writes differ'
  if output.exists() and output.read_bytes()!=images[0]:
   backup=HERE/('previous-target-'+sha(output)+'.d64');shutil.copy2(output,backup)
  staging=output.with_suffix('.candidate-building.d64');staging.write_bytes(images[0]);staging.replace(output)
 assert all(sha(p)==h for p,h in bindings.items())
 report={'status':'candidate_packaging_verified_game_qualification_pending','scope':__doc__,'output':str(output.relative_to(ROOT)),
         'bytes':output.stat().st_size,'sha256':sha(output),'source_bindings':bindings,
         'tool':{'path':str(TOOL),'sha256':sha(TOOL)},'reproduced_twice_byte_identical':True,'runs':runs,
         'score_seed':'User-supplied original D64/hiscores-taxi.prg,252bytes with original$4A89header/250payload',
         'foreign_game_assets_or_companion_files':[],'producer_sha256':sha(__file__)}
 output.with_suffix('.candidate-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='runs'}));print(json.dumps(runs[0]['verification']))
if __name__=='__main__':main()
