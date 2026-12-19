"""Seal the independently implemented custom-demo successor after qualification.

This producer is deliberately inert without --seal. It never overwrites a release.
It validates the original accepted archive and the caller-pinned final artifacts,
keeps predecessor qualification under an explicitly historical evidence directory,
and creates a self-contained literal-ASM build package. Native game qualification
must already be complete before invoking it; this is a packaging check only.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = 'SpaceTaxi-Ultimate-CustomDemos-2026-10-18'
BASE_NAME = 'SpaceTaxi-Ultimate-Final-2026-10-17-complete'
BASE_ZIP = ROOT / (BASE_NAME + '.zip')
BASE_SHA = 'bb2e9225845d37fce5ff8ca73aeabebdf188145c29815f6be8d712d57149b57f'
SOURCE = ROOT / 'UltimateCustomDemos'
STAGE = ROOT / 'Releases' / NAME
ARCHIVE = ROOT / (NAME + '.zip')
HISTORY = 'evidence/history/baseline-20261017'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(Path(path).read_bytes())


def encoded(value):
    return (json.dumps(value, indent=2) + '\n').encode('utf-8')


def disk_contents(image):
    assert len(image) == 174848, 'Expected a clean 35-track D64.'
    def sectors(track):
        return 21 if track <= 17 else 19 if track <= 24 else 18 if track <= 30 else 17
    def block(track, sector):
        assert 1 <= track <= 35 and 0 <= sector < sectors(track)
        offset = (sum(sectors(t) for t in range(1, track)) + sector) * 256
        return image[offset:offset+256]
    files, used, directory = {}, {(18, 0)}, set()
    track, sector = 18, 1
    while track:
        assert (track, sector) not in used, 'Cyclic/crosslinked directory.'
        used.add((track, sector)); directory.add((track, sector))
        data = block(track, sector)
        for slot in range(8):
            entry = data[slot*32:(slot+1)*32]
            if not entry[2]:
                continue
            assert entry[2] == 0x82, 'Expected a closed PRG entry.'
            name = entry[5:21].rstrip(b'\xa0').decode('ascii')
            assert name not in files
            file_track, file_sector = entry[3:5]
            payload, chain = bytearray(), []
            while file_track:
                assert (file_track, file_sector) not in used, 'Cyclic/crosslinked PRG.'
                used.add((file_track, file_sector)); chain.append((file_track, file_sector))
                fragment = block(file_track, file_sector)
                file_track, file_sector = fragment[:2]
                if not file_track:
                    assert 2 <= file_sector <= 255
                payload.extend(fragment[2:] if file_track else fragment[2:file_sector+1])
            assert len(chain) == int.from_bytes(entry[30:32], 'little') == math.ceil(len(payload)/254)
            files[name] = bytes(payload)
        track, sector = data[:2]
    bam = block(18, 0)
    assert bam[:3] == bytes([18, 1, 0x41])
    allocated, free = set(), 0
    for track in range(1, 36):
        bits = int.from_bytes(bam[track*4+1:track*4+4], 'little')
        assert bits >> sectors(track) == 0
        count = sum(bool(bits & (1 << n)) for n in range(sectors(track)))
        assert count == bam[track*4]
        if track != 18:
            free += count
        allocated.update((track, n) for n in range(sectors(track)) if not bits & (1 << n))
    assert allocated == used, 'Orphan allocation or BAM error.'
    return files, free


README = '''SPACE TAXI - OPTIONAL CUSTOM DEMOS
18 October 2026

Run Run.cmd to play the supplied D64 in VICE. Build.cmd reproduces the game,
separate documentation reader and fresh three-file D64 from the literal ASM
sources. Assemble.cmd builds only the raw and Dali-packed game PRGs. The
root prebuilt artifacts stay intact; new builds go into build/. An existing
different build disk is backed up before replacement.

The game source is SpaceTaxi-Standalone.asm. It contains all game code and
assets literally, with no include files, binary imports, original disk or
network dependency. External tools required to rebuild are 64tass 1.60.3243,
Bitbreaker's Dali 0.3.5, and VICE c1541 for the D64. Build.cmd has the local
tool paths and supports SPACETAXI_64TASS, SPACETAXI_DALI and SPACETAXI_C1541.

The trainer menu opens before the original title. UP/DOWN selects, SPACE
changes, RETURN accepts; joystick port 2 uses UP/DOWN, LEFT/RIGHT and FIRE.
YES starts a trainer active and permits its hotkey. NO disables both effect
and hotkey. LEFT ARROW beside 1 skips a turn; Commodore/F7 refills fuel when
permitted. TRAINER_OPTIONS.txt describes the other options and controls.

All 25 levels, music, sprites, speech, original demos and ending remain inside
the one-file game. Optional custom demo files are described in CUSTOM_DEMOS.txt.
Their absence never makes a level or the original demos unavailable.
CUSTOM_DEMOS_TECHNICAL.txt documents memory lifetimes, validation and hooks.
The clean supplied D64 intentionally contains no custom demo recordings:
  SPACE TAXI       one-file runnable game
  TAXI DOCS        separate reader
  TAXI-HISCORES    original blank score seed
Recordings are created at runtime only when a writable boot device is present.

Any used gameplay cheat permanently disqualifies that game/all cabbies from
score entry and saving, including after switching it off. A new clean game
can qualify again. RESET SCORES persists the cleared normal table even after
cheating. Missing score files or failed writes keep the game usable in RAM.

Load the separate reader with LOAD"TAXI DOCS",8,1 then RUN. Cursor keys scroll
or flip pages; F1/F3 flip pages, 0..9 selects topics, Q or RUN/STOP returns to
BASIC. The updated reader includes optional custom-demo instructions and
failure/fallback behavior. Its current tests are under evidence/current/.

Current qualification is CUSTOM_DEMO_IO_QUALIFICATION.txt/.json and the
corresponding evidence/current/ receipts and captures. Read those for exact
native test scope and declared fixtures. Earlier all 25/Mystery/ending and
score-policy qualification belongs to the accepted 17October predecessor
and is kept separately under evidence/history/baseline-20261017/. It does
not claim a new full playthrough of this changed game.

All game assets come from the user's supplied original. Optional demo I/O,
validation and UI compaction are independently implemented. No other group's
game code, patches, graphics or demo files are release inputs. VICE checks
are emulator evidence, not physical C64/sd2iec hardware qualification.

SHA256SUMS.txt and RELEASE_MANIFEST.json bind this package. Historical paths
in test receipts are provenance, not build dependencies. Native test producers
retain their workspace imports; the standalone game/reader build does not.
'''

CUSTOM_DEMOS = '''SPACE TAXI - OPTIONAL CUSTOM DEMO FILES
18 October 2026

The original recorder is retained. From the original title, joystick DOWN
opens Instructions. Enable EASY SECRET MENU in setup, press * in Instructions,
and choose 1 RECORD YOUR OWN DEMO. At WHICH SCREEN, press H, S, T or M.
Fly using the original controls. Finishing/crashing the recorded turn returns
through the original completion path and attempts to save that screen's demo.

Optional PRG names are TAXI-DEMO-H, TAXI-DEMO-M, TAXI-DEMO-S, TAXI-DEMO-T.
Each is the original $0902 recording format: a two-byte PRG load header and
bounded control/count pairs. Files are read as data through standard KERNAL
channels, with explicit header, pair, value and buffer-length validation.
An invalid, incomplete or oversized stream falls back to the embedded demo.
Playback has an independent end bound, so even a valid recording ending in
ordinary flight cannot run past its file into neighboring RAM.

Attract mode checks the matching optional file when it prepares H/M/S/T.
A missing file uses the original embedded stream. The program and every level
remain fully playable when launched directly without a D64 or drive attached.
The device is the startup KERNAL boot device 8..30; other values disable I/O.

Saving overwrites only the matching custom-demo file and uses the recorder's
bounded actual length. Missing devices, write protection, full media and other
I/O errors return to the game. The four embedded original demos stay immutable.
A failed save does not promise persistence. Standard DOS overwrite is not an
atomic transaction; a failed replacement can leave an absent or partial file.
Missing or invalid streams use embedded playback. A partial stream that ends
on complete valid pairs can play that bounded prefix safely; this original
pair format has no expected-length field or checksum to identify such a prefix.

RESET DEMO FILES in setup attempts to scratch all four optional custom-demo
names, then clears the original recording mode and demo-unlock counters.
It does not scratch TAXI-HISCORES or any unrelated file. If the medium is
read-only or offline, its files may remain and become available again later.
With no optional files the four built-in demos are used automatically.

Recordings are independent of score persistence. Existing clean-run eligibility
and the original demo/recording trainer bypass are retained. Keep writable
media mounted to retain recordings or clean highscores.

The native qualification report states the exact tested devices/backends and
failure fixtures. No physical sd2iec hardware or timing claim is made.
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seal', action='store_true', help='Create the new stage and ZIP only after all qualifications pass.')
    parser.add_argument('--disk', type=Path, default=SOURCE/'build/SpaceTaxi-Ultimate.d64')
    parser.add_argument('--game-sha256', required=True)
    parser.add_argument('--disk-sha256', required=True)
    parser.add_argument('--qualification-json', type=Path, required=True)
    parser.add_argument('--qualification-txt', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, action='append', default=[])
    args = parser.parse_args()
    assert not STAGE.exists() and not ARCHIVE.exists(), 'Preserve existing releases; never overwrite.'
    assert file_sha(BASE_ZIP) == BASE_SHA
    game = SOURCE/'build/SpaceTaxi-Ultimate.dali.prg'
    raw = SOURCE/'build/SpaceTaxi-Ultimate.prg'
    standalone = SOURCE/'SpaceTaxi-Standalone.asm'
    assert file_sha(game) == args.game_sha256
    assert file_sha(args.disk) == args.disk_sha256
    report_bytes = args.qualification_json.read_bytes()
    report = json.loads(report_bytes)
    assert report['status'] == 'passed'
    assert args.game_sha256 in report_bytes.decode('utf-8'), 'Current qualification must bind the packed game.'
    assert args.disk_sha256 in report_bytes.decode('utf-8'), 'Current qualification must bind the D64.'
    assert args.qualification_txt.is_file()
    disk_files, free = disk_contents(args.disk.read_bytes())
    assert set(disk_files) == {'SPACE TAXI', 'TAXI DOCS', 'TAXI-HISCORES'}
    assert disk_files['SPACE TAXI'] == game.read_bytes()
    assert disk_files['TAXI-HISCORES'] == (ROOT/'D64/hiscores-taxi.prg').read_bytes()
    assert disk_files['TAXI DOCS'] == (SOURCE/'DocumentationReader/build/SpaceTaxi-Docs.dali.prg').read_bytes()
    assert not re.search(r'^\s*\.(?:include|binary)\b', standalone.read_text(encoding='utf-8'), re.M)
    assert standalone.is_file() and raw.is_file()
    if not args.seal:
        print(json.dumps({'status':'ready_to_seal_when_authorized_by_root', 'stage':str(STAGE),
                          'archive':str(ARCHIVE), 'game_sha256':args.game_sha256,
                          'disk_sha256':args.disk_sha256, 'disk_blocks_free':free}, indent=2))
        return

    entries = {}
    def put(relative, data):
        name = PurePosixPath(relative)
        assert not name.is_absolute() and '..' not in name.parts
        key = name.as_posix()
        assert key not in entries, 'Duplicate package destination: '+key
        entries[key] = data

    # Work from the immutable accepted archive, never a player's mutable D64.
    with zipfile.ZipFile(BASE_ZIP) as baseline:
        assert baseline.testzip() is None
        for member in baseline.namelist():
            if member.endswith('/'):
                continue
            relative = PurePosixPath(member).relative_to(BASE_NAME).as_posix()
            assert '..' not in PurePosixPath(relative).parts
            if relative in ('Build.cmd','Assemble.cmd','Run.cmd','TAXI-HISCORES.prg','HIGHSCORES.txt'):
                data = baseline.read(member)
                if relative == 'Run.cmd':
                    data = data.replace(b'echo Highscores are saved to this D64; keep the extracted folder writable.',
                                        b'echo Scores and optional custom demos use this D64; keep the folder writable.')
                put(relative, data)
            elif relative.startswith(('evidence/','reports/','release-tools/')) or relative.endswith(('_QUALIFICATION.txt','_QUALIFICATION.json')) or relative in ('README.txt','RELEASE_MANIFEST.json','SHA256SUMS.txt','TRAINER_OPTIONS.txt','HOOKS.txt','DocumentationReader/QUALIFICATION.json'):
                put(HISTORY+'/'+relative, baseline.read(member))
        trainer = baseline.read(BASE_NAME+'/TRAINER_OPTIONS.txt').decode('utf-8')
        old = ('recording mode; four original embedded demo streams remain immutable. Custom\n'
               'recordings are not saved as external files.')
        replacement = ('recording mode and attempts to remove TAXI-DEMO-H/M/S/T; four original\n'
                       'embedded demo streams remain immutable. CUSTOM_DEMOS.txt describes saving,\n'
                       'loading, failure fallback and reset details.')
        assert old in trainer
        trainer = trainer.replace(old, replacement)
        marker = '\nEVIDENCE SCOPE\n'
        assert marker in trainer
        trainer = trainer.split(marker)[0] + marker + (
            'The current successor is qualified by CUSTOM_DEMO_IO_QUALIFICATION.txt/json.\n'
            'Earlier trainer, full-playthrough and score-policy reports under\n'
            'evidence/history/baseline-20261017 describe the accepted predecessor.\n'
            'No unchanged-code or prior test claim substitutes for current native checks.\n')
        put('TRAINER_OPTIONS.txt', trainer.encode('utf-8'))

    for relative, source in [('SpaceTaxi-Standalone.asm',standalone),
                             ('SpaceTaxi-Ultimate.prg',raw),
                             ('SpaceTaxi-Ultimate.dali.prg',game),
                             ('SpaceTaxi-Ultimate.d64',args.disk)]:
        put(relative, source.read_bytes())
    put('README.txt', README.encode('utf-8'))
    put('CUSTOM_DEMOS.txt', CUSTOM_DEMOS.encode('utf-8'))
    put('CUSTOM_DEMOS_TECHNICAL.txt',(SOURCE/'CUSTOM_DEMOS_TECHNICAL.txt').read_bytes())
    for source in sorted((SOURCE/'DocumentationReader').rglob('*')):
        if source.is_file() and source.suffix.lower() not in ('.listing','.pyc') and '__pycache__' not in source.parts:
            put('DocumentationReader/'+source.relative_to(SOURCE/'DocumentationReader').as_posix(),source.read_bytes())
    put('CUSTOM_DEMO_IO_QUALIFICATION.json', report_bytes)
    put('CUSTOM_DEMO_IO_QUALIFICATION.txt', args.qualification_txt.read_bytes())
    for name in ('SpaceTaxi.labels','menu.labels','demo-io.labels','byte-verification.json','provenance.json','SpaceTaxi.map'):
        source = SOURCE/'build'/name
        if source.exists():
            put('evidence/current/build/'+name, source.read_bytes())
    omitted = {}
    for index, directory in enumerate(args.evidence or [HERE]):
        directory = directory.resolve()
        prefix = 'evidence/current/'+(directory.name if directory != HERE.resolve() else 'custom-demo-io')
        for source in sorted(directory.rglob('*')):
            if not source.is_file():
                continue
            relative = source.relative_to(directory)
            path = prefix+'/'+relative.as_posix()
            reason = None
            if '__pycache__' in relative.parts or any('clean extraction' in p.lower() for p in relative.parts):
                reason = 'Temporary cache or duplicate clean extraction.'
            elif source.name == Path(__file__).name or source.name.startswith('package-result'):
                reason = 'Producer is included once under release-tools; archive result is external.'
            elif source.suffix.lower() in ('.vsf','.d64','.prg','.raw','.bin','.dali','.zip','.pyc'):
                reason = 'Temporary binary fixture; pristine final artifacts and reports are shipped separately.'
            elif source.name.endswith('vice.log') or source.name == 'trajectory.jsonl':
                reason = 'Large verbose trace; compact receipts and normal-close evidence are retained.'
            elif source.stat().st_size > 8*1024*1024:
                reason = 'Large diagnostic; identity retained here.'
            if reason:
                omitted[path] = {'bytes':source.stat().st_size,'sha256':file_sha(source),'reason':reason}
            else:
                put(path, source.read_bytes())
    put('evidence/current/OMITTED_FILES.json', encoded(omitted))
    put('release-tools/package_custom_demos.py', Path(__file__).read_bytes())
    put('reports/README.txt', (
        'CURRENT: ../CUSTOM_DEMO_IO_QUALIFICATION.txt/.json and evidence/current/.\n'
        'HISTORIC: evidence/history/baseline-20261017 contains predecessor reports,\n'
        'captures and manifests. Their old game/disk hashes are intentionally\n'
        'unchanged and do not qualify the modified custom-demo successor.\n'
        'The supplied documentation reader has been updated for optional demos;\n'
        'its new qualification is under evidence/current/custom-demo-io/reader/.\n').encode('utf-8'))
    labels_text = (SOURCE/'build/SpaceTaxi.labels').read_text(encoding='utf-8')
    labels = {m[2]:int(m[1],16) for line in labels_text.splitlines()
              if (m:=re.match(r'al ([\da-f]+) \.(\w+)',line))}
    important = ['DemoIO','DemoOperation','DemoReadValid','DemoStatus','DemoEnd',
                 'DemoPlaybackFrame','RecordingFrame','MemoryLoadLevel',
                 'CompactTextSeries','CompactCreditsEnd','CompactSecretEnd',
                 'ScoreDevice','ScoreTainted','TrainerPermissions']
    hooks = ('CURRENT CUSTOM-DEMO HOOKS AND STATE\n\n'
             '$48F8 -> DemoPlaybackFrame, bounded original pair decoding\n'
             '$4924 -> RecordingFrame, bounded original recording\n'
             '$4962 -> optional custom-demo SAVE, then original $498C cleanup\n'
             'MemoryLoadLevel -> optional READ or original embedded fallback\n'
             'Setup RESET DEMO FILES -> optional scratch of four demo names\n\n')
    hooks += '\n'.join(name+': $'+format(labels[name],'04X') for name in important)+'\n'
    hooks += '\nAll exact emitted addresses are in evidence/current/build/SpaceTaxi.labels.\n'
    put('HOOKS.txt', hooks.encode('utf-8'))
    current_files = {name:{'bytes':len(data),'sha256':sha(data)} for name,data in sorted(entries.items())}
    core_names = ['SpaceTaxi-Standalone.asm','SpaceTaxi-Ultimate.prg','SpaceTaxi-Ultimate.dali.prg',
                  'SpaceTaxi-Ultimate.d64','TAXI-HISCORES.prg','DocumentationReader/SpaceTaxi-Docs.asm',
                  'DocumentationReader/build/SpaceTaxi-Docs.dali.prg','Build.cmd','Assemble.cmd','Run.cmd']
    manifest = {'format_version':1,'name':NAME,'date':'2026-10-18',
                'source_provenance':'Supplied original game only; independent demo I/O and UI compaction.',
                'predecessor_archive':BASE_NAME+'.zip','predecessor_archive_sha256':BASE_SHA,
                'current_qualification':'CUSTOM_DEMO_IO_QUALIFICATION',
                'historical_evidence_directory':HISTORY,'disk_blocks_free':free,
                'disk_files':{n:{'bytes':len(d),'sha256':sha(d)} for n,d in disk_files.items()},
                'optional_runtime_files':['TAXI-DEMO-H','TAXI-DEMO-M','TAXI-DEMO-S','TAXI-DEMO-T'],
                'optional_demo_files_intentionally_absent_at_distribution':True,
                'core_pins':{name:current_files[name]['sha256'] for name in core_names},
                'manifest_excludes':['RELEASE_MANIFEST.json','SHA256SUMS.txt'],'files':current_files}
    put('RELEASE_MANIFEST.json', encoded(manifest))
    put('SHA256SUMS.txt', ('\n'.join(sha(data)+'  '+name for name,data in sorted(entries.items()))+'\n').encode('utf-8'))
    STAGE.mkdir(parents=True)
    for name,data in entries.items():
        target = STAGE/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    with zipfile.ZipFile(ARCHIVE,'x',zipfile.ZIP_DEFLATED,9) as archive:
        for name,data in sorted(entries.items()):
            info = zipfile.ZipInfo(NAME+'/'+name,(2026,10,18,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info,data)
    with zipfile.ZipFile(ARCHIVE) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(set(archive.namelist())) == len(entries)
        for name,data in entries.items():
            assert archive.read(NAME+'/'+name) == data == (STAGE/name).read_bytes()
    assert file_sha(BASE_ZIP) == BASE_SHA
    result = {'status':'passed_packaging_only','archive':str(ARCHIVE),'archive_bytes':ARCHIVE.stat().st_size,
              'archive_sha256':file_sha(ARCHIVE),'stage':str(STAGE),'members':len(entries),
              'packed_game_sha256':args.game_sha256,'disk_sha256':args.disk_sha256,
              'qualification_json_sha256':sha(report_bytes),'predecessor_preserved':True,
              'producer_sha256':file_sha(__file__),
              'verified_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (HERE/'package-result.json').write_bytes(encoded(result))
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
