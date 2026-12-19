"""Read-only independent audit of the final native D64 score save.

This module neither launches VICE nor writes any disk. It may be imported by
the replay producer; its CLI writes only a separate JSON qualification file.
"""
from pathlib import Path
import argparse
import hashlib
import json

SECTORS = (0,) + (21,) * 17 + (19,) * 7 + (18,) * 6 + (17,) * 5
SCORE_NAME = b'TAXI-HISCORES'


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def inspect_disk(path):
    path = Path(path)
    image = path.read_bytes()
    assert len(image) == 174848, ('Expected plain 35-track D64', len(image))

    def sector(track, number):
        assert 1 <= track <= 35 and 0 <= number < SECTORS[track], (track, number)
        offset = 256 * (sum(SECTORS[:track]) + number)
        return image[offset:offset + 256]

    owners = {(18, 0): 'BAM'}
    directory_sectors = []
    files = {}
    directory = {}
    track, number = 18, 1
    while track:
        ts = (track, number)
        assert ts not in owners, ('Crosslinked/cyclic directory', ts)
        owners[ts] = 'DIRECTORY'
        directory_sectors.append(ts)
        block = sector(*ts)
        for index in range(8):
            offset = 32 * index
            kind = block[offset + 2]
            if not kind:
                continue
            assert kind & 0x80, ('Unclosed directory entry', ts, index, kind)
            name = bytes(block[offset + 5:offset + 21]).rstrip(b'\xa0')
            assert name and name not in files, ('Duplicate/empty filename', name)
            first = tuple(block[offset + 3:offset + 5])
            file_track, file_sector = first
            payload = bytearray()
            chain = []
            while file_track:
                file_ts = (file_track, file_sector)
                assert file_ts not in owners, ('Crosslinked/cyclic file', name, file_ts)
                owners[file_ts] = name.decode('ascii')
                chain.append(file_ts)
                chunk = sector(*file_ts)
                if chunk[0]:
                    payload += chunk[2:]
                else:
                    assert 1 <= chunk[1] <= 255, ('Invalid terminal sector', name, file_ts)
                    payload += chunk[2:1 + chunk[1]]
                file_track, file_sector = chunk[:2]
            assert chain, ('Empty file chain', name)
            declared = int.from_bytes(block[offset + 30:offset + 32], 'little')
            assert declared == len(chain), ('Directory sector count mismatch', name, declared, len(chain))
            files[name] = bytes(payload)
            directory[name.decode('ascii')] = {
                'raw_name_hex': name.hex(), 'file_type': kind,
                'sectors': len(chain), 'bytes': len(payload),
                'sha256': sha256_bytes(payload), 'chain': chain,
            }
        track, number = block[:2]

    bam = sector(18, 0)
    allocated = set()
    free_total = 0
    track_counts = []
    for track in range(1, 36):
        offset = 4 * track
        bits = int.from_bytes(bam[offset + 1:offset + 4], 'little')
        free = sum(bool(bits & (1 << number)) for number in range(SECTORS[track]))
        assert bam[offset] == free, ('BAM free count mismatch', track, bam[offset], free)
        free_total += free
        for number in range(SECTORS[track]):
            if not bits & (1 << number):
                allocated.add((track, number))
        track_counts.append({'track': track, 'free': free, 'total': SECTORS[track]})
    assert allocated == set(owners), {
        'BAM_allocated_orphans': sorted(allocated - set(owners)),
        'used_sectors_marked_free': sorted(set(owners) - allocated),
    }
    return {
        'path': str(path.resolve()), 'sha256': sha256_bytes(image),
        'directory': directory, 'directory_sectors': directory_sectors,
        'allocated_sectors': len(allocated), 'free_sectors': free_total,
        'free_1541_directory_blocks': sum(x['free'] for x in track_counts if x['track'] != 18),
        'BAM_and_file_chains_valid': True,
        'files': files,
    }


def verify_saved_scores(before_path, after_path, expected_table):
    """Audit a native-save result after its owned emulator has exited normally."""
    if isinstance(expected_table, str):
        expected_table = bytes.fromhex(expected_table)
    assert len(expected_table) == 250, len(expected_table)
    before, after = inspect_disk(before_path), inspect_disk(after_path)
    first, last = before.pop('files'), after.pop('files')
    assert set(first) == set(last) == {b'SPACE TAXI', b'TAXI DOCS', SCORE_NAME}
    assert last[SCORE_NAME] == b'\x89\x4a' + expected_table, 'Saved table differs from native RAM'
    assert first[SCORE_NAME] != last[SCORE_NAME], 'No persistent highscore change occurred'
    for name in first.keys() - {SCORE_NAME}:
        assert first[name] == last[name], ('Non-score payload changed', name)
    assert len(last[SCORE_NAME]) == 252
    records = []
    for index in range(10):
        record = expected_table[index * 24:(index + 1) * 24]
        # Original offset8 holds the first entered name character after the
        # temporary cabbie index has been consumed. It is not a saved player ID.
        records.append({
            'rank': index + 1, 'raw_hex': record.hex(),
            'score': record[:7].decode('ascii', errors='replace'),
            'name': record[8:].decode('ascii', errors='replace').rstrip(' \x00'),
        })
    return {
        'status': 'passed_read_only_native_D64_score_persistence_audit',
        'producer_sha256': sha256_bytes(Path(__file__).read_bytes()),
        'before': before, 'after': after,
        'native_RAM_table_sha256': sha256_bytes(expected_table),
        'disk_score_exact_native_RAM': True,
        'persistent_score_changed': True,
        'all_non_score_payloads_unchanged': True,
        'original_250_byte_format_retained': True,
        'original_metadata_hex': expected_table[240:].hex(),
        'records': records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('table', type=Path, help='Binary native $4A89..$4B82 table (250 bytes)')
    parser.add_argument('receipt', type=Path)
    args = parser.parse_args()
    result = verify_saved_scores(args.before, args.after, args.table.read_bytes())
    args.receipt.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'receipt': str(args.receipt)}))


if __name__ == '__main__':
    main()
