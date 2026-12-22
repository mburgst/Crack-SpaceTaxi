# Space Taxi – TrainerMenuKit start menu

The CustomDemos release (2026-10-18) with its in-game setup menu replaced by the
shared [TrainerMenuKit](https://github.com/mburgst/TrainerMenuKit) menu, which now runs **before**
the game, as Markus asked (2026-12-21).

- The loaded file is: BASIC line, the packed game at `$0900`, then the start stage and
  two menu pages behind the packed game (`$A800`, `$C000`; screen `$BC00`). After START
  the stage copies the packed game down to `$0801` and starts it as before.
- Page 1 has the 16 trainers, each with its in-game key as menu hotkey; O switches
  to page 2 (secret menu, secret level, see end first, reset scores, reset demo files,
  SID speech mode), B switches back. RETURN starts from any line.
- The choices are handed over at `$02C0` (`$A5` mark) + `$02C2..$02D7` and copied once
  into `TrainerPermissions` at cold start. They stay set for every later game in this
  session; the old setup menu before later games is gone.
- Game changes in `SpaceTaxi-Standalone.asm` (otherwise the release source): handoff
  read in the cold-start helper, startup routing calls `TrainerApplyStart` (the
  one-shot settings the old overlay ran on accept) placed in the now unused space of
  the packed menu stream part 0; the overlay staging code is removed.

Build: `python build_trainerkit.py` (64tass, Dali 0.3.5, c1541 as in the release).
Test: `python test_trainerkit.py` (hidden VICE, PAL and NTSC, with and without
choices: menu values, page switch, handoff, game permissions, title, first game
commits the 14 effect flags). Output: `build/SpaceTaxi-Ultimate.d64`.

The TAXI DOCS reader (`DocumentationReader/`, texts in `generate_reader.py`) describes the
new start menu. Release copy: `../Releases/SpaceTaxi-Ultimate-TrainerKit-2026-12-22/`.
