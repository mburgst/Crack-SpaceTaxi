SPACE TAXI - ORIGINAL-DERIVED DISK-FREE BUILD

Run build\SpaceTaxi-Ultimate.dali.prg, or double-click RunVICE.cmd.
All 25 original level modules, ten optional sprite files, four original demos,
graphics, sampled speech, nine music selections and the ending are resident.
No game bytes or cleaned assets from other cracking groups are build inputs.
The original disk and the old WIP are preserved outside this successor folder.

SOURCE AND BUILD

SpaceTaxi-Standalone.asm is a literal single source file. It contains the
readable original engine, new loader/trainers and embedded original-derived
data. It has no .include or .binary dependencies. Run Assemble.cmd to assemble
it with 64tass and pack the runnable PRG with Bitbreaker's Dali 0.3.5.
Standalone edits are built with Assemble.cmd. Build.cmd regenerates this
file from the modular sources and original assets, replacing standalone edits.

The maintainable version is SpaceTaxi.asm, generated/taxi-cmd.asm,
trainers.asm, loader.asm and includes/. Assemble either form with 64tass -i
--cbm-prg. The unpacked intermediate contains RAM behind I/O and ROM; use the
Dali output for ordinary C64 LOAD/RUN. A monitor must load the intermediate
under bank RAM before returning to bank CPU.

Assemble.cmd needs only 64tass and Dali. Override SPACETAXI_64TASS and
SPACETAXI_DALI if installed elsewhere. The defaults match this workspace.
Build.cmd additionally regenerates and audits all assets from the original
disk and D64 exports, using Node.js, Python 3 and py65. Those scripts refuse
changed original-disk/main hashes and compare all 51 exports against the disk.
Every runtime Dali stream is regenerated; existing packed caches are not trusted.
Full regeneration and original-comparison tests use the surrounding workspace:
../Space_Taxi_(Original).d64, ../D64/ and ../SourceBaseline/ (and ../Analysis/
for the preservation inventory). The release archive contains the successor;
Assemble.cmd builds it without those surrounding game files.

Regenerator 2000 plus 64tass is the selected reverse-engineering toolchain:
the original engine disassembly round-trips byte for byte before patches.
The annotated analysis project is ../Analysis/projects/taxi-cmd-analysis.regen2000proj.
The build emits VICE symbols, a complete listing, a memory map and provenance.

IN-GAME CONTROLS

All trainers begin OFF and can be toggled during normal gameplay.
F1: toggle no gravity; momentum, thrust and level-specific wind remain.
F3: toggle unlimited fuel; freezes consumption at the current quantity.
F5: toggle fare countdown freeze; other fare penalties/costs remain.
L : toggle unlimited lives; original collisions, death and respawn remain.
F7: refill the complete fuel gauge once, independently of the F3 setting.
N : use the original next-level exit. With multiple players this advances
    the current player's turn; the level changes after the active turns finish.
Green border flash: trainer enabled. Red: disabled. Cyan: fuel refill.
Controls are also shown in the original setup menu's unused bottom rows.
The original pause and RUN/STOP controls remain. Trainers are bypassed for
attract demos, recording and scripted ending sequences.

CLEANUP

Removed 12,770 raw bytes of safely unreachable level tails. Cuts retain all
reachable callback code, direct data references, full 256-byte indexed windows,
reviewed indirect graphics pointers and nine-byte sound records. Mystery is
retained completely. Original screens, colour low nibbles and retained code
are unchanged. Discarded tails reconstruct as zero, so a previous level's
state cannot leak through them. Colour high bits are normalized to VIC nibbles.

Removed 887 bytes of main-file assembler residue and reclaimed 1,375 unused
music bytes. The original/cleaned music streams and SID writes matched in CPU
traces for all nine selections. The obsolete disk loaders, commands, filename
strings and SAVE paths are replaced by resident operations. All 39 runtime
Dali streams occupy 19,756 bytes; 1,852 bytes remain in the allocated safe slabs.
The full runnable Dali PRG is 38,389 bytes including its load address.

High scores survive games within the same run and restart from the embedded
original disk table after a cold restart. Recording is temporary in the original
RAM buffer; disk persistence is omitted. Recording cannot grow into resident
assets: it terminates the command stream at the original page-$16 limit.
An original attract-demo load can replace that temporary recording.

EVIDENCE

generated/cleanup.json: original-only extraction, every level cut and music proof.
build/provenance.json: input hashes and all runtime stream placements.
build/byte-verification.json: original retained bytes, patch targets and bounds.
build/safety-tests.json: recording canaries, an original-overwrite negative
fixture, recording completion and banked-out NMI/IRQ/decimal/ZP restoration.
build/clean-rebuild.json: single-source hash and exact raw/Dali rebuild hashes.
tests/evidence/: native VICE boot, level/callback and trainer reports.
tests/evidence/final-ending: seeded single-player complete ending, cash-out,
high-score prompt, Return input and return to the original title loop.
tests/evidence/bug-audit-multiplayer: two-/four-player PAL final and secret-level
ending fixtures, original asset/canvas checks, cashout, highscore and handover.
BUG_AUDIT.txt: public Nostalgia V1-V4 notes checked against our original code;
original cabbie displays verified, unspecified sprites/SID audio left unproven.
tests/evidence/bug-issue-evidence-audit.json: hashes binding those issue checks
and full bank-RAM/framebuffer captures to this unchanged runnable PRG.
evidence/keyboard-natural-pal and keyboard-natural-ntsc: original joystick
menus from cold boot, followed by CIA keyboard press/hold/release tests.
tests/README.txt: repeatable native tests and distinctions between input methods.

The original engine keeps its original addresses. The resident depacker turns
off IRQs, clears decimal mode, saves $01 and all six workspace bytes, installs
a RAM NMI vector, reads all RAM with $01=$34, then restores the original state.
Protected recording RAM is $0900-$1603; optional sprites end before $23C0;
the level staging area is $7530-$80E7. Build assertions protect each boundary.

Native VICE evidence is emulator evidence. Physical C64 hardware and a complete
human-played run through every rare callback/ending remain additional checks.
