SPACE TAXI - AUTOMATIC STARTUP TRAINER MENU

Run build/SpaceTaxi-Ultimate.dali.prg or boot build/SpaceTaxi-Ultimate.d64.
The trainer menu opens automatically after loading, BEFORE the original title.
Keyboard UP/DOWN selects, SPACE changes, RETURN accepts. Joystick port2 uses
UP/DOWN, LEFT/RIGHT and FIRE. Accepting the menu displays the original title.
The first title FIRE continues directly to cabbies and shift selection.
After a completed or aborted game, title FIRE offers the menu again.

Continuous YES trainers start active when the actual game starts. NO disables
the effect and its hotkey. Attract demos retain their original rules. Each new
game applies the selected permissions again and starts a new score-eligibility
latch. During play, permitted hotkeys toggle the effects individually.
C= or F7 refills fuel; physical LEFT ARROW beside1 skips the current turn.

All25 levels, demos, sprites, speech, music and ending remain in one PRG.
The D64 also contains the unchanged independent TAXI DOCS reader and original
blank TAXI-HISCORES seed. Clean-run score saving retains the same policy:
once any gameplay cheat is used, switching it off cannot requalify that run.

SpaceTaxi-Standalone.asm has no include/binary dependencies. Assemble.cmd
compiles it with64tass1.60.3243 and Bitbreaker's Dali0.3.5. Set SPACETAXI_64TASS
and SPACETAXI_DALI to override tool paths. Build.cmd regenerates the modular
source from the verified original assets in the parent workspace.

Startup routing uses40 bytes of obsolete original disk-error text. It runs
after original initialization and preserves the original title/cabbie flow.
No game code or assets from other groups are inputs.

This successor is separate from UltimateDiskEdition. That earlier af72/8559
release and its full25-level qualification remain an unchanged rollback.
Its full playthrough is historical evidence for that version. Current startup
qualification is recorded separately for this build; see STARTUP_QUALIFICATION.

CURRENT FULL PLAYTHROUGH QUALIFICATION

The exact c77d/6ff3 startup-menu game/D64 now passed a fresh native
all25-level playthrough including Mystery and the original ending.
CODEX earned $1032.82; the original highscore SAVE, fresh disk reload
and original visible highscore table were verified. All owned VICE
sessions remained hidden and closed normally. Runtime is unchanged.
Read FULL_PLAYTHROUGH_QUALIFICATION.txt for the current complete scope.
STARTUP_QUALIFICATION describes the earlier startup-only component
checks and remains valid for its stated scope. This ZIP preserves the
same two-input literal ASM build and separate reader build.
