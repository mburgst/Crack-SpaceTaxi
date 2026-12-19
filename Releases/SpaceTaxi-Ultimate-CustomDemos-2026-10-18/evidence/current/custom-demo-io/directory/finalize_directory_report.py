from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=HERE/'native-04/qualification.json';q=json.loads(p.read_text());assert q['status']=='passed' and q['no_D64_attached'] and not q['physical_sd2iec_qualification']
assert all(z['process_closed'] and z['quit_acknowledged'] and z['returncode']==0 and not z['kill_used'] for z in q['sessions'])
assert sorted(x['module'] for x in q['demos'])==list('HMST')
assert all(c['Drive8Type']==0 and c['Drive8TrueEmulation']==0 and c['TrapDevice8']==1 and c['FileSystemDevice8']==1 and c['FSDevice8SaveP00']==0 and c['FSDeviceOverwrite']==0 and c['Speed']==10000 for c in q['configuration'])
assert q['saved_demo']['hex']=='0209890e'
assert q['bindings'][str(ROOT/'UltimateCustomDemos/build/SpaceTaxi-Ultimate.dali.prg')]=='780b7a399b485a7c8f372f2e1d5c8fa8ba5f2a9c7e95f0fc10908f972bff9fd8'
report=dict(status='passed',scope=q['scope'],accepted_receipt=dict(path='native-04/qualification.json',sha256=sha(p)),final_prg_sha256=q['bindings'][str(ROOT/'UltimateCustomDemos/build/SpaceTaxi-Ultimate.dali.prg')],ordinary_basic_loads=q['basic_packed_loads'],saved_demo=q['saved_demo'],verified_attract_modules=[x['module'] for x in q['demos']],configuration=q['configuration'],sessions=q['sessions'],owned_emulators_closed=True,physical_sd2iec_hardware_claim=False,diagnostics=[])
for folder in ['native-01','native-03']:
 d=HERE/folder/'qualification.json';r=json.loads(d.read_text());assert r['status']=='failed' and all(s['process_closed'] and s['quit_acknowledged'] and s['returncode']==0 and not s['kill_used'] for s in r['sessions'])
 report['diagnostics'].append(dict(path=str(d.relative_to(HERE)),sha256=sha(d),status='failed',accepted=False,error=r['error'],sessions=r['sessions']))
(HERE/'DIRECTORY_DEMO_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
(HERE/'DIRECTORY_DEMO_QUALIFICATION.txt').write_text("""OPTIONAL CUSTOM DEMOS - NO-D64 LOOSE-DIRECTORY QUALIFICATION
18 October 2026

PASSED for final03 packedPRG
SHA256780b7a399b485a7c8f372f2e1d5c8fa8ba5f2a9c7e95f0fc10908f972bff9fd8.
Accepted receipt: native-04/qualification.json. Both cold sessions used
ordinary BASIC LOAD\"SPACE TAXI\",8,1 and RUN from a private host folder.
Each loaded every packed payload byte exactly; no D64 was attached.

Actual original secret-menu option1 and H selection entered recording.
Physical joystick UP+LEFT caused the original crash/record-finish path,
which returned to title and ran ten original title iterations. A new raw
host file taxi-demo-h was created:0209890e,4bytes including0902PRG header.
The recorded pair89,0e preserves the original meaningful joystick bits.
The game file remained unchanged; no score file or other demo slot appeared.

A fresh VICE process repeated the real filename LOAD/RUN. It loaded customH
exactly and ran native original playback; M,S,T used their embedded originals
with the optional files missing. All four screen payload checks and twenty
original game-loop iterations for each observation passed. No source, host
file payload or protected asset changed after those playback checks.

VICE settings: device8 filesystem provider, no emulated drive/image,
Drive8Type0,Drive8TrueEmulation0,TrapDevice8=1,FileSystemDevice8=1,
FSDevice8SaveP00=0,FSDeviceOverwrite=0. Supported Speed10000 was SET/GET
verified; C64 PALcycles remain emulated. No human realtime cadence claim.
This is standard filename-I/O compatibility, not physical sd2iec evidence.

The monitor and owned windows stayed hidden. PIDs18220 and32576 both
acknowledged QUIT and exited0 without a kill. Both owned emulators closed.
Native screenshots include the selector, recording, title return and all
four attract screens; the final customH screen was visually inspected.

Preserved diagnostics are not accepted qualification:
native-01 used the pre-raster-fix build, created the custom file but timed out
at404b during the fresh playback sequence. Both processes closed normally.
native-03 rejected the obsolete WarpMode resource before any BASIC load or
recording; that process also closed normally. The supported Speed wrapper
and final03 game replace those attempts for acceptance.
""",encoding='ascii')
print(json.dumps(dict(status='passed',sha256=sha(HERE/'DIRECTORY_DEMO_QUALIFICATION.json')),indent=2))
