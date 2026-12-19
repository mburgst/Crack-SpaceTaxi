"""RAM/no-device companion to the immutable accelerated native driver.

The original RAM-autostart branch makes no Speed request. This wrapper starts
through that exact branch, then explicitly sets and verifies supported Speed
10000 at its first cold menu. All CIA input restrictions and continuation
checks from the accelerated wrapper remain unchanged.
"""
from pathlib import Path
import argparse
import qualify_custom_demo_warp_v2 as warp

base=warp.base


class RamTest(warp.WarpTest):
    def __init__(self,a):
        super().__init__(a)
        self.r['bindings'][str(Path(__file__).resolve())]=base.sha(__file__)
        self.r['RAM_speed_setup_override']=__doc__
        self.save()

    def open(self,*args,**kwargs):
        # Directly invoke the frozen input-only branch; its state() dispatch
        # still uses WarpReceipt's noninvasive VIC/IRQ observations.
        base.Test.open(self,*args,**kwargs)
        warp._original_resource_integer(self.v,'Speed',10000)
        key=b'Speed'
        z=self.v.request(0x51,bytes([len(key)])+key)
        value=int.from_bytes(z[2:2+z[1]],'little')
        assert value==10000,z.hex()
        self.r.setdefault('Speed_resource_checks',[]).append(value)
        self.save()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game',type=Path,default=base.ROOT/'UltimateCustomDemos')
    p.add_argument('--case',choices=('no-device','reset-no-device'),required=True)
    p.add_argument('--folder',type=Path,required=True)
    p.add_argument('--demo-prefix',default='TAXI-DEMO-')
    return RamTest(p.parse_args()).run()


if __name__=='__main__':
    raise SystemExit(main())
