"""Consolidate the final03 original-only custom-demo native components."""
from pathlib import Path
import hashlib, json

HERE = Path(__file__).resolve().parent
CASES = ('roundtrip-04', 'missing-03', 'valid-slots-03', 'malformed-03', 'bad-controls-03',
         'end-guard-03', 'max-size-03', 'readonly-03', 'disk-full-03', 'offline-03',
         'no-device-03', 'overwrite-03', 'overwrite-readonly-03')
PIN = '780b7a399b485a7c8f372f2e1d5c8fa8ba5f2a9c7e95f0fc10908f972bff9fd8'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    report = {'status': 'passed', 'scope': __doc__, 'packed_PRG_sha256': PIN,
              'no_full_game_playthrough_claim': True, 'sd2iec_hardware_claim': False,
              'producer_sha256': sha(__file__), 'cases': [], 'sessions': []}
    for name in CASES:
        path = HERE/name/'qualification.json'
        d = json.loads(path.read_text(encoding='utf-8'))
        assert d['status'] == 'passed', (name, d['status'], d.get('error'))
        assert d['no_game_code_RAM_register_GETIN_writes'] is True
        assert any(p.endswith('SpaceTaxi-Ultimate.dali.prg') and h == PIN for p, h in d['bindings'].items())
        assert all(sha(p) == h for p, h in d['bindings'].items()), name
        assert all(s['process_closed'] and s['quit_acknowledged'] and s['returncode'] == 0
                   and not s['kill_used'] for s in d['sessions']), name
        report['sessions'].extend(d['sessions'])
        report['cases'].append({'case': name, 'receipt': str(path), 'receipt_sha256': sha(path),
                                'elapsed_seconds': d['elapsed_seconds'], 'checks': d['checks'],
                                'input_only': True, 'closed_sessions': len(d['sessions']),
                                'capture_hashes': d.get('capture_hashes', {})})
    matrix = HERE/'matrix-03.json'
    d = json.loads(matrix.read_text(encoding='utf-8'))
    assert d['status'] == 'passed' and d['dependent_producers_unchanged'] is True
    report['orchestrator_receipt'] = {'path': str(matrix), 'sha256': sha(matrix)}
    report['accepted_case_count'] = len(report['cases'])
    report['normally_closed_owned_VICE_sessions'] = len(report['sessions'])
    report['historical_diagnostics'] = [
        {'folder': 'roundtrip-01', 'classification': 'Fixed original raw joystick high bits: canonical recording now masks the low five bits and sets bit7'},
        {'folder': 'roundtrip-02', 'classification': 'Fixed D011 raster-high readback during I/O restore; final03 also bounds each built-in event stream exactly'},
        {'folder': 'roundtrip-03', 'classification': 'Pre-game host harness only: unsupported WarpMode resource; replaced by supported Speed setting'}]
    (HERE/'MAIN_MATRIX_REPORT.json').write_bytes((json.dumps(report, indent=2)+'\n').encode('utf-8'))
    lines = ['SPACE TAXI ORIGINAL-ONLY OPTIONAL CUSTOM DEMOS: NATIVE COMPONENTS',
             'Status: PASSED', 'Packed PRG SHA256: '+PIN,
             str(len(CASES))+' accepted input-only cases; '+str(len(report['sessions']))+' owned VICE sessions closed with QUIT acknowledgement, exit0 and no forced kill.',
             'VICE: GTK3VICE 3.10 x64sc, native PAL C64 and real1541 except the explicitly labelled RAM/no-device case.',
             'All executable/label/producer bindings remained unchanged.',
             'This report does not claim a full game playthrough or physical sd2iec qualification.', '',
             'Coverage:',
             '- Physical original secret menu, record H, ordinary UP+LEFT crash, real SAVE, fresh real1541 BASIC LOAD/RUN and exact custom playback.',
             '- Four valid optional slots; four missing files; wrong/truncated header, odd payload, oversized valid-pair file, invalid controls, invalid count0/count201 and empty data.',
             '- Minimum complete pair terminates safely; exact maximum3328-byte payload loads without touching the protected asset region.',
             '- Read-only/full/disconnected/no-device saves return safely; physical menus then start a clean game and execute100 ordinary engine loops.',
             '- Existing H file is replaced on writable media; a failed read-only replacement preserves it; fresh native processes verify both outcomes.', '',
             'Accepted receipts:']
    lines += ['- '+c['case']+': '+c['receipt_sha256'] for c in report['cases']]
    (HERE/'MAIN_MATRIX_REPORT.txt').write_bytes(('\n'.join(lines)+'\n').encode('utf-8'))
    print(json.dumps({'status': report['status'], 'cases': len(CASES),
                      'sessions': len(report['sessions']), 'report': str(HERE/'MAIN_MATRIX_REPORT.json')}))


if __name__ == '__main__':
    main()
