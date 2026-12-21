"""Build Space Taxi with the TrainerMenuKit start menu in front of the game.

1. Assemble the game (SpaceTaxi-Standalone.asm) and pack it with Dali as before.
2. Build the two menu pages (menu_trainers.json, menu_options.json).
3. Assemble stage.asm: BASIC line, packed game at $0900, stage + menu pages
   behind it. The stage copies the packed game down to $0801 and starts it.
4. Write the D64 (game, docs reader, high-score file).
"""
from pathlib import Path
import hashlib, json, re, subprocess, sys
HERE = Path(__file__).resolve().parent
BUILD = HERE / 'build'
TASS = Path(r'C:\C64\Tools\64tass-1.60.3243\64tass.exe')
DALI = Path(r'C:\C64\Tools\dali035-win_x64\dali035.exe')
C1541 = Path(r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\c1541.exe')
KIT = HERE.parents[1] / 'TrainerMenuKit/tools/build_menu.py'
RELEASE = HERE.parent / 'Releases/SpaceTaxi-Ultimate-CustomDemos-2026-10-18'


def sha(b): return hashlib.sha256(b).hexdigest()


def run(cmd, cwd=HERE):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode: sys.exit(' '.join(map(str, cmd)) + '\n' + r.stdout + r.stderr)
    return r.stdout


def syms(path):
    return {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s*=\s*\$([0-9a-fA-F]+)', path.read_text(), re.M)}


def main():
    BUILD.mkdir(exist_ok=True)
    run([TASS, '-q', '-i', '--cbm-prg', '-o', BUILD / 'game.prg', '-l', BUILD / 'game.labels', '--map', BUILD / 'game.map',
         'SpaceTaxi-Standalone.asm'])
    run([DALI, '--sfx', '2064', '--01', '55', '--cli', '-o', BUILD / 'game.dali.prg', BUILD / 'game.prg'])
    packed = (BUILD / 'game.dali.prg').read_bytes()
    assert packed[:2] == b'\x01\x08' and packed[7:11] == b'2061'
    sfx_end = 0x0900 + len(packed) - 2
    stage = 0x0900 + ((len(packed) - 2 + 255) // 256) * 256
    p1 = stage + 0x80
    out = {}
    for tag, cfg, base in (('page1', 'menu_trainers.json', p1), ('page2', 'menu_options.json', 0xc000)):
        c = json.loads((HERE / cfg).read_text()); c['base'] = '0x%04x' % base
        (BUILD / (tag + '.json')).write_text(json.dumps(c, indent=1))
        run([sys.executable, KIT, BUILD / (tag + '.json'), BUILD / tag])
        out[tag] = syms(BUILD / tag / 'trainer-menu.inc')
    lines = []
    for tag, pre in (('page1', 'P1'), ('page2', 'P2')):
        s = out[tag]
        lines += ['%s_BASE = $%04x' % (pre, s['TM_BASE']), '%s_COLD = $%04x' % (pre, s['TM_COLD']),
                  '%s_RESUME = $%04x' % (pre, s['TM_RESUME']), '%s_RET_PAGE = 2' % pre]
    (BUILD / 'stage-symbols.inc').write_text('\n'.join(lines) + '\n')
    run([TASS, '-q', '-i', '--cbm-prg', '-o', BUILD / 'SpaceTaxi-Ultimate.prg', '-l', BUILD / 'stage.labels', 'stage.asm'])
    prg = (BUILD / 'SpaceTaxi-Ultimate.prg').read_bytes()
    assert prg[2 + 0x0900 - 0x0801:2 + 0x0900 - 0x0801 + len(packed) - 2] == packed[2:]
    docs = RELEASE / 'DocumentationReader/build/SpaceTaxi-Docs.dali.prg'
    if not docs.exists():
        docs = HERE / 'DocumentationReader/build/SpaceTaxi-Docs.dali.prg'
    disk = BUILD / 'SpaceTaxi-Ultimate.d64'
    if disk.exists(): disk.unlink()
    run([C1541, '-format', 'space taxi,st', 'd64', disk, '-write', BUILD / 'SpaceTaxi-Ultimate.prg', 'space taxi',
         '-write', docs, 'taxi docs', '-write', HERE / 'TAXI-HISCORES.prg', 'taxi-hiscores'])
    manifest = dict(game_prg_sha256=sha((BUILD / 'game.prg').read_bytes()), game_sfx_sha256=sha(packed),
                    stage='$%04x' % stage, page1=[out['page1']['TM_BASE'], out['page1']['TM_END']],
                    page2=[out['page2']['TM_BASE'], out['page2']['TM_END']], file_end='$%04x' % (0x801 + len(prg) - 2),
                    prg_sha256=sha(prg), prg_bytes=len(prg), d64_sha256=sha(disk.read_bytes()), docs_sha256=sha(docs.read_bytes()))
    (BUILD / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
