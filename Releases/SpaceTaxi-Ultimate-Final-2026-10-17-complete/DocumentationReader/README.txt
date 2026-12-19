SPACE TAXI - SEPARATE C64 DOCUMENT READER

Runnable packed program: build/SpaceTaxi-Docs.dali.prg
Runnable raw program: build/SpaceTaxi-Docs.prg
Literal standalone source: SpaceTaxi-Docs.asm
Build: run Build.cmd (64tass 1.60.3243, Bitbreaker's Dali 0.3.5).
Override SPACETAXI_64TASS or SPACETAXI_DALI for other local tool paths.
Only the standalone ASM and Build.cmd are needed to reproduce both PRGs.
The maintainable generator is optional and reads original module-title fields.

The reader is a separate program, not an overlay on a running game. Load
the game again after returning to BASIC. It never opens a score file or
changes game settings. Game, reader and mutable score data can share a D64.

Controls
--------
0..9 select a document; C/0 opens contents; RETURN advances document.
Cursor UP/DOWN scroll one line, with standard KERNAL cursor-key repeat.
Cursor LEFT/RIGHT or F1/F3 flips a 20-line page; SPACE flips forward.
HOME goes to the first line; SHIFT+HOME goes to the final page.
Q or RUN/STOP restores the standard display and returns to BASIC.
The game's physical LEFT ARROW key is unrelated to reader cursor-left.

Ten documents cover original controls, all original level names, trainer
behavior, secret features, clean-run score rules, disk files, project limits,
sources/credits and reader navigation. Body text has 38 columns with margins;
the topic header, line counter and navigation footer stay visible.

Documentation scope
-------------------
Original in-game instructions are identified as original. New playing,
trainer and project notes are independent prose. The gathered internet
manual/interview references and release comparisons are in PROVENANCE.txt.
No Nostalgia/Crest code, artwork, fonts or retyped manual is reused.
The host DOCUMENTS.txt is the matching readable text export.

Qualification
-------------
Both final current-reader native runs passed under
Analysis/docs-reader-20261016/native-reader-current-packed and
Analysis/docs-reader-20261016/native-reader-current-raw-score-disk. Each cold-
booted its runnable PRG in hidden GTK3VICE3.10 and used physical CIA/KERNAL
keyboard-matrix input. The packed run checked 109 complete 1000-cell states
and all 791 lines across ten documents. The raw run separately checked the
two changed score/disk documents (154 lines), navigation and RUN/STOP exit.
All navigation routes, held cursor repeat, release stability and end clamps
passed. Packed Q exit and raw RUN/STOP exit both restored BASIC.
Both had zero post-load ROM
LOAD/SAVE calls and closed owned VICE normally without a kill.
This is not a physical C64 hardware claim.
The first prototype's Dali-stack-dependent RTS exit was corrected to an
explicit BASIC warm start; the failed prototype receipt remains historical.
Literal-reproduction-scorefilename verifies ASM+Build.cmd-only rebuilds.
QUALIFICATION.json binds current files and all selected receipts by SHA256.

Actual D64 companion check
-------------------------
The reproduced three-file game disk also passed a separate reader load:
Analysis/docs-reader-20261016/native-reader-final-d64-05/qualification.json.
It used an untouched copy of SpaceTaxi-Ultimate.d64, true 1541 emulation and
disabled drive traps. Ordinary BASIC LOAD "TAXI DOCS",8,1 loaded all 11,278
packed payload bytes exactly, then RUN started this reader. Startup LOAD/RUN
used explicitly declared emulator keyboard-buffer input; navigation used
66 physical CIA/KERNAL matrix roundtrips. All 154 score/disk document lines,
33 complete screen states, navigation and normal Q exit passed. The reader
made zero further ROM LOAD/SAVE calls, and owned VICE closed normally.
Both the test copy and original disk remained unchanged.

The independent D64 builder reproduces two byte-identical images and verifies
all file payloads, raw directory-name bytes and the complete BAM allocation.
Its filenames are SPACE TAXI, TAXI DOCS and TAXI-HISCORES. The score seed is
the user-supplied original 250-byte table in its original $4A89 PRG wrapper.
c1541 receives lowercase filename arguments so directory bytes use ordinary
uppercase PETSCII letters rather than shifted high-bit letters.
The disk-load summary is beside the disk as
SpaceTaxi-Ultimate.reader-disk-qualification.json. Overall game qualification
is separate from this reader and disk-packaging check.
