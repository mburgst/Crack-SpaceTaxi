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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--full-report', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=WORKSPACE / 'SpaceTaxi-UltimateMenu-source-release.zip')
    args = parser.parse_args()
    packed = ROOT / 'build/SpaceTaxi-Ultimate.dali.prg'
    raw = ROOT / 'build/SpaceTaxi-Ultimate.prg'
    packed_hash, raw_hash = sha(packed.read_bytes()), sha(raw.read_bytes())
    source = ROOT / 'SpaceTaxi-Standalone.asm'
    assert not re.search(r'^\s*\.(?:include|incbin|binary)\b', source.read_text(), re.MULTILINE | re.IGNORECASE)
    report = json.loads(args.full_report.read_text())
    assert report['status'] == 'passed', 'Full playthrough has not passed'
    assert report['candidate_sha256'] == packed_hash, 'Playthrough belongs to another PRG'
    assert report['observed_sequence'] == EXPECTED
    assert report['ending_reached'] and report['returned_to_title']
    assert report['candidate_unchanged'] and report['producer_unchanged']
    assert report['emulator_close']['process_closed']
    assert all(item['hits'] == 0 for item in report['disk_guards'])
    proofs = [
        ('byte-verification', ROOT / 'build/byte-verification.json', 'dali_prg_sha256'),
        ('menu-no', ANALYSIS / 'native-menu/candidate-no-05/qualification.json', 'prg_sha256'),
        ('menu-yes', ANALYSIS / 'native-menu/candidate-yes-02/qualification.json', 'prg_sha256'),
        ('refill-skip', ANALYSIS / 'native-menu/actions-qualification-summary.json', 'candidate_sha256'),
        ('secret-utilities', ANALYSIS / 'utility-native/final-qualification.json', 'candidate_sha256'),
        ('literal-build', ANALYSIS / 'menu-cpu/literal-standalone-qualification.json', 'candidate_packed_sha256'),
    ]
    files = {}
    for name in ['SpaceTaxi-Standalone.asm', 'Assemble.cmd', 'RunVICE.cmd', 'RunVICE8580.cmd',
                 'README.txt', 'HOOKS.txt', 'MINI_TAXI.txt', 'BUGFIX_AUDIT.txt']:
        files['UltimateMenu/' + name] = (ROOT / name).read_bytes()
    for path in [raw, packed]:
        files['UltimateMenu/build/' + path.name] = path.read_bytes()
    receipts = []
    for label, path, key in proofs:
        payload = path.read_bytes()
        proof = json.loads(payload)
        assert proof['status'].startswith('passed'), label
        assert proof[key] == packed_hash, label + ' belongs to another PRG'
        target = 'evidence/' + label + '.json'
        files[target] = payload
        receipts.append({'report': target, 'sha256': sha(payload), 'status': proof['status']})
        if label == 'literal-build':
            assert proof['candidate_raw_sha256'] == raw_hash
            assert proof['literal_source_sha256'] == sha(source.read_bytes())
    files['evidence/full-playthrough.json'] = args.full_report.read_bytes()
    for path in sorted(args.full_report.parent.glob('level-*.png')):
        files['evidence/full-playthrough/' + path.name] = path.read_bytes()
    for name in ['natural-ending.png', 'final-title.png']:
        path = args.full_report.parent / name
        assert path.exists(), name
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
        assert archive.testzip() is None
        assert set(archive.namelist()) == set(files)
        assert all(archive.read(name) == payload for name, payload in files.items())
    summary = {'zip': str(args.output), 'bytes': args.output.stat().st_size,
               'sha256': sha(args.output.read_bytes()), 'manifest': manifest}
    (ROOT / 'build/menu-release-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({key: summary[key] for key in ['zip', 'bytes', 'sha256']}))


if __name__ == '__main__':
    main()
