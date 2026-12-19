SPACE TAXI - ORIGINAL-ONLY TRAINER MENU SUCCESSOR

Playable program: build/SpaceTaxi-Ultimate.dali.prg
One literal compilable source: SpaceTaxi-Standalone.asm
Maintainable entry point: SpaceTaxi.asm
Assembler: 64tass 1.60.3243. Packer: Bitbreaker's Dali 0.3.5.
Assemble.cmd builds the literal source and packs it.
Build.cmd rederives assets and hooks from ../D64 and the verified original disk.
RunVICE.cmd / RunVICE8580.cmd use GTK3VICE3.10 with SID engine256/257.

This is a separate successor. UltimateFixes remains the accepted rollback.
All game code/assets derive from the verified original game. Reference release
screens/manual/play behavior were studied; no Nostalgia/Crest game code or assets
are build inputs. Added taxi graphics derive from the original taxi sprites.

SETUP AND RUNTIME
Up/down (joystick or cursor) selects. Left/right or SPACE changes.
FIRE or RETURN starts the original cabbie/shift setup.
Menu YES starts each continuous effect ACTIVE and permits its hotkey.
Menu NO clears the effect and ignores that hotkey.
Turning an allowed effect OFF during play retains permission to turn it ON again.
Refill and skip are one-shot commands: YES permits a press; they do not act at boot.
Flags apply to all cabbies and persist until changed or cold restart.
Original attract demos, recording mode and scripted ending bypass effects/keys.

F1: omit the vertical level-gravity addition; thrust/momentum remain.
F3: hold fuel quantity (C= can fill an already low tank).
F5: freeze normal fare countdown. Landing/killed-fare penalties are separate.
L: infinite cabs; original crashes and respawn remain.
M: original-derived smaller taxi/exhaust; normal collision/landing remain.
F: free normal fuel-pad purchases, including when cash is zero.
C: harmful collision immunity; original portals and switches remain usable.
1: once a fare is aboard, request UP PLEASE through the original exit opening.
P: omit wrong/rough landing fare reset and killed-fare cash penalties.
K: prevent the taxi's passenger-killing collision branch.
I: bypass the original control transform (Interference).
E: omit wind/attraction; use original G base gravity and ordinary L downward
   gravity; bypass the Fast Break gate speed check and open its original cells.
   Turning E OFF restores the original Fast Break gate once.
S: use original Trainer A thrust (vertical20/256, horizontal17/256).
V: freeze moving B/T/U/Y terrain; Y hostile sprites remain.
   Keep X growth, M switches and W portals, which are required for progression.
C= (COMMODORE modifier key): one-shot full fuel reload, once per press.
F7: secondary refill key with the same menu permission.
LEFT ARROW: level skip. This is the top-left C64 key beside1, not cursor-left.
   It finishes the current cabbie's turn via original6BFD. With multiple cabbies,
   the next level begins after all active cabbies have finished their turns.
Green border=effectON, red=OFF, cyan=refill; original border returns after8 loops.

ORIGINAL SECRET FEATURES AND UTILITIES
Easy Secret Menu YES: at original instructions, '*' opens the original secret
menu without the original two arrow counters/completion gate.
Secret Level in Selector YES: unlock Y (Mystery) in the original manual demo/random
selector. It does not change ordinary standard-shift progression or disable kills.
Use the original secret menu's option4 to enable manual demo/random selection.
With both permissions NO, original secret gates remain in force.
See End First previews the original ending before cabbie setup, then returns
without consuming lives or cashing out a player's turn.
Reset Scores calls the original in-RAM score reset. Scores are not saved to disk.
Reset Demo Files resets RAM recording mode; the one-file cache always retains
the four original immutable demo streams. Custom recordings are not disk files
or persistent saved demos in this build.
SID speech mode AUTO uses original-derived cold detection;658/858 force the
independently implemented speech sustain setting for that chip family.

The additional environment/speed/movement trainer scopes above are our explicit
original-code definitions. Exact parity with similarly named reference options
has not been established. The reference behavior matrix records that limitation.

MEMORY AND BUILD EVIDENCE
Resident runtime trainers:7227..73C5; Extras:80E8..82FF (always-visible RAM).
Modal menu:0D00..128B only during setup. Four packed fragments stage0902..0BDD.
Original demos may reuse0902 after setup. Original level destination7530..80E7.
Dali decoder:FEF4..FFF9, called only with all RAM visible ($01=$34).
The decoder has a legitimate RAM instruction atFFD5. Disk guards must test
HIRAM, e.g. (@cpu:$0001 & $02) != $00, to distinguish ROM LOAD/SAVE from RAM code.
Sources,25levels,10sprite overlays,4demos,9music selections,voice and ending remain.
Cleaned original level tails/color metadata, main residue and music residue
retain the prior original-only cleanup proofs. Two new redundant thrust-high
wrappers were omitted: all25 original high thrust bytes are invariant zero.

Packed program: 39812 bytes
Packed SHA256: 9680dfeaec25a84d6b792a97034df6220e22576a98b02d764b561bae48d94c81
43 resident fragments: 20488 bytes; 313 audited free bytes.
Byte/source/input/menu/utility CPU and native checks are recorded under
../Analysis/trainer-menu-20261012. Native full standard-shift playthrough remains
in progress under ../Analysis/full-playthrough-20261012/menu-attempt-02.
Do not infer a complete playthrough from seeded component tests.
