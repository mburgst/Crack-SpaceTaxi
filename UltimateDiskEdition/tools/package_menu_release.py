"""Package the literal-source release only after the same PRG's full run passes."""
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


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--full-report', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=WORKSPACE / 'SpaceTaxi-UltimateMenu-source-release.zip')
    args = parser.parse_args()
    packed = ROOT / 'build/SpaceTaxi-Ultimate.dali.prg'
    raw = ROOT / 'build/SpaceTaxi-Ultimate.prg'
    packed_hash, raw_hash = sha(packed.read_bytes()), sha(raw.read_bytes())
    source = ROOT / 'SpaceTaxi-Standalone.asm'
    require(not re.search(r'^\s*\.(?:include|incbin|binary)\b', source.read_text(), re.MULTILINE | re.IGNORECASE), 'Literal ASM has external inputs')
    report = json.loads(args.full_report.read_text())
    require(report['status'] == 'passed', 'Full playthrough has not passed')
    require(report['candidate_sha256'] == packed_hash, 'Playthrough belongs to another PRG')
    require(report['observed_sequence'] == EXPECTED and len(report['levels']) == 25, 'Missing standard-shift levels')
    require(report['ending_reached'] and report['returned_to_title'], 'Ending/title path incomplete')
    require(report['candidate_unchanged'] and report['producer_unchanged'], 'Candidate/producer changed during run')
    require(report['loaded_host_sources_unchanged'], 'Loaded host sources changed')
    require(report['emulator_close']['process_closed'], 'Owned VICE is still running')
    guards = report['disk_guards']
    require(len(guards) == 2 and sorted((item['start'], item['end']) for item in guards) == [(0xffd5, 0xffd5), (0xffd8, 0xffd8)], 'Missing LOAD/SAVE guards')
    require(all(item['hits'] == 0 for item in guards), 'Mapped disk entry was called')
    require(report['disk_guard_condition'] == '(@cpu:$0001 & $02) != $00', 'Wrong bank-aware disk guard')
    proofs = [
        ('byte-verification', ROOT / 'build/byte-verification.json', 'dali_prg_sha256', packed_hash),
        ('menu-no', ANALYSIS / 'native-menu/clean-fcf7-no-01/qualification.json', 'prg_sha256', packed_hash),
        ('menu-yes', ANALYSIS / 'native-menu/clean-fcf7-yes-01/qualification.json', 'prg_sha256', packed_hash),
        ('refill-skip', ANALYSIS / 'native-menu/clean-fcf7-qualification-summary.json', 'candidate_sha256', packed_hash),
        ('secret-utilities', ANALYSIS / 'utility-native/fcf7-final-complete-qualification.json', 'candidate_sha256', packed_hash),
        ('literal-build', ANALYSIS / 'release-audit/final-cpu-fcf7/literal-standalone-qualification.json', 'candidate_packed_sha256', packed_hash),
        ('menu-cpu', ANALYSIS / 'release-audit/final-cpu-fcf7/qualification-v2.json', 'candidate_sha256', raw_hash),
        ('stage-dali-cpu', ANALYSIS / 'release-audit/final-cpu-fcf7/stage-depack-qualification.json', 'packed_candidate_sha256', packed_hash),
        ('trainers-cpu', ANALYSIS / 'release-audit/final-cpu-fcf7/emitted-extras-qualification.json', 'packed_candidate_sha256', packed_hash),
    ]
    files = {}
    for name in ['SpaceTaxi-Standalone.asm', 'Assemble.cmd', 'RunVICE.cmd', 'RunVICE8580.cmd',
                 'README.txt', 'HOOKS.txt', 'MINI_TAXI.txt', 'BUGFIX_AUDIT.txt']:
        files['UltimateMenu/' + name] = (ROOT / name).read_bytes()
    for path in [raw, packed]:
        files['UltimateMenu/build/' + path.name] = path.read_bytes()
    receipts = []
    for label, path, key, expected_hash in proofs:
        payload = path.read_bytes()
        proof = json.loads(payload)
        require(proof['status'].startswith('passed'), label + ' has not passed')
        require(proof[key] == expected_hash, label + ' belongs to another PRG')
        target = 'evidence/' + label + '.json'
        files[target] = payload
        receipts.append({'report': target, 'sha256': sha(payload), 'status': proof['status']})
        if label == 'literal-build':
            require(proof['candidate_raw_sha256'] == raw_hash, 'Literal build raw PRG mismatch')
            require(proof['literal_source_sha256'] == sha(source.read_bytes()), 'Literal source changed')
    files['evidence/full-playthrough.json'] = args.full_report.read_bytes()
    cleanup_folder = ANALYSIS / 'release-audit'
    cleanup_manifest = json.loads((cleanup_folder / 'release-audit-manifest.json').read_bytes())
    require(cleanup_manifest['status'].startswith('passed'), 'Cleanup/provenance audit incomplete')
    require(cleanup_manifest['candidate']['packed_sha256'] == packed_hash and cleanup_manifest['candidate']['raw_sha256'] == raw_hash, 'Cleanup audit belongs to another PRG')
    require(cleanup_manifest['protected_inventory_count'] == 665 and cleanup_manifest['protected_inventory_changed'] == 0, 'Protected input inventory changed')
    for name, digest in cleanup_manifest['report_hashes'].items():
        payload = (cleanup_folder / name).read_bytes()
        require(sha(payload) == digest, 'Cleanup proof changed: ' + name)
        files['evidence/cleanup/' + name] = payload
    files['evidence/cleanup/release-audit-manifest.json'] = (cleanup_folder / 'release-audit-manifest.json').read_bytes()
    files['evidence/cleanup/RELEASE-AUDIT.md'] = (cleanup_folder / 'RELEASE-AUDIT.md').read_bytes()
    for path in sorted(args.full_report.parent.glob('level-*.png')):
        files['evidence/full-playthrough/' + path.name] = path.read_bytes()
    for name in ['natural-ending.png', 'final-title.png']:
        path = args.full_report.parent / name
        require(path.exists(), 'Missing ending capture: ' + name)
        files['evidence/full-playthrough/' + name] = path.read_bytes()
    manifest = {
        'status': 'passed_same_PRG_full_playthrough_and_standalone_build',
        'packed_bytes': packed.stat().st_size,
        'packed_sha256': packed_hash,
        'raw_sha256': raw_hash,
        'literal_source_sha256': sha(source.read_bytes()),
        'original_disk_sha256': '456b8124f50e785c4679ef2f7c105f7b44dafb973403e8f22dbdff45ca37659a',
        'original_main_sha256': '8c3e6d225e25a28114fadf06cd67f9f56ad0851a3288b06c24126df345a86398',
        'foreign_game_code_or_assets_in_build': False,
        'full_playthrough_sequence': EXPECTED,
        'full_playthrough_report_sha256': sha(args.full_report.read_bytes()),
        'qualification_limits': ['VICE emulator qualification; physical C64 not tested.',
                                 'Reference trainer scopes are not claimed to match exactly.',
                                 'Custom recordings and edited scores are not saved to disk.'],
        'receipts': receipts,
        'files': [{'file': name, 'bytes': len(payload), 'sha256': sha(payload)}
                  for name, payload in sorted(files.items())],
    }
    files['release-manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    files['START_HERE.txt'] = (
        'SPACE TAXI - ORIGINAL-ONLY ONE-FILE TRAINER MENU RELEASE\n\n'
        'Load UltimateMenu/build/SpaceTaxi-Ultimate.dali.prg to play.\n'
        'Compile UltimateMenu/SpaceTaxi-Standalone.asm using Assemble.cmd.\n'
        'The ASM contains every required byte; no binary/include inputs are needed.\n'
        'Assembler and Dali tool paths may be overridden with SPACETAXI_64TASS\n'
        'and SPACETAXI_DALI. The tools themselves are not bundled.\n\n'
        'Menu YES starts continuous effects active; NO disables their hotkeys.\n'
        'C= refills fuel once per press. Top-left LEFT ARROW skips a cabbie turn.\n'
        'Both actions require their menu permissions. See UltimateMenu/README.txt\n'
        'for all controls, independent secret features, and precise trainer scopes.\n\n'
        'The same packed PRG cleared all25 standard-shift levels, ending and title\n'
        'through ordinary joystick input with trainers off in hidden PAL VICE.\n'
        'See release-manifest.json and evidence/. VICE was closed afterwards.\n'
    ).encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, payload in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2026, 10, 13, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, payload)
    with zipfile.ZipFile(args.output) as archive:
        require(archive.testzip() is None, 'Archive CRC failure')
        require(set(archive.namelist()) == set(files), 'Archive member mismatch')
        require(all(archive.read(name) == payload for name, payload in files.items()), 'Archive payload mismatch')
    summary = {'zip': str(args.output), 'bytes': args.output.stat().st_size,
               'sha256': sha(args.output.read_bytes()), 'manifest': manifest}
    (ROOT / 'build/menu-release-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({key: summary[key] for key in ['zip', 'bytes', 'sha256']}))


if __name__ == '__main__':
    main()
