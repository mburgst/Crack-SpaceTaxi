"""Prepare/seal the current startup-menu D64 full-playthrough source release.

Default mode only writes a preparation receipt. --go requires completed native
full25, independent audit, fresh saved-score UI and root verification receipts.
No emulators, game runtime, old archive, production document or test disk changes.
"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, zipfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
GAME = ROOT / 'UltimateStartupMenu'
BASE = ROOT / 'SpaceTaxi-UltimateStartupMenu-source-release.zip'
BASE_SHA = '8d6301bc62b64d0b4ce104bf814870cadca213897605c2db6827cd3adddd6594'
ARCHIVE = ROOT / 'SpaceTaxi-UltimateStartupMenu-full-playthrough-qualified-source-release.zip'
PINS = {
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg': 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.prg': '5da18d16d5f6e859ed07a770fe3f0a2d7a4786dcb203162068ef97a3add4635e',
    'UltimateStartupMenu/SpaceTaxi-Standalone.asm': '8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222',
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64': '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
    'DocumentationReader/build/SpaceTaxi-Docs.dali.prg': '1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9',
    'Analysis/updated-d64-playthrough-20261017/play_updated_disk.py': 'fd5c4ac4420d531e08ceca7f000824b900ef7343fe3f52922ccc58d9b3a6663b',
}
GAME_SHA = PINS['UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg']
DISK_SHA = PINS['UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64']
SEQUENCE = 'QOIAXEWMCFLGVNBPKDJSRUHTY'

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''): h.update(block)
    return h.hexdigest()
def digest(data): return hashlib.sha256(data).hexdigest()
def load(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def encode(data): return (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode()
def check(value, why):
    if not value: raise AssertionError(why)
def absolute(path):
    p = Path(path)
    return p if p.is_absolute() else ROOT / p
def normal_close(data, label):
    check(all(data.get(k) is True for k in ('process_closed', 'quit_attempted', 'quit_acknowledged')), label + ': normal close incomplete')
    check(data.get('returncode') == 0 and data.get('kill_used') is False, label + ': forced/abnormal close')
def audit_lifecycle(path, session):
    normal_close(session, str(path))
    events = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    closes = [e for e in events if e.get('event') == 'closed']
    check(len(closes) == 1 and closes[0]['owned_pid'] == session['owned_pid'], str(path) + ': close ownership')
    normal_close(closes[0], str(path))
    hidden = [e for e in events if e.get('event') == 'hidden_window_check']
    check(hidden, str(path) + ': no hidden-window checks')
    for event in hidden:
        check(event['owned_pid'] == session['owned_pid'] and all(w['owner_pid'] == session['owned_pid'] and w['visible_after'] is False for w in event['windows']), str(path) + ': visible/unowned windows')

def write_reports(native, audit, ui, inputs):
    table = bytes.fromhex(native['earned_table'])
    cash = table[:7].decode('ascii').strip()
    name = table[8:23].split(b'\0', 1)[0].decode('ascii').strip()
    report = (
        'SPACE TAXI - UPDATED STARTUP-MENU D64 FULL PLAYTHROUGH QUALIFICATION\n'
        '17 October 2026\n\n'
        f'Current packed game SHA256: {GAME_SHA}\n'
        f'Current clean D64 SHA256: {DISK_SHA}\n'
        f'Current literal ASM SHA256: {PINS["UltimateStartupMenu/SpaceTaxi-Standalone.asm"]}\n\n'
        'A fresh native PAL VICE 3.10 session loaded the distributed D64 with\n'
        'ordinary BASIC LOAD"SPACE TAXI",8,1 and RUN in true 1541 mode. The\n'
        'automatic trainer menu appeared before the original title; all trainer\n'
        'permissions were NO. One cabbie completed the standard 24-hour shift,\n'
        'all24 ordinary levels plus the secret Mystery level, then the original\n'
        f'ending. Natural level order: {SEQUENCE}.\n\n'
        'Only ordinary joystick positions from a previously recorded input\n'
        'trajectory were replayed. All current game state, passenger pickups,\n'
        'deliveries, level exits and ending were produced anew by VICE. No\n'
        'gameplay cheats, level skips, game memory/code/register writes, game\n'
        'GETIN feeding or gameplay snapshot restores were used. Original name\n'
        'entry used physical CIA key-matrix roundtrips with all RAM/PC unchanged.\n\n'
        f'Independent streaming audit compared {audit["trajectory"]["rows"]:,} native\n'
        f'observations across {audit["trajectory"]["state_fields_per_row"]} state fields, plus loop and joystick values,\n'
        f'for {audit["trajectory"]["total_scalar_or_structured_field_comparisons"]:,} identical field/input comparisons. It verified\n'
        'all25 geometric exits, natural Mystery completion, original ending,\n'
        'name entry and return to the original animated title.\n\n'
        f'{name} earned ${cash}. The original game performed one metadata SAVE\n'
        'when naturally unlocking Mystery and one earned highscore SAVE after\n'
        'the ending. No level-load KERNAL LOAD occurred. The independently\n'
        'parsed played D64 contains the exact original-format 250-byte earned\n'
        'table; game/reader and other file payloads were preserved.\n'
        'A separate fresh VICE process loaded the played D64 and restored every\n'
        'one of those250 bytes. An additional fresh, read-only UI session opened\n'
        f'the original highscore screen and verified visible {name} and ${cash},\n'
        'then returned to the original title without changing the disk.\n\n'
        'All three owned VICE sessions kept their windows/monitors hidden and\n'
        'acknowledged normal quit with exit0; none required forced termination.\n'
        'True 1541 mode, device traps disabled and drive model1541 were verified.\n'
        'The distributed D64 retains its blank original score seed unchanged.\n\n'
        'The existing standalone literal game/reader builds and startup/menu\n'
        'regression qualification remain included. Independent provenance audit\n'
        'also rechecked the original-only code, declared hooks, original assets,\n'
        'all25 level reconstructions and all665 original/WIP files. No foreign\n'
        'release executable or asset is a build input. Game runtime bytes did\n'
        'not change during this full-playthrough qualification.\n\n'
        'Large trajectories, input-only keyboard snapshots and played/test D64s\n'
        'are omitted from the source ZIP; their file sizes and SHA256 identities\n'
        'are recorded in evidence/full-playthrough/OMITTED_FILES.json. Compact\n'
        'receipts, producers, lifecycle records and native PNG captures remain.\n'
        'This is native emulator qualification, not physical C64 hardware proof.\n'
    ).encode()
    summary = {
        'status': 'passed_current_full25_secret_ending_earned_score_SAVE_fresh_reload_and_visible_UI',
        'date': '2026-10-17', 'candidate_sha256': GAME_SHA, 'final_d64_sha256': DISK_SHA,
        'literal_source_sha256': PINS['UltimateStartupMenu/SpaceTaxi-Standalone.asm'],
        'fresh_current_full_playthrough': True, 'normal_levels': 24, 'secret_level': 'Y / Mystery',
        'observed_sequence': native['observed_sequence'], 'ending_completed': True,
        'native_observations': audit['trajectory']['rows'],
        'independent_comparisons': audit['trajectory']['total_scalar_or_structured_field_comparisons'],
        'earned_name': name, 'earned_cash_ASCII': cash, 'native_original_SAVE_calls': 2,
        'fresh_process_all250_score_bytes_reloaded': True,
        'fresh_process_original_highscore_UI_verified': True,
        'owned_sessions_hidden_and_normally_closed': 3,
        'producer_receipts': {key: {'path': str(value.relative_to(ROOT)), 'sha256': sha(value)} for key, value in inputs.items()},
        'report_sha256': digest(report),
        'scope_limit': 'Native PAL VICE evidence; no physical C64 hardware qualification.',
    }
    # Production docs are only written after --go has verified every final gate.
    for folder in (HERE, GAME):
        (folder / 'FULL_PLAYTHROUGH_QUALIFICATION.txt').write_bytes(report)
        (folder / 'FULL_PLAYTHROUGH_QUALIFICATION.json').write_bytes(encode(summary))
        check(sha(folder / 'FULL_PLAYTHROUGH_QUALIFICATION.txt') == summary['report_sha256'], 'Report newline/hash mismatch')
    return report, summary

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--full-folder', default='full-d64-01')
    p.add_argument('--score-ui', default='saved-score-ui/native-01/qualification.json', help='Saved-score UI receipt relative to this Analysis folder')
    p.add_argument('--root-receipt', default='root-verification.json')
    p.add_argument('--go', action='store_true')
    a = p.parse_args()
    check(sha(BASE) == BASE_SHA, 'Protected startup ZIP changed')
    for name, value in PINS.items(): check(sha(ROOT / name) == value, 'Frozen source/runtime changed: ' + name)
    folder = HERE / a.full_folder
    inputs = {'native_full25': folder / 'qualification.json', 'independent_audit': folder / 'independent-audit.json', 'saved_score_UI': HERE / a.score_ui, 'root_verification': HERE / a.root_receipt}
    statuses = {key: load(path).get('status') if path.exists() else 'missing' for key, path in inputs.items()}
    pending = [key for key, status in statuses.items() if not str(status).startswith('passed')]
    preparation = {'status': 'pending_final_native_gates' if pending else 'ready', 'candidate_sha256': GAME_SHA, 'd64_sha256': DISK_SHA, 'base_startup_archive_sha256': BASE_SHA, 'current_gate_statuses': statuses, 'pending': pending, 'final_release_created': False}
    (HERE / 'package-preparation-audit.json').write_bytes(encode(preparation))
    print(json.dumps(preparation), flush=True)
    if not a.go: return
    check(not pending, 'Final release requires all completed passing native/audit/root gates')
    native, audit, ui, root = [load(inputs[name]) for name in ('native_full25', 'independent_audit', 'saved_score_UI', 'root_verification')]
    check(native['status'] == 'passed' and native['new_full_playthrough'] and native['sources_unchanged'], 'Native full run incomplete')
    check(native['candidate_sha256'] == ui['candidate_sha256'] == GAME_SHA and native['final_d64_sha256'] == ui['final_d64_sha256'] == DISK_SHA, 'Native/UI candidate mismatch')
    check(native['observed_sequence'] == SEQUENCE and native['secret_level_naturally_completed'] and native['ending_reached'] and native['returned_to_title'], 'Required endpoints missing')
    check(native['score_file_matches_earned_table'] and native['fresh_process_disk_reload_equal_earned_table'] and native['other_disk_files_unchanged'], 'Native score persistence incomplete')
    check(audit['native_receipt_sha256'] == sha(inputs['native_full25']) and audit['native_producer_sha256'] == sha(HERE / 'play_updated_disk.py'), 'Independent audit/native producer bindings mismatch')
    check(audit['audit_producer_sha256'] == sha(HERE / 'audit_updated_full_playthrough.py'), 'Independent audit producer changed')
    check(audit['trajectory']['rows'] == 88099 and audit['trajectory']['all_state_fields_and_inputs_identical'], 'Independent native comparison incomplete')
    check(ui['main_receipt_sha256'] == sha(inputs['native_full25']) and ui['scores_from_actual_full_run'] and ui['earned_CODEX_name_and_score_visible_in_original_UI'], 'UI is not from actual full run')
    check(ui['all250_loaded_bytes_equal_actual_earned_table'] and ui['source_and_copy_D64_unchanged'] and ui['bound_sources_unchanged'], 'UI persistence/source contract missing')
    check(ui['producer_sha256'] == sha(HERE / 'saved-score-ui/native_saved_score_ui.py'), 'UI producer changed')
    check(len(native['sessions']) == 2, 'Expected full-run and reload sessions')
    for name, session in zip(('vice.lifecycle.jsonl', 'reload-vice.lifecycle.jsonl'), native['sessions']): audit_lifecycle(folder / name, session)
    audit_lifecycle(inputs['saved_score_UI'].parent / 'vice.lifecycle.jsonl', ui['close'])
    check(len({s['owned_pid'] for s in native['sessions']} | {ui['close']['owned_pid']}) == 3, 'Fresh process identities overlap')
    for name, value in native['source_bindings'].items(): check(sha(absolute(name)) == value, 'Native bound source changed: ' + name)
    for name, value in ui['source_bindings'].items(): check(sha(absolute(name)) == value, 'UI bound source changed: ' + name)
    check(GAME_SHA in json.dumps(root) and DISK_SHA in json.dumps(root), 'Root receipt lacks exact candidate identities')
    report, summary = write_reports(native, audit, ui, inputs)
    check(not ARCHIVE.exists(), 'Refuse to overwrite a prior release archive')
    with zipfile.ZipFile(BASE) as z:
        check(z.testzip() is None and len(z.namelist()) == 62, 'Startup base ZIP CRC/inventory mismatch')
        payloads = {name: z.read(name) for name in z.namelist()}
    for archive_name, local in [('SpaceTaxi-Ultimate.dali.prg', 'build/SpaceTaxi-Ultimate.dali.prg'), ('SpaceTaxi-Ultimate.d64', 'build/SpaceTaxi-Ultimate.d64'), ('SpaceTaxi-Standalone.asm', 'SpaceTaxi-Standalone.asm'), ('Assemble.cmd', 'Assemble.cmd')]:
        check(payloads[archive_name] == (GAME / local).read_bytes(), 'Startup base payload differs from frozen current game: ' + archive_name)
    payloads['evidence/startup-package-manifest.json'] = payloads.pop('qualification-manifest.json')
    payloads['evidence/current/STARTUP_ONLY_SCOPE.txt'] = payloads.pop('evidence/current/SCOPE.txt')
    text = payloads['README.txt'].decode('utf-8')
    text += ('\nCURRENT FULL PLAYTHROUGH QUALIFICATION\n\n'
             f'The exact c77d/6ff3 startup-menu game/D64 now passed a fresh native\n'
             f'all25-level playthrough including Mystery and the original ending.\n'
             f'{summary["earned_name"]} earned ${summary["earned_cash_ASCII"]}; the original highscore SAVE, fresh disk reload\n'
             'and original visible highscore table were verified. All owned VICE\n'
             'sessions remained hidden and closed normally. Runtime is unchanged.\n'
             'Read FULL_PLAYTHROUGH_QUALIFICATION.txt for the current complete scope.\n'
             'STARTUP_QUALIFICATION describes the earlier startup-only component\n'
             'checks and remains valid for its stated scope. This ZIP preserves the\n'
             'same two-input literal ASM build and separate reader build.\n')
    payloads['README.txt'] = text.encode()
    payloads['FULL_PLAYTHROUGH_QUALIFICATION.txt'] = report
    payloads['FULL_PLAYTHROUGH_QUALIFICATION.json'] = encode(summary)
    payloads['evidence/current/SCOPE.txt'] = ('Current scope: existing startup regression plus a fresh current-game\nfull25, Mystery/ending, earned score SAVE, fresh disk reload and original\nhighscore UI qualification. See the root full-playthrough report.\n').encode()
    sources = {}
    def add(source, name):
        path = Path(source); name = str(PurePosixPath(name))
        check(not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts and name not in payloads, 'Unsafe/duplicate archive name: ' + name)
        data = path.read_bytes(); payloads[name] = data; sources[str(path)] = digest(data)
    for key, path in inputs.items(): add(path, 'evidence/full-playthrough/' + key + '.json')
    for name in ('play_updated_disk.py', 'audit_updated_full_playthrough.py'):
        add(HERE / name, 'evidence/full-playthrough/producers/' + name)
    add(HERE / 'saved-score-ui/native_saved_score_ui.py', 'evidence/full-playthrough/producers/native_saved_score_ui.py')
    add(ROOT / 'Analysis/final-d64-playthrough-20261016/audit_disk_persistence.py', 'evidence/full-playthrough/producers/audit_disk_persistence.py')
    for name in ('vice.lifecycle.jsonl', 'reload-vice.lifecycle.jsonl'): add(folder / name, 'evidence/full-playthrough/lifecycles/' + name)
    add(inputs['saved_score_UI'].parent / 'vice.lifecycle.jsonl', 'evidence/full-playthrough/lifecycles/saved-score-ui.lifecycle.jsonl')
    for name, value in audit['native_screenshot_sha256'].items():
        check(sha(folder / name) == value, 'Full native screenshot changed: ' + name)
        add(folder / name, 'evidence/full-playthrough/captures/' + name)
    for name, value in ui['capture_hashes'].items():
        check(sha(inputs['saved_score_UI'].parent / name) == value, 'UI native screenshot changed: ' + name)
        add(inputs['saved_score_UI'].parent / name, 'evidence/full-playthrough/saved-score-UI/' + name)
    for name in ('reloaded-highscores-screen.bin', 'reloaded-highscores-screen.txt'):
        add(inputs['saved_score_UI'].parent / name, 'evidence/full-playthrough/saved-score-UI/' + name)
    omitted_paths = {folder / 'trajectory.jsonl', ROOT / 'Analysis/full-playthrough-20261012/menu-attempt-11/trajectory.jsonl'}
    for parent in (folder, inputs['saved_score_UI'].parent):
        omitted_paths.update(q for q in parent.rglob('*') if q.is_file() and q.suffix.lower() in {'.vsf', '.vsz', '.d64'})
    omitted = [{'path': str(q.relative_to(ROOT)), 'bytes': q.stat().st_size, 'sha256': sha(q), 'reason': 'Large trajectory or native/test snapshot/disk omitted from compact source ZIP'} for q in sorted(omitted_paths)]
    check(sha(folder / 'trajectory.jsonl') == audit['trajectory']['native_sha256'], 'Full native trajectory changed')
    payloads['evidence/full-playthrough/OMITTED_FILES.json'] = encode(omitted)
    add(Path(__file__), 'release-tools/package_full_playthrough.py')
    manifest = {
        'status': 'passed_current_full25_secret_ending_earned_score_SAVE_fresh_reload_visible_UI_and_package',
        'candidate_sha256': GAME_SHA, 'disk_sha256': DISK_SHA,
        'fresh_current_full_playthrough': True, 'base_startup_archive_sha256': BASE_SHA,
        'full_playthrough_report_sha256': summary['report_sha256'],
        'packager_sha256': sha(__file__), 'omitted_files': omitted,
        'archive_payloads': {name: {'bytes': len(data), 'sha256': digest(data)} for name, data in sorted(payloads.items())},
    }
    payloads['qualification-manifest.json'] = encode(manifest)
    with zipfile.ZipFile(ARCHIVE, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(payloads.items()):
            item = zipfile.ZipInfo(name, (2026, 10, 17, 0, 0, 0)); item.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(item, data)
    with zipfile.ZipFile(ARCHIVE) as z:
        check(z.testzip() is None and set(z.namelist()) == set(payloads), 'New ZIP CRC/inventory mismatch')
        for name, data in payloads.items(): check(z.read(name) == data, 'New ZIP payload differs: ' + name)
        check(digest(z.read('FULL_PLAYTHROUGH_QUALIFICATION.txt')) == json.loads(z.read('FULL_PLAYTHROUGH_QUALIFICATION.json'))['report_sha256'], 'New ZIP qualification report hash mismatch')
        check([name for name in z.namelist() if name.lower().endswith('.d64')] == ['SpaceTaxi-Ultimate.d64'], 'Unexpected test disk in archive')
        check(not any(name.lower().endswith(('.vsf', '.vsz', 'trajectory.jsonl')) for name in z.namelist()), 'Large/native state artifact in archive')
    for name, value in sources.items(): check(sha(name) == value, 'Evidence changed while packaging: ' + name)
    check(sha(BASE) == BASE_SHA, 'Protected startup archive changed while packaging')
    for name, value in PINS.items(): check(sha(ROOT / name) == value, 'Frozen source/runtime changed while packaging: ' + name)
    (HERE / 'package-manifest.json').write_bytes(encode(manifest))
    result = {'status': 'passed', 'archive': str(ARCHIVE), 'bytes': ARCHIVE.stat().st_size, 'sha256': sha(ARCHIVE), 'members': len(payloads), 'CRC_and_every_payload_checked': True, 'candidate_sha256': GAME_SHA, 'disk_sha256': DISK_SHA, 'current_full_playthrough_claim': True, 'previous_startup_archive_unchanged': True}
    (HERE / 'qualified-package.json').write_bytes(encode(result)); print(json.dumps(result), flush=True)

if __name__ == '__main__': main()
