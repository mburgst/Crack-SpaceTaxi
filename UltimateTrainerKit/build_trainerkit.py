"""Build Space Taxi with the TrainerMenuKit start menu in front of the game.

1. Assemble the trainers (trainer/main.asm, KickAssembler), put them into the game
   (SpaceTaxi-Standalone.asm, 64tass) and pack it with Dali as before.
2. Build the two menu pages (menu_trainers.json, menu_options.json).
3. Pack the game instructions (guide/guide.txt) and assemble stage.asm: BASIC line,
   packed game at $0900, stage, menu pages and instructions behind it. The stage copies the packed game down to $0801 and starts it.
4. Build TAXI DOCS and write the D64 (game, docs reader, high-score file).
"""
from pathlib import Path
import hashlib, json, re, subprocess, sys
sys.path.insert(0, str(Path(__file__).resolve().parent / 'guide'))
import guide_text
from kickass import assemble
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


BLOCKS = ('resident', 'mini-taxi', 'startup', 'apply-start', 'runtime', 'extras')
GAME_LABELS = ('ScoreMarkUsed', 'ScoreRunBegin', 'DemoIO')      # declared in trainer/main.asm


def trainers():
    """Assemble the trainer code and hand its blocks and labels to the game source."""
    out = BUILD / 'trainer'
    out.mkdir(exist_ok=True)
    prg, sym = assemble(HERE / 'trainer/main.asm', out / 'trainers.prg', [HERE / 'trainer'], prg=True)
    load = prg[0] | prg[1] << 8
    for name in BLOCKS:
        a, b = (sym['Block_' + name.replace('-', '_') + end] for end in ('', '_end'))
        (out / (name + '.bin')).write_bytes(prg[2 + a - load:2 + b - load])
    (out / 'trainer-symbols.inc').write_text(''.join(
        '%s = $%04x\n' % (k, v) for k, v in sorted(sym.items()) if not k.startswith('Block_') and k not in GAME_LABELS))
    return sym


def docs_reader():
    """TAXI DOCS, the long guide as a program of its own."""
    folder = HERE / 'DocumentationReader'
    assemble(folder / 'SpaceTaxi-Docs.asm', folder / 'build/SpaceTaxi-Docs.prg', prg=True)
    run([DALI, '--sfx', '2064', '--01', '55', '--cli', '-o', folder / 'build/SpaceTaxi-Docs.dali.prg', folder / 'build/SpaceTaxi-Docs.prg'])


def main():
    BUILD.mkdir(exist_ok=True)
    trainer_symbols = trainers()
    run([TASS, '-q', '-i', '--cbm-prg', '-o', BUILD / 'game.prg', '-l', BUILD / 'game.labels', '--map', BUILD / 'game.map',
         'SpaceTaxi-Standalone.asm'])
    game = syms(BUILD / 'game.labels')
    assert all(game[n] == trainer_symbols[n] for n in GAME_LABELS), 'trainer/main.asm: game label moved'
    run([DALI, '--sfx', '2064', '--01', '55', '--cli', '-o', BUILD / 'game.dali.prg', BUILD / 'game.prg'])
    packed = (BUILD / 'game.dali.prg').read_bytes()
    assert packed[:2] == b'\x01\x08' and packed[7:11] == b'2061'
    sfx_end = 0x0900 + len(packed) - 2
    stage = 0x0900 + ((len(packed) - 2 + 255) // 256) * 256
    p1 = stage + 0x90
    out = {}
    for tag, cfg, base in (('page1', 'menu_trainers.json', p1), ('page2', 'menu_options.json', 0xc000)):
        c = json.loads((HERE / cfg).read_text()); c['base'] = '0x%04x' % base
        (BUILD / (tag + '.json')).write_text(json.dumps(c, indent=1))
        run([sys.executable, KIT, BUILD / (tag + '.json'), BUILD / tag])
        out[tag] = syms(BUILD / tag / 'trainer-menu.inc')
    lines = []
    for tag, pre in (('page1', 'P1'), ('page2', 'P2')):
        s = out[tag]
        lines += ['.label %s_BASE = $%04x' % (pre, s['TM_BASE']), '.label %s_COLD = $%04x' % (pre, s['TM_COLD']),
                  '.label %s_RESUME = $%04x' % (pre, s['TM_RESUME']), '.const %s_RET_PAGE = 2' % pre, '.const %s_RET_DOCS = 3' % pre]
    (BUILD / 'stage-symbols.asm').write_text('\n'.join(lines) + '\n')
    guide = BUILD / 'guide'
    guide.mkdir(exist_ok=True)
    guide_info = guide_text.write(HERE / 'guide/guide.txt', guide, packed=True, first_part=0xbb80 - out['page1']['TM_END'])
    prg, stage_symbols = assemble(HERE / 'stage.asm', BUILD / 'SpaceTaxi-Ultimate.prg', [BUILD, guide, HERE / 'guide'], prg=True)
    (BUILD / 'stage.labels').write_text(''.join('%s = $%04x\n' % kv for kv in sorted(stage_symbols.items())))
    docs_reader()
    assert prg[2 + 0x0900 - 0x0801:2 + 0x0900 - 0x0801 + len(packed) - 2] == packed[2:]
    docs = HERE / 'DocumentationReader/build/SpaceTaxi-Docs.dali.prg'   # texts updated for the start menu
    disk = BUILD / 'SpaceTaxi-Ultimate.d64'
    if disk.exists(): disk.unlink()
    run([C1541, '-format', 'space taxi,st', 'd64', disk, '-write', BUILD / 'SpaceTaxi-Ultimate.prg', 'space taxi',
         '-write', docs, 'taxi docs', '-write', HERE / 'TAXI-HISCORES.prg', 'taxi-hiscores'])
    manifest = dict(guide=guide_info, game_prg_sha256=sha((BUILD / 'game.prg').read_bytes()), game_sfx_sha256=sha(packed),
                    stage='$%04x' % stage, page1=[out['page1']['TM_BASE'], out['page1']['TM_END']],
                    page2=[out['page2']['TM_BASE'], out['page2']['TM_END']], file_end='$%04x' % (0x801 + len(prg) - 2),
                    prg_sha256=sha(prg), prg_bytes=len(prg), d64_sha256=sha(disk.read_bytes()), docs_sha256=sha(docs.read_bytes()))
    (BUILD / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
