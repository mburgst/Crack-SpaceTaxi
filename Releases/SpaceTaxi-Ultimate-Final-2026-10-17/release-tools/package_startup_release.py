"""Package the frozen standalone startup-menu successor after native gates pass.

Without --go this only checks current inputs and writes preparation-audit.json.
The archive is created exclusively and every member/CRC is then verified.
No assembler, VICE instance, old release, or production runtime is modified.
"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, zipfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
GAME = ROOT / 'UltimateStartupMenu'
READER = ROOT / 'DocumentationReader'
PINS = {
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg': 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.prg': '5da18d16d5f6e859ed07a770fe3f0a2d7a4786dcb203162068ef97a3add4635e',
    'UltimateStartupMenu/SpaceTaxi-Standalone.asm': '8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222',
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64': '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
    'DocumentationReader/build/SpaceTaxi-Docs.dali.prg': '1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9',
    'D64/hiscores-taxi.prg': '80b8cfc8f8af9d5fd121ddafc79873afb48ff260b708015dc0567e1c775416e9',
}
GAME_SHA = PINS['UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg']
DISK_SHA = PINS['UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64']

def digest(data): return hashlib.sha256(data).hexdigest()
def sha(path): return digest(Path(path).read_bytes())
def load(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def encoded(data): return (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode()
def check(condition, message):
    if not condition: raise AssertionError(message)

def normal_close(data, label):
    check(all(data.get(k) is True for k in ('process_closed', 'quit_attempted', 'quit_acknowledged')), label + ': incomplete normal close')
    check(data.get('returncode') == 0 and data.get('kill_used') is False, label + ': abnormal/forced close')

def sessions(data): return data.get('sessions', [data['close']] if 'close' in data else [])

def receipt(path, case):
    data = load(path)
    check(data.get('status') == 'passed' and (case == 'fire' or data.get('case') == case), str(path) + ': native case has not passed')
    check(data['candidate_sha256'] == GAME_SHA and data['candidate_unchanged'], str(path) + ': candidate mismatch')
    check(data.get('full_playthrough_claim', False) is False, str(path) + ': unexpected full-playthrough claim')
    if case == 'fire':
        check(all(data.get(k) is True for k in ('no_memory_code_register_GETIN_writes', 'no_snapshot_restores', 'ordinary_joystick_only', 'cold_FIRE_waits_for_release_before_title', 'release_enters_original_title', 'first_title_FIRE_direct_original_cabbies_no_duplicate_menu')), str(path) + ': FIRE qualification incomplete')
    else:
        check(data['labels_unchanged'], str(path) + ': labels changed')
        check(all(data.get(k) is True for k in ('no_gameplay_RAM_code_register_writes', 'no_gameplay_snapshot_restores', 'no_game_GETIN_feed')), str(path) + ': input-only contract missing')
    for name, value in data.get('labels', {}).items(): check(sha(name) == value, 'Changed label binding: ' + name)
    producer = HERE / ('qualify_fire_startup.py' if case == 'fire' else 'qualify_startup_native.py')
    check(sha(producer) == data['producer_sha256'], 'Native producer changed since receipt: ' + str(path))
    check(sessions(data), str(path) + ': no owned sessions')
    for session in sessions(data): normal_close(session, str(path))
    lifecycle = path.parent / 'vice.lifecycle.jsonl'
    events = [json.loads(line) for line in lifecycle.read_text().splitlines() if line.strip()]
    closes = [row for row in events if row.get('event') == 'closed']
    check(len(closes) == len(sessions(data)), str(path) + ': lifecycle session count')
    for row in closes: normal_close(row, str(lifecycle))
    owned = {row['owned_pid'] for row in sessions(data)}
    hidden = [row for row in events if row.get('event') == 'hidden_window_check']
    check(hidden, str(path) + ': no hidden-window checks')
    for row in hidden:
        check(row['owned_pid'] in owned and all(w['owner_pid'] == row['owned_pid'] and w['visible_after'] is False for w in row['windows']), str(path) + ': visible or unowned window')
    for name, value in data['capture_hashes'].items(): check(sha(path.parent / name) == value, 'Changed native capture: ' + name)
    if case == 'core':
        check(data['all_14_enabled_keys_toggle_off_on_after_startup_menu'], 'Enabled trainer keys not qualified')
        check(data['all_17_disabled_hotkeys_ignored_after_later_clean_game'], 'Disabled trainer keys not qualified')
        demos = data['original_attract_demos_unchanged_with_selected_YES']
        check(set(row['module'] for row in demos) == set('HMST'), 'Attract demo coverage incomplete')
        check(all(row['original_demo_payload_match'] and row['flags'] == [0] * 14 and row['tainted'] == 0 for row in demos), 'Attract demo rules changed')
    if case == 'preview': check(data['preview_original_ending_returns_to_title_and_game'], 'Preview return not qualified')
    if case == 'disk':
        check(data['final_d64_sha256'] == DISK_SHA and data['full_BASIC_LOAD_payload_exact'] and data['cold_disk_scores_valid_at_menu'] and data['working_and_release_disk_unchanged'], 'Actual D64 boot not qualified')
        for key in ('drive_before', 'drive_after'): check(data[key] == {'Drive8TrueEmulation': 1, 'TrapDevice8': 0, 'Drive8Type': 1541}, 'True 1541 resources changed')
    return data

def write_qualification(source, native, folders):
    summary = load(HERE / 'native-qualification-summary.json')
    check(summary['status'] == 'passed' and summary['candidate_sha256'] == GAME_SHA and summary['final_d64_sha256'] == DISK_SHA, 'Native summary identity mismatch')
    check(sha(HERE / 'audit_native_results.py') == summary['auditor_sha256'], 'Native summary auditor changed')
    for row in summary['receipts']: check(sha(ROOT / row['path']) == row['sha256'], 'Native summary receipt changed')
    check(len(summary['receipts']) == 4 and len(summary['owned_processes']) == 4, 'Four-case native summary incomplete')
    report = (
        'SPACE TAXI - AUTOMATIC STARTUP TRAINER MENU QUALIFICATION\n'
        '17 October 2026\n\n'
        'The trainer menu appears automatically after loading and before the\n'
        'original title. RETURN or released joystick-port-2 FIRE accepts setup.\n'
        'The first title FIRE goes directly to original cabbies/shift selection.\n'
        'After an aborted/completed game, title FIRE offers the trainer menu again.\n'
        'YES continuous trainers become active at actual game start; NO disables\n'
        'the effect and its key. Attract demos retain their original rules.\n\n'
        f'Packed game: 40,010 bytes, SHA256 {GAME_SHA}\n'
        f'Final D64: 174,848 bytes, SHA256 {DISK_SHA}\n'
        f'Literal ASM: SHA256 {PINS["UltimateStartupMenu/SpaceTaxi-Standalone.asm"]}\n\n'
        'Four current native PAL VICE 3.10 cases passed on this exact packed PRG:\n'
        '* Core: automatic cold menu before any original title entry; keyboard\n'
        '  RETURN; all 14 continuous trainers selected YES, inactive in all four\n'
        '  original attract demos H/S/T/M and active at real game start; each\n'
        '  enabled continuous key toggles OFF/ON; abort, later menu and a clean\n'
        '  second game; all 17 disabled trainer hotkeys ignore their inputs.\n'
        '* Ending preview: original ending from cold menu returns to the title,\n'
        '  then to normal gameplay with the original stack/title flow intact.\n'
        '* True 1541 D64: ordinary BASIC LOAD"SPACE TAXI",8,1 and RUN; exact\n'
        '  packed payload, valid cold score seed, automatic menu, original title\n'
        '  and clean game. TrueDrive=1, device traps=0, drive model1541 verified\n'
        '  before/after. Both release and working D64 remained byte-identical.\n'
        '* FIRE debounce: ordinary port2 FIRE holds the cold menu until release;\n'
        '  release reaches original title; fresh title FIRE opens cabbie choice\n'
        '  directly without a duplicate first-game trainer menu.\n\n'
        'The receipts contain 100 physical CIA keyboard matrix roundtrips. Only\n'
        'input state was changed in same-session keyboard snapshots, with RAM\n'
        'and PC verified unchanged. No gameplay code/RAM/register writes, no\n'
        'gameplay restores and no gameplay GETIN feed were used. Ordinary BASIC\n'
        'keyboard-buffer input was used only to load/run the actual D64.\n'
        'All four owned VICE sessions kept their windows/monitors hidden and\n'
        'acknowledged normal quit with exit0; no forced termination was needed.\n\n'
        'Source and rebuild audit passed: literal ASM plus Assemble.cmd alone\n'
        'reproduce the raw and Dali-packed game byte-for-byte. Startup routing\n'
        'uses40 bytes of obsolete original disk-error text. All39 original\n'
        'compressed asset streams and all25 level payloads are unchanged; the\n'
        'gameplay trainer, score, loader, mini-taxi and SID sources are unchanged.\n'
        'All665 original/WIP files and the earlier qualified releases/reader\n'
        'were verified unchanged. No foreign release code or assets are inputs.\n\n'
        'Qualification scope: startup/menu routing and component regression.\n'
        'This is not a new full25-level playthrough or a new score-write test.\n'
        'The preserved af72 UltimateDiskEdition completed all25 levels including\n'
        'Mystery, the original ending, score saving and fresh disk reload. That\n'
        'full playthrough remains historical evidence for the af72 rollback.\n'
        'Native emulator evidence does not assert physical C64 qualification.\n'
    )
    result = {
        'status': 'passed_startup_and_native_component_regression', 'date': '2026-10-17',
        'candidate_sha256': GAME_SHA, 'final_d64_sha256': DISK_SHA,
        'literal_source_sha256': PINS['UltimateStartupMenu/SpaceTaxi-Standalone.asm'],
        'packed_bytes': 40010, 'current_full_25_level_playthrough_claim': False,
        'current_score_write_test_claim': False,
        'historical_full25_candidate_sha256': 'af72bdc61ecee981282f5873f232d10826a5f0f49cce926cfbba3c1e964150ce',
        'source_audit_sha256': sha(HERE / 'source-and-rebuild-audit.json'),
        'native_summary_sha256': sha(HERE / 'native-qualification-summary.json'),
        'physical_CIA_keyboard_roundtrips': summary['physical_CIA_keyboard_roundtrips'],
        'native_cases': {case: {'path': str(folder.relative_to(ROOT)), 'receipt_sha256': sha(folder / 'qualification.json'), 'owned_pids': [s['owned_pid'] for s in sessions(native[case])]} for case, folder in folders.items()},
        'literal_rebuild_byte_exact': source['literal_rebuild_byte_exact'],
        'original_and_WIP_files_unchanged': source['original_and_WIP_files_unchanged'],
        'original_compressed_asset_streams_unchanged': source['original_compressed_asset_streams_unchanged'],
        'all25_level_payloads_unchanged': True, 'all_owned_sessions_hidden_and_normally_closed': True,
        'report_sha256': digest(report.encode()),
    }
    for folder in (HERE, GAME):
        (folder / 'STARTUP_QUALIFICATION.txt').write_bytes(report.encode())
        (folder / 'STARTUP_QUALIFICATION.json').write_bytes(encoded(result))
        check(sha(folder / 'STARTUP_QUALIFICATION.txt') == result['report_sha256'], 'Qualification report hash mismatch')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core', default='native-core-01', help='Passing current core case directory below this script')
    parser.add_argument('--go', action='store_true')
    args = parser.parse_args()
    for name, value in PINS.items(): check(sha(ROOT / name) == value, 'Changed frozen input: ' + name)
    source = load(HERE / 'source-and-rebuild-audit.json')
    check(source['status'] == 'passed' and source['candidate_sha256'] == GAME_SHA and source['d64_sha256'] == DISK_SHA and source['literal_source_sha256'] == PINS['UltimateStartupMenu/SpaceTaxi-Standalone.asm'], 'Source audit candidate mismatch')
    check(source['literal_rebuild_byte_exact'] and source['original_and_WIP_files_unchanged'] == 665 and source['original_compressed_asset_streams_unchanged'] == 39, 'Source audit incomplete')
    for name, value in source['rollback_and_reader_unchanged'].items(): check(sha(ROOT / name) == value, 'Protected rollback/reader changed: ' + name)
    for row in load(ROOT / 'Analysis/inventory.json')['inventory']: check(sha(ROOT / row['file']) == row['sha256'], 'Original/WIP file changed: ' + row['file'])
    for name, key in [('byte-verification.json', 'dali_prg_sha256'), ('clean-rebuild.json', None)]:
        data = load(GAME / 'build' / name)
        check(data['status'] == 'passed', name + ': not passed')
        if key: check(data[key] == GAME_SHA, name + ': wrong candidate')
    disk = load(GAME / 'build/SpaceTaxi-Ultimate.candidate-manifest.json')
    check(disk['sha256'] == DISK_SHA and disk['reproduced_twice_byte_identical'], 'D64 packaging manifest mismatch')
    for name, value in disk['source_bindings'].items(): check(sha(name) == value, 'D64 source binding changed: ' + name)
    folders = {'core': HERE / args.core, 'preview': HERE / 'native-preview-01', 'disk': HERE / 'native-true1541-01', 'fire': HERE / 'native-FIRE-01'}
    pending = [case for case, folder in folders.items() if not (folder / 'qualification.json').exists() or load(folder / 'qualification.json').get('status') != 'passed']
    preparation = {'status': 'pending_native_gates' if pending else 'ready', 'candidate_sha256': GAME_SHA, 'd64_sha256': DISK_SHA, 'pending': pending, 'full_playthrough_claim': False}
    (HERE / 'package-preparation-audit.json').write_bytes(encoded(preparation))
    print(json.dumps(preparation), flush=True)
    if not args.go: return
    check(not pending, 'Package requires all current native cases to pass')
    native = {case: receipt(folder / 'qualification.json', case) for case, folder in folders.items()}
    write_qualification(source, native, folders)
    report_path = GAME / 'STARTUP_QUALIFICATION.txt'
    summary_path = GAME / 'STARTUP_QUALIFICATION.json'
    check(report_path.exists() and summary_path.exists(), 'Root qualification report must be ready before sealing')
    root_summary = load(summary_path)
    check(GAME_SHA in json.dumps(root_summary) and DISK_SHA in json.dumps(root_summary), 'Root report has no current candidate identities')
    archive = ROOT / 'SpaceTaxi-UltimateStartupMenu-source-release.zip'
    check(not archive.exists(), 'Refuse to overwrite an existing release archive')
    payloads, sources = {}, {}
    def add(source_path, archive_name):
        path = Path(source_path); name = PurePosixPath(archive_name)
        check(not name.is_absolute() and '..' not in name.parts, 'Unsafe archive path')
        data = path.read_bytes(); check(str(name) not in payloads, 'Duplicate archive path: ' + str(name))
        payloads[str(name)] = data; sources[str(path)] = digest(data)
    # This is deliberately the complete two-input literal game build, without
    # inherited modular proofs, old source snapshots, foreign releases or assets.
    for name in ('Assemble.cmd', 'SpaceTaxi-Standalone.asm', 'README.txt', 'TRAINER_OPTIONS.txt', 'HIGHSCORES.txt', 'HOOKS.txt', 'STARTUP_QUALIFICATION.txt', 'STARTUP_QUALIFICATION.json'):
        add(GAME / name, name)
    for name in ('SpaceTaxi-Ultimate.dali.prg', 'SpaceTaxi-Ultimate.d64'): add(GAME / 'build' / name, name)
    add(ROOT / 'D64/hiscores-taxi.prg', 'TAXI-HISCORES.prg')
    for name in ('SpaceTaxi-Docs.asm', 'Build.cmd', 'README.txt', 'DOCUMENTS.txt', 'PROVENANCE.txt', 'Original-Instructions.txt'):
        add(READER / name, 'DocumentationReader/' + name)
    add(READER / 'build/SpaceTaxi-Docs.dali.prg', 'DocumentationReader/build/SpaceTaxi-Docs.dali.prg')
    for name in ('source-and-rebuild-audit.json', 'audit_source_and_rebuild.py', 'qualify_startup_native.py', 'qualify_fire_startup.py', 'audit_native_results.py', 'native-qualification-summary.json', 'root-verification.json'):
        add(HERE / name, 'evidence/current/' + name)
    for name in ('byte-verification.json', 'clean-rebuild.json', 'SpaceTaxi-Ultimate.candidate-manifest.json', 'SpaceTaxi.labels', 'menu.labels'):
        add(GAME / 'build' / name, 'evidence/current/build/' + name)
    for case, folder in folders.items():
        for name in ('qualification.json', 'vice.lifecycle.jsonl'): add(folder / name, 'evidence/current/native-' + case + '/' + name)
        for name in native[case]['capture_hashes']: add(folder / name, 'evidence/current/native-' + case + '/' + name)
    helpers = [
        'Analysis/trainer-menu-20261012/native-menu/candidate_paths_v1.py',
        'Analysis/full-playthrough-20261012/lifecycle/hidden_vice.py',
        'Analysis/score-disk-20261016/native-policy/qualify_scores_native.py',
        'UltimateFixes/tests/qualify_keyboard.py', 'UltimateFixes/tests/qualify_native.py', 'UltimateFixes/tests/vice_binary.py',
    ]
    for name in helpers: add(ROOT / name, 'evidence/native-helper-sources/' + Path(name).name)
    add(Path(__file__), 'release-tools/package_startup_release.py')
    note = (
        'CURRENT QUALIFICATION SCOPE\n\n'
        'This c77d startup successor has direct native startup, menu, title, four\n'
        'attract demos, enabled/disabled hotkeys, later-game menu, ending-preview\n'
        'return and true 1541 D64 boot regression checks. All owned sessions\n'
        'closed normally with hidden windows and monitors. See root reports.\n\n'
        'The prior af72 game completed a full 25-level playthrough, secret level,\n'
        'ending and score persistence check. That remains historical evidence for\n'
        'the unchanged UltimateDiskEdition rollback, not a new full playthrough\n'
        'of this c77d executable. No af72 reports are bundled as current proof.\n\n'
        'Native helper scripts are producer evidence, retained with their exact\n'
        'workspace paths/import assumptions; the archive promises the standalone\n'
        'two-input game build and separate two-input reader build. The unchanged\n'
        'reader predates this startup-flow change; root README/TRAINER_OPTIONS\n'
        'describe the current automatic trainer-menu entry.\n'
    )
    payloads['evidence/current/SCOPE.txt'] = note.encode()
    manifest = {
        'status': 'passed_startup_and_regression_qualification_and_package',
        'candidate_sha256': GAME_SHA, 'd64_sha256': DISK_SHA,
        'literal_source_sha256': PINS['UltimateStartupMenu/SpaceTaxi-Standalone.asm'],
        'current_full_25_level_playthrough_claim': False,
        'historical_full25_candidate_sha256': 'af72bdc61ecee981282f5873f232d10826a5f0f49cce926cfbba3c1e964150ce',
        'original_only_game_implementation': True, 'foreign_release_code_assets': [],
        'source_and_WIP_preservation_file_count': 665,
        'native_receipts': {case: {'source': str(folders[case].relative_to(ROOT)), 'sha256': sha(folders[case] / 'qualification.json'), 'owned_pids': [s['owned_pid'] for s in sessions(data)]} for case, data in native.items()},
        'packager_sha256': sha(__file__),
        'archive_payloads': {name: {'bytes': len(data), 'sha256': digest(data)} for name, data in sorted(payloads.items())},
    }
    payloads['qualification-manifest.json'] = encoded(manifest)
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(payloads.items()):
            entry = zipfile.ZipInfo(name, (2026, 10, 17, 0, 0, 0)); entry.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(entry, data)
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None and set(z.namelist()) == set(payloads), 'ZIP CRC/inventory mismatch')
        for name, data in payloads.items(): check(z.read(name) == data, 'ZIP member changed: ' + name)
    for name, value in sources.items(): check(sha(name) == value, 'Source changed during packaging: ' + name)
    for name, value in PINS.items(): check(sha(ROOT / name) == value, 'Frozen input changed during packaging: ' + name)
    (HERE / 'package-manifest.json').write_bytes(encoded(manifest))
    result = {'status': 'passed', 'archive': str(archive), 'bytes': archive.stat().st_size, 'sha256': sha(archive), 'members': len(payloads), 'CRC_and_every_payload_checked': True, 'candidate_sha256': GAME_SHA, 'disk_sha256': DISK_SHA, 'current_full_playthrough_claim': False}
    (HERE / 'qualified-package.json').write_bytes(encoded(result))
    print(json.dumps(result), flush=True)

if __name__ == '__main__': main()
