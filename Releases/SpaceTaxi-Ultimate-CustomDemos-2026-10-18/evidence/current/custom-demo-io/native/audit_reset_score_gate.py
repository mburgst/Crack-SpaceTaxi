"""Seal the five independent final-core reset and score-gate receipts."""
from pathlib import Path
import hashlib,json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
GAME_SHA='780b7a399b485a7c8f372f2e1d5c8fa8ba5f2a9c7e95f0fc10908f972bff9fd8'
DISK_SHA='c25bf0d6d873cee82d212c2ad9eaaf94f75c52e1bef8a99aff831baba55750ca'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
names=('reset-04','reset-readonly-04','reset-offline-04','reset-no-device-04','score-gate-04')
rows=[];pids=[]
for name in names:
    folder=HERE/name;path=folder/'qualification.json';r=json.loads(path.read_bytes())
    assert r['status']=='passed',name
    assert GAME_SHA in r['bindings'].values() and DISK_SHA in r['bindings'].values()
    assert all(sha(path)==pin for path,pin in r['bindings'].items()),name
    assert all(sha(folder/path)==pin for path,pin in r['capture_hashes'].items()),name
    for session in r['sessions']:
        assert session['quit_acknowledged'] and session['returncode']==0
        assert session['process_closed'] and not session['kill_used']
        pids.append(session['owned_pid'])
    if name=='score-gate-04':
        assert r['score_gate_synthetic_caller_only_exception']
        assert r['no_game_code_RAM_register_GETIN_writes'] is False
        assert r['no_game_code_or_arbitrary_game_data_GETIN_writes']
        assert r['score_table_and_score_file_unchanged']
    else:
        assert r['no_game_code_RAM_register_GETIN_writes']
    if name in ('reset-04','reset-readonly-04','reset-offline-04'):
        assert sorted(d['module'] for d in r['demos'])==list('HMST')
    rows.append({'case':name,'receipt_sha256':sha(path),'checks':r['checks'],
                 'elapsed_seconds':r['elapsed_seconds'],'sessions':r['sessions'],
                 'native_demo_screens':[d['module'] for d in r['demos']],
                 'screenshots':r['capture_hashes'],
                 'score_gate_synthetic_caller_exception':name=='score-gate-04'})
assert len(pids)==len(set(pids))==8
report={'status':'passed','scope':__doc__,'packed_game_sha256':GAME_SHA,'clean_D64_sha256':DISK_SHA,
        'cases':rows,'owned_processes_closed_normally':pids,'forced_kills':0,
        'all_monitors_hidden':True,'full_playthrough_claim':False,
        'score_gate_scope':'Actual original recording and custom SAVE first. Then declared synthetic CPU/stack calls exercise only score routines; no game code, arbitrary gameplay data, score-table data or GETIN injections.',
        'diagnostics_excluded':['reset-01: earlier game raster-register hazard; failed receipt retained.',
                                'reset-03: unsupported WarpMode host resource before game startup; failed receipt retained.'],
        'limits':['Focused native PAL VICE components, not a new full game playthrough.',
                  'Speed10000 accelerates host execution only; no display cadence or physical hardware claim.'],
        'producer_sha256':sha(__file__)}
(HERE/'RESET_AND_SCORE_GATE_QUALIFICATION.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
text='''OPTIONAL CUSTOM DEMOS - RESET AND SCORE GATE QUALIFICATION
18 October 2026

PASS: five focused native PAL VICE cases bind the final corrected game and D64.

RESET: physical setup selection deleted exactly the four optional demo files,
preserved game/docs/scores, and returned safely to the original title. A fresh
process ran all four embedded H/S/T/M fallbacks with exact original bytes.

READONLY RESET: failed deletion returned safely and preserved every file.
A fresh process reloaded all four retained custom demos exactly and ran them.

OFFLINE RESET: the drive was disabled after the actual cold load. Four failed
scratch attempts returned safely, preserving every file. A fresh enabled drive
then loaded and ran all four retained custom demos exactly.

NO-DEVICE RESET: RAM-autostarted standalone game, no D64/device. Physical setup
reset returned safely with I/O disabled and no gameplay data injection.

SCORE GATE: after a real original recording and custom-demo SAVE, declared
synthetic CPU/stack callers exercised the unchanged score routines. Clean SAVE
was allowed; a persistent used-cheat latch blocked repeated SAVE even while
all effect flags were OFF; a new clean game allowed SAVE; force reset allowed
SAVE and cleared its force flag. All250 score bytes and the score file stayed
unchanged. This score component is explicitly not an input-only playthrough.

All8 owned VICE processes kept their monitors hidden and closed with QUIT
acknowledged, return0 and no forced kill. The JSON binds receipts, captures,
game/D64, producers and tool hashes. Speed10000 is host acceleration, not a
display-cadence or physical-hardware claim. Older failed reset01/game and
reset03/host-resource diagnostics are retained separately and never counted
as passing qualification of this corrected release.
'''
text+='\nPacked game SHA256: '+GAME_SHA+'\nClean D64 SHA256: '+DISK_SHA+'\n'
(HERE/'RESET_AND_SCORE_GATE_QUALIFICATION.txt').write_bytes(text.encode())
print(json.dumps({'status':'passed','cases':len(rows),'normally_closed_processes':len(pids),
                  'json_sha256':sha(HERE/'RESET_AND_SCORE_GATE_QUALIFICATION.json'),
                  'txt_sha256':sha(HERE/'RESET_AND_SCORE_GATE_QUALIFICATION.txt')},indent=2))
