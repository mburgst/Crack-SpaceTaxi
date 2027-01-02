"""Headless VICE: what the EasyFlash cartridge saves, and TAXI DOCS from the menu.

python test_easyflash.py pal|ntsc      (menu and game: set ST_CRT=1 for test_trainerkit.py)
"""
from pathlib import Path
import json
import re
import shutil
import sys

import build_easyflash
from build_easyflash import HERE, OUT
sys.path.insert(0, str(HERE.parents[1]/'TrainerMenuKit/tests'))
from hidden_vice import HiddenViceBinary        # noqa: E402
from keyboard_matrix import set_keys            # noqa: E402

ef = build_easyflash.load_kit()
VICE = Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe')
M = json.loads((OUT/'manifest.json').read_text())
LIST = [dict(name=n.encode()) for n in M['names']]
CRT = HERE/M['crt']
machine = sys.argv[1]
out = OUT/('saves-'+machine)
out.mkdir(parents=True, exist_ok=True)
checks = []


def labels(p):
    return {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s*=\s*\$([0-9a-fA-F]+)', Path(p).read_text(), re.M)}


p1, p2, g = labels(OUT/'page1/trainer-menu.labels'), labels(OUT/'page2/trainer-menu.labels'), labels(OUT/'game.labels')
r = {m[1]: int(m[2], 16) for m in re.finditer(r'\.label\s+(\w+)\s*=\s*\$([0-9a-fA-F]+)', (OUT/'resident.sym').read_text())}


def check(name, cond, detail=None):
    checks.append(dict(name=name, passed=bool(cond), detail=detail))
    print('PASS' if cond else 'FAIL', machine, name, '' if detail is None else detail, flush=True)


def vice(crt, tag):
    copy = out/(tag+'.crt')
    shutil.copyfile(crt, copy)
    return HiddenViceBinary(VICE, out/(tag+'.log'), machine=machine, warp=True, extra_cli=['-speed', '0', '-cartcrt', str(copy)])


def frames(v, page, n):
    for _ in range(n):
        v.resume_until(page['tm_frame'], timeout=60)


def key(v, page, name):
    set_keys(v, out/'kbd', [name])
    v.resume_until(page['tm_exit'], timeout=30)
    set_keys(v, out/'kbd', [])


def title(v):
    frames(v, p1, 20)
    key(v, p1, 'RETURN')
    v.resume_until(0x477a, timeout=120)


def call(v, entry, a=0):
    """Call a game routine at the title; returns the changed RAM outside screen and stack."""
    regs, stack = v.registers(), v.memory(0x100, 0x1ff)
    io = [v.memory(x, x, 'io')[0] for x in (0xd015, 0xd018)]
    port = v.memory(1, 1, 'cpu')[0]
    before = v.memory(0, 0xffff, 'ram')
    v.set_registers(A=a)
    v.call(entry, timeout=60)
    after = v.memory(0, 0xffff, 'ram')
    assert io == [v.memory(x, x, 'io')[0] for x in (0xd015, 0xd018)] and v.memory(0xd011, 0xd011, 'io')[0] & 0x10
    v.write(0x100, stack)
    v.set_registers(**{k: regs[k] for k in ('PC', 'A', 'X', 'Y', 'SP', 'FL')})
    assert port & 7 == v.memory(1, 1, 'cpu')[0] & 7
    ignore = {0, 1, 0xa2, r['call']+2}                     # $a2: KERNAL clock; the call's own operand
    return [i for i in range(0x10000) if before[i] != after[i] and not 0x100 <= i < 0x200 and i not in ignore]


table = bytes((i*3+5) & 255 for i in range(250))
blank = (HERE/'TAXI-HISCORES.prg').read_bytes()[2:]
pairs = {n: bytes(x for i in range(k) for x in (0x80 | (i+n) & 31, 1+i % 200)) for n, k in ((72, 1664), (77, 1), (83, 400), (84, 129))}
if sys.argv[2:] != ['docs']:
    with vice(CRT, 'first') as v:
        title(v)
        check('new cartridge: original score table', v.memory(0x4a89, 0x4a89+249) == blank)
        for n in pairs:
            v.write(0x716b, [n])
            call(v, r['DemoIO'], 0)
            check('no own recording %c: built-in demo is used' % n, v.memory(r['DemoReadValid'], r['DemoReadValid'])[0] == 0)
        v.write(0x4a89, table)
        v.write(r['ScoreTainted'], [1, 0])
        call(v, r['ScoreSave'])
        v.snapshot(out/'t.vsf')
        check('game with trainer: nothing saved', not ef.saved_files(ef.snapshot_flash(out/'t.vsf'), LIST)['files'])
        v.write(r['ScoreTainted'], [0, 0])
        screen = v.memory(0x0400, 0x07ff)
        changed = [a for a in call(v, r['ScoreSave']) if not 0x0902 <= a <= 0x1601]
        check('score save changes nothing but the unused recording buffer', not changed and v.memory(0x0400, 0x07ff) == screen,
              [hex(a) for a in changed][:9])
        for n, data in pairs.items():
            v.write(0x716b, [n])
            v.write(0x0902, data)
            end = 0x0902+len(data)
            v.write(0x3f, [(end-2) & 255, (end-2) >> 8])
            changed = [a for a in call(v, r['DemoIO'], 1) if not 0x0400 <= a <= 0x07f7 and a not in range(r['DemoOperation'], r['DemoEnd']+2)]
            check('recording %c saved, RAM unchanged' % n, not changed, [hex(a) for a in changed][:9])
        v.snapshot(out/'end.vsf')
        for _ in range(60):
            v.run_instructions(50000)
        v.screenshot(out/'after-saves.png')
        pc = v.registers()['PC']
        check('game runs on', pc < 0xa000 or 0xc000 <= pc < 0xe000, hex(pc))
    flash = ef.snapshot_flash(out/'end.vsf')
    s = ef.saved_files(flash, LIST)
    want = {b'R': table, **{bytes([n]): (0x0902+len(d)).to_bytes(2, 'little')+d for n, d in pairs.items()}}
    check('flash holds exactly these files', s['files'] == want, {k: s[k] for k in ('generation', 'records', 'used')})
    ef.write_crt(CRT, flash, out/'after.crt')
    with vice(out/'after.crt', 'second') as v:
        title(v)
        check('cold start: score table read back', v.memory(0x4a89, 0x4a89+249) == table)
        for n, data in pairs.items():
            v.write(0x716b, [n])
            call(v, r['DemoIO'], 0)
            end = int.from_bytes(v.memory(r['DemoEnd'], r['DemoEnd']+1), 'little')
            check('cold start: recording %c read back' % n, v.memory(r['DemoReadValid'], r['DemoReadValid'])[0] == 1
                  and end == 0x0902+len(data) and v.memory(0x0902, end-1) == data)
        call(v, r['DemoIO'], 2)
        for n in pairs:
            v.write(0x716b, [n])
            call(v, r['DemoIO'], 0)
            check('recording %c removed' % n, v.memory(r['DemoReadValid'], r['DemoReadValid'])[0] == 0)
with vice(CRT, 'docs') as v:
    frames(v, p1, 20)
    key(v, p1, 'O')
    frames(v, p2, 20)
    v.screenshot(out/'menu-2.png')
    key(v, p2, 'D')
    v.resume_until(0x080d, timeout=60)
    for _ in range(60):
        v.run_instructions(50000)
    v.screenshot(out/'docs.png')
    text = bytes(c & 127 for c in v.memory(0x0400, 0x07e7))
    check('TAXI DOCS runs', b'\x14\x01\x18\x09' in text, text[:80].hex())
    v.key_buffer(b'\x03')
    v.run_instructions(1)
    frames(v, p1, 20)
    v.screenshot(out/'menu-again.png')
    check('RUN/STOP starts the cartridge again', True)
ok = all(c['passed'] for c in checks)
(out/'result.json').write_text(json.dumps(dict(passed=ok, crt_sha256=M['sha256'], checks=checks), indent=1))
print('RESULT', machine, 'PASS' if ok else 'FAIL')
sys.exit(not ok)
