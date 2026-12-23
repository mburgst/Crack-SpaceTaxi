"""Build literal independent reader source and screen-code document collection.

Only original supplied level-name bytes are read; no foreign executable, art,
font, packed stream or document retype is a build input.
"""
from pathlib import Path
import hashlib,json,textwrap
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

TOPICS=[
('CONTENTS', '''SPACE TAXI - READING ROOM

An independent companion to the original-derived one-file game.

1  FLYING AND ORIGINAL CONTROLS
2  SHIFTS AND LEVEL DIRECTORY
3  TRAINERS AND LIVE HOTKEYS
4  SECRET MENU AND MYSTERY
5  HIGHSCORES AND FAIR PLAY
6  DISK FILES AND LOADING
7  PROJECT NOTES AND LIMITS
8  SOURCES AND CREDITS
9  HOW TO USE THIS READER

Press a number to open a document.
RETURN opens the next document.
C or 0 returns here.

UP/DOWN scroll one line. Hold a cursor key for repeat. LEFT/RIGHT or F1/F3 turn a page. SPACE also moves forward. HOME goes to the top; SHIFT+HOME goes to the end. Q or RUN/STOP returns to BASIC.

This program reads from its own memory after loading. It does not load the game, change settings, or access a score file.
'''),
('FLYING AND ORIGINAL CONTROLS', '''ORIGINAL IN-GAME INSTRUCTIONS

The following text is decoded from the instruction screen on the supplied original game disk, not from another group's manual retype.

{ORIGINAL_INSTRUCTIONS}

END OF ORIGINAL INSTRUCTIONS

PROJECT QUICK PLAY GUIDE

Use a joystick in port 2. Directions apply thrust; momentum remains when you let go. FIRE lowers the landing gear. Brake before descending onto a pad, and wait until the passenger has finished walking before taking off. UP launches the cab and retracts its gear.

Collect a waving passenger without landing on him. Follow the displayed destination. After serving the required pads, the passenger asks to leave upward. Fly through the opened top exit.

Watch fuel, landing-speed and takeoff indicators. Fuel pads sell refills. A damaged cab is replaced while cabs remain. Fast, smooth deliveries earn tips in addition to fares.

At the original title: joystick UP shows scores; DOWN opens instructions; FIRE begins setup. Select one to four cabbies, then a shift. Cabbies share port 2 and take turns. SHIFT LOCK pauses. RUN/STOP aborts to the title.

The original instructions also accept F8 to reset the score table. In the new disk build, consult document 5 for persistence and eligibility.

PROJECT PLAYING NOTES

Keep clear space above a passenger before landing. The cab may touch terrain safely at a valid landing pad only when its gear, speed and horizontal placement satisfy the original checks.

Thrust changes velocity rather than instantly moving the cab. Counter-thrust can slow a drift, but momentum must be allowed for near walls. Lowered gear also changes the movement response and the opaque sprite footprint.

Refueling is a normal paid transaction, separate from the F3 infinite-fuel trainer and the C= one-shot refill trainer. The landing gear and passenger state still matter when a trainer is enabled.

Only a cabbie's own turn ends after a successful exit. With several cabbies the next level begins after the remaining cabbies have finished their turns. The level-skip command follows that same original turn transition.

Use the original dashboard lamps rather than assuming every pad is safe at a given speed. Collision immunity does not replace all landing and passenger rules. Passenger protection is a separate trainer.
'''),
('SHIFTS AND LEVEL DIRECTORY', '''ORIGINAL GAME: SHIFTS

Morning, Day and Night each cover eight screens. Standard visits the 24 ordinary screens in order. Random chooses their order. Completing the full shift reaches the additional Mystery screen.

The following directory is decoded from the supplied original game's level-name fields. Letters are the original module names, not a new ordering system.

{LEVELS}

PROJECT NOTES ON LEVEL RULES

Teleports and Puzzler switches remain usable with collision immunity. Their special contact paths are needed for navigation.

Beanstalk grows new terrain and changes its physical pad count. The one-fare trainer limits fare selection without deleting pads or stopping growth.

Electroids, Shift-O-Rama and On The Move are the moving-terrain targets of V. V leaves Beanstalk growth and Mystery's original terrain and sprites running.

Interference and The Switch alter controls. I bypasses those control effects. E and S are separate: E handles selected special environment behavior; S normalizes the underlying movement fields.

Turbo and the gravity/wind screens have their own original movement profile. S selects the original Beach profile; F1 can additionally omit gravity.

Fast Break keeps its original gate timing and cells. E bypasses its speed test and bounce without removing the gate mechanism.

Mystery remains the original bonus screen. Selecting it through the optional manual selector does not itself make the cab invulnerable.
'''),
('TRAINERS AND LIVE HOTKEYS', '''PROJECT TRAINERS: PERMISSION FIRST

The start menu appears once, before the game is unpacked. Page 1 holds the TRAINERS; O opens page 2, OPTIONS / UTILITIES, and B returns. D shows a short guide to the game. Select a row with UP/DOWN or press the key shown beside it; LEFT/RIGHT changes it. FIRE or RETURN starts the game at the original title. The choices stay set for every game until the program is loaded again.

For a continuous trainer, YES means its effect starts active and its hotkey may toggle it OFF and ON in play. NO means the effect is off and its hotkey has no effect. Release a trainer key before pressing it again; holding does not repeat.

Refill and level skip are one-shot commands. YES permits their keys; it does not execute either command at startup. NO makes those keys inactive.

Effects apply to all cabbies. Attract demos, recording and the scripted ending bypass trainer effects and runtime keys.

F1  NO GRAVITY
Omits the level-gravity addition. Thrust, momentum and other forces remain. F1 retains priority when E or S is active.

F3  INFINITE FUEL
Holds fuel quantity. It does not fill an already low tank; use the permitted C= or F7 command to refill once.

F5  FREEZE FARE TIMER
Holds the ordinary fare countdown. Penalties have their own P trainer.

L  INFINITE CABS
Crashes and respawns still occur, but the selected cabbie does not lose a cab.

M  SMALL TAXI
Uses a narrower body and exhaust derived from original taxi pixels. The actual sprite footprint shrinks; landing limits stay original. Restoring the large taxi beside an obstacle can cause a normal collision.

F  FREE FUEL
Normal purchases on a fuel pad do not deduct cash. This also permits purchases with no money. It does not refill in mid-air.

C  NO COLLISIONS
Suppresses harmful collisions, including Rebound's bounce path. Original switches and portals remain usable. Protecting fares from the taxi is a separate option.

1  ONE FARE PER LEVEL
Uses a virtual fare limit of one while preserving the real pads. An initially aboard Day Shift fare retains Pad 1 as its destination. The first selected pickup is Pad 1 and then uses the original upward-exit request.

Beanstalk may keep growing while this trainer is active. Fuel-pad eligibility uses the same virtual limit. Turning it off resumes original comparisons; it cannot undo an upward-exit request already made.

P  NO FARE PENALTIES
Omits wrong/rough landing fare resets and killed-fare cash penalties. Normal countdown, fuel costs and payments remain separate.

K  CANNOT KILL FARES
Prevents the taxi's passenger-killing collision branch. It does not grant the taxi general collision immunity.

I  NO CONTROL EFFECTS
Bypasses random controls in Interference and remapped directions in The Switch.

E  NO ENVIRONMENT EFFECTS
Removes Black Hole attraction while keeping its base gravity. Magnets uses downward gravity. Fast Break bypasses only its speed threshold and bounce. Blizzard and Rebound wind remain original.

S  NO SPEED MODIFIERS
Independently selects the original Beach movement profile: thrust 17/256 on both axes, gravity 1/256 and wind zero. S works with E either off or on.

Turning S off restores original level fields, with E's own gravity adjustment if E is still on. Turning E off leaves S on. F1 can independently omit vertical gravity. Neither S nor E replaces live level metadata.

V  FREEZE MOVING TERRAIN
Freezes Electroids, On The Move and Shift-O-Rama. Mystery remains original. Beanstalk growth, Puzzler switches and Teleport portals remain available for progression.

C= OR F7  REFILL FUEL
One press fills the tank. C= means the physical COMMODORE modifier beside left SHIFT, not cursor-left. F7 is an alternative with the same permission.

LEFT ARROW  LEVEL SKIP
Use the physical top-left C64 key beside 1, not cursor-left. One press finishes the current cabbie's turn through the original transition. In multiplayer, all active cabbies must finish their turns before the level advances.

Green/red border feedback means an effect is ON/OFF; cyan acknowledges refill. The original border returns after eight gameplay loops. A scene transition finishes pending feedback before installing the new scene color.

HIGHSCORES
Using any gameplay cheat makes that run ineligible for saved highscores. Switching the effect off later does not restore eligibility. See document 5.
'''),
('SECRET MENU AND MYSTERY', '''ORIGINAL SECRET FEATURES

The original game contains a secret menu and a 25th screen, Mystery. The menu includes demo/recording and manual selection controls plus information about the author. These original features remain in the one-file game.

The original instruction-screen puzzle uses PI, then the up-arrow character key, then *. The up-arrow character key is not a cursor key. The puzzle's color steps are described in the original Mystery screen. The new Easy Secret Menu option offers a simpler access route.

PROJECT ACCESS OPTIONS

EASY SECRET MENU: at the original instructions screen, * opens the secret menu without its ordinary unlock gate. This is an access option, not a live toggle.

SECRET LEVEL IN SELECTOR: permits Y / Mystery in the original manual selector. Ordinary full-shift progression remains unchanged. Selecting Y does not disable hazards.

MANUAL SELECTION ROUTE
Enable both access options in the start menu and begin a game once. RUN/STOP returns to the title. Move the joystick DOWN for instructions and press *.

In the secret menu, 4 selects manual screen selection and 7 leaves that menu. FIRE returns to the title. Start again, choose the Random shift and select the desired original module letter. Y is Mystery when its selector option is permitted.

OTHER OPTIONS / UTILITIES

SEE END FIRST previews the original ending once, before the original title appears. It does not spend a cab or cash out a turn.

CUSTOM DEMO RECORDING

The original secret menu includes option 1, RECORD YOUR OWN DEMO. Choose it, then press H, M, S or T when the original screen prompt appears. Those are the four original attract-demo screen slots. Fly with the joystick in port 2; a crash ends recording.

When recording ends, the game attempts to save that slot automatically as TAXI-DEMO-H, TAXI-DEMO-M, TAXI-DEMO-S or TAXI-DEMO-T on the device used to load the game, if its number is 8 through 30. A new recording replaces the file for that slot.

These are optional PRG data files, not runnable programs. They hold bounded original-style control/count pairs at load address $0902. The new writer omits the unrelated trailing byte found in the original disk demos. Do not rename an arbitrary PRG as a demo.

When an attract demo selects that screen, the game tries its custom file automatically. A missing, malformed, overlong or unreadable file falls back to the embedded original demo. Custom playback ends safely at its validated boundary even if the cab has not crashed.

The recording buffer has a fixed safe capacity. Once it is full, new input is no longer recorded and the live cab receives neutral input until recording ends. The completed bounded stream can still be saved.

Missing media, write protection, a full disk or an ordinary file-I/O error does not make the game depend on the optional file. A failed save returns to the title. It does not promise that an older file survived a failed replacement.

RESET DEMO FILES attempts to delete all four TAXI-DEMO-H/M/S/T files and clears the original RAM recording mode and secret-menu counters. Missing files and failed deletion attempts are ignored. Embedded originals remain intact; any custom file that could not be deleted may still load later.

Without an available supported device, the game continues with its embedded original demos. Custom recordings are not persistent across reloading unless their files were saved successfully.

SID SPEECH MODE AUTO performs the original-derived cold detection. 658 and 858 force the independently implemented speech sustain setting. This does not switch the physical SID chip or the emulator's chosen chip model.

RESET SCORES clears the original score table. Persistence and fair-play rules for the new disk build are covered in document 5.
'''),
('HIGHSCORES AND FAIR PLAY', '''PROJECT SCORE POLICY

Saved highscores are reserved for runs in which no gameplay cheat has been used. Once a cheat has affected a run, switching it off later does not make that run eligible again.

A menu permission alone is not the same as using a one-shot command. Refill or skip must actually execute to taint a run. Continuous trainers set to YES start active, so those runs are ineligible immediately.

The small taxi is a cheat because its opaque sprite footprint changes real collision contacts. No Gravity, Infinite Fuel, Free Fuel, Infinite Cabs, timer freeze, collision/fare/control/environment/speed/moving-terrain changes, One Fare, refill and skip are gameplay cheats.

Original manual Random-shift level selection and the original secret-menu collision cheat also make the run ineligible. Merely allowing secret-menu access or the secret level, choosing SID speech mode, or previewing the ending does not by itself count as using a cheat.

Ineligible scores do not enter the normal Immortal Cabbies table. Eligibility stays lost even if the active cheat is later turned off. Start a fresh clean run to compete for saved scores.

OPTIONAL PERSISTENCE

The disk build loads TAXI-HISCORES automatically at cold startup, from the disk device used to load the game, when that device is 8 through 30. After an eligible original highscore name entry, it saves the table automatically to the same device.

TAXI-HISCORES is a separate PRG data file, not a runnable program: its load address is $4A89 and its payload is the original 250-byte score table. All levels and other game assets remain in the one-file game.

A missing, short, overlong or wrongly addressed score file leaves the embedded table intact. Use a correctly generated game disk rather than renaming unrelated files as highscores.

Without a disk, scores remain in RAM. Keep the disk writable to retain changes. Disk access is optional score storage rather than a requirement for loading levels or continuing play.

Original title UP displays Immortal Cabbies. The original instructions screen accepts F8 to reset the table. The start menu's RESET SCORES utility clears the same original table.

Resetting is a deliberate table operation, not a scored run. Reset persists even after a trained run; all original reset routes must update the saved table too. Reset does not enable or disable any trainer menu setting.

This reader has no score editor and never changes the game or disk. Use the final game's release notes for its tested disk-error behavior and exact qualification results.
'''),
('DISK FILES AND LOADING', '''SEPARATE PROGRAMS, ONE GAME FILE

SPACE TAXI is the runnable game. All original screens, music, sprites, voice and four attract-demo streams are embedded. Gameplay does not require individual level files.

TAXI DOCS is this separate runnable reader. It contains its own code and text. Load it independently when you want instructions. Reading docs does not overwrite a saved score file.

For a 1541 disk on device 8:
LOAD "SPACE TAXI",8,1
RUN

To read this collection:
LOAD "TAXI DOCS",8,1
RUN

Q leaves the reader for BASIC. Load the game again to play. The reader does not attempt to preserve a running game in RAM.

THE D64 COMPANION DATA

TAXI-HISCORES holds the original 250-byte score table in a PRG wrapper. The game loads and saves it on the disk device used for the game load, for device numbers 8 through 30. Keep that disk writable if you want changes retained.

OPTIONAL CUSTOM DEMO FILES

TAXI-DEMO-H
TAXI-DEMO-M
TAXI-DEMO-S
TAXI-DEMO-T

The release disk does not need seed copies of these files. The original four attract demos are already inside SPACE TAXI. Secret-menu recording creates or replaces the selected custom slot when saving succeeds; document 4 explains the route.

Custom files are PRG data with a $0902 header and complete control/count pairs. Their payload must be nonempty, even in length and no larger than 3328 bytes. Invalid data is rejected before playback and the corresponding embedded original is used.

Only optional data is accessed during play: the score table and custom demo slots. Levels, graphics, sound and built-in demos do not need disk loading. The reader itself performs no disk I/O after loading.

PRG WITHOUT A D64

The game can run from its standalone PRG. Standard KERNAL file I/O uses the remembered boot device only when it is 8 through 30. A loose-file device can hold the optional files beside the game; the game does not require a D64 container.

With no usable disk device, scores remain in RAM, original demos remain available and the game can continue. Missing files or ordinary failed saves return safely. Native VICE error tests are recorded separately; this is not a physical sd2iec hardware qualification.

Keep writable media available if you want custom recordings or clean highscores retained. Save replacement is not atomic: a failed overwrite can lose an older file. Keep backups of recordings you want to preserve.

NOSTALGIA DIRECTORY CROSS-CHECK

The clean V4 disk audit identifies a game, separate docs, one highscore entry and four numbered demo files. Those four demos match the supplied original M/S/H/T streams. V1 also separated docs, scores and four small entries.

The comparison establishes file roles only. Our embedded demos come from the supplied original disk, and our custom file I/O is independently implemented from original recording behavior. No foreign executable, font, sprite, document retype or loader bytes are build inputs.

Our disk separates the game, reader and TAXI-HISCORES. Custom TAXI-DEMO-H/M/S/T files are created only when the player records them successfully. The final release notes carry the exact disk listing and disk-error qualification results.
'''),
('PROJECT NOTES AND LIMITS', '''ORIGINAL-ONLY DEVELOPMENT

The supplied original disk is the source of game code, level data and assets. New trainers, the loader, menus and this reader are independently implemented. The small taxi is generated from original taxi pixels.

Other releases were used as public descriptions or black-box behavior references. Their code and assets are not build inputs. Similar feature names do not establish identical implementation or exhaustive parity.

The game uses Bitbreaker's Dali packer. Its standalone ASM embeds the original-derived assets and assembles without external binary includes. This reader's standalone ASM also embeds its own independent text and needs no game files.

NO SPEED MODIFIERS AND ENVIRONMENT

Our S and E effects deliberately work independently, as requested. Each has its own menu permission and runtime toggle. The historical reference interaction is not a requirement for this version.

BUG CHECKS AND LIMITS

The earlier feedback fix finishes a trainer border flash before a normal level transition. A late flash cannot restore the previous scene's border over the next scene's colors.

The project preserves the original timing shortcut in Beanstalk: an early passenger may allow an exit before every possible leaf has grown. There is no established original-author erratum requiring removal.

Reports about 8580 gear timbre and early-VIC title sparkle remain hardware reproduction leads. An emulator result does not prove a physical analog sound or video correction. No speculative hardware patch is described as fixed.

Tests distinguish physical key input, actual native effects, CPU branch checks and full playthroughs. A component fixture is not called a full playthrough. Qualification reports bind results to the exact PRG hash.

Earlier release directories remain rollback copies. Use the final disk's release notes to identify the current game build. This reader documents behavior, not a promise that unrelated historical test receipts apply to a newer file.
'''),
('SOURCES AND CREDITS', '''GAME AND PROJECT CREDITS

Space Taxi was created by John F. Kutcher and published by MUSE Software in 1984. Original supplied game assets remain attributed to their creators.

This reader, navigation code, project notes and trainer explanations were written independently for this project. It uses the standard C64 ROM character set rather than copied game or reference-release fonts.

PRIMARY PROJECT INPUTS
Supplied original Space_Taxi disk and its extracted D64 files; original module names and existing original-only analysis; our TRAINER_OPTIONS and README; the user's requested controls and no-cheats-used score policy.

PUBLIC PROSE REFERENCES

Nostalgia V4 public release summary:
csdb.dk/release/?id=245976

V3: csdb.dk/release/?id=245818
V2: csdb.dk/release/?id=245773
V1: csdb.dk/release/?id=16458

Official V1 release page:
www.n0stalgia.org/common/pages/
releases.php?id=176&op=showrelease

C64Games original-manual collection:
c64games.de/hugo.php?helpfiles=
/s/space_taxi_anl.zip

The English manual in that collection explicitly credits a Nostalgia retype. It was consulted for basic controls, not copied wholesale or included as an original project file. The German scan and author interview are not presented here as reproduced documents.

C64-Wiki article:
www.c64-wiki.com/wiki/Space_Taxi

Hardware report by John64:
www.lemon64.com/forum/
viewtopic.php?t=38864

The host source package includes exact URLs, metadata and the independent notes in PROVENANCE.txt. Internet descriptions are leads; original-only behavior checks decide code changes.

No other group's program or document-reader implementation, artwork or retyped manual is included.
'''),
('HOW TO USE THIS READER', '''READING CONTROLS

0..9: jump to a document; 0 is contents.
C: contents.
RETURN: next document, wrapping after 9.

Cursor DOWN: scroll one line down.
Cursor UP: scroll one line up.
Hold a cursor key for standard repeat.

Cursor RIGHT or F3: next 20 lines.
Cursor LEFT or F1: previous 20 lines.
SPACE: next 20 lines.

HOME: beginning of this document.
SHIFT+HOME: end of this document.
Q or RUN/STOP: return to BASIC.

The last page is aligned with the final line, so it may overlap the previous page. UP/DOWN never wraps at an end. Topic selection always starts at its first line.

The status row shows the topic number and the first visible line versus total lines. Text is 38 columns wide with a one-character margin on both sides. Twenty body rows leave navigation controls visible.

On a real C64, UP and LEFT are shifted cursor keys. The reader receives ordinary KERNAL character input, so use the emulator's normal C64 key mapping. The game's physical LEFT ARROW skip key is unrelated to this reader's cursor-left navigation.

This program leaves IRQ scanning running for reliable keyboard repeat. It makes no disk calls after initial loading and does not need a joystick. Reading can continue with the drive detached.

BUILDING
SpaceTaxi-Docs.asm is a literal standalone source. Build.cmd uses KickAssembler plus Dali and creates raw and Dali-packed PRGs. No Python, network access, original disk or other binary assets are needed for that build.
''')]

