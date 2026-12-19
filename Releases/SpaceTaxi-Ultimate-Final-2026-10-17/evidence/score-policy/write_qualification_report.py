"""Seal a readable current-build score-policy report from completed receipts."""
from pathlib import Path
import hashlib,json,subprocess

ROOT=Path(r'C:/C64/Source/Space_Taxi');HERE=Path(__file__).resolve().parent
GAME=ROOT/'UltimateStartupMenu'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())

def main():
 native=HERE/'independent-native-policy-audit.json'
 assert sha(native)=='b6063a05a4c66f17fa6810c13c3826fa404413208ae1e25777aee882393dd5dc'
 assert load(native)['status']=='passed_independent_read_only_native_policy_audit'
 emitted=HERE/'emitted-score-policy-audit.json'
 assert load(emitted)['status'].startswith('passed')
 paths=['continuous-and-oneshot-01/qualification.json']
 paths += ['controls/'+p+'/qualification.json' for p in (
  'trained-clean-01','multiplayer-tainted-01','denied-keys-clean-01',
  'original-secret-01','original-manual-01','original-unlock-guard-01')]
 paths += ['reset/'+p+'/qualification.json' for p in ('cold-menu-01','tainted-menu-01','tainted-original-01')]
 receipts={p:load(HERE/p) for p in paths}
 assert len(receipts)==10 and all(d['status']=='passed' for d in receipts.values())
 pins={'build/SpaceTaxi-Ultimate.dali.prg':'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
  'build/SpaceTaxi-Ultimate.d64':'6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
  'SpaceTaxi-Standalone.asm':'8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222'}
 for p,h in pins.items():assert sha(GAME/p)==h
 archive=ROOT/'SpaceTaxi-UltimateStartupMenu-full-playthrough-qualified-source-release.zip'
 assert sha(archive)=='64dc76ff35290e8dadf45af67187a6021201611d0beb423d9b10053f2f7d54bc'
 n=receipts[paths[0]]
 assert len(n['cases'])==17 and n['real_KERNAL_SAVE_calls']==0
 assert n['final_counts']=={'ScoreRunBegin':17,'ScoreEntryGate':17,'ScoreSave':0,'ScoreResetBegin':0,'ScoreMarkUsed':18}
 assert n['fresh_process_reload_original_earned_scores_unchanged']
 sessions=[s for d in receipts.values() for s in d['sessions']]
 assert len(sessions)==20 and len({s['owned_pid'] for s in sessions})==20
 for p in ('reset/tainted-menu-ui-followup-01/qualification.json','reset/tainted-menu-ui-followup-02/qualification.json'):
  d=load(HERE/p);assert d['status']=='failed';sessions+=d['sessions']
 assert len(sessions)==22
 for s in sessions:assert s['process_closed'] and s['quit_acknowledged'] and s['quit_attempted'] and s['returncode']==0 and not s['kill_used']
 check=subprocess.run(['powershell','-NoProfile','-Command','@(Get-Process x64sc -ErrorAction SilentlyContinue).Count'],capture_output=True,text=True,check=True)
 assert check.stdout.strip()=='0'
 text='''SPACE TAXI - UPDATED D64 SCORE POLICY AND RESET QUALIFICATION
17 October 2026

PASSED. A gameplay cheat permanently disqualifies the current game/all cabbies,
even after its effect is switched OFF. Only actual new-game setup clears the
eligibility latch. An explicit score reset saves the cleared table while
preserving the cheated-game latch; it cannot save the cheated cash.

CURRENT BUILD
Packed PRG SHA256: c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55
D64 SHA256: 6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237
Standalone ASM SHA256: 8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222
Game code, original assets, release disk and qualified source ZIP are unchanged.
No runtime defect or code fix was required.

NATIVE CHEAT TESTS
* Each of the 14 continuous trainers was individually selected YES, then
  switched OFF with its actual physical hotkey. All 14 effects were OFF before
  each genuine original last-life crash/game-over. Every qualifying score was
  rejected before comparison, insertion or name entry; the latch stayed set.
* Commodore fuel refill, its F7 alias and physical LEFT ARROW level skip each
  made an otherwise clean game ineligible. Seventeen individual games produced
  seventeen score-entry gate calls and ZERO KERNAL SAVE calls. The original
  earned 250-byte score table and the entire test disk stayed unchanged; a
  fresh true1541 boot reloaded those same bytes.
* In a two-cabbie game, cabbie1 used a cheat and switched it OFF. Both cabbies
  were rejected; original player handover did not clear the shared latch.
* A later all-NO new game in the same VICE process could enter a score, SAVE
  and reload it. All 17 menu-disabled hotkeys were also ignored without
  marking a clean run; that clean control could SAVE normally.
* The original secret sprite-kill cheat and original manual random selector
  also blocked scores. The original sprite-kill option is title-only; turning
  it OFF before a NEW game correctly allowed a clean game to qualify.
* A separate exact clean 6ff disk boot used 24 physical LEFT ARROW skips to
  reach Mystery. Original $516F updated unlock byte244 in RAM and invoked
  ScoreSave with taint=1/force_reset=0. ScoreSave made ZERO KERNAL SAVE calls.
  The disk remained byte-identical to 6ff and fresh reload retained byte244=0.
  This directly tests the SAVE guard as well as the score-entry gate.

NATIVE RESET TESTS
* RESET SCORES in the automatic startup menu.
* RESET SCORES in the later menu after cheat ON -> OFF -> abort.
* Original instructions F8 reset after the same cheated-game sequence.
All three cleared all ten 24-byte records, preserved all ten metadata bytes
(including the legitimately earned secret unlock), set ForceReset for exactly
one real disk SAVE and consumed it without clearing the cheated-game latch.
Each reset reloaded all250 expected bytes in a fresh true1541 session. The
original highscore UI displayed ten empty rows. All three native PNGs have
identical valid nonblank pixels. Original secret-menu option1 records a demo;
it is not a score-reset route. The original reset is F8; the trainer menu is
the additional reset entry.

AUDIT AND LIMITS
Ten native component receipts / twenty successful VICE sessions passed.
Independent review recomputed 192 input-only keyboard snapshot roundtrips,
all source bindings, disk BAM/sector chains and file payload preservation.
The emitted-code audit also enumerated all32768 menu/secret-kill combinations,
gate states and allowed/denied toggle/refill/skip/reset paths.
Game-over component tests use declared cash, last-life and ground-contact pose
fixtures. Actual game code performs the crash, original score flow and I/O.
No code, PC/register, trainer flag, eligibility latch or score-table writes
were allowed. Reset and direct Mystery-save-guard tests use zero RAM fixtures.
All disks were separate copies of the current clean release or the actual
earned-score disk from the preceding full25-level current-build playthrough.
This is native PAL VICE3.10 qualification, not physical C64 hardware proof.

Two unnecessary supplemental display-harness attempts encountered unsupported
VICE resource/count parameters. Their failed diagnostic receipts are retained;
the actual three original UI PNGs are valid and byte-identical. All twenty-two
owned sessions, including those two diagnostics, kept monitors/windows hidden
and closed normally with exit0 and no forced termination. No VICE remains.

Detailed receipts and producers: Analysis/updated-score-policy-20261017/
independent-native-policy-audit.json and emitted-score-policy-audit.json.
'''
 data=text.encode()
 result={'status':'passed','date':'2026-10-17','candidate_sha256':pins['build/SpaceTaxi-Ultimate.dali.prg'],
  'final_d64_sha256':pins['build/SpaceTaxi-Ultimate.d64'],'literal_source_sha256':pins['SpaceTaxi-Standalone.asm'],
  'report_sha256':hashlib.sha256(data).hexdigest(),'report_producer_sha256':sha(__file__),
  'primary_native_receipts':{p:sha(HERE/p) for p in paths},
  'independent_native_audit_sha256':sha(native),'emitted_code_audit_sha256':sha(emitted),
  'native_passed_receipts':10,'successful_native_sessions':20,'diagnostic_sessions':2,
  'all22_owned_sessions_closed_normally':True,'remaining_VICE_processes':0,
  'runtime_unchanged':True,'no_runtime_fix_required':True,
  'qualified_source_archive_unchanged_sha256':sha(archive)}
 for folder in (HERE,GAME):
  (folder/'SCORE_POLICY_QUALIFICATION.txt').write_bytes(data)
  (folder/'SCORE_POLICY_QUALIFICATION.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
  assert sha(folder/'SCORE_POLICY_QUALIFICATION.txt')==result['report_sha256']
 print(json.dumps(result,indent=2))

if __name__=='__main__':main()
