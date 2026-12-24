# Space Taxi – Ultimate (C64 crack)

A complete rework of **Space Taxi** (Muse Software, 1984) for the Commodore 64,
derived only from the original disk. The game was fully disassembled into
reassemblable source, then turned into a disk-free one-file program: all 25
levels, sprites, sampled speech, music, the original attract demos and the ending stay
resident, so gameplay never loads from disk. On top come a trainer menu, independent
bug fixes, high-score saving, a separate documentation reader and optional custom demo
recordings.

No game code, patches, graphics or demo files from other groups are build inputs.

![Trainer menu](UltimateTrainerKit/menu-trainers.png)

## Release

Current release: **SpaceTaxi-Ultimate-CustomDemos-2026-10-18** in
`Releases/SpaceTaxi-Ultimate-CustomDemos-2026-10-18/` (also as
`SpaceTaxi-Ultimate-CustomDemos-2026-10-18.zip`).

The D64 contains three files:

| File | Content |
|------|---------|
| `SPACE TAXI` | One-file game with trainer menu |
| `TAXI DOCS` | Separate documentation reader (`LOAD"TAXI DOCS",8,1`) |
| `TAXI-HISCORES` | Original blank high-score table |

**Start:** `LOAD"*",8,1` and `RUN`. The trainer menu opens before the original title:
UP/DOWN selects, SPACE changes, RETURN accepts (joystick port 2 works too). LEFT ARROW
skips a turn, C=/F7 refills fuel when allowed. Using a cheat disqualifies that game from
the high-score table.

**New start menu:** `Releases/SpaceTaxi-Ultimate-TrainerKit-r3-2026-12-24/` has the disk
with the shared [TrainerMenuKit](https://github.com/mburgst/TrainerMenuKit) menu in front
of the packed game (two pages: trainers, options/utilities). Key D in the menu shows the
game instructions (six pages); the long guide stays on the disk as TAXI DOCS. The choices
are kept for all games. Source and tests: `UltimateTrainerKit/`.

r3 changes only the instructions reader, so that it works like the readers of the other
cracks: SPACE, cursor right/down or joystick right/down turn to the next page, SHIFT+cursor
or joystick left/up go back, both ends wrap around; RETURN, D, RUN/STOP, left arrow or fire
go back to the menu. Up to r2 RETURN and fire turned the page. Tests:
`python UltimateTrainerKit/test_trainerkit.py` (PAL and NTSC, keys, joystick and plain runs,
every page compared with the text); all six passed in hidden VICE. Not tested: real hardware.
The r1/r2 folders and the October 2026 Final releases were removed from the repository on
2026-12-24; they are in the Git history.

In `UltimateTrainerKit/` the trainers, the menu stage, the instructions and TAXI DOCS are
written in KickAssembler. The game source and all older folders are 64tass.


## Building

The game source is one literal file, `SpaceTaxi-Standalone.asm`, with all code and
assets inline. No original disk or network access is needed to rebuild.

Requirements: 64tass 1.60.3243, Bitbreaker's Dali 0.3.5, VICE `c1541` (for the D64).

```bat
cd Releases\SpaceTaxi-Ultimate-CustomDemos-2026-10-18
set SPACETAXI_64TASS=C:\path\to\64tass.exe
set SPACETAXI_DALI=C:\path\to\dali035.exe
set SPACETAXI_C1541=C:\path\to\c1541.exe
Build.cmd
```

`Build.cmd` assembles and packs the game and the reader and writes a fresh D64 to
`build/`. `Assemble.cmd` builds only the game PRGs. `Run.cmd` starts the disk in VICE.

The same scheme (`Build.cmd` / `Assemble.cmd` with 64tass and Dali) applies to the
development folders below. Their `build/` outputs are not stored in the repository.

## Repository layout

| Path | Contents |
|------|----------|
| `Releases/` | Finished release packages with sources, docs, manifests and evidence |
| `SourceBaseline/` | Reassemblable source of the unmodified original (`SpaceTaxi.asm` + includes) |
| `Ultimate/` | First disk-free one-file build |
| `UltimateFixes/` | Bug-fix successor (`BUGFIX_AUDIT.txt`) |
| `UltimateMini/` | Mini-taxi variant |
| `UltimateMenu*/` | Trainer menu variants: clean, parity, independent runtime trainers, grouped, border feedback fix |
| `UltimateStartupMenu/` | Trainer menu opens automatically at startup, full playthrough qualified |
| `UltimateDiskEdition/` | Disk edition with high-score saving |
| `UltimateCustomDemos/` | Current development tree with optional custom demo recordings |
| `DocumentationReader/` | Separate C64 documentation reader |
| `Legacy/` | Earlier disassembly and packing experiments (KickAssembler) |

Each folder has its own `README.txt`, hook list and audit files.

## Not included in this repository

The original disk images, the extracted original files, the large VICE test and
qualification captures (`Analysis/`, `*/tests/`, `*/evidence/`) and older source
release ZIPs are kept locally only.

## Credits

- Original game: Muse Software, 1984 (John Kutcher).
- Packer: Dali 0.3.5 by Tobias Bindhammer (Bitbreaker), based on Salvador by Emmanuel Marty.
- Assembler: 64tass.

This repository contains no license grant for the original game. It is a
preservation and hobby project.
