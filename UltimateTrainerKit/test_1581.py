"""Hidden-VICE test of the 1581 disk: start from a real 1581, title, score table and a recording
saved, read back after a cold start, TAXI DOCS. python test_1581.py pal|ntsc"""
import re, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'TrainerMenuKit/tests'))
from hidden_vice import HiddenViceBinary        # noqa: E402
from keyboard_matrix import set_keys            # noqa: E402
VICE = Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe')
B = HERE/'build'; machine = sys.argv[1]; out = B/'1581'/machine; out.mkdir(parents=True, exist_ok=True)
disk = out/'working.d81'; shutil.copyfile(HERE.parent/'Releases/SpaceTaxi-Ultimate-TrainerKit-r5-2026-12-25/SpaceTaxi-Ultimate.d81', disk)
ok = []


def labels(p): return {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s*=\s*\$([0-9a-fA-F]+)', Path(p).read_text(), re.M)}


def check(name, good, detail=''):
    ok.append(bool(good)); print('PASS' if good else 'FAIL', machine, name, detail, flush=True)


p1, g = labels(B/'page1/trainer-menu.labels'), labels(B/'game.labels')


def vice(tag): return HiddenViceBinary(VICE, out/(tag+'.log'), machine=machine, warp=True, extra_cli=[
    '-drive8type', '1581', '-drive8truedrive', '+autostart-handle-tde', '-8', str(disk)])


def title(v):
    v.resume_until(0xa474, timeout=60); v.key_buffer(b'LOAD"*",8,1\rRUN\r')
    for n in range(20): v.resume_until(p1['tm_frame'], timeout=30 if n else 150)
    v.screenshot(out/'menu.png'); set_keys(v, out/'kbd', ['RETURN']); v.resume_until(p1['tm_exit'], timeout=30); set_keys(v, out/'kbd', [])
    v.resume_until(0x477a, timeout=120)


def call(v, entry, a=0):
    regs, stack = v.registers(), v.memory(0x100, 0x1ff)
    v.set_registers(A=a); v.call(entry, timeout=90); v.write(0x100, stack)
    v.set_registers(**{k: regs[k] for k in ('PC', 'A', 'X', 'Y', 'SP', 'FL')})


table = bytes((i*3+5) & 255 for i in range(250)); demo = bytes(x for i in range(300) for x in (0x80 | i & 31, 1+i % 200)); end = 0x902+len(demo)
with vice('first') as v:
    title(v); check('title reached, score device 8', v.memory(g['ScoreDevice'], g['ScoreDevice'])[0] == 8)
    v.write(0x4a89, table); v.write(g['ScoreTainted'], [0, 0]); call(v, g['ScoreSave'])
    v.write(0x716b, [72]); v.write(0x902, demo); v.write(0x3f, [(end-2) & 255, (end-2) >> 8]); call(v, g['DemoIO'], 1)
    for _ in range(40): v.run_instructions(50000)
    v.screenshot(out/'after-saves.png'); pc = v.registers()['PC']; check('game runs on', pc < 0xa000 or 0xc000 <= pc < 0xe000, hex(pc))
with vice('second') as v:
    title(v); check('cold start: score table read back', v.memory(0x4a89, 0x4a89+249) == table)
    v.write(0x716b, [72]); call(v, g['DemoIO'], 0)
    check('cold start: recording read back', v.memory(g['DemoReadValid'], g['DemoReadValid'])[0] == 1 and v.memory(0x902, end-1) == demo)
with vice('docs') as v:
    v.resume_until(0xa474, timeout=60); v.key_buffer(b'LOAD"TAXI DOCS",8,1\rRUN\r')
    for _ in range(500):
        v.run_instructions(50000); text = bytes(c & 127 for c in v.memory(0x400, 0x7e7))
        if b'\x14\x01\x18\x09 ' in text and b'load'.upper() not in text and b'\x0c\x0f\x01\x04"' not in text: break
    v.screenshot(out/'docs.png'); check('TAXI DOCS runs', b'\x0c\x0f\x01\x04"' not in text and b'\x14\x01\x18\x09' in text)
print('RESULT', machine, 'PASS' if all(ok) else 'FAIL'); sys.exit(not all(ok))
