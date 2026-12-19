"""Package verified native completion while preserving the driver's final failure.

This is a separate evidence mode. The original strict packager is unchanged.
It never manufactures missing cumulative LOAD/SAVE checkpoint counts.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
ANALYSIS = WORKSPACE / 'Analysis/trainer-menu-20261012'
EXPECTED = 'QOIAXEWMCFLGVNBPKDJSRUHTY'
STATUS = 'passed_same_PRG_native_completion_with_reporting_limits'


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--driver-report', type=Path, required=True)
    parser.add_argument('--title-proof', type=Path, required=True)
    parser.add_argument('--postgame-proof', type=Path, required=True)
    parser.add_argument('--postgame-title', type=Path, required=True)
    parser.add_argument('--evidence-out', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=WORKSPACE / 'SpaceTaxi-UltimateMenu-source-release.zip')
    args = parser.parse_args()
    require(not args.evidence_out.exists(), 'Use a fresh evidence output directory')
    packed = ROOT / 'build/SpaceTaxi-Ultimate.dali.prg'
    raw = ROOT / 'build/SpaceTaxi-Ultimate.prg'
    source = ROOT / 'SpaceTaxi-Standalone.asm'
    ph, rh, sh = (sha(p.read_bytes()) for p in (packed, raw, source))
    require(not re.search(r'^\s*\.(?:include|incbin|binary)\b', source.read_text(), re.M | re.I), 'ASM needs external inputs')
    driver = json.loads(args.driver_report.read_bytes())
    title = json.loads(args.title_proof.read_bytes())
    post = json.loads(args.postgame_proof.read_bytes())
    require(driver['status'] == 'failed', 'This evidence mode requires the preserved failed driver report')
    require(driver['candidate_sha256'] == ph and driver['ending_reached'], 'Wrong game or no genuine ending')
    require(''.join(x['module'] for x in driver['levels']) == EXPECTED and len(driver['levels']) == 25, 'Missing native levels')
    for name in ('candidate_unchanged', 'producer_unchanged', 'loaded_host_sources_unchanged'):
        require(driver[name] is True, 'Native source identity failed: ' + name)
    require(driver['emulator_close']['process_closed'], 'Original VICE still running')
    for name in ('menu_commit_flags', 'natural_start_flags'):
        require(len(driver[name]) == 14 and all(value == 0 for value in driver[name].values()), 'Trainers not all OFF: ' + name)
    require(driver['disk_guard_condition'] == '(@cpu:$0001 & $02) != $00', 'Wrong original bank-aware guards')
    require(title['status'].startswith('passed'), 'Title source audit failed')
    for name, digest in title['source_bindings'].items():
        require(sha(Path(name).read_bytes()) == digest, 'Title audit binding changed: ' + name)
    for proof in (title, post):
        require(proof['source_bindings'][str(args.driver_report.resolve())] == sha(args.driver_report.read_bytes()), 'Evidence belongs to another driver report')
        require(proof['source_bindings'][str((args.driver_report.parent / 'timeout-native.vsf').resolve())] == sha((args.driver_report.parent / 'timeout-native.vsf').read_bytes()), 'Evidence belongs to another snapshot')
    require(post['status'].startswith('passed'), 'Postgame title continuation failed')
    # The postgame schema is deliberately explicit and independently inspectable.
    require(post['schema'] == 'SpaceTaxi.postgame-title-continuation.v1', 'Wrong postgame-only schema')
    require(post['restored_ram_and_cpu_exact'] is True and post['initial_registers']['PC'] == 0x42d2, 'Wrong postgame initial state')
    require(post['source_bindings'][str(packed)] == ph, 'Postgame candidate mismatch')
    require(post['title_checkpoint']['start'] == 0x47e4 and post['title_checkpoint']['hits'] >= 33, 'Actual title loop not reached')
    require(post['title_animation_engine_changed'] is True and all(x['title_cells_equal_original'] for x in post['title_samples']), 'Title identity or animation failed')
    require(post['sources_unchanged'] is True, 'Postgame sources changed')
    for name, digest in post['source_bindings'].items():
        require(sha(Path(name).read_bytes()) == digest, 'Postgame binding changed: ' + name)
    require(post['emulator_close']['process_closed'], 'Postgame VICE still running')
    require(post['source_snapshot_sha256'] == sha((args.driver_report.parent / 'timeout-native.vsf').read_bytes()), 'Wrong continuation snapshot')
    guards = post['disk_guards_this_session_only']
    require(len(guards) == 2 and sorted((g['start'], g['end']) for g in guards) == [(0xffd5, 0xffd5), (0xffd8, 0xffd8)], 'Missing postgame guards')
    require(all(g['hits'] == 0 for g in guards), 'Mapped ROM disk call in postgame continuation')
    producer = args.postgame_proof.parent.parent / 'qualify_ending_title_continuation_v1.py'
    require(driver['disk_guard_condition'] in producer.read_text(), 'Wrong postgame guard bank condition')
    require(args.postgame_title.resolve() == (args.postgame_proof.parent / 'final-title.png').resolve(), 'Use the producer final-title capture')
    require(sha(args.postgame_title.read_bytes()) == '6a1863d1587443f62eac07a184c840eb2922687c21279caa582ea83eca114dc2', 'Reviewed final title capture changed')

    files = {}
    for name in ('SpaceTaxi-Standalone.asm', 'Assemble.cmd', 'RunVICE.cmd', 'RunVICE8580.cmd', 'README.txt', 'HOOKS.txt', 'MINI_TAXI.txt', 'BUGFIX_AUDIT.txt'):
        files['UltimateMenu/' + name] = (ROOT / name).read_bytes()
    files['UltimateMenu/build/' + packed.name] = packed.read_bytes()
    files['UltimateMenu/build/' + raw.name] = raw.read_bytes()
    proofs = [
        ('byte-verification', ROOT / 'build/byte-verification.json', 'dali_prg_sha256', ph),
        ('menu-no', ANALYSIS / 'native-menu/clean-fcf7-no-01/qualification.json', 'prg_sha256', ph),
        ('menu-yes', ANALYSIS / 'native-menu/clean-fcf7-yes-01/qualification.json', 'prg_sha256', ph),
        ('refill-skip', ANALYSIS / 'native-menu/clean-fcf7-qualification-summary.json', 'candidate_sha256', ph),
        ('secret-utilities', ANALYSIS / 'utility-native/fcf7-final-complete-qualification.json', 'candidate_sha256', ph),
        ('literal-build', ANALYSIS / 'release-audit/final-cpu-fcf7/literal-standalone-qualification.json', 'candidate_packed_sha256', ph),
        ('menu-cpu', ANALYSIS / 'release-audit/final-cpu-fcf7/qualification-v2.json', 'candidate_sha256', rh),
        ('stage-dali-cpu', ANALYSIS / 'release-audit/final-cpu-fcf7/stage-depack-qualification.json', 'packed_candidate_sha256', ph),
        ('trainers-cpu', ANALYSIS / 'release-audit/final-cpu-fcf7/emitted-extras-qualification.json', 'packed_candidate_sha256', ph),
    ]
    receipts = []
    for label, path, key, expected in proofs:
        payload = path.read_bytes()
        proof = json.loads(payload)
        require(proof['status'].startswith('passed') and proof[key] == expected, 'Invalid same-PRG proof: ' + label)
        if label == 'literal-build':
            require(proof['candidate_raw_sha256'] == rh and proof['literal_source_sha256'] == sh, 'Standalone identity mismatch')
        target = 'evidence/' + label + '.json'
        files[target] = payload
        receipts.append({'report': target, 'sha256': sha(payload), 'status': proof['status']})
    cleanup = ANALYSIS / 'release-audit'
    cm = json.loads((cleanup / 'release-audit-manifest.json').read_bytes())
    require(cm['status'].startswith('passed'), 'Cleanup audit incomplete')
    require(cm['candidate']['packed_sha256'] == ph and cm['candidate']['raw_sha256'] == rh, 'Cleanup game mismatch')
    require(cm['protected_inventory_count'] == 665 and cm['protected_inventory_changed'] == 0, 'Original/WIP inventory changed')
    for name, digest in cm['report_hashes'].items():
        payload = (cleanup / name).read_bytes()
        require(sha(payload) == digest, 'Cleanup proof changed: ' + name)
        files['evidence/cleanup/' + name] = payload
    for name in ('release-audit-manifest.json', 'RELEASE-AUDIT.md'):
        files['evidence/cleanup/' + name] = (cleanup / name).read_bytes()

    for index, code in enumerate(EXPECTED, 1):
        name = f'level-{index:02d}-{code}.png'
        files['evidence/full-playthrough/' + name] = (args.driver_report.parent / name).read_bytes()
    files['evidence/full-playthrough/natural-ending.png'] = (args.driver_report.parent / 'natural-ending.png').read_bytes()
    files['evidence/full-playthrough/final-title.png'] = args.postgame_title.read_bytes()
    files['evidence/full-playthrough/native-title-initialization.png'] = (args.driver_report.parent / 'timeout-native.png').read_bytes()
    files['evidence/original-driver-report.json'] = args.driver_report.read_bytes()
    files['evidence/title-source-audit.json'] = args.title_proof.read_bytes()
    files['evidence/postgame-title-continuation.json'] = args.postgame_proof.read_bytes()
    derived = {
        'status': 'passed_native_gameplay_and_separate_postgame_title',
        'candidate_sha256': ph, 'observed_sequence': EXPECTED,
        'levels': driver['levels'], 'ending_reached': True, 'returned_to_title': True,
        'emulator_close': driver['emulator_close'],
        'candidate_unchanged': True, 'producer_unchanged': True, 'loaded_host_sources_unchanged': True,
        'original_driver_status': 'failed', 'original_driver_report_sha256': sha(args.driver_report.read_bytes()),
        'native_title_evidence': 'Original title initialization, exact title screen and call stack in original timeout snapshot.',
        'postgame_title_evidence': 'Separate snapshot continuation after all gameplay; genuine title loop reached and owned VICE closed.',
        'postgame_snapshot_restore_is_not_part_of_gameplay': True,
        'cumulative_native_disk_guard_counts': None,
        'disk_guard_limit': 'Native ROM LOAD/SAVE checkpoints were installed, but cumulative hits were not collected before the final driver failure. Zero is not inferred.',
        'postgame_disk_guards': guards,
        'input_class': driver['input_class'],
        'limitations': driver['limitations'] + ['Final driver wait failed; the failed report is preserved.', 'Cumulative native LOAD/SAVE checkpoint totals are unavailable.', 'Title-loop completion was verified by a separate post-game-only continuation.'],
    }
    files['evidence/full-playthrough.json'] = (json.dumps(derived, indent=2) + '\n').encode()
    manifest = {
        'status': STATUS, 'packed_bytes': packed.stat().st_size, 'packed_sha256': ph,
        'raw_sha256': rh, 'literal_source_sha256': sh,
        'foreign_game_code_or_assets_in_build': False, 'full_playthrough_sequence': EXPECTED,
        'full_playthrough_report_sha256': sha(files['evidence/full-playthrough.json']),
        'cumulative_native_disk_guard_counts': 'unavailable_not_inferred_zero',
        'qualification_limits': derived['limitations'] + ['Physical C64 not tested.', 'Reference trainer scopes are not claimed to match exactly.', 'Custom recordings and edited scores are not saved to disk.'],
        'receipts': receipts,
        'files': [{'file': name, 'bytes': len(payload), 'sha256': sha(payload)} for name, payload in sorted(files.items())],
    }
    files['release-manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    files['START_HERE.txt'] = (
        'SPACE TAXI - ORIGINAL-ONLY ONE-FILE TRAINER MENU RELEASE\n\n'
        'Play: UltimateMenu/build/SpaceTaxi-Ultimate.dali.prg\n'
        'Build: UltimateMenu/SpaceTaxi-Standalone.asm with Assemble.cmd\n'
        'Only the literal ASM, Assemble.cmd, external 64tass and Dali are needed.\n'
        'Override tool paths with SPACETAXI_64TASS / SPACETAXI_DALI.\n\n'
        'Menu YES starts continuous effects active; NO disables their hotkeys.\n'
        'C= refills once per press. Top-left LEFT ARROW skips a cabbie turn.\n'
        'Both actions require their menu permissions. See README.txt.\n\n'
        'The same PRG cleared all25 levels and reached the original ending/title\n'
        'through ordinary input with trainers OFF. VICE is closed.\n'
        'The final driver wait failed; its original failed report is preserved.\n'
        'A separate post-game-only continuation verified the title loop.\n'
        'Old cumulative disk-checkpoint totals are unavailable, not claimed zero.\n'
        'Read evidence/full-playthrough.json and release-manifest.json.\n'
    ).encode()
    manifest['start_here_sha256'] = sha(files['START_HERE.txt'])
    files['release-manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    args.evidence_out.mkdir(parents=True)
    (args.evidence_out / 'qualification.json').write_bytes(files['evidence/full-playthrough.json'])
    (args.evidence_out / 'release-manifest.json').write_bytes(files['release-manifest.json'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, payload in sorted(files.items()):
            archive.writestr(name, payload)
    with zipfile.ZipFile(args.output) as archive:
        require(archive.testzip() is None and set(archive.namelist()) == set(files), 'ZIP integrity failed')
        require(all(archive.read(name) == payload for name, payload in files.items()), 'ZIP payload differs')
    result = {'status': STATUS, 'zip': str(args.output.resolve()), 'bytes': args.output.stat().st_size, 'sha256': sha(args.output.read_bytes())}
    (args.evidence_out / 'archive.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
