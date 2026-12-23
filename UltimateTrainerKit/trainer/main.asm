// Space Taxi trainers (KickAssembler).
// build_trainerkit.py assembles this file, cuts out the six blocks and puts them
// into the game (SpaceTaxi-Standalone.asm) at the same addresses. The labels go to
// the game as trainer-symbols.inc.
//
// Addresses written as numbers ($5fb2 ...) belong to the original engine.
.encoding "petscii_upper"

// Routines of the game source used here. The build checks them after assembling.
.label ScoreMarkUsed = $03ec    // a cheat was used: no high score for this run
.label ScoreRunBegin = $706b
.label DemoIO = $033c

* = $081d "resident"            // permissions, start-menu handoff, secret menu, C= key
Block_resident:
#import "resident.asm"
Block_resident_end:

* = $5d3d "mini-taxi"           // small taxi display (sprite data stays in the game source)
Block_mini_taxi:
#import "mini-taxi.asm"
Block_mini_taxi_end:

* = $5e2f "startup"             // title and first-game routing
Block_startup:
#import "startup.asm"
Block_startup_end:

* = $6222 "apply-start"         // one-shot settings from the menu
Block_apply_start:
#import "apply-start.asm"
Block_apply_start_end:

* = $7227 "runtime"             // hotkeys and the first five trainers
Block_runtime:
#import "runtime.asm"
Block_runtime_end:

* = $80e8 "extras"              // the other nine trainers
Block_extras:
#import "extras.asm"
Block_extras_end:
