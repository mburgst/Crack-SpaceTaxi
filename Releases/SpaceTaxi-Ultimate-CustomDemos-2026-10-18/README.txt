SPACE TAXI - OPTIONAL CUSTOM DEMOS
18 October 2026

Run Run.cmd to play the supplied D64 in VICE. Build.cmd reproduces the game,
separate documentation reader and fresh three-file D64 from the literal ASM
sources. Assemble.cmd builds only the raw and Dali-packed game PRGs. The
root prebuilt artifacts stay intact; new builds go into build/. An existing
different build disk is backed up before replacement.

The game source is SpaceTaxi-Standalone.asm. It contains all game code and
assets literally, with no include files, binary imports, original disk or
network dependency. External tools required to rebuild are 64tass 1.60.3243,
Bitbreaker's Dali 0.3.5, and VICE c1541 for the D64. Build.cmd has the local
tool paths and supports SPACETAXI_64TASS, SPACETAXI_DALI and SPACETAXI_C1541.

The trainer menu opens before the original title. UP/DOWN selects, SPACE
changes, RETURN accepts; joystick port 2 uses UP/DOWN, LEFT/RIGHT and FIRE.
YES starts a trainer active and permits its hotkey. NO disables both effect
and hotkey. LEFT ARROW beside 1 skips a turn; Commodore/F7 refills fuel when
permitted. TRAINER_OPTIONS.txt describes the other options and controls.

All 25 levels, music, sprites, speech, original demos and ending remain inside
the one-file game. Optional custom demo files are described in CUSTOM_DEMOS.txt.
Their absence never makes a level or the original demos unavailable.
CUSTOM_DEMOS_TECHNICAL.txt documents memory lifetimes, validation and hooks.
The clean supplied D64 intentionally contains no custom demo recordings:
  SPACE TAXI       one-file runnable game
  TAXI DOCS        separate reader
  TAXI-HISCORES    original blank score seed
Recordings are created at runtime only when a writable boot device is present.

Any used gameplay cheat permanently disqualifies that game/all cabbies from
score entry and saving, including after switching it off. A new clean game
can qualify again. RESET SCORES persists the cleared normal table even after
cheating. Missing score files or failed writes keep the game usable in RAM.

Load the separate reader with LOAD"TAXI DOCS",8,1 then RUN. Cursor keys scroll
or flip pages; F1/F3 flip pages, 0..9 selects topics, Q or RUN/STOP returns to
BASIC. The updated reader includes optional custom-demo instructions and
failure/fallback behavior. Its current tests are under evidence/current/.

Current qualification is CUSTOM_DEMO_IO_QUALIFICATION.txt/.json and the
corresponding evidence/current/ receipts and captures. Read those for exact
native test scope and declared fixtures. Earlier all 25/Mystery/ending and
score-policy qualification belongs to the accepted 17October predecessor
and is kept separately under evidence/history/baseline-20261017/. It does
not claim a new full playthrough of this changed game.

All game assets come from the user's supplied original. Optional demo I/O,
validation and UI compaction are independently implemented. No other group's
game code, patches, graphics or demo files are release inputs. VICE checks
are emulator evidence, not physical C64/sd2iec hardware qualification.

SHA256SUMS.txt and RELEASE_MANIFEST.json bind this package. Historical paths
in test receipts are provenance, not build dependencies. Native test producers
retain their workspace imports; the standalone game/reader build does not.
