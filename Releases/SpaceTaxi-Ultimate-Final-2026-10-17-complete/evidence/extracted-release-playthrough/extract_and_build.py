"""Extract the final release ZIP into a new clean folder and rebuild in place."""
from pathlib import Path,PurePosixPath
import hashlib,json,os,subprocess,zipfile

ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
ZIP=ROOT/'SpaceTaxi-Ultimate-Final-2026-10-17.zip'
ZIP_SHA='6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917'
NAME='SpaceTaxi-Ultimate-Final-2026-10-17';DEST=HERE/'clean extraction'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 assert sha(ZIP)==ZIP_SHA
 assert not DEST.exists(),'A new clean extraction is required; preserve prior work.'
 DEST.mkdir(parents=True)
 with zipfile.ZipFile(ZIP) as z:
  assert z.testzip() is None
  names=z.namelist();assert len(names)==223 and len(set(names))==223
  for n in names:
   p=PurePosixPath(n);assert not p.is_absolute() and '..' not in p.parts and p.parts[0]==NAME
  manifest=json.loads(z.read(NAME+'/RELEASE_MANIFEST.json'))
  for n,r in manifest['files'].items():
   data=z.read(NAME+'/'+n);assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
  z.extractall(DEST)
 folder=DEST/NAME;assert not (folder/'build').exists()
 extracted={p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*') if p.is_file()}
 assert len(extracted)==223
 assert all(sha(folder/n)==r['sha256'] for n,r in manifest['files'].items())
 report={'status':'building','producer_sha256':sha(__file__),'release_zip':str(ZIP),'release_zip_sha256':ZIP_SHA,
  'extraction_folder':str(folder),'extracted_files':extracted,'clean_new_folder':True,
  'no_preexisting_game_build_directory':True,'manifest_payloads_verified':len(manifest['files']),
  'build_command':['cmd.exe','/d','/c','Build.cmd'],'uses_only_packaged_sources_and_installed_tools':True}
 receipt=HERE/'extraction-and-build.json'
 def save():receipt.write_bytes((json.dumps(report,indent=2)+'\n').encode())
 save();env=os.environ.copy()
 for name in ('SPACETAXI_64TASS','SPACETAXI_DALI','SPACETAXI_C1541'):env.pop(name,None)
 log=HERE/'fresh-extracted-build.log'
 with log.open('wb') as out:result=subprocess.run(report['build_command'],cwd=folder,env=env,stdout=out,stderr=subprocess.STDOUT)
 assert result.returncode==0,(result.returncode,str(log))
 pins={'build/SpaceTaxi-Ultimate.prg':'5da18d16d5f6e859ed07a770fe3f0a2d7a4786dcb203162068ef97a3add4635e',
  'build/SpaceTaxi-Ultimate.dali.prg':'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
  'build/SpaceTaxi-Ultimate.d64':'6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
  'DocumentationReader/build/SpaceTaxi-Docs.dali.prg':'1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9'}
 for n,h in pins.items():assert sha(folder/n)==h,n
 assert all(sha(folder/n)==h for n,h in extracted.items())
 assert sha(ZIP)==ZIP_SHA
 report.update(status='passed',exit_code=result.returncode,build_log_sha256=sha(log),
  extracted_original_files_unchanged_after_build=True,
  outputs={n:{'bytes':(folder/n).stat().st_size,'sha256':h} for n,h in pins.items()},
  fresh_main_labels=str(folder/'build/SpaceTaxi.labels'),
  packaged_menu_labels=str(folder/'evidence/current/build/menu.labels'))
 save();print(json.dumps({'status':'passed','folder':str(folder),'outputs':report['outputs']},indent=2),flush=True)

if __name__=='__main__':main()
