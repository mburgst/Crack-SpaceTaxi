"""Headless VICE: the release disk write-protected. The score save (as after a reset)
must not hang and must leave the disk unchanged; the game runs on. (The game reads
the disk only at a cold start, which also resets the drive's error state.)

python test_writeprotect.py pal|ntsc
"""
from pathlib import Path
import hashlib, re, shutil, sys
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1] / 'TrainerMenuKit/tests'
sys.path.insert(0, str(KIT))
from hidden_vice import HiddenViceBinary  # noqa: E402
from keyboard_matrix import set_keys  # noqa: E402
VICE = Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe')
B = HERE / 'build'
REL = HERE.parent / 'Releases/SpaceTaxi-Ultimate-TrainerKit-r5-2026-12-25/SpaceTaxi-Ultimate.d64'


def labels(p):
    return {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s*=\s*\$([0-9a-fA-F]+)', Path(p).read_text(), re.M)}


machine = sys.argv[1]
out = B / 'wp' / machine
out.mkdir(parents=True, exist_ok=True)
disk = out / 'working.d64'
shutil.copyfile(REL, disk)
before = hashlib.sha256(disk.read_bytes()).hexdigest()
p1, g = labels(B / 'page1/trainer-menu.labels'), labels(B / 'game.labels')
ok = []


def check(name, cond, detail=None):
    ok.append(bool(cond))
    print(('PASS ' if cond else 'FAIL ') + machine + ' ' + name, '' if detail is None else detail, flush=True)


v = HiddenViceBinary(VICE, out / 'vice.log', machine=machine,
                     extra_cli=([] if __import__('os').environ.get('ST_RW') else ['-attach8ro'])+['-drive8type', '1541', '-drive8truedrive', '+autostart-handle-tde', '-8', str(disk)])
with v:
    v.resume_until(0xa474, timeout=60)
    v.key_buffer(b'LOAD"*",8,1\rRUN\r')
    v.resume_until(p1['tm_frame'], timeout=120)
    for _ in range(20):
        v.resume_until(p1['tm_frame'], timeout=30)
    set_keys(v, out / 'kbd', ['RETURN'])
    v.resume_until(p1['tm_exit'], timeout=30)
    set_keys(v, out / 'kbd', [])
    v.resume_until(0x477a, timeout=120)
    check('score device is the boot drive', v.memory(g['ScoreDevice'], g['ScoreDevice'])[0] == 8)
    v.write(g['ScoreForceReset'], [1])          # as the reset option and the secret menu do
    def call(entry):
        regs = v.registers()
        stack = v.memory(0x100, 0x1ff)
        v.call(entry, timeout=60)
        v.write(0x100, stack)
        v.set_registers(**{k: regs[k] for k in ('PC', 'A', 'X', 'Y', 'SP', 'FL')})
    call(g['ScoreSave'])
    check('score save returns on the write-protected disk', True)
    for _ in range(60):
        v.run_instructions(50000)
    v.screenshot(out / 'after-save.png')
    pc = v.registers()['PC']
    check('game runs on after the save (not in BASIC or the KERNAL)', pc < 0xa000, hex(pc))
check('disk unchanged', hashlib.sha256(disk.read_bytes()).hexdigest() == before)
print('RESULT', machine, 'PASS' if all(ok) else 'FAIL')
