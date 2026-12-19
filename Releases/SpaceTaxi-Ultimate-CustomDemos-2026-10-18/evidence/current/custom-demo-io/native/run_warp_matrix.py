"""Run independent private-media custom-demo components in two owned lanes."""
from pathlib import Path
import argparse, concurrent.futures, hashlib, json, subprocess, sys, threading, time

HERE = Path(__file__).resolve().parent
CASES = ('missing', 'valid-slots', 'malformed', 'bad-controls', 'end-guard', 'max-size',
         'readonly', 'disk-full', 'offline', 'no-device', 'overwrite', 'overwrite-readonly')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--suffix', default='02')
    p.add_argument('--cases', nargs='+', choices=CASES, default=CASES)
    p.add_argument('--workers', type=int, choices=(1, 2), default=2)
    a = p.parse_args()
    stop = threading.Event()
    began = time.monotonic()
    producer = HERE/'qualify_custom_demo_warp_v2.py'
    report = {'status': 'running', 'scope': __doc__, 'workers': a.workers,
              'producer_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'wrapper_sha256': hashlib.sha256(producer.read_bytes()).hexdigest(),
              'dependent_producers': {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in
                                      (producer, HERE/'qualify_custom_demo_native.py', HERE/'qualify_demo_overwrite_native.py')},
              'results': []}
    path = HERE/('matrix-'+a.suffix+'.json')

    def save():
        report['elapsed_seconds'] = round(time.monotonic()-began, 3)
        path.write_bytes((json.dumps(report, indent=2)+'\n').encode('utf-8'))

    def run(case):
        if stop.is_set():
            return {'case': case, 'status': 'not_started_after_another_failure'}
        folder = HERE/(case+'-'+a.suffix)
        assert not folder.exists(), str(folder)
        r = subprocess.run([sys.executable, str(producer), '--case', case, '--folder', str(folder)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        (folder/'driver-output.txt').write_bytes(r.stdout)
        receipt = folder/'qualification.json'
        d = json.loads(receipt.read_text(encoding='utf-8'))
        out = {'case': case, 'status': d['status'], 'returncode': r.returncode,
               'error': d.get('error'), 'elapsed_seconds': d['elapsed_seconds'],
               'receipt': str(receipt), 'receipt_sha256': hashlib.sha256(receipt.read_bytes()).hexdigest()}
        if r.returncode or d['status'] != 'passed':
            stop.set()
        return out

    save()
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        futures = [pool.submit(run, case) for case in a.cases]
        for f in concurrent.futures.as_completed(futures):
            try:
                out = f.result()
            except BaseException as e:
                stop.set()
                out = {'status': 'driver_exception', 'error': repr(e)}
            report['results'].append(out)
            print(json.dumps(out), flush=True)
            save()
    report['status'] = 'passed' if all(r['status'] == 'passed' for r in report['results']) else 'failed'
    report['dependent_producers_unchanged'] = all(hashlib.sha256(Path(p).read_bytes()).hexdigest() == h
                                                for p, h in report['dependent_producers'].items())
    if not report['dependent_producers_unchanged']:
        report['status'] = 'failed'
    save()
    return int(report['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
