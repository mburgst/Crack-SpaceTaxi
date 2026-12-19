SPACE TAXI - INDEPENDENT RUNTIME TRAINERS

Playable program: build/SpaceTaxi-Ultimate.dali.prg
One literal compilable source: SpaceTaxi-Standalone.asm
Assembler: 64tass 1.60.3243. Packer: Bitbreaker's Dali 0.3.5.
Assemble.cmd builds the literal source and packs it.
The source archive needs only SpaceTaxi-Standalone.asm and Assemble.cmd to build.
Set SPACETAXI_64TASS / SPACETAXI_DALI to override the tool paths in Assemble.cmd.
In the development workspace, SpaceTaxi.asm is the maintainable entry point;
Build.cmd rederives assets and hooks from ../D64 and the verified original disk.
Those development inputs and scripts are outside the standalone source archive.
RunVICE.cmd / RunVICE8580.cmd use GTK3VICE3.10 with SID engine256/257.
Paths into ../Analysis or ../UltimateFixes below refer to the development
workspace. The source archive includes its selected qualification receipts
and native playthrough images under evidence/.

This successor makes No Speed Modifiers independent of No Environment Effects,
as requested. UltimateMenuParity, UltimateMenuGrouped and UltimateMenu remain
unchanged rollbacks. Both effects have their own menu permission and runtime key.
All game code/assets derive from the verified original game. Reference release
screens/manual/play behavior were studied; no Nostalgia/Crest game code or assets
are build inputs. Added taxi graphics derive from the original taxi sprites.

SETUP AND RUNTIME
The screen separates 16 TRAINERS from 6 OPTIONS / UTILITIES.
Trainers: 14 continuous effects plus the refill and skip command permissions.
Options/utilities: easy secret menu, secret level selector, ending preview,
score reset, demo reset and SID speech mode. Section headings are not selectable.
TRAINER_OPTIONS.txt compares all 18 configurable Nostalgia V4 screenshot entries
with these independently implemented counterparts and explains scope differences.

Up/down (joystick or cursor) selects. Left/right or SPACE changes.
FIRE or RETURN starts the original cabbie/shift setup.
Menu YES starts each continuous effect ACTIVE and permits its hotkey.
Menu NO clears the effect and ignores that hotkey.
Turning an allowed effect OFF during play retains permission to turn it ON again.
Refill and skip are one-shot commands: YES permits a press; they do not act at boot.
Release a hotkey before pressing it again; holding it does not repeat the action.
Flags apply to all cabbies and persist until changed or cold restart.
Original attract demos, recording mode and scripted ending bypass effects/keys.

F1: omit the vertical level-gravity addition; thrust/momentum remain.
F3: hold fuel quantity (C= can fill an already low tank).
F5: freeze normal fare countdown. Landing/killed-fare penalties are separate.
L: infinite cabs; original crashes and respawn remain.
M: original-derived smaller taxi/exhaust; normal collision/landing remain.
F: free normal fuel-pad purchases, including when cash is zero.
C: harmful collision immunity; original portals and switches remain usable.
1: use a virtual one-pad fare limit. An initial day-start fare still requests
   Pad1; the first selected pickup is Pad1, followed by original UP PLEASE.
   Beanstalk keeps its real growing terrain/pad count. Fuel-pad eligibility
   uses the same virtual limit while enabled. OFF restores original comparisons.
P: omit wrong/rough landing fare reset and killed-fare cash penalties.
K: prevent the taxi's passenger-killing collision branch.
I: bypass both K/Interference's random controls and J/The Switch's direction remap.
E: remove Black Hole attraction, leaving gravity 3/256 and no wind; use downward
   gravity 1/256 for Magnets. Blizzard and Rebound wind remain original.
   In Fast Break bypass only the upward-speed threshold/bounce; retain original
   gate state, transitions, cells, velocity reset and sound. No blanket opening.
S: independently use original Beach thrust 17/256 in both axes, gravity 1/256
   and wind 0, whether E is active or inactive. E retains its separate Fast Break
   gate behavior. Turning S OFF restores original level physics, with E's own
   Black Hole/Magnets adjustments if E remains active. Turning E OFF leaves an
   active S profile intact. F1 still has priority over vertical gravity.
