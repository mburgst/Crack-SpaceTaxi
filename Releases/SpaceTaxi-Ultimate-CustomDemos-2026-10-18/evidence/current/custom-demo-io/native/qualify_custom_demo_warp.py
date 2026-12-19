"""Accelerated native PAL wrapper; game CPU and real 1541 remain fully emulated.

The frozen original component driver requests obsolete Speed=0, which VICE
3.10 rejects and can clear its launch-time warp state. This wrapper uses
Speed=100 followed by WarpMode=1 instead. It makes no display cadence claim.
"""
from pathlib import Path
import argparse
import qualify_custom_demo_native as base
import qualify_demo_overwrite_native as overwrite

_original_resource_integer = base.resource_integer


def resource_integer(v, name, value):
    if name == 'Speed' and value == 0:
        _original_resource_integer(v, 'Speed', 100)
        _original_resource_integer(v, 'WarpMode', 1)
    else:
        _original_resource_integer(v, name, value)


base.resource_integer = resource_integer


class WarpReceipt:
    def __init__(self, a):
        super().__init__(a)
        self.r['bindings'][str(Path(__file__).resolve())] = base.sha(__file__)
        self.r['bindings'][str(Path(base.__file__).resolve())] = base.sha(base.__file__)
        self.r['host_timing_override'] = __doc__
        self.r['display_cadence_claim'] = False
        if a.case == 'score-gate':
            self.r['no_game_code_RAM_register_GETIN_writes'] = False
            self.r['score_gate_synthetic_caller_only_exception'] = True
            self.r['no_game_code_or_arbitrary_game_data_GETIN_writes'] = True
        self.save()

    def open(self, *args, **kwargs):
        super().open(*args, **kwargs)
        key = b'WarpMode'
        z = self.v.request(0x51, bytes([len(key)])+key)
        value = int.from_bytes(z[2:2+z[1]], 'little')
        assert value == 1, z.hex()
        self.r.setdefault('warp_resource_checks', []).append(value)
        self.save()

    def state(self, tag):
        z = super().state(tag)
        d011 = self.v.memory(0xd011, 0xd011, 'cpu')[0]
        d012 = self.v.memory(0xd012, 0xd012, 'cpu')[0]
        z['vic_read_context'] = {'D011': d011, 'D011_display_bits_0_to_6': d011 & 0x7f,
                                 'current_raster_from_D011_D012': ((d011 & 0x80) << 1) | d012,
                                 'D012_is_current_raster_low_not_compare_latch': True,
                                 'irq_vector_0314': int.from_bytes(self.mem(0x0314, 0x0315), 'little')}
        self.save()
        return z

    def record(self):
        super().record()
        if self.a.case not in ('readonly', 'disk-full', 'offline', 'no-device', 'overwrite-readonly'):
            return
        self.pins(16, 'after failed save original title FIRE')
        self.to(0x445d)
        self.pins(0, 'release title FIRE')
        self.v.resume_until(0x52f7)
        self.pins(16, 'after failed save original one cabbie')
        self.to(0x445d)
        self.pins(0, 'release one cabbie FIRE')
        self.v.resume_until(0x54f8)
        self.pins(16, 'after failed save original morning shift')
        self.to(0x5f18)
        self.pins(0, 'release shift FIRE')
        self.v.resume_until(0x5f40)
        assert self.b(0x721c) == 0 and self.b(self.L['ScoreTainted']) == 0
        for _ in range(100):
            self.to(0x5f40)
        self.state('100-original-game-loops-after-failed-demo-save')
        self.v.screenshot(self.folder/'gameplay-after-failed-demo-save.png')
        assert self.mem(0x1604, 0x176f) == self.protected
        self.r['checks'].append('After failed/omitted demo SAVE, physical menus started a clean ordinary game and ran 100 genuine engine loops')


class WarpTest(WarpReceipt, base.Test):
    pass


class WarpOverwriteTest(WarpReceipt, overwrite.OverwriteTest):
    pass


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, default=base.ROOT/'UltimateCustomDemos')
    p.add_argument('--case', choices=('roundtrip', 'missing', 'valid-slots', 'malformed', 'bad-controls', 'end-guard', 'max-size',
                                    'readonly', 'disk-full', 'offline', 'no-device', 'reset', 'reset-readonly',
                                    'reset-offline', 'reset-no-device', 'score-gate', 'overwrite', 'overwrite-readonly'), required=True)
    p.add_argument('--folder', type=Path, required=True)
    p.add_argument('--demo-prefix', default='TAXI-DEMO-')
    a = p.parse_args()
    if a.case.startswith('overwrite'):
        a.mode = 'readonly' if a.case == 'overwrite-readonly' else 'replace'
        return WarpOverwriteTest(a).run()
    return WarpTest(a).run()


if __name__ == '__main__':
    raise SystemExit(main())
