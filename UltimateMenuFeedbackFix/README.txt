SPACE TAXI - ORIGINAL-DERIVED TRAINERS AND BORDER FEEDBACK FIX

Playable program: build/SpaceTaxi-Ultimate.dali.prg
One literal compilable source: SpaceTaxi-Standalone.asm
Assembler: 64tass 1.60.3243. Packer: Bitbreaker's Dali 0.3.5.
Assemble.cmd builds the literal source and packs it.
The source archive needs only SpaceTaxi-Standalone.asm and Assemble.cmd to build.
Set SPACETAXI_64TASS / SPACETAXI_DALI to override the tool paths in Assemble.cmd.
In the development workspace, SpaceTaxi.asm is the maintainable entry point;
Build.cmd rederives assets and hooks from ../D64 and the verified original disk.
The standalone build needs no original disk, includes or binary asset input.
Modular ASM is included for study; the maintainable development rebuild also
needs the original-derived project inputs retained in the workspace.
RunVICE.cmd / RunVICE8580.cmd use GTK3VICE3.10 with SID engine256/257.
Paths into ../Analysis or ../UltimateFixes below refer to the development
workspace. The source archive includes its selected qualification receipts
and native playthrough images under evidence/.

This successor fixes a trainer-feedback border color surviving a normal level
transition. It retains independently selectable No Speed and No Environment
effects. UltimateMenuIndependent and all earlier releases remain unchanged
rollbacks. Each effect has its own menu permission and runtime key.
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
A normal scene transition now finishes any outstanding feedback before the new
level installs its own colors. It cannot restore the old scene border afterward.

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

FEEDBACK LIFECYCLE CORRECTION
A permitted trainer key briefly saves the current scene border. Previously a
natural level exit during those eight loops could leave the saved value pending;
after the next scene initialized, expiry then restored the old scene border.
MemoryLoadLevel now calls the existing TrainerRestoreBorder before beginning
original level initialization. The old flash is completed in the old scene and
its timer is zero before the new colors are installed. This is a three-byte JSR
in this project's resident loader. No original game instruction/data or foreign
implementation was copied to produce the correction. The normal eight-loop
feedback and each effect/hotkey retain their existing behavior.

FROZEN BUILD IDENTITY
Packed program: 39818 bytes
Packed SHA256: 0d31ae79ecd4e78115073fd3fdd4e30ff7e0e744be09279d75bef52997966e75
Raw PRG SHA256:
1ad52b23233b366fc87a5c32c80d0ed6f215a5c219913bd57ddba84f1fda33af
Literal ASM SHA256:
ff5ce031197177c9aa0a69f82045825a8f7bd0169e6ab87ad65d3e5727834db3
Resident loader/code ends at $703F exclusive. Runtime trainers and the 524-byte
extras retain their reservations. All 43 original-derived packed streams are
byte-identical to UltimateMenuIndependent: 20497 bytes, 304 audited free bytes.

CURRENT QUALIFICATION STATUS
Fresh checks target this frozen build under
../Analysis/full-qualification-feedbackfix-20261016/. Build/byte, literal rebuild,
menu, regression, fare, environment and independent-speed CPU checks passed.
Current hidden VICE checks passed all17 physical keys, natural L ON/OFF/ON
crashes, independent E/S physics, enabled/disabled border-boundary cases and
eight multiplayer ending trajectories. Their fixture/native/CPU effect limits
are recorded in the corresponding receipts. The fresh successor full run passed
all25 standard levels, the original ending, highscore return and33 original
title-loop checkpoints in the same cold session, using recorded ordinary
joystick inputs only. All88099 gameplay observations matched all37 semantic
state fields plus loop/buttons; no trainer, skip, game RAM/register/GETIN write
or old gameplay restore was used. Bank-aware ROM LOAD/SAVE guards recorded0/0.
The owned VICE process closed normally without force. See QUALIFICATION_REPORT.txt
and evidence/current/ for the frozen same-hash receipts, captures and limits.

HISTORICAL EVIDENCE
UltimateMenuIndependent (da39a81e...) completed a new cold PAL VICE run of all25
standard levels, the original ending, highscore return and33 title checkpoints.
All 88099 recorded semantic states and joystick inputs matched the preserved
input trajectory. That run discovered no progression failure, but separate
trainer transition tests exposed the border-feedback bug corrected here.
That da39 run is historical evidence; it does not qualify this rebuilt PRG.
Older UltimateMenu (fcf7a398...) evidence and its original driver/title reporting
limits remain separately historical. No old native receipt is relabelled as
new successor proof. The previous Independent ZIP remains unchanged.

Internet research distinguishes original defects, reference-trainer/loader
regressions, intended mechanics, unsupported anecdotes and hardware targets.
No foreign game code or assets enter this build. Early VIC sparkle, 8580 gear
timbre and an unspecified historical sprite report require better reproduction;
VICE cannot establish physical hardware correction. No physical C64 test is
claimed. See the final research notes and per-trainer effect coverage receipt
for native input versus CPU-only scene-effect coverage.
