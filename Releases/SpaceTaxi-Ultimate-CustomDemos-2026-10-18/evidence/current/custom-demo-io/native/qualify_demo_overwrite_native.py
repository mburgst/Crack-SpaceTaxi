"""Native original-recorder replacement of one existing optional demo file.

Imports the frozen input-only test driver. The private D64 is seeded with the
original H demo complete event pairs; actual physical recording then attempts
to replace it. A fresh real-1541 process verifies successful replacement or
preservation after a write-protected failure, plus the other three built-ins.
"""
from pathlib import Path
import argparse, hashlib, json, stat, traceback
import qualify_custom_demo_native as base


class OverwriteTest(base.Test):
    def prepare(self):
        super().prepare()
        seed = (base.ROOT/'D64/demo-h.prg').read_bytes()[:-1]
        path = self.folder/'existing-custom-H.prg'
        path.write_bytes(seed)
        self.c1541(['-attach', self.disk, '-write', path, 'taxi-demo-h'])
        self.before = base.disk_files(self.disk)
        self.r.update(scope=__doc__, mode=self.a.mode,
                      disk_before_sha256=base.sha(self.disk),
                      disk_file_names_before=[n.decode() for n in self.before],
                      original_H_seed_sha256=hashlib.sha256(seed).hexdigest())
        self.r['bindings'][str(Path(base.__file__).resolve())] = base.sha(base.__file__)
        if self.a.mode == 'readonly':
            self.disk.chmod(stat.S_IREAD)
        self.save()

    def run(self):
        try:
            self.prepare()
            self.open('initial-existing')
            self.record()
            self.close()
            self.disk.chmod(stat.S_IREAD | stat.S_IWRITE)
            after = base.disk_files(self.disk)
            for n, d in self.before.items():
                if n != b'TAXI-DEMO-H' or self.a.mode == 'readonly':
                    assert after[n] == d
            saved = after[b'TAXI-DEMO-H']
            if self.a.mode == 'replace':
                assert saved != self.before[b'TAXI-DEMO-H']
                assert saved[:2] == b'\x02\x09' and 4 <= len(saved) <= 3330
                assert saved[2:] == bytes.fromhex(self.r['recording_finish_buffer'])[:len(saved)-2]
            else:
                assert after == self.before
            self.r['persisted_H'] = {'bytes': len(saved), 'hex': saved.hex(),
                                     'sha256': hashlib.sha256(saved).hexdigest()}
            self.open('fresh-existing', fresh=True)
            self.attract({'H': saved})
            self.close()
            assert base.disk_files(self.disk) == after
            assert all(base.sha(p) == h for p, h in self.r['bindings'].items())
            self.r.update(status='passed', disk_after_sha256=base.sha(self.disk))
            self.r['checks'].append('Physical original record/save safely replaced the existing H file' if self.a.mode == 'replace'
                                    else 'Physical original record/save returned safely and preserved the existing write-protected H file')
            self.r['checks'].append('Fresh real-1541 boot reloaded the persisted H stream exactly and ran all four attract screens')
        except BaseException as e:
            self.r.update(status='failed', error=repr(e), traceback=traceback.format_exc())
            print(self.r['traceback'], flush=True)
        finally:
            if self.v:
                try:
                    self.close()
                except BaseException as e:
                    self.r['closing_error'] = repr(e)
            if self.disk:
                self.disk.chmod(stat.S_IREAD | stat.S_IWRITE)
            self.r['capture_hashes'] = {p.name: base.sha(p) for p in self.folder.glob('*.png')}
            self.save()
        print(json.dumps({k: self.r.get(k) for k in ('mode', 'status', 'error', 'elapsed_seconds', 'sessions')}, indent=2), flush=True)
        return int(self.r['status'] != 'passed')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, default=base.ROOT/'UltimateCustomDemos')
    p.add_argument('--folder', type=Path, required=True)
    p.add_argument('--mode', choices=('replace', 'readonly'), required=True)
    a = p.parse_args()
    a.case, a.demo_prefix = 'overwrite', 'TAXI-DEMO-'
    return OverwriteTest(a).run()


if __name__ == '__main__':
    raise SystemExit(main())
