"""Independent read-only release/extraction/build/disk audit. No build or VICE."""
from pathlib import Path, PurePosixPath
import hashlib, json, math, re, stat, zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = 'SpaceTaxi-Ultimate-Final-2026-10-17'
ARCHIVE = ROOT / (NAME + '.zip')
FOLDER = HERE / 'clean extraction' / NAME
ZIP_SHA = '6a89afb00c73618f7afd6f1a9e6563c2eb235350ad41b8b310e533fe80eac917'
PINS = {
    'SpaceTaxi-Standalone.asm': '8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222',
    'Assemble.cmd': '29a311068b54199f3b62efe04fb2348f2b703bf7df434f3274b6c2656dac4848',
    'Build.cmd': '6d63c2de816bf39ac68b4118d64774f574bfca46b11002afc524191cc95054f1',
    'Run.cmd': '0cd6eb1f921799479cfee1d718ef01d233cee8694c376bfd92e6e5883e68ec3b',
    'TAXI-HISCORES.prg': '80b8cfc8f8af9d5fd121ddafc79873afb48ff260b708015dc0567e1c775416e9',
    'SpaceTaxi-Ultimate.dali.prg': 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
    'SpaceTaxi-Ultimate.d64': '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
    'DocumentationReader/build/SpaceTaxi-Docs.dali.prg': '1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9',
    'build/SpaceTaxi-Ultimate.prg': '5da18d16d5f6e859ed07a770fe3f0a2d7a4786dcb203162068ef97a3add4635e',
    'build/SpaceTaxi-Ultimate.dali.prg': 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
    'build/SpaceTaxi-Ultimate.d64': '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def file_sha(path):
    return digest(Path(path).read_bytes())

def disk_audit(path):
    """Independently read all allocation bits, directory and PRG sector chains."""
    image = path.read_bytes()
    assert len(image) == 174848
    track_lengths = [0] + [21] * 17 + [19] * 7 + [18] * 6 + [17] * 5
    track_start = [0] * 36
    for track in range(2, 36):
        track_start[track] = track_start[track - 1] + track_lengths[track - 1] * 256

    def sector(track, number):
        assert 1 <= track <= 35 and 0 <= number < track_lengths[track], (track, number)
        index = track_start[track] + number * 256
        return image[index:index + 256]

    bam = sector(18, 0)
    assert bam[:3] == bytes((18, 1, 65))
    allocated = set()
    free_per_track = []
    for track in range(1, 36):
        offset = track * 4
        bits = int.from_bytes(bam[offset + 1:offset + 4], 'little')
        assert not bits >> track_lengths[track]
        free = {number for number in range(track_lengths[track]) if bits & (1 << number)}
        assert len(free) == bam[offset], ('bad BAM count', track)
        free_per_track.append(len(free))
        allocated.update((track, number) for number in range(track_lengths[track]) if number not in free)

    occupied = {(18, 0)}
    entries = []
    current = (18, 1)
    directory_sectors = []
    while current[0]:
        assert current not in occupied, ('directory cycle/overlap', current)
        occupied.add(current)
        directory_sectors.append(current)
        block = sector(*current)
        for slot in range(8):
            entry = block[slot * 32:(slot + 1) * 32]
            if entry[2] == 0:
                continue
            assert entry[2] == 0x82, ('not closed PRG', entry[2])
            name = entry[5:21].rstrip(b'\xa0').decode('ascii')
            entries.append((name, (entry[3], entry[4]), int.from_bytes(entry[30:32], 'little')))
        current = tuple(block[:2])

    sources = {
        'SPACE TAXI': FOLDER / 'build/SpaceTaxi-Ultimate.dali.prg',
        'TAXI DOCS': FOLDER / 'DocumentationReader/build/SpaceTaxi-Docs.dali.prg',
        'TAXI-HISCORES': FOLDER / 'TAXI-HISCORES.prg',
    }
    assert [name for name, _, _ in entries] == list(sources)
    files = []
    for name, pointer, expected_blocks in entries:
        payload = bytearray()
        chain = []
        while pointer[0]:
            assert pointer not in occupied, ('crosslink/cycle', name, pointer)
            occupied.add(pointer)
            chain.append(pointer)
            block = sector(*pointer)
            next_pointer = tuple(block[:2])
            if next_pointer[0]:
                payload.extend(block[2:])
            else:
                assert 2 <= next_pointer[1] <= 255
                payload.extend(block[2:next_pointer[1] + 1])
            pointer = next_pointer
        assert len(chain) == expected_blocks == math.ceil(len(payload) / 254)
        assert payload == sources[name].read_bytes(), name
        files.append({'name': name, 'bytes': len(payload), 'blocks': len(chain),
                      'sha256': digest(payload), 'sector_chain': chain,
                      'exactly_matches_fresh_build_input': True})
    assert occupied == allocated, {'orphans': sorted(allocated - occupied), 'used_but_free': sorted(occupied - allocated)}
    assert sum(free_per_track[:17] + free_per_track[18:]) == 460
    seed = sources['TAXI-HISCORES'].read_bytes()
    assert len(seed) == 252 and seed[:2] == b'\x89\x4a'
    assert seed == (ROOT / 'D64/hiscores-taxi.prg').read_bytes()
    return {'bytes': len(image), 'sha256': digest(image), 'files': files,
            'directory_sectors': directory_sectors, 'BAM_counts_and_bits_match': True,
            'no_orphan_or_crosslinked_sectors': True, 'free_blocks_excluding_directory_track': 460,
            'original_250_byte_blank_score_seed_exact': True}

def main():
    receipt_path = HERE / 'extraction-and-build.json'
    build = json.loads(receipt_path.read_bytes())
    assert build['status'] == 'passed' and build['exit_code'] == 0
    assert build['clean_new_folder'] and build['no_preexisting_game_build_directory']
    assert Path(build['extraction_folder']).resolve() == FOLDER.resolve()
    assert file_sha(ARCHIVE) == ZIP_SHA == build['release_zip_sha256']
    assert file_sha(HERE / 'fresh-extracted-build.log') == build['build_log_sha256']
    with zipfile.ZipFile(ARCHIVE) as archive:
        assert archive.testzip() is None
        records = archive.infolist()
        assert len(records) == 223
        assert len({entry.filename for entry in records}) == 223
        assert len({entry.filename.casefold() for entry in records}) == 223
        archive_files = {}
        for entry in records:
            parts = PurePosixPath(entry.filename)
            assert not parts.is_absolute() and '..' not in parts.parts and parts.parts[0] == NAME
            assert not entry.is_dir()
            assert not stat.S_ISLNK(entry.external_attr >> 16)
            relative = '/'.join(parts.parts[1:])
            archive_files[relative] = archive.read(entry)
        manifest = json.loads(archive_files['RELEASE_MANIFEST.json'])
        assert len(manifest['files']) == 221
        assert set(manifest['files']) == set(archive_files) - {'RELEASE_MANIFEST.json', 'SHA256SUMS.txt'}
        for name, binding in manifest['files'].items():
            data = archive_files[name]
            assert len(data) == binding['bytes'] and digest(data) == binding['sha256'], name
        lines = archive_files['SHA256SUMS.txt'].decode().splitlines()
        checksums = {}
        for line in lines:
            match = re.fullmatch(r'([0-9a-f]{64})  (.+)', line)
            assert match
            checksum, name = match.groups()
            assert name not in checksums
            checksums[name] = checksum
        assert len(checksums) == 222 and set(checksums) == set(archive_files) - {'SHA256SUMS.txt'}
        assert all(digest(archive_files[name]) == checksum for name, checksum in checksums.items())
        archive_hashes = {name: digest(data) for name, data in archive_files.items()}
        assert archive_hashes == build['extracted_files'], 'Pre-build extraction snapshot differs from ZIP'
        for name, data in archive_files.items():
            assert (FOLDER / name).read_bytes() == data, ('packaged file changed after build', name)
        assert not any(name.startswith('build/') for name in archive_files)

    pinned = {}
    for name, expected in PINS.items():
        path = FOLDER / name
        assert file_sha(path) == expected, name
        pinned[name] = {'bytes': path.stat().st_size, 'sha256': expected}
    for name in ('SpaceTaxi-Standalone.asm', 'DocumentationReader/SpaceTaxi-Docs.asm'):
        assert not re.search(r'(?im)^\s*\.(?:include|incbin|binary)\b', (FOLDER / name).read_text()), name
    assert (FOLDER / 'build/SpaceTaxi-Ultimate.d64').read_bytes() == (FOLDER / 'SpaceTaxi-Ultimate.d64').read_bytes()
    assert (FOLDER / 'build/SpaceTaxi-Ultimate.dali.prg').read_bytes() == (FOLDER / 'SpaceTaxi-Ultimate.dali.prg').read_bytes()
    tools = [Path(r'C:\C64\Tools\64tass-1.60.3243\64tass.exe'),
             Path(r'C:\C64\Tools\dali035-win_x64\dali035.exe'),
             Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\c1541.exe')]
    report = {
        'status': 'passed_independent_extraction_fresh_build_and_disk_integrity_audit',
        'scope': 'Fresh ZIP extraction and emitted build packaging only. Gameplay qualification is separate.',
        'date': '2026-10-17', 'producer_sha256': file_sha(__file__),
        'archive': str(ARCHIVE), 'archive_bytes': ARCHIVE.stat().st_size, 'archive_sha256': ZIP_SHA,
        'archive_CRC_test_passed': True, 'ZIP_members_verified': 223,
        'manifest_payloads_verified': 221, 'SHA256SUMS_entries_verified': 222,
        'prebuild_extraction_snapshot_all_archive_members_exact': True,
        'prebuild_new_folder_and_no_game_build_directory_attested_by_build_receipt': True,
        'postbuild_all_223_packaged_files_still_exact': True,
        'folder': str(FOLDER), 'extraction_build_receipt_sha256': file_sha(receipt_path),
        'build_log_sha256': file_sha(HERE / 'fresh-extracted-build.log'),
        'build_exit_code': 0, 'source_and_build_output_pins': pinned,
        'both_literal_asm_sources_have_no_include_binary_dependencies': True,
        'installed_build_tools': [{'path': str(tool), 'sha256': file_sha(tool)} for tool in tools],
        'disk': disk_audit(FOLDER / 'build/SpaceTaxi-Ultimate.d64'),
    }
    output = HERE / 'independent-extraction-build-audit.json'
    output.write_bytes((json.dumps(report, indent=2) + '\n').encode())
    print(json.dumps({key: value for key, value in report.items() if key not in ('disk', 'source_and_build_output_pins')}, indent=2))

if __name__ == '__main__':
    main()
