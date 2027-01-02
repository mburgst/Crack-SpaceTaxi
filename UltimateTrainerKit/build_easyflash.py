"""EasyFlash cartridge of Space Taxi, made from the sources of the disk version.

High scores and own demo recordings are kept in the flash (easyflash/*.asm replaces the disk
routines in the game), TAXI DOCS is started from page 2 of the menu. Everything else is the
disk version. Run build_trainerkit.py first. Needs EasyFlashKit and TrainerMenuKit next to
the folder Crack_Space_Taxi. Output: build/easyflash/SpaceTaxi-Ultimate-EasyFlash.crt
"""
import importlib.util
import json
import os
from pathlib import Path
import re
import sys

import build_trainerkit as T

HERE, KITS = T.HERE, T.HERE.parents[1]
OUT = T.BUILD/'easyflash'
KIT = Path(os.environ.get('EASYFLASH_KIT', KITS/'EasyFlashKit'))
REVISION = 'R5'


def load_kit():
    spec = importlib.util.spec_from_file_location('easyflash', KIT/'tools/easyflash.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def change(text, *pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text


def cut(text, first, last, new):
    """Replace from the line first up to the line last."""
    a = text.index('\n'+first+'\n')+1
    b = text.index('\n'+last+'\n', a)+1
    return text[:a]+new+text[b:]


def game_source(resident):
    """The game with the cartridge's resident part instead of its disk routines."""
    text = (HERE/'SpaceTaxi-Standalone.asm').read_text()
    names = ''.join('%s = $%04x\n' % (k, resident[k]) for k in
                    ('DemoIO', 'DemoReadValid', 'DemoEnd', 'ScoreSave', 'ScoreMarkUsed', 'ScoreResetBegin'))
    text = cut(text, '* = $0902', '* = $706b', names+'''* = $0902
ScoreInstall:                   ; once at the start: the resident part to $033c
    lda #$37
    sta $01
    cld
    ldx #ScoreInstallImageEnd-ScoreInstallImage
ScoreInstallCopy:
    lda ScoreInstallImage-1,x
    sta $033b,x
    dex
    bne ScoreInstallCopy
    rts
ScoreInstallImage:
    .binary "build/easyflash/resident.bin"
ScoreInstallImageEnd:
.cerror * > $0a00, "resident part too long"
''')
    return cut(text, '* = $0a00', '* = $7111', '''* = $0a00
ScoreColdLoad:                  ; the saved table, or the original one from the cartridge
    ldx #9
ScoreColdKeep:
    lda $f0,x
    pha
    dex
    bpl ScoreColdKeep
    lda #8
    sta ScoreDevice
    ldx #<$%04x
    ldy #>$%04x
    clc
    jsr $%04x
    ldx #0
ScoreColdRestore:
    pla
    sta $f0,x
    inx
    cpx #10
    bne ScoreColdRestore
    rts
''' % (resident['ScoreName'], resident['ScoreName'], resident['EfLoad']))


def stage_source():
    return change((HERE/'stage.asm').read_text(), ('''page2_result:
        cmp #P2_RET_PAGE
        bne start_game
''', '''page2_result:
        cmp #P2_RET_PAGE
        beq to_page1
        cmp #4                  // TAXI DOCS
        bne start_game
        ldx #docs_end-docs_start-1
!:      lda docs_start,x
        sta $0340,x
        dex
        bpl !-
        jmp $0340
to_page1:
'''), ('page2_seen: .byte 0\n', '''page2_seen: .byte 0
docs_start: .import binary "docs-start.bin"
docs_end:
'''))


def menus():
    for name in ('menu_trainers.json', 'menu_options.json'):
        text = (HERE/name).read_text()
        text, n = re.subn(r'ULTIMATE %s\b' % REVISION, 'ULTIMATE %s EASYFLASH' % REVISION, text)
        assert n == 1, name
        text = text.replace('EASYFLASH - OPTIONS AND UTILITIES', 'EASYFLASH - OPTIONS')
        c = json.loads(text)
        if name == 'menu_options.json':
            at = next(i for i, it in enumerate(c['items']) if it.get('id') == 'page')
            c['items'].insert(at, {'type': 'action', 'id': 'docs', 'text': 'READ TAXI DOCS, THE LONG GUIDE', 'key': 'D',
                                   'return': 4, 'help': 'RUN/STOP THERE RETURNS TO THE MENU'})
        (OUT/name).write_text(json.dumps(c, indent=1))


def guide_source():
    text = (HERE/'guide/guide.txt').read_text()
    a = text.index('=== DISK\n')
    return text[:a]+'''=== CARTRIDGE
The whole game is in memory. These are
saved in the cartridge itself:

High scores, if no trainer ran, and
your own demo recordings from the
secret menu (one for each of the four
demo levels).

Do not switch off while the picture is
blank after a new high score. Should
it happen, the last table stays.

# MORE TO READ
TAXI DOCS, the long guide with all
level names, is on page 2 of the menu
(key O). It was written for the disk
version: here nothing needs a disk.
'''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ef = load_kit()
    base = T.syms(T.BUILD/'game.labels')
    for name, address in (('ScoreTainted', 0x7081), ('ScoreForceReset', 0x7082), ('DemoIO', 0x033c), ('ScoreMarkUsed', 0x03ec)):
        assert base[name] == address, name
    cart = ef.Cartridge('SPACE TAXI', OUT/'cart', namep=0xf0, destp=0xf2, lz=0xf4, work=0x0400)
    for name, load in ((b'TAXI', 0x0801), (b'DOCS', 0x0801), (b'1', 0x0710), (b'2', 0x0e10)):
        cart.raw(name, load, b'?')
    cart.raw(b'R', 0x4a89, (HERE/'TAXI-HISCORES.prg').read_bytes()[2:], saved=True)
    for letter in b'HMST':
        cart.raw(bytes([letter]), 0x0900, b'\0\0', saved=True)
    libs = [OUT, *cart.config()]
    resident, r = ef.assemble(HERE/'easyflash/resident.asm', OUT/'resident.bin', libs)
    assert r['DemoIO'] == 0x033c and r['ScoreMarkUsed'] == 0x03ec and len(resident) <= 0xc0
    (OUT/'ef-labels.asm').write_text(''.join('.label %s = $%04x\n' % (k, r[k]) for k in (
        'ScoreName', 'DemoOperation', 'DemoReadValid', 'DemoEnd'))
        + '.label LoadFile = $%04x\n' % r['EfLoad']
        + '.const SCORE_HI = $0e\n.const DEMO_HI = $07\n.const OVERLAY_LO = $10\n')
    demo, _ = ef.assemble(HERE/'easyflash/overlay-demo.asm', OUT/'overlay-demo.bin', libs)
    score, _ = ef.assemble(HERE/'easyflash/overlay-score.asm', OUT/'overlay-score.bin', libs)
    ef.assemble(HERE/'easyflash/docs-start.asm', OUT/'docs-start.bin', libs)
    # the game
    (OUT/'game.asm').write_text(game_source(r))
    T.run([T.TASS, '-q', '-i', '--cbm-prg', '-I', str(HERE), '-o', OUT/'game.prg', '-l', OUT/'game.labels', 'build/easyflash/game.asm'])
    game = T.syms(OUT/'game.labels')
    for name in ('ScoreTainted', 'ScoreForceReset', 'ScoreRunBegin', 'TrainerPermissions', 'DemoPlaybackFrame'):
        assert game[name] == base[name], name
    T.run([T.DALI, '--sfx', '2064', '--01', '55', '--cli', '-o', OUT/'game.dali.prg', OUT/'game.prg'])
    packed = (OUT/'game.dali.prg').read_bytes()
    stage = 0x0900+((len(packed)-2+255)//256)*256
    # menu, guide, stage: as build_trainerkit.main, 0x100 instead of 0x90 bytes for the stage
    menus()
    lines, page = [], {}
    for tag, pre, cfg, at in (('page1', 'P1', 'menu_trainers.json', stage+0x100), ('page2', 'P2', 'menu_options.json', 0xc000)):
        c = json.loads((OUT/cfg).read_text())
        c['base'] = '0x%04x' % at
        (OUT/(tag+'.json')).write_text(json.dumps(c, indent=1))
        T.run([sys.executable, T.KIT, OUT/(tag+'.json'), OUT/tag])
        s = page[tag] = T.syms(OUT/tag/'trainer-menu.inc')
        lines += ['.label %s_%s = $%04x' % (pre, k, s['TM_'+k]) for k in ('BASE', 'COLD', 'RESUME')]
        lines += ['.const %s_RET_PAGE = 2' % pre, '.const %s_RET_DOCS = 3' % pre]
    (OUT/'stage-symbols.asm').write_text('\n'.join(lines)+'\n')
    guide = OUT/'guide'
    guide.mkdir(exist_ok=True)
    (guide/'guide.txt').write_text(guide_source())
    T.guide_text.write(guide/'guide.txt', guide, packed=True, first_part=0xbb80-page['page1']['TM_END'])
    (OUT/'stage.asm').write_text(stage_source())
    prg, labels = ef.assemble(OUT/'stage.asm', OUT/'stage.bin', [OUT, guide, T.KIT.parents[1]/'guide'])
    (OUT/'stage.labels').write_text(''.join('%s = $%04x\n' % kv for kv in sorted(labels.items())))
    # TAXI DOCS: RUN/STOP starts the cartridge again instead of BASIC
    docs = change((HERE/'DocumentationReader/SpaceTaxi-Docs.asm').read_text(),
                  ('    jmp $a474                 // BASIC warm start; valid for raw and packed PRGs.\n', '''    sei
    ldx #5
!:  lda restart,x
    sta $0340,x
    dex
    bpl !-
    lda #0
    sta $de00
    lda #5                    // Ultimax mode: the cartridge's own reset vector
    jmp $0340
restart:
    sta $de02
    jmp ($fffc)
'''))
    (OUT/'docs.asm').write_text(docs)
    ef.assemble(OUT/'docs.asm', OUT/'docs.prg', prg=True)
    T.run([T.DALI, '--sfx', '2064', '--01', '55', '--cli', '-o', OUT/'docs.dali.prg', OUT/'docs.prg'])
    docs = (OUT/'docs.dali.prg').read_bytes()
    assert docs[7:11] == packed[7:11] == b'2061'
    contents = {b'TAXI': prg, b'DOCS': docs[2:], b'1': demo, b'2': score}
    for f in cart.files:
        if f['name'] in contents:
            f['data'] = contents[f['name']]
            f['size'] = len(f['data'])
            cart.check_io(f['name'], f['load'], f['size'])
    info = cart.write(OUT/'SpaceTaxi-Ultimate-EasyFlash.crt', b'TAXI', 0x080d, hook_at=0x0380)
    info['crt'] = 'build/easyflash/SpaceTaxi-Ultimate-EasyFlash.crt'
    info['names'] = [f['name'].decode() for f in cart.files]
    (OUT/'manifest.json').write_text(json.dumps(info, indent=1)+'\n')
    print(json.dumps(info, indent=1), 'resident ends at $%04x' % r['ResidentEnd'], 'file ends at $%04x' % (0x801+len(prg)))


if __name__ == '__main__':
    main()