V: freeze moving B/T/U terrain. Mystery Y terrain and hostile sprites stay original.
   Keep X growth, M switches and W portals, which are required for progression.
C= means the physical COMMODORE modifier key beside the left SHIFT key.
   One press fully reloads fuel; holding does not refill again. Release to rearm.
F7: secondary refill key with the same menu permission.
LEFT ARROW (<-): skip once per press using the physical top-left C64 key beside 1.
   Cursor-left is a separate key. Holding <- does not skip further turns/levels.
   It finishes the current cabbie's turn via original6BFD. With multiple cabbies,
   the next level begins after all active cabbies have finished their turns.
Green border=effectON, red=OFF, cyan=refill; original border returns after8 loops.

ORIGINAL SECRET FEATURES AND UTILITIES
Easy Secret Menu YES: at original instructions, '*' opens the original secret
menu without the original two arrow counters/completion gate.
Secret Level in Selector YES: unlock Y (Mystery) in the original manual demo/random
selector. It does not change ordinary standard-shift progression or disable kills.
Earlier baseline native checks verified this route: set both options YES and
start a game once.
Press RUN/STOP to return to the title, then joystick DOWN for Instructions.
Press '*' there, then 4 for manual selection and 7 to leave the secret menu.
FIRE returns to the title. Start again, choose RANDOM (shift 5), and select Y.
With both permissions NO, original secret gates remain in force.
See End First previews the original ending before cabbie setup, then returns
without consuming lives or cashing out a player's turn.
Reset Scores calls the original in-RAM score reset. Scores are not saved to disk.
Reset Demo Files resets RAM recording mode; the one-file cache always retains
the four original immutable demo streams. Custom recordings are not disk files
or persistent saved demos in this build.
SID speech mode AUTO uses original-derived cold detection;658/858 force the
independently implemented speech sustain setting for that chip family.

Historical paired component observations refined One Fare, environment, moving-terrain
and control behavior. They use ordinary menu input plus explicitly logged
original mutable-state fixtures; they are not complete reference playthroughs.
No reference executable, sprite or charset bytes were examined or reused.
Historical V4 probes found that its Beach profile required E and S together.
This successor deliberately changes that observed dependency at your request: S
alone now selects the same original-derived profile. Reference implementation
bytes remain outside the build.
See PARITY_CHANGES.txt and TRAINER_OPTIONS.txt for scope and evidence limits.

MEMORY AND BUILD EVIDENCE
Resident runtime trainers:7227..73C5. Extras:80E8..82F3 (524 bytes, visible RAM).
The grouped modal menu:0D00..12BE, in original demo workspace only during setup.
Original demos may reuse0902 after setup. Original level destination7530..80E7.
Dali decoder:FEF4..FFF9, called only with all RAM visible ($01=$34).
The decoder has a legitimate RAM instruction atFFD5. Disk guards must test
HIRAM, e.g. (@cpu:$0001 & $02) != $00, to distinguish ROM LOAD/SAVE from RAM code.
Sources,25levels,10sprite overlays,4demos,9music selections,voice and ending remain.
Cleaned original level tails/color metadata, main residue and music residue
retain the prior original-only cleanup proofs. The predecessor already omitted
two redundant thrust-high wrappers: all25 original high thrust bytes are zero.
Mystery also omits29 pattern bytes at80CB..80E7. Its indexed table is bounded
by the original AND#0F/TAY sequence. All callback/read/write bounds and long
attack/ticker/barrier CPU comparisons prove those bytes unused. This saves19
bytes in the resident Dali stream and20 bytes in the final packed program.
Colour cleanup normalizes unused high nibbles; it does not delete colour cells.

The audited cleanup covers 15,061 original byte positions: 887 in the main file,
1,375 in music and 12,799 in level suffixes, including Mystery's 29-byte tail.
These are source-position counts, not a 15,061-byte reduction of the final PRG.
Level suffixes are packed as zeros; the original 3000-byte runtime level buffer
remains. Conservative read/write bounds protect retained level data. The audit
does not claim that every retained byte is necessary. See the included
evidence/baseline/cleanup/RELEASE-AUDIT.md for the per-level table and proof limits.

