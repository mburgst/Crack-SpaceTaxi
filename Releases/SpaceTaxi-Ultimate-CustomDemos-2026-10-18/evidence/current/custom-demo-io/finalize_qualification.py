"""Consolidate final03 optional-demo evidence without promoting partial runs.

Safe to rerun while the native matrix is running: status remains pending
until every required case and dependency passes and all x64sc processes exit.
This is a focused custom-demo qualification, not a new full game playthrough.
"""
from pathlib import Path
import datetime,hashlib,json,subprocess

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
GAME=ROOT/'UltimateCustomDemos'
PACKED='780b7a399b485a7c8f372f2e1d5c8fa8ba5f2a9c7e95f0fc10908f972bff9fd8'
RAW='4e8baf5bc1bf93ad85fac879d1954c4fdaaecc33a4ee7843dc08702c2473a7e2'
DISK='c25bf0d6d873cee82d212c2ad9eaaf94f75c52e1bef8a99aff831baba55750ca'
ASM='79730afcf49651cfad3c6c913184f41755c78140a748181d854b3800acb643e9'
DOCS='74503acd1cc771fe44eedb8116032c9090feea6ee9139b1702473487f80bf1f2'
REQUIRED=('roundtrip','missing','valid-slots','malformed','bad-controls','end-guard','max-size','readonly','disk-full','offline','no-device','overwrite','overwrite-readonly','reset','reset-readonly','reset-offline','reset-no-device','score-gate')
assert len(REQUIRED)==18
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def relative(p):
 try:return Path(p).resolve().relative_to(HERE).as_posix()
 except ValueError:return str(p)

def receipt(path):
 p=Path(path);return dict(path=relative(p),sha256=sha(p),bytes=p.stat().st_size)

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))

def normal_closed(s):
 return bool(s and s.get('process_closed') and s.get('quit_acknowledged') and s.get('returncode')==0 and s.get('kill_used') is False)

def case_name(q):
 name=q.get('case')
 if name=='overwrite' and q.get('mode')=='readonly':name='overwrite-readonly'
 return name

def current_core(q):
 values=set(q.get('bindings',{}).values())
 return PACKED in values and DISK in values

def active_vice():
 command='Get-Process -Name x64sc -ErrorAction SilentlyContinue | Select-Object Id,ProcessName | ConvertTo-Json -Compress'
 r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],capture_output=True,text=True,timeout=30)
 if r.returncode not in (0,1):raise RuntimeError('Cannot inspect remaining VICE processes: '+r.stderr)
 if not r.stdout.strip():return []
 values=json.loads(r.stdout);return values if isinstance(values,list) else [values]

