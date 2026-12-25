# Space Taxi – TrainerMenuKit start menu

The CustomDemos release (2026-10-18) with its in-game setup menu replaced by the
shared [TrainerMenuKit](https://github.com/mburgst/TrainerMenuKit) menu, which now runs **before**
the game, as Markus asked (2026-12-21).

![Trainers](menu-trainers.png)

- The loaded file is: BASIC line, the packed game at `$0900`, then the start stage and
  two menu pages behind the packed game (`$A790`, `$C000`; screen `$BC00`). After START
  the stage copies the packed game down to `$0801` and starts it as before.
- Page 1 has the 16 trainers, each with its in-game key as menu hotkey; O switches
  to page 2 (secret menu, secret level, see end first, reset scores, reset demo files,
  SID speech mode), B switches back. RETURN starts from any line.
- D shows the game instructions (`guide/guide.txt`, six pages) and returns to the menu with
  all choices kept. The text is packed with byte pairs (3.8 KB to 1.6 KB) and lies behind
  menu page 1; the reader (`guide-reader.asm` from TrainerMenuKit's `guide/`, shared with
  Grand Prix Circuit) lies behind menu page 2. The file ends
  at `$CD9D`; the limit is `$D000`.
- The choices are handed over at `$02C0` (`$A5` mark) + `$02C2..$02D7` and copied once
  into `TrainerPermissions` at cold start. They stay set for every later game in this
  session; the old setup menu before later games is gone.
- Game changes in `SpaceTaxi-Standalone.asm` (otherwise the release source): handoff
  read in the cold-start helper, startup routing calls `TrainerApplyStart` (the
  one-shot settings the old overlay ran on accept) placed in the now unused space of
  the packed menu stream part 0; the overlay staging code is removed.

Sources: `trainer/` (all trainer code), `stage.asm`, `guide/`, the menu and the
DocumentationReader are KickAssembler. `build_trainerkit.py` assembles `trainer/main.asm`,
puts its six blocks into the game source (`SpaceTaxi-Standalone.asm`, 64tass) and passes
the labels on. The move from 64tass did not change a byte of the game or of TAXI DOCS.

Build: `python build_trainerkit.py` (Java, KickAssembler 5, 64tass, Dali 0.3.5, c1541;
`KICKASS` and `JAVA` override the default paths).
Test: `python test_trainerkit.py` (hidden VICE, PAL and NTSC, with and without
choices: menu values, every instruction page by keyboard and joystick, page switch, handoff, game permissions, title, first game
commits the 14 effect flags, F7 and Q switch their trainers during play). Output: `build/SpaceTaxi-Ultimate.d64`.

The TAXI DOCS reader (`DocumentationReader/`, texts in `generate_reader.py`) describes the
new start menu. Release copy: `../Releases/SpaceTaxi-Ultimate-TrainerKit-r5-2026-12-25/`.
