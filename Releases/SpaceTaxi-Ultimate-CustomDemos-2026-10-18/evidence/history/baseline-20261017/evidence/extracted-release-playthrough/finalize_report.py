"""Verify completed fresh-release evidence and write the consolidated report."""
import datetime
import hashlib
import json
import pathlib
import subprocess
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
PROJECT = ROOT.parent.parent
EXTRACTED = ROOT / 'clean extraction/SpaceTaxi-Ultimate-Final-2026-10-17'
ARCHIVE = PROJECT / 'SpaceTaxi-Ultimate-Final-2026-10-17.zip'


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


pins = {
    'extraction-and-build.json': '20622c4eb63473b217c1d4011d815a6434485ababd6b2683014fbee923606c5d',
    'independent-extraction-build-audit.json': '3a99af004002fb3b9c15df49bf2478e5a5307496f26c16225af82eb99c72fb6f',
    'full-d64-01/qualification.json': 'f82cfd75458e3640e8289b341060ed855668aaae187613c7f9568d0b7d0b60be',
    'full-d64-01/independent-audit.json': 'bbb6d3bbdef61a21333c32cbecdab8066bab9f3c618d957c98566eb7606d1d26',
    'saved-score-ui/native-01/qualification.json': '60cb6b3fce4d444eeeeda81d8b4753ee4217fecb2c2f0cd7c947c17bb5d9cf2b',
}
receipts = {}
for rel, expected in pins.items():
    assert sha(ROOT / rel) == expected, rel
    receipts[rel] = json.loads((ROOT / rel).read_text(encoding='utf-8'))
    assert receipts[rel]['status'].startswith('passed'), rel

build = receipts['extraction-and-build.json']
audit_build = receipts['independent-extraction-build-audit.json']
play = receipts['full-d64-01/qualification.json']
audit = receipts['full-d64-01/independent-audit.json']
ui = receipts['saved-score-ui/native-01/qualification.json']
archive_sha = '6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917'
assert sha(ARCHIVE) == archive_sha == play['release_package_sha256'] == ui['release_zip_sha256']
assert play['extraction_and_build_sha256'] == pins['extraction-and-build.json']
assert audit['native_receipt_sha256'] == pins['full-d64-01/qualification.json']
assert ui['main_receipt_sha256'] == pins['full-d64-01/qualification.json']
assert build['clean_new_folder'] and build['no_preexisting_game_build_directory']
assert build['exit_code'] == 0

with zipfile.ZipFile(ARCHIVE) as archive:
    assert archive.testzip() is None
    members = [m for m in archive.infolist() if not m.is_dir()]
    assert len(members) == 223
    for member in members:
        relative = pathlib.PurePosixPath(member.filename).relative_to('SpaceTaxi-Ultimate-Final-2026-10-17')
        assert (EXTRACTED / relative).read_bytes() == archive.read(member), member.filename

for rel, output in build['outputs'].items():
    path = EXTRACTED / rel
    assert path.stat().st_size == output['bytes'] and sha(path) == output['sha256'], rel
for receipt in (play, ui):
    for filename, expected in receipt['source_bindings'].items():
        assert sha(filename) == expected, filename
assert play['sources_unchanged'] and ui['bound_sources_unchanged']
assert play['new_full_playthrough_of_rebuilt_release'] and play['new_full_playthrough']
assert play['observed_sequence'] == 'QOIAXEWMCFLGVNBPKDJSRUHTY'
assert play['ending_reached'] and play['secret_level_naturally_completed']
assert play['returned_to_title'] and len(audit['levels_and_endpoints']['natural_level_exits']) == 25
assert audit['trajectory']['rows'] == 88099
assert audit['trajectory']['total_scalar_or_structured_field_comparisons'] == 3435861
assert audit['trajectory']['all_state_fields_and_inputs_identical']
assert play['fresh_process_disk_reload_equal_earned_table']
assert len(bytes.fromhex(play['earned_table'])) == 250
assert play['earned_table'] == play['reload']['table']
assert play['reload']['drive'] == {'Drive8TrueEmulation': 1, 'TrapDevice8': 0, 'Drive8Type': 1541}
assert ui['all250_loaded_bytes_equal_actual_earned_table']
assert ui['earned_CODEX_name_and_score_visible_in_original_UI']
assert ui['automatic_menu_all1000_screen_and_color_cells_match']
assert ui['source_and_copy_D64_unchanged'] and ui['all_disk_file_payloads_unchanged']
assert ui['no_game_ram_code_PC_register_writes'] and ui['no_game_GETIN_feeding'] and ui['no_snapshot_restores']
row = ui['score_rows'][0]
assert (row['name_ascii'], row['cash_ascii'], row['shift']) == ('CODEX', '1032.82', 4)
assert sha(play['working_disk']) == play['played_disk_sha256'] == 'ace35377cbb1aa5ce5cd4bf2e755add74677ee554b2f992cb7035c7a91c1f5de'
assert audit['disk_persistence']['all_non_score_payloads_unchanged']
assert audit['disk_persistence']['before']['BAM_and_file_chains_valid']
assert audit['disk_persistence']['after']['BAM_and_file_chains_valid']

sessions = play['sessions'] + [ui['close']]
assert len(sessions) == 3
for session in sessions:
    assert session['quit_acknowledged'] and session['process_closed']
    assert session['returncode'] == 0 and not session['kill_used']
for lifecycle in audit['lifecycles']:
    assert sha(lifecycle['path']) == lifecycle['sha256']
    assert lifecycle['all_observed_owned_windows_hidden']
