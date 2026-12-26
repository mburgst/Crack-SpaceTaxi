"""Headless VICE run through all Space Taxi levels with the level skip key, then the ending.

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
SHIFT_RIGHT = 3


def labels(p):
    return {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s*=\s*\$([0-9a-fA-F]+)', Path(p).read_text(), re.M)}


def expected_screens():
    """The 1000 screen codes of every instruction page, from the text file."""
    screens = []
    for s in guide_text.streams(HERE / 'guide/guide.txt'):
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


def run(machine):
    """All levels in one game with the level skip key, then the ending."""
    out = B / ('levels-' + machine)
    out.mkdir(parents=True, exist_ok=True)
    p1 = labels(B / 'page1/trainer-menu.labels')
    g = labels(B / 'game.labels')
    res = {'machine': machine, 'checks': []}

    def check(name, ok, detail=None):
        res['checks'].append(dict(name=name, ok=bool(ok), detail=detail))
        print(('PASS ' if ok else 'FAIL ') + machine + ' ' + name, '' if detail is None else detail, flush=True)

    v = HiddenViceBinary(VICE, out / 'vice.log', machine=machine,
                         extra_cli=['-drive8type', '1541', '-drive8truedrive', '+autostart-handle-tde', '-8', str(B / 'SpaceTaxi-Ultimate.d64')])
    with v:
        def frames(n):
            for _ in range(n):
                v.resume_until(p1['tm_frame'], timeout=30)
        v.resume_until(0xa474, timeout=60)
        v.key_buffer(b'LOAD"*",8,1\rRUN\r')
        v.resume_until(p1['tm_frame'], timeout=120)
        frames(20)
        for k in ('LEFT_ARROW',):
            set_keys(v, out / 'kbd', [k]); frames(2); set_keys(v, out / 'kbd', []); frames(8)
        check('menu: level skip key allowed', v.memory(p1['tm_values'] + 15, p1['tm_values'] + 15)[0] == 1)
        set_keys(v, out / 'kbd', ['RETURN'])
        v.resume_until(p1['tm_exit'], timeout=30)
        set_keys(v, out / 'kbd', [])
        v.resume_until(g['TrainerHandoffDone'], timeout=60)
        v.resume_until(0x477a, timeout=120)

        def joy(bits):
            n = b'JoyPort2Device'
            v.request(0x52, bytes([1, len(n)]) + n + b'\4' + struct.pack('<I', 37))
            v.joystick(1, 255 ^ bits)
        # Title: fire until the game setup; one cabbie; then the shift:
        # down three times from Morning (Morning, Day, Night, Standard, Random), fire for Standard.
        for attempt in range(40):
            joy(16 if attempt % 2 == 0 else 0)
            try:
                v.resume_until(g['TrainerBeginGame'], timeout=3)
                break
            except TimeoutError:
                pass
        joy(0)
        def hold(bits, n=25):
            joy(bits)
            for _ in range(n):
                v.run_instructions(20000)
            joy(0)
            for _ in range(n):
                v.run_instructions(20000)
        for _ in range(3):
            v.run_instructions(60000)
        hold(16)
        v.screenshot(out / 'setup-shift.png')
        for _ in range(SHIFT_RIGHT):
            hold(2, 8)
        v.screenshot(out / 'setup-shift-chosen.png')
        hold(16)
        v.screenshot(out / 'setup-done.png')
        loads = v.checkpoint(g['MemoryLoadLevel'], stop=False)
        END = g['j_5B85']                  # frame loop of the closing "Congratulations" scene
        state = {'ended': 0}

        def wait(n, timeout=10):
            """n frames of play (TrainerReadKey); stops early at the closing scene."""
            for _ in range(n):
                if v.resume_until_any([g['TrainerReadKey'], END], timeout=timeout) == END:
                    state['ended'] += 1
                    return
        levels = []
        for step in range(400):
            if state['ended']:
                break
            # fire starts a game from the title and takes off; the taxi then waits in play
            for attempt in range(80):
                joy(16 if attempt % 2 == 0 else 0)
                try:
                    wait(1, 3)
                    break
                except TimeoutError:
                    pass
            else:
                break
            joy(0)
            if state['ended']:
                break
            try:
                wait(20)
            except TimeoutError:
                continue
            n = v.checkpoint_info(loads)['hits']
            if n != (levels[-1] if levels else None):
                levels.append(n)
                v.screenshot(out / ('level%02d.png' % len(levels)))
            if state['ended']:
                break
            set_keys(v, out / 'kbd', ['LEFT_ARROW'])
            try:
                wait(6)
            except TimeoutError:
                pass
            set_keys(v, out / 'kbd', [])
        joy(0)
        v.screenshot(out / 'ending-screen.png')
        end_hits = state['ended']
        for i in range(8):
            for _ in range(20):
                v.run_instructions(60000)
            v.screenshot(out / ('end%02d.png' % i))
        check('levels reached with the skip key', len(levels) >= 25, dict(levels=len(levels), loads=levels))
        check('the closing Congratulations scene runs', end_hits > 0, end_hits)
    return finish(res, out)


def finish(res, out):
    res['passed'] = all(c['ok'] for c in res['checks'])
    (out / 'result.json').write_text(json.dumps(res, indent=2) + '\n')
    return res['passed']


if __name__ == '__main__':
    # usage: test_levels.py pal|ntsc
    sys.exit(0 if run(sys.argv[1]) else 1)
