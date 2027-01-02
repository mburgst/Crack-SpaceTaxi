# Space Taxi Ultimate (C64, TrainerKit r5)

![Platform](https://img.shields.io/badge/Commodore_64-PAL_%2F_NTSC-5547a3)

[Project page](https://mburgst.github.io/projects/crack-spacetaxi/) · [All projects](https://mburgst.github.io/)

A complete rework of **Space Taxi** (Muse Software, 1984) for the Commodore 64, derived
only from the original disk. The game was fully disassembled into reassemblable source
and turned into a disk-free one-file program: all 25 levels, sprites, sampled speech,
music, the attract demos and the ending stay in memory, so play never loads from disk.
No game code, patches, graphics or demo files from other groups are build inputs.

![Trainer menu](UltimateTrainerKit/menu-trainers.png)

## Features

- **One file**, no loading during play; the disk is only used for scores and demos.
- **Start menu** with 16 trainers, each also **switchable during play** when allowed in
  the menu, plus a second page with the secret menu, the secret level, the ending,
  resets and the SID speech mode.
- **High scores are saved on the disk**, only for games without trainers, and can be reset.
- **Own demo recordings** from the secret menu, saved as `TAXI-DEMO-x`.
- **Six-page instructions** in the menu (key D) and the long guide **TAXI DOCS** with
  all level names as a program of its own.
- **Independent bug fixes** of the original, PAL and NTSC.

## Disks

| File in `Releases/SpaceTaxi-Ultimate-TrainerKit-r5-2026-12-25/` | Content |
|------|---------|
| `SpaceTaxi-Ultimate.d64` | `SPACE TAXI` (game with menu), `TAXI DOCS`, `TAXI-HISCORES` |
| `SpaceTaxi-Ultimate.d81` | The same files on a D81 for a 1581 |
| `SpaceTaxi-Ultimate.prg` | The game alone |
| `SHA256SUMS.txt` | Checksums |

`LOAD"*",8,1` and `RUN`, joystick in port 2. Keep the disk writable to save scores and
demos; the game also runs without a disk. `LOAD"TAXI DOCS",8,1` and `RUN` for the long guide.

## EasyFlash

`Releases/SpaceTaxi-Ultimate-TrainerKit-r5-EasyFlash-2027-01-02/SpaceTaxi-Ultimate-EasyFlash.crt` is the whole game as an EasyFlash cartridge, for an EasyFlash 3 (EasyFlash slot) or an EasyFlash.
High scores and the demos recorded by the player are saved in the flash. No disk drive is needed. C=, Q or RUN/STOP held while switching on gives a normal C64.

Files are packed with Dali and loaded by [EasyFlashKit](https://github.com/mburgst/EasyFlashKit) while interrupts go on.
Build: `python UltimateTrainerKit/build_easyflash.py`. Tests: `ST_CRT=1 python test_trainerkit.py` and `python test_easyflash.py pal|ntsc` (saves, docs, restart) passed on PAL and NTSC. `test_levels.py` ran on the disk version only. VICE only so far, not tested on a real EasyFlash or EasyFlash 3.

## Keys

| Start menu, page 1 | |
|---|---|
| F1, F3, F5, F7 | no gravity, infinite fuel, freeze fare timer, small taxi |
| L, F, C | infinite cabs, free fuel, no collisions |
| Q, P, K | one fare per level, no fare penalties, fares cannot be killed |
| I, E, S, V | no control effects, no environment effects, no speed modifiers, freeze moving terrain |
| C=, ← | allow the refill and level skip keys in the game |
| D | instructions: SPACE, cursor keys or stick turn the page; RETURN, D, RUN/STOP, ← or fire go back |
| O / B | page 2 (secrets, ending, resets, SID mode) / back |
| RETURN, fire | start from any line |

YES in the menu starts a trainer and allows its key during play; NO turns off both.
During play the same keys switch the trainers (border green on, red off), C=
fills the tank, and ← finishes the level for the cabbie whose turn it is. A game in
which a trainer was used does not enter the high scores.

![The game](UltimateTrainerKit/game.png)

## Compared with other releases

Only release pages on CSDb were compared; no foreign code was read.

| | This version | Nostalgia +15HD 2024 | Talent +8 |
|---|---|---|---|
| Trainers | 16, switchable during play | 15 | 8 |
| High scores saved | yes, only without trainers, reset | yes | not documented |
| One file | yes, no loading during play | yes | not documented |
| Bug fixes | yes, independently derived | yes | not documented |
| Instructions | 6 pages in the menu + TAXI DOCS | docs | not documented |
| Own demo recordings | yes | not documented | not documented |

## Tests

`python UltimateTrainerKit/test_trainerkit.py`: hidden VICE 3.10, PAL and NTSC, with and
without choices: menu values and hotkeys, page switch, every instruction page by keyboard
and joystick compared with the text, the handoff to the game, game permissions, the title
and the first game. `python UltimateTrainerKit/test_levels.py pal|ntsc` plays the
Standard 24 hour shift with the level skip key: all 24 screens, the Mystery screen and
the closing Congratulations scene. The game also loads and starts from VICE's bus-level
file system device, an SD2IEC stand-in. `python UltimateTrainerKit/test_writeprotect.py pal|ntsc`
saves the high scores on a write-protected disk: the save returns, the game runs on and
the disk stays unchanged. Earlier releases were qualified with a full
playthrough by joystick (`UltimateStartupMenu`, see the Git history). Not tested: real hardware.

A checklist for tests on real hardware (in German): [HARDWARE-TESTS.md](HARDWARE-TESTS.md).

## Building

```bat
cd UltimateTrainerKit
python build_trainerkit.py
python test_trainerkit.py
```

The game source is one literal file, `UltimateTrainerKit/SpaceTaxi-Standalone.asm` (64tass),
with all code and assets inline; trainers, menu stage, instructions and TAXI DOCS are
KickAssembler. No original disk or network access is needed. Needs Python 3, Java with
KickAssembler 5 (`KICKASS`, `JAVA`), 64tass 1.60, Dali 0.3.5, VICE 3.10 (`c1541`) and
[TrainerMenuKit](https://github.com/mburgst/TrainerMenuKit) next to this folder. Output:
`UltimateTrainerKit/build/SpaceTaxi-Ultimate.d64`. Details in
[UltimateTrainerKit/README.md](UltimateTrainerKit/README.md).

## Repository layout

| Path | Contents |
|------|----------|
| `Releases/` | Current disk |
| `UltimateTrainerKit/` | Game source, trainers, start menu, instructions, TAXI DOCS, build and test |
| `SourceBaseline/` | Reassemblable source of the unmodified original (`SpaceTaxi.asm` + includes) |
| `CHANGELOG.md` | All versions |

## Credits and license

- Original game: Muse Software, 1984 (John Kutcher).
- Packer: Dali 0.3.5 by Tobias Bindhammer (Bitbreaker), based on Salvador by Emmanuel Marty.
- Assemblers: 64tass, KickAssembler.

Our own code (crack, loader glue, trainers, menu, guide, fixes, build and test tools) is under the MIT license, see [LICENSE](LICENSE). It does not cover the original game, its graphics, music and data, or the third-party tools, which keep their own rights. The game source `SpaceTaxi-Standalone.asm` and `SourceBaseline/` are a disassembly of the original game: its code and data stay the original authors' work and are not covered; only the trainers, menu, instructions, fixes and tools written for this project are. This is a preservation and hobby project.

## Related projects

- [TrainerMenuKit](https://github.com/mburgst/TrainerMenuKit) — Build a joystick-driven menu.
- [Grand Prix Circuit](https://github.com/mburgst/Crack-GrandPrixCircuit) — See how the 1988 Accolade racing game selects PAL or NTSC at startup and keeps assisted races out of the best lap records.
