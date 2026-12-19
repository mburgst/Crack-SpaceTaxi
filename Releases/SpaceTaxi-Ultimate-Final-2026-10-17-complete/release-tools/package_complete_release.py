"""Add the latest immutable fresh-build/playthrough evidence to a new release."""
import datetime
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OLD_NAME = 'SpaceTaxi-Ultimate-Final-2026-10-17'
NAME = OLD_NAME + '-complete'
OLD_ZIP = PROJECT / (OLD_NAME + '.zip')
ARCHIVE = PROJECT / (NAME + '.zip')
STAGE = PROJECT / 'Releases' / NAME
LATEST = PROJECT / 'Analysis/extracted-release-playthrough-20261017'
PREFIX = 'evidence/extracted-release-playthrough'
OLD_SHA = '6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return digest(Path(path).read_bytes())


def encoded(data):
    return (json.dumps(data, indent=2) + '\n').encode('utf-8')


def put(name, data):
    path = STAGE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def main():
    assert not STAGE.exists() and not ARCHIVE.exists(), 'Preserve existing releases.'
    assert sha(OLD_ZIP) == OLD_SHA
    latest_report = json.loads((LATEST / 'QUALIFICATION_REPORT.json').read_bytes())
    assert latest_report['status'] == 'passed'
    assert latest_report['release_archive_sha256'] == OLD_SHA
    assert latest_report['text_report_sha256'] == sha(LATEST / 'QUALIFICATION_REPORT.txt')
    for name, expected in latest_report['evidence_receipts_sha256'].items():
        assert sha(LATEST / name) == expected, name
    assert latest_report['completed_levels'] == 25
    assert latest_report['Mystery_completed_naturally']
    assert latest_report['highscore']['all250_bytes_saved_and_reloaded']
    assert latest_report['highscore']['visible_original_UI_verified']

    STAGE.mkdir(parents=True)
    with zipfile.ZipFile(OLD_ZIP) as old:
        assert old.testzip() is None
        raw_names = [n for n in old.namelist() if not n.endswith('/')]
        assert len(raw_names) == len(set(raw_names)) == 223
        for raw_name in raw_names:
            relative = PurePosixPath(raw_name).relative_to(OLD_NAME)
            assert '..' not in relative.parts
            put(relative.as_posix(), old.read(raw_name))

    old_manifest = json.loads((STAGE / 'RELEASE_MANIFEST.json').read_bytes())
    for name, pin in old_manifest['files'].items():
        assert (STAGE / name).stat().st_size == pin['bytes'] and sha(STAGE / name) == pin['sha256'], name
    for name in ('RELEASE_MANIFEST.json', 'SHA256SUMS.txt', 'README.txt', 'reports/README.txt'):
        put('evidence/history/pre-complete-' + name.replace('/', '-'), (STAGE / name).read_bytes())

    included, omitted, screenshots = {}, {}, []
    for source in sorted(LATEST.rglob('*')):
        if not source.is_file():
            continue
        relative = source.relative_to(LATEST)
        if 'clean extraction' in relative.parts or '__pycache__' in relative.parts:
            continue
        name = relative.as_posix()
        reason = None
        if source.name == 'trajectory.jsonl':
            reason = 'Large native trajectory; exact identity and complete comparison results retained in the independent audit.'
        elif source.suffix.lower() == '.vsf':
            reason = 'Temporary keyboard matrix/ending observation snapshot; not a report or screenshot.'
        elif source.suffix.lower() == '.d64':
            reason = 'Mutable score test disk; clean final D64 and score persistence receipts are included.'
        elif source.name.endswith('vice.log'):
            reason = 'Verbose emulator log; qualification and normal-close lifecycle receipts are included.'
        info = {'bytes': source.stat().st_size, 'sha256': sha(source)}
        if reason:
            omitted[name] = dict(info, reason=reason)
        else:
            put(PREFIX + '/' + name, source.read_bytes())
            included[name] = info
            if source.suffix.lower() == '.png':
                screenshots.append(name)
    assert len(screenshots) == 38
    assert sum(n.startswith('full-d64-01/level-') for n in screenshots) == 25
    assert 'full-d64-01/natural-ending.png' in screenshots
    assert 'saved-score-ui/native-01/reloaded-highscores-stable.png' in screenshots
    labels = LATEST / 'clean extraction' / OLD_NAME / 'build/SpaceTaxi.labels'
    assert sha(labels) == '3c6512cb22b1bc3cac55679c095829232ba5470501b48c4581d781815c7d895a'
    put(PREFIX + '/rebuilt/SpaceTaxi.labels', labels.read_bytes())
    put(PREFIX + '/OMITTED_FILES.json', encoded({
        'scope': 'Latest fresh extraction evidence only; clean extraction duplicate tree and Python bytecode caches are not copied.',
        'files': omitted,
    }))
    put(PREFIX + '/SCREENSHOTS.json', encoded({'count': 38, 'files': {name: included[name] for name in screenshots}}))
    for extension in ('txt', 'json'):
        put('EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION.' + extension,
            (LATEST / ('QUALIFICATION_REPORT.' + extension)).read_bytes())

    note = '''LATEST FRESH RELEASE EXTRACTION / FULL PLAYTHROUGH
17 October 2026

EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION.txt/.json is the latest test report.
It covers a new extraction of the previously sealed final release, running
its packaged Build.cmd in a clean directory, then completing all 25 levels
including Mystery and the original ending in native PAL VICE 3.10.
CODEX $1032.82, Shift 4 was saved, reloaded through true1541 in a fresh process,
and visibly confirmed in the original score UI in another fresh process.
The independent audit passed 3,435,861 comparisons over 88,099 observations.
All monitors stayed hidden and all three VICE processes closed normally.

All 38 new native screenshots are in:
  evidence/extracted-release-playthrough/full-d64-01/
  evidence/extracted-release-playthrough/saved-score-ui/native-01/
SCREENSHOTS.json lists their exact hashes. All 25 level captures, Mystery,
the ending, earned name entry and reloaded score screen are included.
The same evidence directory contains original reports, native receipts,
independent audits, lifecycle receipts, build log and test producers.
The four earlier root qualification report pairs and their evidence remain.

This complete ZIP changes packaging/documentation only. The tested D64,
packed PRG, standalone ASM, build scripts, reader and blank score seed retain
their exact qualified bytes. The root D64 starts with the original blank
score table; the test's earned score is evidence, not a preloaded score.

The latest reports are preserved byte-for-byte, including original paths
and the SHA256 of the previously tested 223-file ZIP:
  6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917
That is the predecessor archive identity. It is not the identity of this
new, expanded evidence archive. Its manifest/checksums and README are retained
under evidence/history/pre-complete-*. The current inventory is the root
RELEASE_MANIFEST.json and SHA256SUMS.txt. Core runtime/source hashes are equal.
Historical workspace paths/imports are evidence and are not build dependencies.
The EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION root pair is an exact copy
of evidence/extracted-release-playthrough/QUALIFICATION_REPORT.txt/.json.
Relative paths in those receipts resolve within that evidence directory;
their recorded absolute workspace paths are intentionally unchanged.

Large native trajectories, temporary snapshots, mutable score-test disks,
duplicate clean extraction folders and verbose VICE logs are omitted.
OMITTED_FILES.json records individual omitted diagnostic identities. All
latest reports, 38 screenshots and normal-close lifecycle receipts are kept.
No new emulator run was needed to add evidence; no hardware claim is made.
'''
    put('reports/LATEST_EXTRACTED_RELEASE.txt', note.encode('utf-8'))
    readme = (STAGE / 'README.txt').read_text(encoding='utf-8')
    readme = readme.replace('The three root qualification TXT/JSON report pairs cover the same exact',
                            'The qualification TXT/JSON report pairs cover the same exact')
    readme += '''
LATEST COMPLETE EVIDENCE PACKAGE
Read EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION.txt for the newest clean
extraction, rebuild, all25/Mystery/ending and earned-score SAVE/reload/UI test.
All 38 latest native screenshots and full supporting receipts are under
evidence/extracted-release-playthrough/. All earlier reports are retained.
reports/LATEST_EXTRACTED_RELEASE.txt explains the evidence and predecessor
archive identity. The game, source, scripts and docs are unchanged.
'''
    put('README.txt', readme.encode('utf-8'))
    index = (STAGE / 'reports/README.txt').read_bytes()
    put('reports/README.txt', ('''LATEST ADDITION
See ../EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION.txt/.json and
LATEST_EXTRACTED_RELEASE.txt for the newest fresh ZIP extraction/rebuild,
full25/Mystery/ending, saved score reload/UI and all 38 screenshots.
The earlier qualification scopes below remain valid and are preserved.

''').encode('utf-8') + index)

    update = {
        'status': 'passed_packaging_evidence_update',
        'date': '2026-10-17',
        'predecessor_archive': OLD_ZIP.name,
        'predecessor_archive_sha256': OLD_SHA,
        'latest_report_sha256': sha(STAGE / 'EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION.txt'),
        'latest_report_json_sha256': sha(STAGE / 'EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION.json'),
        'latest_original_evidence_files_copied': included,
        'latest_screenshots': len(screenshots),
        'core_pins_unchanged': old_manifest['core_pins'],
        'all_previous_reports_and_evidence_preserved': True,
        'source_runtime_build_script_or_documentation_program_changes': False,
        'producer_sha256': sha(__file__),
    }
    put('reports/COMPLETE_PACKAGE_UPDATE.json', encoded(update))
    put('release-tools/package_complete_release.py', Path(__file__).read_bytes())
    for name, expected in old_manifest['core_pins'].items():
        assert sha(STAGE / name) == expected, name
    for name in ('Build.cmd', 'Assemble.cmd', 'Run.cmd', 'DocumentationReader/Build.cmd', 'DocumentationReader/SpaceTaxi-Docs.asm'):
        assert sha(STAGE / name) == old_manifest['files'][name]['sha256'], name

    manifest = {
        'format_version': 1,
        'name': NAME,
        'date': '2026-10-17',
        'source_provenance': old_manifest['source_provenance'],
        'predecessor_archive_sha256': OLD_SHA,
        'core_pins': old_manifest['core_pins'],
        'reports': old_manifest['reports'] + ['EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION'],
        'latest_screenshot_count': 38,
        'manifest_excludes': ['RELEASE_MANIFEST.json', 'SHA256SUMS.txt'],
        'files': {},
    }
    for source in sorted(STAGE.rglob('*')):
        if source.is_file():
            name = source.relative_to(STAGE).as_posix()
            if name not in manifest['manifest_excludes']:
                manifest['files'][name] = {'bytes': source.stat().st_size, 'sha256': sha(source)}
    put('RELEASE_MANIFEST.json', encoded(manifest))
    checksums = {name: pin['sha256'] for name, pin in manifest['files'].items()}
    checksums['RELEASE_MANIFEST.json'] = sha(STAGE / 'RELEASE_MANIFEST.json')
    put('SHA256SUMS.txt', ('\n'.join(value + '  ' + name for name, value in sorted(checksums.items())) + '\n').encode('utf-8'))
    with zipfile.ZipFile(ARCHIVE, 'x', zipfile.ZIP_DEFLATED, 9) as archive:
        for source in sorted(STAGE.rglob('*')):
            if source.is_file():
                info = zipfile.ZipInfo(NAME + '/' + source.relative_to(STAGE).as_posix(), (2026, 10, 17, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, source.read_bytes())
    with zipfile.ZipFile(ARCHIVE) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert len(names) == len(set(names)) == len(manifest['files']) + 2
        for name in names:
            relative = PurePosixPath(name).relative_to(NAME)
            assert '..' not in relative.parts
            assert archive.read(name) == (STAGE / relative).read_bytes(), name
    assert sha(OLD_ZIP) == OLD_SHA
    result = {
        'status': 'passed',
        'verified_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'archive': str(ARCHIVE),
        'archive_bytes': ARCHIVE.stat().st_size,
        'archive_sha256': sha(ARCHIVE),
        'members': len(names),
        'manifest_sha256': sha(STAGE / 'RELEASE_MANIFEST.json'),
        'latest_screenshots': 38,
        'predecessor_preserved_sha256': sha(OLD_ZIP),
        'all_member_CRCs_and_bytes_verified': True,
        'runtime_source_scripts_and_reader_unchanged': True,
    }
    (HERE / 'package-update.json').write_bytes(encoded(result))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
