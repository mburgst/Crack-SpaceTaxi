"""Read-only evidence inventory for the final compact release package.

Does not launch VICE, build/alter the game, copy test disks, or modify prior
releases. Resolves the earlier current-build qualified ZIP plus later score
policy receipts, checking all report bindings and an independent D64 chain read.
"""
from pathlib import Path
from collections import Counter
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'SpaceTaxi-UltimateStartupMenu-full-playthrough-qualified-source-release.zip'
POLICY = ROOT / 'Analysis/updated-score-policy-20261017'
PIN = {
    'SpaceTaxi-Ultimate.dali.prg': 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55',
    'SpaceTaxi-Ultimate.d64': '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237',
    'SpaceTaxi-Standalone.asm': '8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222',
    'TAXI-HISCORES.prg': '80b8cfc8f8af9d5fd121ddafc79873afb48ff260b708015dc0567e1c775416e9',
    'DocumentationReader/build/SpaceTaxi-Docs.dali.prg': '1763e4f8d328a01ba1f1794b7d2507c8b0d8b604cdee3b9e1658eadfd9eb44a9',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_json(path):
    return json.loads(path.read_bytes())

def d64_files(data):
    """Independent standard 35-track D64 reader, never imports builder code."""
    assert len(data) == 174848
    tracks = [0] + [21 if t <= 17 else 19 if t <= 24 else 18 if t <= 30 else 17 for t in range(1, 36)]
    def sector(t, s):
        assert 1 <= t <= 35 and 0 <= s < tracks[t]
        p = (sum(tracks[:t]) + s) * 256
        return data[p:p+256]
    chains = set()
    directory = set()
    files = {}
    t, s = 18, 1
    while t:
        assert (t, s) not in directory
        directory.add((t, s))
        sec = sector(t, s)
        for pos in range(2, 256, 32):
            entry = sec[pos:pos+30]
            if not entry[0]:
                continue
            assert entry[0] == 0x82
            name = entry[3:19].rstrip(b'\xa0').decode('ascii')
            ft, fs = entry[1:3]
            payload = bytearray()
            seen = set()
            while ft:
                assert (ft, fs) not in seen and (ft, fs) not in chains
                seen.add((ft, fs)); chains.add((ft, fs))
                fsec = sector(ft, fs)
                if fsec[0]:
                    payload.extend(fsec[2:])
                else:
                    assert 1 <= fsec[1] <= 255
                    payload.extend(fsec[2:1+fsec[1]])
                ft, fs = fsec[:2]
            assert len(seen) == int.from_bytes(entry[28:30], 'little')
            assert name not in files
            files[name] = {'bytes': bytes(payload), 'sectors': sorted(seen)}
        t, s = sec[:2]
    bam = sector(18, 0)
    used = chains | directory | {(18, 0)}
    free = 0
    for t in range(1, 36):
        b = bam[t*4:t*4+4]
        bitmap = int.from_bytes(b[1:], 'little')
        assert sum(bool(bitmap & (1 << s)) for s in range(tracks[t])) == b[0]
        for s in range(tracks[t]):
            assert bool(bitmap & (1 << s)) == ((t, s) not in used)
        if t != 18:
            free += b[0]
    return files, free

def main():
    assert sha(BASE.read_bytes()) == '64dc76ff35290e8dadf45af67187a6021201611d0beb423d9b10053f2f7d54bc'
    entries = []
    with zipfile.ZipFile(BASE) as z:
        assert z.testzip() is None
        names = z.namelist()
        assert len(names) == len(set(names)) == 119
        base_manifest = json.loads(z.read('qualification-manifest.json'))
        for n, rec in base_manifest['archive_payloads'].items():
            content = z.read(n)
            assert sha(content) == rec['sha256'] and len(content) == rec['bytes'], n
        for n, expected in PIN.items():
            assert sha(z.read(n)) == expected, n
        for n in ['FULL_PLAYTHROUGH_QUALIFICATION', 'STARTUP_QUALIFICATION']:
            report = json.loads(z.read(n + '.json'))
            assert report['candidate_sha256'] == PIN['SpaceTaxi-Ultimate.dali.prg']
            if 'final_d64_sha256' in report:
                assert report['final_d64_sha256'] == PIN['SpaceTaxi-Ultimate.d64']
            if 'report_sha256' in report:
                assert sha(z.read(n + '.txt')) == report['report_sha256']
        for n in names:
            content = z.read(n)
            target = n
            role = 'retained prior current-build qualification'
            if n == 'README.txt':
                target = 'evidence/history/full-qualified-README.txt'
                role = 'historical README; replace root with fresh final quickstart'
            elif n == 'qualification-manifest.json':
                target = 'evidence/history/prior-qualified-package-manifest.json'
                role = 'historical manifest of earlier ZIP; final package gets its own manifest'
            elif n == 'evidence/current/STARTUP_ONLY_SCOPE.txt':
                target = 'evidence/history/STARTUP_ONLY_SCOPE.txt'
                role = 'historical scope before the later current-build full25 qualification'
            elif n == 'evidence/current/SCOPE.txt':
                target = 'evidence/history/FULL25_SCOPE.txt'
                role = 'historical scope before later score-policy/reset qualification'
            entries.append({'source_kind': 'zip_member', 'source': str(BASE), 'member': n,
                            'package_path': target, 'bytes': len(content), 'sha256': sha(content), 'role': role})
        disk = z.read('SpaceTaxi-Ultimate.d64')
        files, free = d64_files(disk)
        assert set(files) == {'SPACE TAXI', 'TAXI DOCS', 'TAXI-HISCORES'}
        assert files['SPACE TAXI']['bytes'] == z.read('SpaceTaxi-Ultimate.dali.prg')
        assert files['TAXI DOCS']['bytes'] == z.read('DocumentationReader/build/SpaceTaxi-Docs.dali.prg')
        assert files['TAXI-HISCORES']['bytes'] == z.read('TAXI-HISCORES.prg')
        seed = files['TAXI-HISCORES']['bytes']
        original_seed = (ROOT/'D64/hiscores-taxi.prg').read_bytes()
        assert seed == original_seed and sha(seed) == PIN['TAXI-HISCORES.prg']
        assert len(seed) == 252
        assert seed[:2] == original_seed[:2]
        assert free == 460
        disk_audit = {'status': 'passed', 'directory_names': sorted(files), 'free_blocks': free,
                      'all_BAM_bits_and_chains_valid': True,
                      'game_matches_current_PRG': True, 'reader_matches_current_reader': True,
                      'scores_match_exact_original_blank_seed': True,
                      'score_seed_sha256': sha(seed),
                      'files': {k: {'bytes': len(v['bytes']), 'sha256': sha(v['bytes']),
                                    'blocks': len(v['sectors'])} for k, v in files.items()}}

    # Workspace production inputs must match the earlier full-qualified runtime.
    live = {'SpaceTaxi-Ultimate.dali.prg': ROOT/'UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg',
            'SpaceTaxi-Ultimate.d64': ROOT/'UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64',
            'SpaceTaxi-Standalone.asm': ROOT/'UltimateStartupMenu/SpaceTaxi-Standalone.asm'}
    for n, p in live.items():
        assert sha(p.read_bytes()) == PIN[n]

    policy = read_json(POLICY/'SCORE_POLICY_QUALIFICATION.json')
    assert policy['status'] == 'passed'
    for field, member in [('candidate_sha256', 'SpaceTaxi-Ultimate.dali.prg'),
                          ('final_d64_sha256', 'SpaceTaxi-Ultimate.d64'),
                          ('literal_source_sha256', 'SpaceTaxi-Standalone.asm')]:
        assert policy[field] == PIN[member]
    assert sha((POLICY/'SCORE_POLICY_QUALIFICATION.txt').read_bytes()) == policy['report_sha256']
    assert sha((POLICY/'write_qualification_report.py').read_bytes()) == policy['report_producer_sha256']
    assert sha((POLICY/'independent-native-policy-audit.json').read_bytes()) == policy['independent_native_audit_sha256']
    assert sha((POLICY/'emitted-score-policy-audit.json').read_bytes()) == policy['emitted_code_audit_sha256']
    native = read_json(POLICY/'independent-native-policy-audit.json')
    emitted = read_json(POLICY/'emitted-score-policy-audit.json')
    assert sha((POLICY/'audit_native_policy.py').read_bytes()) == native['producer_sha256']
    assert sha((POLICY/'audit_emitted_score_policy.py').read_bytes()) == emitted['producer_sha256']
    for rel, expected in policy['primary_native_receipts'].items():
        p = POLICY / rel
        assert sha(p.read_bytes()) == expected, rel
        rec = read_json(p)
        assert rec['status'] == 'passed'
        assert rec['candidate_sha256'] == PIN['SpaceTaxi-Ultimate.dali.prg']
        assert rec['final_d64_sha256'] == PIN['SpaceTaxi-Ultimate.d64']
    assert len(policy['primary_native_receipts']) == 10
    for suffix in ['txt', 'json']:
        assert (ROOT/('UltimateStartupMenu/SCORE_POLICY_QUALIFICATION.'+suffix)).read_bytes() == (POLICY/('SCORE_POLICY_QUALIFICATION.'+suffix)).read_bytes()

    # Small receipts and exact producers/captures, including declared diagnostic
    # sessions. Large native keyboard snapshots and mutable test disks stay out.
    skip_names = {'independent-native-partial-audit.json', 'audit-console.json',
                  'reset-audit-before-visual-supplement.json'}
    selected = []
    omitted = Counter()
    omitted_bytes = Counter()
    for p in sorted(POLICY.rglob('*')):
        if not p.is_file():
            continue
        rel = p.relative_to(POLICY).as_posix()
        include = (p.suffix in {'.py', '.png', '.txt', '.json', '.jsonl', '.bin'}
                   and p.name not in skip_names and '__pycache__' not in p.parts)
        if not include:
            omitted[p.suffix] += 1; omitted_bytes[p.suffix] += p.stat().st_size
            continue
        content = p.read_bytes()
        target = ('SCORE_POLICY_QUALIFICATION.' + p.suffix[1:] if rel.startswith('SCORE_POLICY_QUALIFICATION.')
                  else 'evidence/score-policy/' + rel)
        selected.append({'source_kind': 'file', 'source': str(p), 'package_path': target,
                         'bytes': len(content), 'sha256': sha(content),
                         'role': 'latest score-policy/reset qualification, exact producer or native capture'})
    entries.extend(selected)
    assert len({r['package_path'] for r in entries}) == len(entries)
    result = {
        'status': 'passed_independent_read_only_release_evidence_inventory',
        'date': '2026-10-17', 'producer_sha256': sha(Path(__file__).read_bytes()),
        'base_archive_sha256': sha(BASE.read_bytes()), 'base_members': 119,
        'current_pins': PIN, 'D64_independent_audit': disk_audit,
        'latest_score_policy_primary_receipts_validated': 10,
        'latest_report_and_two_independent_audit_producer_bindings_validated': True,
        'new_score_policy_entries': len(selected), 'inventory_entries': len(entries),
        'inventory_bytes': sum(r['bytes'] for r in entries),
        'omitted_policy_files_by_suffix': dict(omitted),
        'omitted_policy_bytes_by_suffix': dict(omitted_bytes),
        'omission_scope': 'Keyboard VSF snapshots, mutable test D64 images and logs are omitted from the compact package; exact native receipts and audit hashes remain. Producer scripts retain original workspace import/path assumptions and are evidence, not a promised portable native-test harness.',
        'provenance': 'Current emitted game and exact original blank score seed verified. Game assets and original-only derivation are bound by retained source-and-rebuild audit; other groups are behavior references, never code/assets inputs.',
        'warnings': [
            'Final root README must describe actual root PRG/D64 and standalone Assemble.cmd; do not retain references to absent modular Build.cmd.',
            'Workspace UltimateStartupMenu/README.txt predates full25 qualification; earlier ZIP README has full25 appendix but older build paths. Preserve earlier README only as historical evidence.',
            'Older startup-only scope describes earlier qualification stage; preserve under history and add current root scope covering full25 and latest score policy/reset.',
            'Reader predates automatic startup menu. Preserve literal reader/source exact and explain current trainer-menu flow in final README.',
            'External 64tass and Dali tools remain prerequisites; no tool executables are licensed/bundled by this inventory.',
            'Finite native PAL VICE tests plus emitted gate-state enumeration do not assert physical C64 qualification.',
        ],
        'entries': entries,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT/'independent-evidence-inventory.json'
    dest.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['entries', 'warnings']}, indent=2))
    print(str(dest))

if __name__ == '__main__':
    main()
