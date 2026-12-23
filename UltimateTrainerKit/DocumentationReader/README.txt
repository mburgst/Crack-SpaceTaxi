SPACE TAXI - CUSTOM DEMO RELEASE DOCUMENT READER
18 October 2026

Build.cmd compiles literal standalone SpaceTaxi-Docs.asm with KickAssembler and
Bitbreaker's Dali. No Python, network, original disk or external assets are
required to rebuild the raw and runnable packed PRGs.

The optional generate_reader.py maintains the text from independent project
notes and original instruction/title fields. In this workspace layout it
reads the original extracted D64 assets two directories above this folder.
DOCUMENTS.txt and documents.json are matching host text exports.

0..9 selects a topic; C/0 opens contents; RETURN advances topic.
Cursor UP/DOWN scrolls one line; held cursor keys repeat normally.
Cursor LEFT/RIGHT, F1/F3 or SPACE changes a 20-line page.
HOME goes to the top; SHIFT+HOME goes to the last page.
Q or RUN/STOP returns to BASIC. Reload SPACE TAXI to play.

Topics 4 and 6 document original secret-menu recording, the optional
TAXI-DEMO-H/M/S/T PRG data files, automatic fallback to embedded originals,
validated playback boundaries, RESET DEMO FILES deletion, optional media and
non-atomic replacement failures. Topics also cover trainer controls, original
levels, clean-run highscore eligibility and original-only provenance.

This reader is a separate program. It makes no file calls after loading and
does not change game settings, scores or demos. Reader navigation tests are
separate from the game's native custom-file I/O qualification. Current reader
receipts are under Analysis/custom-demo-io-20261018/reader and bound by hashes.
Old baseline reader reports do not qualify these changed text bytes.
