SPACE TAXI - ORIGINAL-DERIVED DISK-FREE BUG-FIX SUCCESSOR

Run build\SpaceTaxi-Ultimate.dali.prg, or double-click RunVICE.cmd.
RunVICE8580.cmd starts the same game with the 8580 SID model.
The runnable Dali PRG size and SHA-256 are recorded in build/release-summary.json, with all 25 original levels, ten optional
sprite files, four attract demos, graphics, sampled speech, nine music
selections and the ending resident. No disk is attached or needed for play.
This isolated successor adds independently derived SID corrections to the
runtime-trainer and smaller-taxi build. The prior builds are preserved in
../Ultimate/ and ../UltimateMini/ and their accepted-release archives.

ORIGINAL-ONLY PROVENANCE

Game code and assets come from Space_Taxi_(Original).d64 and verified exports
in ../D64/. Our new loader, trainers and smaller sprites are built here.
Reference Nostalgia V1-V4 and Crest releases were downloaded and run only for
public-note and black-box comparisons after the user authorized that work.
Their executable code and modified game/sprite assets are not build inputs.
Crest's startup Normal/Small choice was observed; its precise sprite dimensions
and later gameplay were not established in the bounded reference run.
research/ and MINI_TAXI.txt explain the source and comparison scope.

SOURCE AND BUILD

SpaceTaxi-Standalone.asm is the complete literal single source file: annotated
original engine, new loader/trainers, mini wrapper and embedded original-derived
data. It has no .include or .binary dependencies. Run Assemble.cmd to assemble
with 64tass and pack with Bitbreaker's Dali 0.3.5. Defaults match this workspace;
SPACETAXI_64TASS and SPACETAXI_DALI can override installed tool paths.
The release archive contains everything Assemble.cmd needs except the tools.

Standalone edits are built with Assemble.cmd. Build.cmd regenerates that file
from modular sources and original assets, replacing standalone edits.
Maintainable sources: SpaceTaxi.asm, generated/taxi-cmd.asm, loader.asm,
trainers.asm, mini.asm, sidfix.asm and includes/. Build.cmd additionally needs Node.js,
Python 3, py65 and the surrounding original disk/exports/SourceBaseline/Analysis
inventory. It verifies the original hashes and all 51 disk exports and rebuilds
every Dali stream. Generated mini art is derived from the original taxi sprite
file every time. Packed caches from references are not used.

The raw PRG contains RAM behind I/O and ROM: use the Dali PRG for ordinary
LOAD/RUN. A monitor loading the raw intermediate must use bank RAM first.
Regenerator 2000 plus 64tass is the reverse-engineering toolchain. The unpatched
original engine round-trips byte for byte. The analysis project is
../Analysis/projects/taxi-cmd-analysis.regen2000proj. Build output includes VICE
symbols, a listing, memory map and original-input provenance.

INDEPENDENT ORIGINAL FIXES

The original SID reset briefly set master volume to zero. A four-byte operand
change clears the non-volume writable registers and preserves the returned
A/X/Y/P/SP contract while avoiding that reset-volume click.

The original filter-routed pulse speech is quieter on 8580. At cold startup,
a small OSC3 latency test recognizes 8580 and raises only the original voice-1
sustain from 6 to 15. 6581 and unknown results retain original speech settings.
The original waveform, samples, timing, other voices and high-level cleanup
remain. Hardware detection runs with interrupts and VIC DMA disabled; original
SID initialization restores the noise voice afterward. No trainer switch is
needed. Current PAL/NTSC 6581/8580 results are in final-audio qualification.

CONTROLS DURING NORMAL PLAY

All five toggles begin OFF. A press toggles once; holding it does not repeat.
F1: no normal gravity; momentum, thrust and level-specific wind remain.
F3: unlimited fuel; consumption freezes at the current quantity.
F5: normal fare countdown freeze; other costs and penalties remain.
L : unlimited lives; original crashes, landing and respawn remain.
M : smaller taxi and matching exhaust; original collision handling remains.
F7: refill the full fuel gauge once, independently of F3.
N : original next-level exit. With multiple cabbies this advances the current
    player's turn; the level changes after the active turns finish.

