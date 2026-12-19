"""RAM/no-device native test wrapper with explicit supported host speed setup.

The frozen v2 driver sets Speed=10000 when preparing disk sessions. RAM
autostart skips that disk branch, so this wrapper sets the same supported
resource immediately after connecting the owned VICE process, before either
disk LOAD or RAM autostart. The v2 post-boot GET verifies the final value.
"""
from pathlib import Path
import qualify_custom_demo_warp_v2 as driver


class EarlySpeedVice(driver.base.DemoVice):
    def __enter__(self):
        result = super().__enter__()
        driver.base.resource_integer(self, 'Speed', 0)  # v2 maps this to 10000.
        return result


driver.base.DemoVice = EarlySpeedVice


class Receipt:
    def __init__(self, a):
        super().__init__(a)
        self.r['bindings'][str(Path(__file__).resolve())] = driver.base.sha(__file__)
        self.r['early_speed_setup'] = __doc__
        self.save()


class Test(Receipt, driver.WarpTest):
    pass


class OverwriteTest(Receipt, driver.WarpOverwriteTest):
    pass


driver.WarpTest = Test
driver.WarpOverwriteTest = OverwriteTest


if __name__ == '__main__':
    raise SystemExit(driver.main())
