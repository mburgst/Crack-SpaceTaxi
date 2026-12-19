SPACE TAXI - ORIGINAL-DERIVED DISK EDITION

Run build/SpaceTaxi-Ultimate.dali.prg or boot build/SpaceTaxi-Ultimate.d64.
All25 levels, original demos, sprites, speech, music and ending are embedded
in one PRG. Gameplay never loads level/sprite files from disk.

The D64 contains SPACE TAXI (game, first entry), TAXI DOCS (separate reader)
and TAXI-HISCORES (original-format score data). To read the docs:
LOAD "TAXI DOCS",8,1 then RUN. UP/DOWN scrolls; LEFT/RIGHT or F1/F3 flips pages.
Contents, topic selection and exit keys are shown in the reader.
Original demos need no external duplicates because they are already embedded.

BUILD
SpaceTaxi-Standalone.asm is literal source without includes/binary inputs.
Assemble.cmd builds it using64tass1.60.3243 and Bitbreaker's Dali0.3.5.
SPACETAXI_64TASS / SPACETAXI_DALI override the executable paths.
Build.cmd regenerates the development version from verified original assets.
DocumentationReader/ has its own standalone ASM and Build.cmd.

TRAINERS
At the original title screen, press FIRE with joystick in port2. The trainer
menu appears before the original cabbie and shift selection. UP/DOWN
selects a row; LEFT/RIGHT or SPACE changes it; FIRE or RETURN continues.
Sixteen trainers are separate from six setup options/utilities. Continuous
YES starts active and permits its hotkey; NO disables effect and key. Keys
toggle once per press. C= and F7 refill; physical LEFT ARROW beside1 ends the
current cabbie's turn. No Speed and No Environment are independent.
TRAINER_OPTIONS.txt lists all keys and effect definitions.

SCORES
Cold startup optionally reads TAXI-HISCORES from the load device(8..30).
Clean qualifying scores use original comparison/name entry and save to that
device. A writable disk is needed for persistence; otherwise scores work inRAM.
Any active continuous gameplay trainer, permitted runtime cheat/refill/skip,
original secret sprite-kill cheat, or manual random-level selection makes the
whole game/all cabbies ineligible. Turning cheats off does not undo this.
Trained scores never enter the normal table. New-game setup starts a new latch.
Unused refill/skip permissions, SID mode, ending preview and merely allowing
secret access do not disqualify a game. RESET SCORES clears and saves the normal
table even after a trained game. It retains original unlock-metadata behavior.
Malformed/read-error files retain embedded scores. See HIGHSCORES.txt.

PROVENANCE / EVIDENCE
All game code/assets derive from the verified original. New trainer/score/reader
code and mini graphics are independent. No n0stalgia/Crest code, artwork, fonts
or manual retype is a build input. Public descriptions/directory metadata were
used only for feature/bug comparisons. Reader provenance is included separately.
The current af72 game on the final 8559 D64 has now completed a fresh native
25-level standard shift run, secret level Y and original ending, then entered
and saved its earned CODEX score and reloaded all250 score bytes in a fresh
true1541 VICE process. See FULL_D64_QUALIFICATION.txt and the source archive
root FULL_D64_QUALIFICATION.json. Existing native trainer/reader/policy
component receipts remain valid. The previous0d31 full run is a separate
historical rollback and was not substituted for the current disk run.
VICE runs use hidden GTK3VICE3.10/reSID/dummy audio and owned normal closure.
No physical C64, IDE64 or SD2IEC qualification is claimed.