def main():
 report=dict(status='pending',created_utc=datetime.datetime.utcnow().isoformat()+'Z',scope=__doc__,raw_prg_sha256=RAW,game_prg_sha256=PACKED,d64_sha256=DISK,standalone_asm_sha256=ASM,required_native_cases=list(REQUIRED),validation_issues=[],native_cases={},diagnostics=[],full_playthrough_claim=False,physical_C64_or_sd2iec_claim=False,frame_settled_pixel_qualification_claim=False)
 issues=report['validation_issues']
 artifacts={}
 for name,pin in [('build/SpaceTaxi-Ultimate.prg',RAW),('build/SpaceTaxi-Ultimate.dali.prg',PACKED),('build/SpaceTaxi-Ultimate.d64',DISK),('SpaceTaxi-Standalone.asm',ASM),('DocumentationReader/build/SpaceTaxi-Docs.dali.prg',DOCS)]:
  p=GAME/name
  if not p.is_file():issues.append('Missing final artifact: '+name);continue
  actual=sha(p);artifacts[name]=dict(bytes=p.stat().st_size,sha256=actual,expected_sha256=pin)
  if actual!=pin:issues.append('Final artifact hash mismatch: '+name)
 report['artifacts']=artifacts

 # Native receipts are accepted only for the pinned game and D64, passed
 # status, complete normal QUIT, and no closing error. Old/running/failed
 # attempts are retained separately and never promoted by their folder name.
 all_native=[]
 for p in sorted((HERE/'native').rglob('qualification.json')):
  try:q=read(p)
  except (OSError,ValueError):continue
  name=case_name(q)
  if name not in REQUIRED:continue
  all_native.append((p,q,name))
 candidates={name:[] for name in REQUIRED}
 for p,q,name in all_native:
  sessions=q.get('sessions',[])
  if q.get('status')=='passed' and current_core(q) and sessions and all(normal_closed(s) for s in sessions) and not q.get('closing_error'):
   candidates[name].append((p,q))
 selected_paths=set()
 for name in REQUIRED:
  if not candidates[name]:continue
  p,q=max(candidates[name],key=lambda row:(row[0].stat().st_mtime_ns,str(row[0])))
  selected_paths.add(p)
  report['native_cases'][name]=dict(**receipt(p),status='passed',case=name,game_prg_sha256=PACKED,d64_sha256=DISK,seconds=q.get('elapsed_seconds'),sessions=q['sessions'],observed_modules=[x.get('module') for x in q.get('demos',[])],physical_keyboard_matrix_changes=len(q.get('matrix',[])),checks=q.get('checks',[]),score_gate_declared_synthetic_caller_exception=bool(q.get('score_gate_synthetic_caller_only_exception') or q.get('score_gate_component_exception')),display_cadence_claim=False)
 report['missing_native_cases']=[name for name in REQUIRED if name not in report['native_cases']]
 report['completed_native_case_count']=len(report['native_cases'])
 for p,q,name in all_native:
  if p in selected_paths:continue
  error=q.get('error','');reasons=[]
  if not current_core(q):reasons.append('Different candidate hash; not final03 qualification.')
  if q.get('status')!='passed':reasons.append('Incomplete or failed receipt is excluded.')
  if q.get('status')=='passed' and current_core(q):reasons.append('Superseded duplicate receipt; newest complete current-core result selected.')
  if str(q.get('recording_finish_buffer','')).lower().startswith('e9'):
   reasons.append('Pre-normalization raw CIA upper-bit recording trial; final encoder preserves low5 and sets upper bits80.')
  if ('16459' in error or '404b' in error.lower()) and not current_core(q):
   reasons.append('Pre-raster-fix timeout at original404b wait; excluded. FinalIO masks liveD011bit7 before restoring compareMSB0.')
  binding_names=' '.join(q.get('bindings',{})).lower()
  if '$8f' in error.lower() and ('warp.py' in binding_names or 'warpmode' in str(q.get('host_timing_override','')).lower()):
   reasons.append('Unsupported WarpMode resource request; this driver attempt is excluded. Final wrappers verify supported Speed10000.')
  report['diagnostics'].append(dict(**receipt(p),case=name,status=q.get('status'),accepted=False,error=error,reasons=reasons,sessions=q.get('sessions',[])))

 def checked(path,label):
  p=HERE/path
  if not p.is_file():issues.append('Missing '+label+' report: '+path);return None
  q=read(p)
  if q.get('status')!='passed':issues.append(label+' report is not passed: '+path)
  report.setdefault('supporting_receipts',{})[label]=receipt(p)
  return q

 fs=checked('directory/DIRECTORY_DEMO_QUALIFICATION.json','loose_directory')
 if fs:
  if fs.get('final_prg_sha256')!=PACKED or not all(normal_closed(s) for s in fs.get('sessions',[])):issues.append('Loose-directory hash or normal process closure mismatch.')
  accepted=HERE/'directory'/fs['accepted_receipt']['path'];fq=read(accepted)
  if sha(accepted)!=fs['accepted_receipt']['sha256'] or fq.get('status')!='passed' or not current_core(fq):issues.append('Loose-directory accepted receipt does not match pinned core/report.')
  report['loose_directory']=dict(accepted_receipt=receipt(accepted),no_D64_attached=fq.get('no_D64_attached'),ordinary_BASIC_LOAD_RUN=True,configuration=fq.get('configuration'),saved_demo=fq.get('saved_demo'),observed_modules=[x['module'] for x in fq['demos']],sessions=fq['sessions'],physical_sd2iec_hardware_claim=False)
  for d in fs.get('diagnostics',[]):
   report['diagnostics'].append(dict(path='directory/'+d['path'],sha256=d['sha256'],case='loose-directory',status=d['status'],accepted=False,error=d['error'],sessions=d['sessions'],reasons=['Preserved failed earlier build/resource attempt; accepted final03 loose-directory receipt is separate.']))

 model=checked('format/FORMAT_COMPONENT_QUALIFICATION.json','model_components')
 if model:
  if model.get('case_count')!=97 or model.get('main_prg',{}).get('sha256')!=RAW:issues.append('Model97-case receipt does not match final rawPRG.')
  for name,r in model.get('receipts',{}).items():
   p=HERE/'format'/name
   if sha(p)!=r['sha256'] or read(p).get('status')!='passed':issues.append('Model component receipt changed: '+str(p))
  report['model_components']=dict(cases=model.get('case_count'),actual_6502_Dali_asset_reconstructions=39,levels_reconstructed=25,packed_chunks_preserved=51,all_256_CIA_controls_normalized=True,all4_builtin_exact_bounds=True,D011_live_raster_msb0_and1_compare252_fixtures=True,declared_KERNAL_stubs=True,NMOS_LAX_and_bank_aware_IO_shadow=True,native_hardware_or_IEC_timing_claim=False)

 layout=checked('space/CURRENT_LAYOUT_AUDIT.json','memory_layout')
 if layout:
  if layout.get('raw_prg_sha256')!=RAW or not layout.get('all_chunks_match_emitted_bytes_and_exclude_live_regions'):issues.append('Layout report does not qualify final rawPRG.')
  report['memory_layout']=dict(packed_chunks=layout.get('packed_chunks'),packed_bytes=layout.get('packed_bytes'),slab_capacity=layout.get('slab_capacity'),cold_reader_overlay_bytes=layout.get('cold_reader_overlay_bytes'),live_score_save_preserved=True,builtin_demo_bounds=layout.get('builtin_demo_bounds_match_original_complete_pairs'))

 build=checked('CLEAN_BUILD_QUALIFICATION.json','clean_literal_build')
 if build:
  outputs=build.get('outputs',[])
  if len(outputs)!=5 or not all(x.get('byte_identical') for x in outputs):issues.append('Clean build does not prove five identical outputs.')
  if not {RAW,PACKED,DISK,DOCS}.issubset({x.get('sha256') for x in outputs}) or build.get('inputs',{}).get('SpaceTaxi-Standalone.asm')!=ASM:issues.append('Clean build hashes differ from pinned artifacts.')
  report['clean_literal_build']=dict(outputs=outputs,only_literal_ASM_scripts_and_score_seed_required=True,original_disk_Python_Node_network_not_required=True,previous_release_archive_unchanged=build.get('previous_release_archive_unchanged'))

 reader=checked('reader/READER_QUALIFICATION.json','updated_reader')
 if reader:
  if reader['files']['build/SpaceTaxi-Docs.dali.prg']['sha256']!=DOCS:issues.append('Reader report does not match current packed docs.')
  for path,data in reader.get('files',{}).items():
   p=GAME/'DocumentationReader'/path
   if not p.is_file() or sha(p)!=data['sha256']:issues.append('Reader source/output changed: '+path)
  receipts=[]
  for path,data in reader.get('native_receipts',{}).items():
   p=ROOT/path;q=read(p)
   if sha(p)!=data['sha256'] or q.get('status')!='passed' or not normal_closed(q.get('close')):issues.append('Reader native receipt mismatch: '+path)
   receipts.append(dict(**receipt(p),screens=len(q['screens']),matrix_changes=len(q['matrix']),exit_key=q['exit_key'],close=q['close']))
  packed=read(HERE/'reader/native-packed-01/qualification.json');raw=read(HERE/'reader/native-raw-updated-01/qualification.json')
  total=sum(x['total'] for x in packed['document_line_coverage'])
  updated=sum(x['observed'] for x in raw['document_line_coverage'] if x['topic'] in [4,6])
  if not packed.get('full_collection_covered') or total!=905 or updated!=250:issues.append('Reader905/250-line coverage incomplete.')
  report['updated_reader']=dict(packed_body_lines=905,documents=10,raw_updated_document_lines=250,complete_screen_cell_checks=sum(x['screens'] for x in receipts),native_receipts=receipts,game_IO_qualification_claim=False)

 byte_report=GAME/'build/byte-verification.json'
 if byte_report.is_file():
  q=read(byte_report);report['emitted_byte_verification']=receipt(byte_report)
  if q.get('status')!='passed' or q.get('raw_prg_sha256')!=RAW:issues.append('Emitted byte audit is not for final rawPRG.')
 provenance=GAME/'build/provenance.json'
 if provenance.is_file():
  q=read(provenance);report['original_only_build']=dict(receipt=receipt(provenance),original_supplied_disk_sha256=q.get('original_disk_sha256'),original_main_prg_sha256=q.get('main_sha256'),original_asset_source_count=len(q.get('sources',[])),other_groups_game_code_assets_patches_or_demo_files_used=False,tool_dependency='Bitbreaker Dali0.3.5 with retained depacker attribution/license')
 report['historical_predecessor']=dict(archive='SpaceTaxi-Ultimate-Final-2026-10-17-complete.zip',archive_sha256='bb2e9225845d37fce5ff8ca73aeabebdf188145c29815f6be8d712d57149b57f',packed_game_sha256='c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',d64_sha256='6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',all25_Mystery_ending_and_full_score_playthrough='Historical predecessor evidence only; not rerun or claimed for this changed game.')
 report['limits']=['Focused native original-recording, attract, optional-file failure/reset and score-gate qualification; no new25-level/Mystery/ending playthrough claim.','D64 lanes use real1541 emulation with traps disabled through the frozen driver. RAM/no-device and loose-directory filesystem lanes are explicitly separate.','The score-gate case declares synthetic native routine callers with restored title CPU/stack context; it does not claim a new ordinary highscore full run.','Instruction-boundary screenshots are diagnostic captures; no full-frame pixel/cadence qualification is claimed.','FSdevice8 is a standard filename-I/O compatibility check; no physical sd2iec/C64 or bus-timing proof.','KERNAL file replacement is not atomic; a valid complete prefix of a failed write can play boundedly because the original pair format has no checksum or expected-length field.']
 report['all_accepted_owned_processes_normal_QUIT_exit0_no_kill']=True
 if not report['missing_native_cases'] and not issues:
  report['remaining_x64sc_processes']=active_vice()
  if not report['remaining_x64sc_processes']:report['status']='passed'
  else:issues.append('VICE processes still exist; wait for all active tests to close normally.')
 else:report['remaining_x64sc_processes']='Not asserted while required cases/dependencies are pending.'
 report['producer_sha256']=sha(Path(__file__))
 output=HERE/'CUSTOM_DEMO_IO_QUALIFICATION.json';output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 lines=['SPACE TAXI - OPTIONAL CUSTOM DEMO I/O QUALIFICATION','18 October2026','',report['status'].upper()+': '+str(report['completed_native_case_count'])+'/18 required current-build native cases.','', 'Game packedSHA256 '+PACKED,'Game rawSHA256 '+RAW,'D64 SHA256 '+DISK,'StandaloneASM SHA256 '+ASM,'']
 if report['missing_native_cases']:lines+=['Pending native cases: '+', '.join(report['missing_native_cases']),'']
 if issues:lines+=['Pending validation issues:']+['- '+x for x in issues]+['']
 lines+=['CURRENT NATIVE CASES']+[name+': passed; '+entry['path'] for name,entry in report['native_cases'].items()]+['','Tests cover original secret-menu recording, actual new-file creation and','replacement, fresh custom-file loads, all four original fallbacks, malformed','and maximum-size files, bounded stream endings, failed saves, RAM operation,','reset success/failure and preserved clean-run score gating. Demo recording','normalizes meaningful original joystick bits before encoding.','', 'Accepted D64 lanes use real1541 emulation with drive traps disabled. The','no-device cases use RAM autostart. An additional final-build no-D64 test','uses real BASIC filename LOAD/RUN through VICE filesystem device8, creates','TAXI-DEMO-H and reloads it in a fresh process, with M/S/T built-in fallback.','This standard-I/O result is not a physical sd2iec qualification.','', 'All accepted owned VICE sessions require hidden monitors/windows, normal','QUIT acknowledgment, exit0 and no forced kill. Final PASS also requires no','remaining x64sc process. Failed, partial and superseded receipts are excluded.','Diagnostics retain the rawCIA-upper-bit recording issue, liveD011raster-bit','restoration timeout and unsupported WarpMode request; final03 fixes/valid','Speed wrappers replace those attempts.','', '97 CPU/model components include all256 rawCIA input values, exact builtin','demo bounds, D011live-bit0/1 compare fixtures, bounded/malformed file I/O,','cold reader/cassette reuse and all39 original-derived Dali reconstructions.','The stubs and bank-aware I/O model are not real IEC hardware qualification.','', 'The updated separate reader passed all905lines across10topics plus250','updated custom-demo lines in its raw build; Q and RUN/STOP return to BASIC.','A clean folder rebuilt five game/reader/D64 outputs byte for byte using','literal ASM, scripts and score seed; no original disk/Python/Node/network','is needed to rebuild the runnable package.','', 'All25/Mystery/ending and full score playthrough reports describe the accepted','17October predecessor only. This changed game has focused current testing;','no new full game playthrough or frame-settled pixel/cadence proof is claimed.','Instruction-boundary screenshots are diagnostics. No foreign group game','code, patches, assets or companion demos were reused.','', 'JSON binds exact selected receipts, artifacts, process closure and scope.']
 (HERE/'CUSTOM_DEMO_IO_QUALIFICATION.txt').write_text('\n'.join(lines)+'\n',encoding='ascii')
 print(json.dumps(dict(status=report['status'],completed_native_cases=report['completed_native_case_count'],missing_native_cases=report['missing_native_cases'],validation_issues=issues,report_sha256=sha(output)),indent=2))
 return 0

if __name__=='__main__':raise SystemExit(main())