def wrap(text):
 result=[]
 for para in text.strip().split('\n'):
  if not para.strip():result.append('');continue
  result+=textwrap.wrap(para,38,break_long_words=True,break_on_hyphens=False)
 assert len(result)<=255
 return result
def codes(line):
 line=(' '+line.upper().ljust(38)+' ')
 assert len(line)==40 and all(32<=ord(c)<96 for c in line),repr(line)
 return bytes(ord(c)-64 if '@'<=c<='_' else ord(c) for c in line)
def record(label,rows):
 out=[label+':']
 for row in rows:
  out.append('    .byte '+','.join('$%02x'%v for v in codes(row))+' // '+row)
 return '\n'.join(out)+'\n'
def main():
 sequence='QOIAXEWMCFLGVNBPKDJSRUHTY';names=[];bindings={}
 for i,letter in enumerate(sequence,1):
  p=ROOT/'D64'/('taxi-mod-'+letter.lower()+'.prg');data=p.read_bytes()
  name=data[2122:2142].decode('ascii').strip();names.append('%02d  %s  %s'%(i,letter,name))
  bindings[str(p.relative_to(ROOT))]=hashlib.sha256(data).hexdigest()
 instpath=ROOT/'D64/taxi-inst.prg';inst=instpath.read_bytes();assert len(inst)==1002 and inst[:2]==b'\x00\x3c'
 bindings[str(instpath.relative_to(ROOT))]=hashlib.sha256(inst).hexdigest()
 # Original screen is plain screen-code text. Join wrapped screen lines, retaining wording.
 original=' '.join(''.join(chr(v+64) if 1<=v<=26 else chr(v) if 32<=v<96 else ' ' for v in inst[2+i:2+i+40]).strip() for i in range(0,1000,40))
 topics=[(title,text.replace('{LEVELS}','\n'.join(names)).replace('{ORIGINAL_INSTRUCTIONS}',original)) for title,text in TOPICS]
 content=[];manifest=[]
 for n,(title,text) in enumerate(topics):
  lines=wrap(text);content.append((title,lines));manifest.append({'topic':n,'title':title,'lines':len(lines),'text':text.strip()})
 out='.const TopicCount = '+str(len(content))+'\n'+(HERE/'reader-engine.asm').read_text()+'\n'
 out+='TopicBodies: .word '+','.join('Doc%d'%n for n in range(len(content)))+'\n'
 out+='TopicTitles: .word '+','.join('Title%d'%n for n in range(len(content)))+'\n'
 out+='TopicLines: .byte '+','.join(str(len(lines)) for _,lines in content)+'\n'
 out+=record('ReaderFooter1',['UP/DN:LINE  LEFT/RIGHT F1/F3:PAGE'])
 out+=record('ReaderFooter2',['0-9:TOPIC C:INDEX RETURN:NEXT Q:QUIT'])
 out+=record('ReaderStatusText',['TOPIC 0      LINE  000/000'])
 for n,(title,lines) in enumerate(content):
  out+=record('Title%d'%n,[('%d / '%n)+title])
  out+=record('Doc%d'%n,lines+['']*19)
 out+='ReaderEndAddress:\n.errorif ReaderEndAddress > $c000, "Reader exceeds text RAM reservation"\n'
 (HERE/'SpaceTaxi-Docs.asm').write_text(out,encoding='ascii')
 (HERE/'DOCUMENTS.txt').write_text('\n\n'.join('%d. %s\n%s\n%s'%(n,title,'='*len(title),'\n'.join(lines)) for n,(title,lines) in enumerate(content))+'\n',encoding='ascii')
 (HERE/'documents.json').write_text(json.dumps(manifest,indent=2)+'\n')
 (HERE/'source-bindings.json').write_text(json.dumps({'original_instruction_screen_and_level_names':bindings,'foreign_binary_inputs':[],'topics':len(content),'body_lines':sum(len(l) for _,l in content)},indent=2)+'\n')
 print(json.dumps({'topics':len(content),'body_lines':sum(len(l) for _,l in content),'topic_lengths':[len(l) for _,l in content]}))
if __name__=='__main__':main()
