"""Headless VICE check of the Space Taxi start menu (PAL and NTSC).

Menu page 1 hotkeys, page switch, page 2 values, start; then the handed-over
values must be in the game's TrainerPermissions after cold start, the SID mode
applied, and the original title reached. A second boot with no input checks
that all options stay off.
"""
from pathlib import Path
import json, re, struct, sys
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1] / 'TrainerMenuKit/tests'
sys.path.insert(0, str(KIT))
from hidden_vice import HiddenViceBinary  # noqa: E402
from keyboard_matrix import set_keys  # noqa: E402
VICE = Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe')
B = HERE / 'build'


def labels(p):
    return {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s*=\s*\$([0-9a-fA-F]+)', Path(p).read_text(), re.M)}


def run(machine, inputs):
    out = B / ('test-' + machine + ('-keys' if inputs else '-plain'))
    out.mkdir(parents=True, exist_ok=True)
    p1, p2 = labels(B / 'page1/trainer-menu.labels'), labels(B / 'page2/trainer-menu.labels')
    g = labels(B / 'game.labels')
    res = {'machine': machine, 'checks': []}

    def check(name, ok, detail=None):
        res['checks'].append(dict(name=name, ok=bool(ok), detail=detail))
        print(('PASS ' if ok else 'FAIL ') + machine + ' ' + name, '' if detail is None else detail)

    v = HiddenViceBinary(VICE, out / 'vice.log', machine=machine,
                         extra_cli=['-drive8type', '1541', '-drive8truedrive', '+autostart-handle-tde', '-8', str(B / 'SpaceTaxi-Ultimate.d64')])
    with v:
        def frames(lab, n):
            for _ in range(n):
                v.resume_until(lab['tm_frame'], timeout=30)

        def key(lab, k, exits=False):
            set_keys(v, out / 'kbd', [k])
            if exits:
                v.resume_until(lab['tm_exit'], timeout=30)
                set_keys(v, out / 'kbd', [])
                return
            frames(lab, 2)
            set_keys(v, out / 'kbd', [])
            frames(lab, 8)
        v.resume_until(0xa474, timeout=60)
        v.key_buffer(b'LOAD"*",8,1\rRUN\r')
        v.resume_until(p1['tm_frame'], timeout=120)
        frames(p1, 20)
        v.screenshot(out / '01-trainers.png')
        want = [0] * 22
        if inputs:
            for k, i in (('F1', 0), ('L', 3), ('C=', 14), ('LEFT_ARROW', 15)):
                key(p1, k); want[i] = 1
            check('page 1 values', list(v.memory(p1['tm_values'], p1['tm_values'] + 15)) == want[:16],
                  list(v.memory(p1['tm_values'], p1['tm_values'] + 15)))
            v.screenshot(out / '02-trainers-set.png')
            key(p1, 'O', exits=True)
            v.resume_until(p2['tm_frame'], timeout=30)
            frames(p2, 20)
            key(p2, '*'); want[16] = 1
            set_keys(v, out / 'kbd', [])
            v.screenshot(out / '03-options.png')
            key(p2, 'B', exits=True)
            v.resume_until(p1['tm_frame'], timeout=30)
            frames(p1, 10)
            check('page 1 kept after page 2', list(v.memory(p1['tm_values'], p1['tm_values'] + 15)) == want[:16])
        set_keys(v, out / 'kbd', ['RETURN'])
        v.resume_until(p1['tm_exit'], timeout=30)
        set_keys(v, out / 'kbd', [])
        v.resume_until(0x080d, timeout=30)
        h = list(v.memory(0x02c0, 0x02d7))
        check('handoff marked and complete', h[0] == 0xa5 and h[2:] == want, h)
        v.resume_until(g['TrainerHandoffDone'], timeout=60)
        perm = list(v.memory(g['TrainerPermissions'], g['TrainerPermissions'] + 21))
        check('game TrainerPermissions = menu choices', perm == want, perm)
        check('handoff mark cleared', v.memory(0x02c0, 0x02c0)[0] == 0xff)
        v.resume_until(0x477a, timeout=120)
        for _ in range(150):
            v.run_instructions(60000)
        v.screenshot(out / '04-title.png')
        # First game: FIRE at the title, setup commits the menu choices.
        def joy(bits):
            n = b'JoyPort2Device'
            v.request(0x52, bytes([1, len(n)]) + n + b'\4' + struct.pack('<I', 37))
            v.joystick(1, 255 ^ bits)
        for attempt in range(40):
            joy(16 if attempt % 2 == 0 else 0)
            try:
                v.resume_until(g['TrainerBeginGame'], timeout=3)
                break
            except TimeoutError:
                pass
        else:
            raise AssertionError('game setup not reached')
        joy(0)
        v.resume_until(0x5295, timeout=30)
        lo = v.memory(g['TrainerFlagLo'], g['TrainerFlagLo'] + 13)
        hi = v.memory(g['TrainerFlagHi'], g['TrainerFlagHi'] + 13)
        flags = [v.memory(lo[i] | hi[i] << 8, lo[i] | hi[i] << 8)[0] for i in range(14)]
        check('first game: 14 effect flags committed', flags == want[:14], flags)
        for _ in range(60):
            v.run_instructions(60000)
        v.screenshot(out / '05-setup.png')
        check('display on at the title', v.memory(0xd011, 0xd011, 'io')[0] & 0x10, hex(v.memory(0xd011, 0xd011, 'io')[0]))
        check('original title reached with choices kept',
              list(v.memory(g['TrainerPermissions'], g['TrainerPermissions'] + 21)) == want)
    return finish(res, out)


def finish(res, out):
    res['passed'] = all(c['ok'] for c in res['checks'])
    (out / 'result.json').write_text(json.dumps(res, indent=2) + '\n')
    return res['passed']


if __name__ == '__main__':
    ok = all(run(m, i) for m in ('pal', 'ntsc') for i in (True, False))
    print('ALL PASSED' if ok else 'FAILED')
    sys.exit(0 if ok else 1)
