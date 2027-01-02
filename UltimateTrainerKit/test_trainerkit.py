"""Headless VICE check of the Space Taxi start menu (PAL and NTSC).

Menu page 1 hotkeys, instructions on key D (every page compared with guide.txt,
by keyboard and by joystick), page switch, page 2 values, start; then the handed-over
values must be in the game's TrainerPermissions after cold start, the SID mode
applied, and the original title reached. A second boot with no input checks
that all options stay off.
"""
from pathlib import Path
import json, re, struct, subprocess, sys
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1] / 'TrainerMenuKit/tests'
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(KIT.parent / 'guide'))   # shared guide reader
import guide_text  # noqa: E402
from hidden_vice import HiddenViceBinary  # noqa: E402
from keyboard_matrix import set_keys  # noqa: E402
VICE = Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe')
B = HERE / 'build'
CART = __import__('os').environ.get('ST_CRT')     # test the EasyFlash cartridge (build_easyflash.py)
if CART:
    B = B / 'easyflash'


def labels(p):
    return {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s*=\s*\$([0-9a-fA-F]+)', Path(p).read_text(), re.M)}


def expected_screens():
    """The 1000 screen codes of every instruction page, from the text file."""
    screens = []
    for s in guide_text.streams(B / 'guide/guide.txt' if CART else HERE / 'guide/guide.txt'):
        rows, row = [], [32]
        for c in s:
            if c in (guide_text.NEWLINE, guide_text.END):
                rows.append((row + [32] * 40)[:40]); row = [32]
            elif c < guide_text.LINE:
                row.append(c)
        assert len(rows) == 25 and max(map(len, rows)) == 40
        screens.append(sum(rows, []))
    return screens


def guide(v, p1, key, check, out, stick):
    """Key D: all pages forward and back, both ends wrap, RETURN/fire returns to the menu."""
    g = labels(B / 'stage.labels')
    screens = expected_screens()

    def joy(bits):
        if not joy.ready:
            n = b'JoyPort2Device'
            v.request(0x52, bytes([1, len(n)]) + n + b'\4' + struct.pack('<I', 37))
            joy.ready = True
        v.joystick(1, 255 ^ bits)
    joy.ready = False

    def press(name, bits):
        v.resume_until(g['guide_wait'], timeout=30)
        if stick:
            joy(bits)
        else:
            set_keys(v, out / 'kbd', name.split('+'))

    def release():
        if stick:
            joy(0)
        else:
            set_keys(v, out / 'kbd', [])

    def shown(n):
        v.resume_until(g['guide_release'], timeout=30)
        release()
        v.resume_until(g['guide_wait'], timeout=30)
        got = list(v.memory(0xbc00, 0xbfe7))
        page = v.memory(g['guide_page'], g['guide_page'])[0]
        bad = [i for i in range(1000) if got[i] != screens[n][i]]
        check('instructions page %d' % (n + 1), page == n and not bad, None if not bad else (page, bad[:5]))
        v.run_instructions(30000)
        v.screenshot(out / ('guide-%d.png' % (n + 1)))
    key(p1, 'D', exits=True)
    v.resume_until(g['guide_show'], timeout=30)
    shown(0)
    names = ['SPACE', 'CRSR_RIGHT', 'CRSR_DOWN']
    for n in range(1, len(screens)):
        press(names[(n - 1) % 3], (8, 2)[n % 2]); shown(n)
    press('LSHIFT+CRSR_RIGHT', 4); shown(len(screens) - 2)
    press('RSHIFT+CRSR_DOWN', 1); shown(len(screens) - 3)
    press('SPACE', 8); shown(len(screens) - 2)
    press('SPACE', 8); shown(len(screens) - 1)
    press('SPACE', 8); shown(0)                         # forward on the last page: first page
    press('LSHIFT+CRSR_RIGHT', 4); shown(len(screens) - 1)   # back on the first: last page
    press('RETURN', 16)                                 # RETURN or fire: back to the menu
    v.resume_until(g['guide_leave'], timeout=30)
    release()
    if stick:
        n = b'JoyPort2Device'
        v.request(0x52, bytes([1, len(n)]) + n + b'\4' + struct.pack('<I', 1))
    v.resume_until(p1['tm_frame'], timeout=30)
    v.resume_until(p1['tm_frame'], timeout=30)
    for _ in range(10):
        v.resume_until(p1['tm_frame'], timeout=30)
    for leave in ('D', 'RUN_STOP', 'LEFT_ARROW'):
        key(p1, 'D', exits=True)
        v.resume_until(g['guide_release'], timeout=30)
        v.resume_until(g['guide_wait'], timeout=30)
        set_keys(v, out / 'kbd', [leave])
        v.resume_until(g['guide_leave'], timeout=30)
        set_keys(v, out / 'kbd', [])
        for _ in range(10):
            v.resume_until(p1['tm_frame'], timeout=30)
        check('%s leaves the instructions' % leave, True)


def run(machine, inputs):
    out = B / ('test-' + machine + ('-' + (inputs or 'plain')))
    out.mkdir(parents=True, exist_ok=True)
    p1, p2 = labels(B / 'page1/trainer-menu.labels'), labels(B / 'page2/trainer-menu.labels')
    g = labels(B / 'game.labels')
    res = {'machine': machine, 'checks': []}

    def check(name, ok, detail=None):
        res['checks'].append(dict(name=name, ok=bool(ok), detail=detail))
        print(('PASS ' if ok else 'FAIL ') + machine + ' ' + name, '' if detail is None else detail)

    v = HiddenViceBinary(VICE, out / 'vice.log', machine=machine,
                         extra_cli=['-cartcrt', str(B / 'SpaceTaxi-Ultimate-EasyFlash.crt')] if CART else
                         ['-drive8type', '1541', '-drive8truedrive', '+autostart-handle-tde', '-8', str(B / 'SpaceTaxi-Ultimate.d64')])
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
        if not CART:
            v.resume_until(0xa474, timeout=60)
            v.key_buffer(b'LOAD"*",8,1\rRUN\r')
        v.resume_until(p1['tm_frame'], timeout=120)
        frames(p1, 20)
        v.screenshot(out / '01-trainers.png')
        want = [0] * 22
        if inputs:
            for k, i in (('F1', 0), ('L', 3), ('F7', 4), ('Q', 7), ('C=', 14), ('LEFT_ARROW', 15)):
                key(p1, k); want[i] = 1
            check('page 1 values', list(v.memory(p1['tm_values'], p1['tm_values'] + 15)) == want[:16],
                  list(v.memory(p1['tm_values'], p1['tm_values'] + 15)))
            v.screenshot(out / '02-trainers-set.png')
            guide(v, p1, key, check, out, inputs == 'stick')
            check('page 1 kept after the instructions', list(v.memory(p1['tm_values'], p1['tm_values'] + 15)) == want[:16])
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
        if inputs == 'keys':
            # r5: the keys during play. F7 small taxi and Q one fare were set YES in the menu.
            for attempt in range(80):
                joy(16 if attempt % 2 == 0 else 0)
                try:
                    v.resume_until(g['TrainerReadKey'], timeout=3)
                    break
                except TimeoutError:
                    pass
            else:
                raise AssertionError('active play not reached')
            joy(0)
            def flag(i):
                return v.memory(lo[i] | hi[i] << 8, lo[i] | hi[i] << 8)[0]
            for _ in range(30):
                v.resume_until(g['TrainerReadKey'], timeout=10)
            v.screenshot(out / '06-play.png')
            for k, i in (('F7', 4), ('Q', 7), ('F7', 4), ('Q', 7)):
                before = flag(i)
                set_keys(v, out / 'kbd', [k])
                for _ in range(6):
                    v.resume_until(g['TrainerReadKey'], timeout=10)
                set_keys(v, out / 'kbd', [])
                for _ in range(6):
                    v.resume_until(g['TrainerReadKey'], timeout=10)
                check('in play %s switches trainer %d' % (k, i), flag(i) == 1 - before, [before, flag(i)])
            check('in play small taxi back on after two F7', flag(4) == 1)
    return finish(res, out)


def finish(res, out):
    res['passed'] = all(c['ok'] for c in res['checks'])
    (out / 'result.json').write_text(json.dumps(res, indent=2) + '\n')
    return res['passed']


if __name__ == '__main__':
    # usage: test_trainerkit.py [pal|ntsc keys|stick|plain]; without arguments all six runs side by side
    if len(sys.argv) == 3:
        sys.exit(0 if run(sys.argv[1], sys.argv[2].replace('plain', '')) else 1)
    jobs = [subprocess.Popen([sys.executable, __file__, m, i], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for m in ('pal', 'ntsc') for i in ('keys', 'stick', 'plain')]
    for job in jobs:
        print(job.communicate()[0], end='')
    ok = not any(job.returncode for job in jobs)
    print('ALL PASSED' if ok else 'FAILED')
    sys.exit(0 if ok else 1)
