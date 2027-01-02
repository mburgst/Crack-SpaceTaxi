# Changelog

Newest first. Older releases and the development folders (`Ultimate*`, `Legacy`,
`DocumentationReader`) are in the Git history.

## 1581 disk (2027-01-02, program unchanged)

New `SpaceTaxi-Ultimate.d81` next to the D64, with the same files. Build: `python UltimateTrainerKit/build_d81.py`. `python UltimateTrainerKit/test_1581.py pal|ntsc`
passed with an emulated 1581 (start, title, score table and a recording saved and read back after a cold start, TAXI DOCS). Not tested on a real 1581.

## EasyFlash version (2027-01-02, disks unchanged)

New `Releases/SpaceTaxi-Ultimate-TrainerKit-r5-EasyFlash-2027-01-02/SpaceTaxi-Ultimate-EasyFlash.crt`. High scores and the demos recorded by the player are saved in the flash.
Build: `python UltimateTrainerKit/build_easyflash.py`. `ST_CRT=1 python test_trainerkit.py` and `python test_easyflash.py pal|ntsc` (saves, docs, restart) passed on PAL and NTSC. `test_levels.py` ran on the disk version only. VICE only so far, not tested on a real EasyFlash or EasyFlash 3.

## Tests (2026-12-28, game unchanged)

New `UltimateTrainerKit/test_writeprotect.py`: r5 from a write-protected disk; the score
save (as after a reset) returns, the game runs on and the disk stays unchanged. Passed on
PAL and NTSC. The other cracks hung on a write-protected 1581 (Krill's saver); Space Taxi
saves through the KERNAL and has no D81, so it was not affected.

## Tests (2026-12-26, game unchanged)

New `UltimateTrainerKit/test_levels.py`: one game of the Standard 24 hour shift in hidden
VICE with the level skip key allowed in the menu. Left arrow takes it through all 24
screens and the Mystery screen to the closing Congratulations scene. Passed on PAL and
NTSC. The game also loads and starts from VICE's bus-level file system device (an SD2IEC
stand-in).

## TrainerKit r5 (2026-12-25): small taxi on F7

- The switch between the normal and the small taxi moved from M to **F7**, in the menu and
  during play, so all four function keys switch trainers. Refilling the tank is C= alone
  (F7 did the same before).
- Tests: 118 checks on PAL and NTSC passed, now including F7 and Q pressed during a
  running game (each switches its trainer on and off again).

## TrainerKit r4 (2026-12-25): one key scheme for all cracks

- "One fare per level" moved from key 1 to **Q**, in the menu and during play: the
  in-game trainer keys no longer use number keys. Changed in the hotkey table of
  `trainer/runtime.asm`, the menu, the instructions and TAXI DOCS.
- Menu titles carry the version ("ULTIMATE R4").
- The instructions reader and its text packer now come from
  [TrainerMenuKit](https://github.com/mburgst/TrainerMenuKit) (`guide/`), shared with
  Grand Prix Circuit; the reader is byte for byte the same.
- The repository now holds only what the current game needs: `UltimateTrainerKit/`
  builds it on its own, `SourceBaseline/` is the source of the unmodified original.
- Tests: `python UltimateTrainerKit/test_trainerkit.py`, 109 checks on PAL and NTSC
  passed. The new Q key was checked in the menu and in the hotkey table, not by
  pressing it during a game.

## TrainerKit r3 (2026-12-24)

The instructions reader works like the readers of the other cracks: SPACE, cursor
right/down or joystick right/down turn to the next page, SHIFT+cursor or joystick
left/up go back, both ends wrap around; RETURN, D, RUN/STOP, left arrow or fire go
back to the menu. Up to r2 RETURN and fire turned the page.

## TrainerKit r1/r2 (2026-12-22)

The CustomDemos release with its in-game setup menu replaced by the shared
TrainerMenuKit menu, which runs before the game. Key D shows the game instructions;
the choices are kept for all games. Trainers, menu stage, instructions and TAXI DOCS
are KickAssembler sources.

## CustomDemos (2026-10-18) and earlier

- Ultimate: the game fully disassembled into reassemblable source and turned into a
  disk-free one-file program (all 25 levels, sprites, speech, music, attract demos and
  ending resident).
- UltimateFixes: independent bug fixes (`BUGFIX_AUDIT.txt` in the history).
- UltimateMini: mini-taxi variant.
- UltimateMenu*: trainer menu variants, independent runtime trainers, grouping,
  border feedback.
- UltimateStartupMenu: the menu at startup, full playthrough qualified.
- UltimateDiskEdition: high-score saving.
- UltimateCustomDemos: optional custom demo recordings.
- DocumentationReader: the separate TAXI DOCS reader.