remaining = subprocess.check_output([
    'powershell.exe', '-NoProfile', '-Command',
    '@(Get-Process -Name x64sc -ErrorAction SilentlyContinue).Count'
], text=True).strip()
assert remaining == '0', remaining

report = {
    'status': 'passed',
    'scope': 'New clean ZIP extraction, packaged Build.cmd rebuild, complete native VICE D64 playthrough, Mystery, ending, earned score SAVE and fresh-process reload with visible original score UI.',
    'verified_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'release_archive': str(ARCHIVE),
    'release_archive_sha256': archive_sha,
    'clean_extraction': str(EXTRACTED),
    'archive_files_verified_unchanged': 223,
    'build_command': build['build_command'],
    'build_exit_code': 0,
    'outputs': build['outputs'],
    'clean_rebuilt_disk': str(EXTRACTED / 'build/SpaceTaxi-Ultimate.d64'),
    'played_writable_disk': play['working_disk'],
    'played_disk_sha256': play['played_disk_sha256'],
    'input_class': play['input_class'],
    'level_sequence': play['observed_sequence'],
    'completed_levels': 25,
    'Mystery_completed_naturally': True,
    'original_ending_and_return_to_title': True,
    'native_observations': 88099,
    'independent_comparisons': 3435861,
    'native_run_elapsed_seconds': play['elapsed_seconds'],
    'highscore': {'name': 'CODEX', 'score': '1032.82', 'shift': 4, 'all250_bytes_saved_and_reloaded': True, 'visible_original_UI_verified': True},
    'drive': play['reload']['drive'],
    'mapped_end_to_title_calls': audit['earned_highscore']['mapped_end_to_title_LOAD_SAVE_calls'],
    'save_explanation': 'One original Mystery unlock metadata SAVE and one earned highscore SAVE after the ending.',
    'source_and_release_runtime_changes_required': False,
    'sessions': sessions,
    'remaining_x64sc_processes': 0,
    'evidence_receipts_sha256': pins,
    'emulator_scope': 'PAL VICE 3.10 with true 1541 emulation and device traps disabled. This is emulator qualification; physical hardware was not tested in this run.',
    'producer_sha256': sha(__file__),
}
text = f"""SPACE TAXI - FRESH RELEASE EXTRACTION AND FULL PLAYTHROUGH
Verified: {report['verified_at']}
Result: PASSED

The final release ZIP was extracted into a new clean folder. All 223 packaged
files were checked against the ZIP and remained unchanged after building.
The packaged Build.cmd completed with exit code 0 using installed 64tass,
Dali and c1541. Newly built game, documentation reader and D64 outputs match
the release hashes. No existing game build directory was reused.

Fresh extraction: {EXTRACTED}
Rebuilt D64: {report['clean_rebuilt_disk']}
Clean D64 SHA256: {build['outputs']['build/SpaceTaxi-Ultimate.d64']['sha256']}
Release ZIP SHA256: {archive_sha}

A writable copy of that newly rebuilt D64 completed all 25 levels in native
PAL VICE 3.10, including the naturally unlocked Mystery level and original
ending, then returned through original name entry to the animated title.
Sequence: {play['observed_sequence']}
Native observations: 88,099. Independent comparisons: 3,435,861.
Native run elapsed time: {play['elapsed_seconds']} seconds.

Input consisted of recorded ordinary joystick actions, produced anew by the
native game. No cheats, skips, game RAM/code/register/GETIN writes or gameplay
snapshot restores were used. Official emulator keyboard-buffer startup was
limited to BASIC LOAD/RUN; name entry used the physical CIA keyboard matrix.

Earned highscore: CODEX - $1032.82 - Shift 4.
The game performed its original Mystery unlock metadata SAVE and its earned
highscore SAVE after the ending. A new VICE process loaded all 250 score bytes
from the played disk through true 1541 emulation with device traps disabled.
A third new VICE process visibly displayed the exact earned name, score and
shift in the original highscore screen. The cold startup trainer menu also
matched all 1,000 expected screen and color cells.

Both pristine and played D64 BAM/file chains are valid. Game and documentation
payloads remained unchanged; the working disk retains the earned score.
Played disk: {play['working_disk']}
Played disk SHA256: {play['played_disk_sha256']}

Independent extraction/build and full-playthrough audits passed. No game or
release changes were required. The original ZIP and clean rebuilt D64 remain
unchanged. All three owned VICE processes acknowledged normal QUIT and exited
with code 0; no forced termination was used. The monitor stayed hidden.
Final process check: no x64sc processes remain.

Evidence:
- extraction-and-build.json and fresh-extracted-build.log
- independent-extraction-build-audit.json
- full-d64-01/qualification.json and independent-audit.json
- saved-score-ui/native-01/qualification.json
- saved-score-ui/native-01/reloaded-highscores-stable.png

This report covers the fresh extraction and full playthrough requested here.
It does not claim a new trainer-effects/reset matrix run. The package retains
the separately qualified trainer and score-policy evidence from earlier runs.
Qualification is for the stated emulator; physical hardware was not tested.
"""
(ROOT / 'QUALIFICATION_REPORT.txt').write_bytes(text.encode('utf-8'))
report['text_report_sha256'] = sha(ROOT / 'QUALIFICATION_REPORT.txt')
(ROOT / 'QUALIFICATION_REPORT.json').write_bytes((json.dumps(report, indent=2) + '\n').encode('utf-8'))
assert sha(ROOT / 'QUALIFICATION_REPORT.txt') == report['text_report_sha256']
print(json.dumps({'status': 'passed', 'report': str(ROOT / 'QUALIFICATION_REPORT.txt'), 'completed_levels': 25, 'highscore': report['highscore'], 'remaining_x64sc_processes': 0}, indent=2))
