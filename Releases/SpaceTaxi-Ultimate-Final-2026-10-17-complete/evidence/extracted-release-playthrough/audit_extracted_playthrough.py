"""Read-only independent audit of a NEW full VICE run from a fresh ZIP extraction.

Reuses the prior independently reviewed pure trajectory, original provenance,
disk-chain/BAM and hidden-lifecycle checks. No emulator is launched, and no
extracted file, release ZIP, native receipt or D64 is modified. The only output
is a new audit JSON outside the extracted release. Prior native reports are not
used as evidence that this new native playthrough took place.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import re
import sys
import traceback
import zipfile

ROOT = Path(r'C:/C64/Source/Space_Taxi')
HERE = Path(__file__).resolve().parent
ARCHIVE = ROOT / 'SpaceTaxi-Ultimate-Final-2026-10-17.zip'
ZIP_SHA = '6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917'
EXTRACTED = HERE / 'clean extraction/SpaceTaxi-Ultimate-Final-2026-10-17'
PREVIOUS_AUDITOR = ROOT / 'Analysis/updated-d64-playthrough-20261017/audit_updated_full_playthrough.py'
PREVIOUS_AUDITOR_SHA = '5e669aed8300faaaf0b486077f66887191b41a39cb2c7ccfd6dd8c5b9063a50c'
PRODUCER = HERE / 'play_rebuilt_disk.py'
BUILD_RECEIPT = HERE / 'extraction-and-build.json'
FROZEN = HERE / 'independent-frozen-bindings.json'


def sha(path):
    d = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            d.update(block)
    return d.hexdigest()


def import_previous():
    assert sha(PREVIOUS_AUDITOR) == PREVIOUS_AUDITOR_SHA
    spec = importlib.util.spec_from_file_location('previous_readonly_full_auditor', PREVIOUS_AUDITOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def audit_clean_build(frozen):
    assert sha(ARCHIVE) == ZIP_SHA
    assert EXTRACTED.is_dir()
    members = {}
    prefix = 'SpaceTaxi-Ultimate-Final-2026-10-17/'
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        names = z.namelist()
        assert len(names) == len(set(names)) == 223
        for item in z.infolist():
            assert not item.is_dir() and item.filename.startswith(prefix)
            rel = Path(item.filename[len(prefix):])
            assert not rel.is_absolute() and '..' not in rel.parts
            target = EXTRACTED / rel
            expected = hashlib.sha256(z.read(item)).hexdigest()
            assert sha(target) == expected, ('Extracted member changed', str(rel))
            members[str(rel).replace('\\', '/')] = expected
    assert sha(BUILD_RECEIPT) == frozen['build_receipt_sha256']
    build = json.loads(BUILD_RECEIPT.read_text())
    assert build['status'] == 'passed'
    assert build['release_zip_sha256'] == ZIP_SHA
    assert Path(build['extraction_folder']).resolve() == EXTRACTED.resolve()
    assert build['clean_new_folder'] is build['no_preexisting_game_build_directory'] is True
    assert build['extracted_original_files_unchanged_after_build'] is True
    assert build['uses_only_packaged_sources_and_installed_tools'] is True
    assert build['exit_code'] == 0 and build['build_command'] == ['cmd.exe', '/d', '/c', 'Build.cmd']
    assert sha(HERE / 'fresh-extracted-build.log') == build['build_log_sha256']
    assert sha(PRODUCER) == frozen['producer_sha256']
    assert frozen['archive_sha256'] == ZIP_SHA
    assert Path(frozen['extracted_root']).resolve() == EXTRACTED.resolve()
    output_pins = {
        'build/SpaceTaxi-Ultimate.prg': '5da18d16d5f6e859ed07a770fe3f0a2d7a4786dcb203162068ef97a3add4635e',
        'build/SpaceTaxi-Ultimate.dali.prg': 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
        'build/SpaceTaxi-Ultimate.d64': '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
        'DocumentationReader/build/SpaceTaxi-Docs.dali.prg': '1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9',
        'build/SpaceTaxi.labels': '3c6512cb22b1bc3cac55679c095829232ba5470501b48c4581d781815c7d895a',
        'SpaceTaxi-Standalone.asm': '8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222',
    }
    for rel, pin in output_pins.items():
        assert sha(EXTRACTED / rel) == pin, ('Rebuilt file differs', rel)
        if rel in build['outputs']:
            assert build['outputs'][rel] == {'bytes': (EXTRACTED / rel).stat().st_size, 'sha256': pin}
    assert sha(EXTRACTED / 'evidence/current/build/menu.labels') == 'a62fa8a7966d12c45b4b2f65037049c1f6c75b2663547cbb59ca05ae6a9b9507'
    def labels(path):
        return {m[2]: int(m[1], 16) for line in path.read_text().splitlines()
                if (m := re.fullmatch(r'al ([0-9a-f]+) \.(\w+)', line.strip()))}
    current_labels = labels(EXTRACTED / 'build/SpaceTaxi.labels')
    historical_labels = labels(EXTRACTED / 'evidence/current/build/SpaceTaxi.labels')
    assert current_labels == historical_labels and len(current_labels) == 1046
    assert not (EXTRACTED / 'generated').exists(), 'Standalone build unexpectedly generated game inputs'
    source = (EXTRACTED / 'SpaceTaxi-Standalone.asm').read_text()
    assert '.include' not in source and '.binary' not in source and '.incbin' not in source
    assert sha(EXTRACTED / 'SpaceTaxi-Ultimate.d64') == output_pins['build/SpaceTaxi-Ultimate.d64']
    return {
        'sealed_archive': str(ARCHIVE), 'archive_sha256': ZIP_SHA,
        'archive_CRC_all_members_passed': True, 'all_extracted_archive_members_unchanged': len(members),
        'extracted_root': str(EXTRACTED), 'member_sha256': members,
        'fresh_build_receipt': str(BUILD_RECEIPT),
        'fresh_build_receipt_sha256': sha(BUILD_RECEIPT),
        'freshly_rebuilt_output_sha256': output_pins,
        'fresh_main_labels_all_1046_symbols_equal_packaged_runtime_labels': True,
        'standalone_ASM_no_external_includes_or_binary_inputs': True,
        'tested_source_disk_is_fresh_build_output': True,
    }


def audit(folder):
    frozen_bytes = FROZEN.read_bytes()
    frozen = json.loads(frozen_bytes)
    provenance = audit_clean_build(frozen)
    old = import_previous()
    old.PINNED_SOURCES = frozen['native_source_bindings']
    assert old.PINNED_SOURCES[str(PRODUCER.relative_to(ROOT)).replace('\\', '/')] == frozen['producer_sha256']
    receipt = folder / 'qualification.json'
    source_bytes = receipt.read_bytes()
    report = json.loads(source_bytes)
    assert report['status'] == 'passed', ('New native run incomplete', report['status'])
    assert report['sources_unchanged'] is True
    assert report['release_package_sha256'] == ZIP_SHA
    assert report['extraction_and_build_sha256'] == frozen['build_receipt_sha256']
    assert Path(report['freshly_rebuilt_disk_source']).resolve() == (EXTRACTED / 'build/SpaceTaxi-Ultimate.d64').resolve()
    assert report['new_full_playthrough_of_rebuilt_release'] is True
    assert report['candidate_sha256'] == old.PRG_SHA and report['final_d64_sha256'] == old.D64_SHA
    actual_bindings = {old.absolute(k): v for k, v in report['source_bindings'].items()}
    expected_bindings = {(ROOT / k).resolve(): v for k, v in frozen['native_source_bindings'].items()}
    assert actual_bindings == expected_bindings, 'New producer source bindings differ from frozen bindings'
    for path, pin in expected_bindings.items():
        assert sha(path) == pin, ('Native source changed', path)
    for rel, pin in {**old.PINNED_HELPERS, **old.PINNED_PROVENANCE}.items():
        assert sha(ROOT / rel) == pin, ('Retained original provenance/helper changed', rel)
    result = {
        'status': 'auditing', 'scope': __doc__, 'audit_producer_sha256': sha(__file__),
        'frozen_bindings_sha256': hashlib.sha256(frozen_bytes).hexdigest(),
        'new_native_receipt': str(receipt.resolve()), 'native_receipt_sha256': sha(receipt),
        'new_native_producer_sha256': frozen['producer_sha256'],
        'clean_extraction_and_build': provenance,
    }
    result['original_provenance'] = old.audit_original_provenance()
    assert result['original_provenance']['raw_prg_sha256'] == sha(EXTRACTED / 'build/SpaceTaxi-Ultimate.prg')
    result['original_provenance']['fresh_rebuilt_raw_PRG_identical_to_original_audited_raw_PRG'] = True
    result['trajectory'] = old.audit_trajectory(folder / 'trajectory.jsonl', report)
    result['levels_and_endpoints'] = old.audit_exits(report)
    result['earned_highscore'] = old.audit_name_and_score(report)
    original = EXTRACTED / 'build/SpaceTaxi-Ultimate.d64'
    working = old.absolute(report['working_disk'])
    assert working == (folder / 'SpaceTaxi-Ultimate-played.d64').resolve()
    assert sha(working) == report['played_disk_sha256'] and sha(original) == old.D64_SHA
    seed = old.inspect_disk(original)['files'][b'TAXI-HISCORES']
    assert report['cold_boot']['table'] == seed[2:].hex()
    result['disk_persistence'] = old.verify_saved_scores(original, working, report['earned_table'])
    sessions = report['sessions']
    assert len(sessions) == 2 and sessions[0]['owned_pid'] != sessions[1]['owned_pid']
    result['lifecycles'] = [old.audit_lifecycle(folder / name, s, working)
        for name, s in zip(('vice.lifecycle.jsonl', 'reload-vice.lifecycle.jsonl'), sessions)]
    names = ['title.png', 'trainer-menu.png', 'standard-shift.png', 'natural-ending.png',
             'earned-highscore-entry.png', 'earned-highscore-name.png', 'final-title.png',
             'cold-reload-title.png', 'cold-reload-menu.png']
    names += [f'level-{n:02}-{m}.png' for n, m in enumerate(old.SEQUENCE, 1)]
    images = {}
    for name in names:
        image = folder / name
        assert image.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n'
        images[name] = sha(image)
    result['new_native_screenshot_sha256'] = images
    assert FROZEN.read_bytes() == frozen_bytes and receipt.read_bytes() == source_bytes
    assert sha(original) == old.D64_SHA and sha(working) == report['played_disk_sha256']
    result['status'] = 'passed_independent_fresh_ZIP_rebuild_full25_Mystery_ending_native_SAVE_and_fresh_true1541_reload'
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder', type=Path, required=True)
    p.add_argument('--receipt', type=Path)
    a = p.parse_args()
    target = a.receipt or a.folder / 'independent-audit.json'
    try:
        result = audit(a.folder.resolve())
    except BaseException as e:
        result = {'status': 'failed_or_native_run_incomplete', 'scope': __doc__,
                  'audit_producer_sha256': sha(__file__), 'error': str(e),
                  'traceback': traceback.format_exc()}
    target.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'receipt': str(target), 'error': result.get('error')}), flush=True)
    return 0 if result['status'].startswith('passed_') else 1


if __name__ == '__main__':
    sys.exit(main())
