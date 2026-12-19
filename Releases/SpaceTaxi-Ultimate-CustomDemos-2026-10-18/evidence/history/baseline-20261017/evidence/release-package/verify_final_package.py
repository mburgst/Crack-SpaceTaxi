"""Independent read-only verification of a final release directory or ZIP.

Usage: python verify_final_package.py <folder-or-zip> [output-json]
The adjacent independent inventory or explicit --inventory supplies frozen
workspace source pins. This does not assemble, start VICE, or modify its input.
"""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('package', type=Path)
    parser.add_argument('output', type=Path, nargs='?')
    parser.add_argument('--inventory', type=Path,
                        default=Path(__file__).with_name('independent-evidence-inventory.json'))
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_bytes())
    z = None
    if args.package.is_file():
        z = zipfile.ZipFile(args.package)
        assert z.testzip() is None
        raw_names = [n for n in z.namelist() if not n.endswith('/')]
        assert len(raw_names) == len(set(raw_names))
        # Accept a release named root directory or a ZIP with files at root.
        prefix = ''
        if 'SpaceTaxi-Standalone.asm' not in raw_names:
            prefixes = {n[:-len('SpaceTaxi-Standalone.asm')] for n in raw_names
                        if n.endswith('/SpaceTaxi-Standalone.asm')}
            assert len(prefixes) == 1, prefixes
            prefix = prefixes.pop()
        names = {n[len(prefix):] for n in raw_names if n.startswith(prefix)}
        assert all(n.startswith(prefix) for n in raw_names)
        read = lambda n: z.read(prefix+n)
    else:
        assert args.package.is_dir()
        names = {p.relative_to(args.package).as_posix() for p in args.package.rglob('*') if p.is_file()}
        read = lambda n: (args.package/n).read_bytes()
    assert all(not n.startswith('/') and '..' not in Path(n).parts for n in names)

    runtime = {}
    for name, expected in inventory['current_pins'].items():
        assert name in names, name
        data = read(name)
        assert sha(data) == expected, name
        runtime[name] = {'bytes': len(data), 'sha256': expected}
    for required in ['README.txt', 'Build.cmd', 'Assemble.cmd', 'Run.cmd',
                     'FULL_PLAYTHROUGH_QUALIFICATION.txt', 'FULL_PLAYTHROUGH_QUALIFICATION.json',
                     'SCORE_POLICY_QUALIFICATION.txt', 'SCORE_POLICY_QUALIFICATION.json',
                     'STARTUP_QUALIFICATION.txt', 'STARTUP_QUALIFICATION.json']:
        assert required in names, required

    # This inventory permits new final quickstart/current scope/trainer text,
    # but all executable/source inputs and exact report/producer receipts bind.
    editable = {'README.txt', 'TRAINER_OPTIONS.txt', 'evidence/current/SCOPE.txt'}
    matched = []
    missing = []
    for item in inventory['entries']:
        n = item['package_path']
        if n in editable:
            continue
        if n not in names:
            missing.append(n)
            continue
        content = read(n)
        assert len(content) == item['bytes'] and sha(content) == item['sha256'], n
        matched.append(n)

    # A compact release may omit auxiliary historical producers/diagnostics,
    # but must retain each of the ten primary latest native score receipts.
    policy = json.loads(read('SCORE_POLICY_QUALIFICATION.json'))
    assert policy['candidate_sha256'] == inventory['current_pins']['SpaceTaxi-Ultimate.dali.prg']
    assert policy['final_d64_sha256'] == inventory['current_pins']['SpaceTaxi-Ultimate.d64']
    assert sha(read('SCORE_POLICY_QUALIFICATION.txt')) == policy['report_sha256']
    for n, expected in policy['primary_native_receipts'].items():
        pn = 'evidence/score-policy/'+n
        assert pn in names, pn
        assert sha(read(pn)) == expected, pn
    assert sha(read('evidence/score-policy/independent-native-policy-audit.json')) == policy['independent_native_audit_sha256']
    assert sha(read('evidence/score-policy/emitted-score-policy-audit.json')) == policy['emitted_code_audit_sha256']

    report = {'status': 'passed_read_only_final_release_verification',
              'package': str(args.package.resolve()),
              'package_kind': 'zip' if z else 'directory',
              'producer_sha256': sha(Path(__file__).read_bytes()),
              'inventory_sha256': sha(args.inventory.read_bytes()),
              'runtime_inputs': runtime,
              'archive_CRCs_valid': bool(z),
              'files': len(names), 'frozen_inventory_entries_matched': len(matched),
              'optional_inventory_entries_absent': missing,
              'ten_primary_policy_receipts_exact': True,
              'latest_policy_audits_exact': True,
              'no_VICE_launched': True}
    if z:
        report['archive_sha256'] = sha(args.package.read_bytes())
        z.close()
    if args.output:
        args.output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
