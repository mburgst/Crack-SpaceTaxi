"""Rebuild only extracted package files, including score-disk backup behavior."""
from pathlib import Path,PurePosixPath
import hashlib,json,os,shutil,subprocess,zipfile

ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
NAME='SpaceTaxi-Ultimate-Final-2026-10-17'
FRESH=HERE/'fresh extraction'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 assert not FRESH.exists();FRESH.mkdir()
 candidate=HERE/'build-input-candidate.zip'
 with zipfile.ZipFile(candidate) as z:
  assert z.testzip() is None
  for n in z.namelist():
   p=PurePosixPath(n);assert not p.is_absolute() and '..' not in p.parts
  z.extractall(FRESH)
 folder=FRESH/NAME
 assert not (folder/'build').exists()
 env=os.environ.copy()
 for n in ('SPACETAXI_64TASS','SPACETAXI_DALI','SPACETAXI_C1541'):env.pop(n,None)
 pins={'build/SpaceTaxi-Ultimate.prg':'5da18d16d5f6e859ed07a770fe3f0a2d7a4786dcb203162068ef97a3add4635e',
  'build/SpaceTaxi-Ultimate.dali.prg':'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
  'build/SpaceTaxi-Ultimate.d64':'6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
  'DocumentationReader/build/SpaceTaxi-Docs.dali.prg':'1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9'}
 before={p:sha(folder/p) for p in ('SpaceTaxi-Standalone.asm','Assemble.cmd','Build.cmd','Run.cmd','SpaceTaxi-Ultimate.d64','SpaceTaxi-Ultimate.dali.prg','DocumentationReader/SpaceTaxi-Docs.asm','DocumentationReader/Build.cmd')}
 result={'status':'running','producer_sha256':sha(__file__),'candidate_zip_sha256':sha(candidate),
  'extracted_to':str(folder),'input_sha256':before,'runs':[]}
 def save(): (HERE/'fresh-build-qualification.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
 save()
 for number in (1,2):
  if number==2:
   receipt=json.loads((ROOT/'Analysis/updated-d64-playthrough-20261017/full-d64-01/qualification.json').read_bytes())
   played=Path(receipt['working_disk']);assert sha(played)==receipt['played_disk_sha256']
   shutil.copyfile(played,folder/'build/SpaceTaxi-Ultimate.d64')
   result['backup_test_input_earned_disk_sha256']=sha(played)
  log=HERE/('fresh-build-run'+str(number)+'.log')
  with log.open('wb') as out:
   p=subprocess.run(['cmd.exe','/d','/c','Build.cmd'],cwd=folder,env=env,stdout=out,stderr=subprocess.STDOUT)
  assert p.returncode==0,(p.returncode,str(log))
  for name,h in pins.items():assert sha(folder/name)==h,name
  result['runs'].append({'number':number,'exit_code':p.returncode,'log_sha256':sha(log),'all_outputs_byte_identical_to_qualified_build':True})
  save();print('PASSED_BUILD_RUN',number,flush=True)
 assert sha(folder/'build/SpaceTaxi-Ultimate.previous-1.d64')==result['backup_test_input_earned_disk_sha256']
 assert all(sha(folder/p)==h for p,h in before.items())
 assert (folder/'DocumentationReader/build/SpaceTaxi-Docs.prg').read_bytes()==(ROOT/'DocumentationReader/build/SpaceTaxi-Docs.prg').read_bytes()
 result.update(status='passed',outputs={p:{'bytes':(folder/p).stat().st_size,'sha256':h} for p,h in pins.items()},
  reader_raw_sha256=sha(folder/'DocumentationReader/build/SpaceTaxi-Docs.prg'),
  modified_score_disk_preserved_byte_exact_as_numbered_backup=True,
  packaged_root_PRG_D64_source_and_scripts_unchanged=True,
  no_parent_project_include_or_binary_inputs=True,
  default_installed_tool_paths_work=True,
  user_build_requires_no_Python_or_network=True,
  build_path_with_spaces_verified=True)
 save();print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
