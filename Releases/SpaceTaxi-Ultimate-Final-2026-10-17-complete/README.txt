SPACE TAXI - FINAL ORIGINAL-DERIVED RELEASE
17 October 2026

PLAY
Run Run.cmd to start the game in VICE. It uses build/SpaceTaxi-Ultimate.d64
if you have rebuilt the package, otherwise the supplied root
SpaceTaxi-Ultimate.d64. Keep the mounted disk writable to retain highscores.
The default emulator is:
  C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe
Set SPACETAXI_VICE to another x64sc.exe location if needed.

You can also attach SpaceTaxi-Ultimate.d64 to drive 8 and enter:
  LOAD "SPACE TAXI",8,1
  RUN
SpaceTaxi-Ultimate.dali.prg is the same standalone one-file game for direct
PRG loading. All 25 levels, music, sprites, speech, four demos and ending
are embedded. Gameplay never loads individual level files.

The trainer menu opens automatically before the original title. Keyboard
UP/DOWN selects, SPACE changes, RETURN accepts. Joystick port 2 uses
UP/DOWN, LEFT/RIGHT and FIRE; release FIRE to accept. First title FIRE goes
straight to cabbie/shift selection. Later games offer the menu again.
At the title, joystick UP opens scores and DOWN opens instructions.

A continuous trainer set to YES starts active at game start; its hotkey
then toggles it. NO disables its effect and hotkey. Refill and skip are
one-shot commands: physical LEFT ARROW beside 1 skips a cabbie turn;
C= or F7 refills fuel. TRAINER_OPTIONS.txt lists all trainers and options.

Using any gameplay cheat permanently disqualifies the current game/all
cabbies from score entry/saving, even after switching it OFF. A new clean
game can qualify again. RESET SCORES and original instructions F8 clear
and save the normal table, even after cheating. Keep the disk mounted and
writable through name entry/reset. See HIGHSCORES.txt.

BUILD
Run Build.cmd to compile the literal game and reader ASM with 64tass and
Bitbreaker's Dali, then create the three-file D64 with c1541. Outputs are:
  build/SpaceTaxi-Ultimate.prg        raw runnable game
  build/SpaceTaxi-Ultimate.dali.prg   Dali-packed runnable game
  build/SpaceTaxi-Ultimate.d64        rebuilt runnable game/docs/score disk
The shipped root D64/PRG remain the unchanged tested copies.

External tools are required; executables are not bundled:
  64tass 1.60.3243:
    C:\C64\Tools\64tass-1.60.3243\64tass.exe
  Bitbreaker Dali 0.3.5:
    C:\C64\Tools\dali035-win_x64\dali035.exe
  VICE c1541:
    C:\C64\Tools\GTK3VICE-3.10-win64\bin\c1541.exe
Override other tool locations in Command Prompt before building:
  set "SPACETAXI_64TASS=D:\Tools\64tass.exe"
  set "SPACETAXI_DALI=D:\Tools\dali035.exe"
  set "SPACETAXI_C1541=D:\Tools\c1541.exe"

SpaceTaxi-Standalone.asm contains all game code/assets literally with no
include or binary dependencies. Assemble.cmd builds just its raw/packed
PRGs. DocumentationReader/Build.cmd builds only the separate reader.
No Python, network access, original disk or original project folder is
required to compile either program or build the release disk.

Build.cmd creates a fresh disk with the supplied original blank score
seed. If an existing build disk differs, it is first preserved as
build/SpaceTaxi-Ultimate.previous-N.d64. Run.cmd prefers the new build disk.
The root prebuilt disk is never overwritten by Build.cmd.

DOCS
On the mounted D64 at BASIC:
  LOAD "TAXI DOCS",8,1
  RUN
0..9 selects topics; UP/DOWN scrolls; LEFT/RIGHT or F1/F3 flips pages;
SPACE advances; Q or RUN/STOP returns to BASIC. Load SPACE TAXI again to
play. This reader is a separate program and does not preserve a running
game. DocumentationReader/DOCUMENTS.txt is the PC-readable guide.
DocumentationReader/STARTUP_ADDENDUM.txt clarifies the final menu flow.

TESTS AND SOURCES
The qualification TXT/JSON report pairs cover the same exact
current game and disk:
  STARTUP_QUALIFICATION: automatic menu, title/demo/preview/key checks.
  FULL_PLAYTHROUGH_QUALIFICATION: all 25 levels including Mystery, original
    ending, earned CODEX $1032.82 SAVE, fresh reload and visible score UI.
  SCORE_POLICY_QUALIFICATION: all continuous/one-shot cheat-latch guards,
    OFF/new-game/multiplayer controls and all reset/save/reload routes.
Compact receipts and native captures accompany the reports. All owned
VICE monitors stayed hidden and every process closed normally. This is
PAL VICE 3.10 qualification, not physical C64 hardware proof.

All game code/assets come from the supplied original. New loader, trainers,
small taxi, menu, score handling and reader are independently implemented.
Other releases supplied descriptions/black-box comparison targets only;
no other group's executable code, sprites, fonts or retyped manual is
included. DocumentationReader/PROVENANCE.txt records sources/attribution.

RELEASE_BUILD_QUALIFICATION.txt records a fresh extracted-folder rebuild
and launcher check. RELEASE_MANIFEST.json and SHA256SUMS.txt identify all
package files. Older workspace paths in evidence are provenance records;
they are not dependencies of the standalone build. Native test producers
are included as evidence and retain their original workspace imports.

LATEST COMPLETE EVIDENCE PACKAGE
Read EXTRACTED_RELEASE_PLAYTHROUGH_QUALIFICATION.txt for the newest clean
extraction, rebuild, all25/Mystery/ending and earned-score SAVE/reload/UI test.
All 38 latest native screenshots and full supporting receipts are under
evidence/extracted-release-playthrough/. All earlier reports are retained.
reports/LATEST_EXTRACTED_RELEASE.txt explains the evidence and predecessor
archive identity. The game, source, scripts and docs are unchanged.