Green border flash means enabled; red means disabled; cyan means refilled.
Controls appear in the setup menu's unused bottom rows. Original pause and
RUN/STOP controls remain. Trainer commands and effects are bypassed during
attract demos, recording and scripted endings. Mini additionally bypasses
crash animation; its setting persists for the next live taxi.

Mini uses a 12-pixel-wide opaque body derived from the original 20-pixel body.
Four direction/gear poses and eight exhaust poses retain the original palette.
Gear-down sprites retain the original lowest occupied row. Turning mini OFF
near a wall can produce an ordinary collision as the taxi becomes wider.
Landing origins and conservative pad boundaries remain the original rules.
See MINI_TAXI.txt for geometry, memory, hooks and qualification details.

CLEANUP AND MEMORY

Safely unreachable level tails account for 12,770 removed raw bytes. Cuts retain
reachable callbacks, direct data references, full 256-byte indexed windows,
reviewed indirect graphics pointers and nine-byte sound records. Mystery is
retained completely. Retained code, original screens and color low nibbles are
unchanged; discarded tails reconstruct as zero. Color high bits are normalized
to VIC nibbles. Removed main-file residue totals 887 bytes; reclaimed unused
music totals 1,375 bytes. All nine music selections matched original SID writes
in CPU traces. Disk loaders/commands/filenames/SAVE paths are replaced by
resident operations.

All 39 runtime Dali streams occupy 19,756 bytes. Mini reserves $23C0-$26BF
(768 bytes) after optional level sprites, leaving 1,084 bytes in the allocated
safe slabs. Its 145-byte display code uses reclaimed drive-validation code
at $5D3D-$5DCD. The96-byte SID adapter uses $5DCE-$5E2D, leavingone
byte before $5E2F. Original engine addresses remain. The resident depacker preserves
$01, decimal/interrupt state, six workspace bytes and banked NMI behavior.
Protected recording RAM is $0900-$1603; level staging is $7530-$80E7.

High scores survive games in RAM and restart from the embedded original table
on cold boot. Recordings are temporary and terminate before resident assets.
An attract-demo load may replace that temporary recording. There is no disk
persistence for scores or recordings.

VERIFICATION

generated/cleanup.json and build/provenance.json: extraction, cuts, stream maps.
build/byte-verification.json: retained original bytes, hooks and memory bounds.
build/mini-semantics.json: original display equivalence, all pointer mappings,
registers/flags, mode gates, five toggles, held/released M and reserved memory.
build/safety-tests.json: recording limit/canaries and banked NMI restoration.
build/clean-rebuild.json: dependency-free ASM and exact raw/Dali rebuild hashes.
build/source-preservation.json: all 665 inventoried source/baseline files.
tests/evidence/ and evidence/: current native VICE reports/captures.
Current audio and multiplayer checks: fourPAL/NTSC6581/8580 model cases with
60original fragment traversals;12seeded player endings and fourcabbie digits.
Level coverage is150 cases: raw/Dali x PAL/NTSC x25, plus packed Mini ON x
PAL/NTSC x25, each with32 native game loops. The focused mini suite adds106
checks across PAL/NTSC. These are seeded trajectories, not full playthroughs.
build/release-summary.json: hash-bound gates included in the delivered archive.

BASELINE_BUG_AUDIT.txt is explicitly historical: it describes the earlier
38,389-byte build, including 12 seeded multiplayer endings and cabbie text
checks. Their evidence remains in ../Ultimate/ and its archived release; those
reports are not relabelled as mini-version results. Public Nostalgia fixes often
concern release-specific trainers. No unspecified fix has been copied.
BUGFIX_AUDIT.txt and tests/evidence/final-audio/ record the current independent
SID corrections and initialized primary-WAV evidence. The earlier dummy-sink
diagnostic was inconclusive and has been superseded. See each report for
precise original/reference/candidate scope and physical-hardware limitations.

The supplied GTK3VICE 3.10 path is used. Automated tests initialize supported
reSID with a silent dummy sink; this avoids the SID initialization dialog.
RunVICE.cmd uses supported reSID and normal audible output.
Native emulator checks do not establish physical C64 operation or a complete
human-played game through every rare state. Each native report labels natural
input and seeded fixtures separately.