INDEPENDENT BUILD IDENTITY
Packed program: 39815 bytes
Packed SHA256: da39a81e4f7c0c927ea744b2d0e8cabb10836407d6f7b49ec08b18ce40d238c2
43 resident streams:20497 bytes; 304 audited packed free bytes.
Only the No Speed/No Environment dependency is changed from UltimateMenuParity.
Current verification receipts are separate from historical reference observations
and prior gameplay evidence below. No new full playthrough is claimed.

CURRENT RELEASE VERIFICATION
The frozen PRG passed original-only build/byte checks and 25 level reconstructions.
The speed suite compared 12,096 complete motion executions against the original
engine with original Beach operands, plus 2,016 F1-priority checks, 200 runtime
toggle edges and 50 checks that changing E leaves an active S profile intact.
Menu drawing, navigation, activation, permissions and unchanged trainers passed.
Fare and environment CPU regressions cover first pickup/day fares, fuel paths,
Beanstalk counts, disabled/demo/record callbacks, Mystery and Fast Break states.

Hidden PAL VICE checked all four E/S menu combinations on Turbo, then independent
runtime toggles on Turbo, Black Hole and Magnets: 26 physics groups with 78
neutral/right/up cases and 20 hotkey sequences. Menu-disabled keys were ignored;
allowed keys toggled independently without repeating while held. The component
checks used 118 disclosed taxi position/velocity fixtures; they wrote no engine
code, CPU registers, trainer flags, level headers, gear, landed state, GETIN or
game progression state. Keyboard matrix snapshot roundtrips preserve C64 RAM
and PC. This is component qualification, not a natural-input full playthrough.
The session recorded zero mapped ROM LOAD/SAVE calls and closed VICE normally.
Current receipts and captures are in evidence/current/.

An isolated build using only SpaceTaxi-Standalone.asm and Assemble.cmd reproduced
both raw and Dali PRGs byte for byte. All 665 inventoried original/WIP files,
three previous release ZIPs and all 43 resident packed streams remain unchanged.

Earlier gameplay evidence belongs to the UltimateMenu baseline hash:
fcf7a3980e7c02220840607df296b88c1d5a9cd4c3c72a8d4e39f1b1a2cc2a8d.

On that baseline, cold attempt11 cleared all25 standard-shift levels in PAL VICE using
ordinary joystick input, with all trainer permissions/effects OFF. It reached
the genuine Congratulations / Shift Over ending with three cabs remaining,
then returned to the original title initialization. No skip, trainer, game
RAM/register writes or gameplay snapshot restore was used. The game PRG,
driver and loaded host sources remained unchanged throughout the run.

The driver failed its final title-checkpoint wait; its original report remains
FAILED. Saved RAM, CPU stack, screen and snapshot independently identify the
original title initialization and all1000 original title screen cells. A NEW
post-game-only hidden VICE session restored that final title snapshot and
verified33 genuine title-loop checkpoints plus animation, then closed cleanly.
This separate UI continuation is explicitly not part of the gameplay run.
Both owned VICE sessions are closed and their temporary awake guards restored.

The original full-run ROM LOAD/SAVE guards were installed, but their cumulative
counts were not collected before the final reporting failure. They remain
UNKNOWN, not inferred zero. The separate post-game session's guarded counts
were0/0. The previous release receipts and original-only cleanup audit are retained
as baseline evidence. Physical C64 hardware has not been tested.

The source archive's evidence/baseline/full-playthrough.json explains the prior
evidence mode and binds the preserved failed original-driver-report.json,
the title-source audit and the separate postgame-title-continuation.json.
No baseline native receipt is presented as a new successor-PRG playthrough.
Development evidence: ../Analysis/full-playthrough-20261012/menu-attempt-11
and ../Analysis/full-playthrough-20261012/pilot_physics/
ending-title-native-continuation-20261016-01.
Earlier incomplete runs, including attempt10's moving-pad pilot failures,
remain preserved separately. Pilot corrections did not change the game PRG.
