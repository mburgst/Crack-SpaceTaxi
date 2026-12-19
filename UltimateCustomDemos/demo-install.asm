; Cold-only image above the score read staging area $0902..$09fd.
; After the one cold score read, reuse only its dead cassette-buffer code.
; Runtime score SAVE/eligibility at $03b6..$03fb remain intact.
* = $0a00
ScoreColdLoad:
    jsr ScoreLoad
    ldx #DemoRuntimeEnd-DemoRuntimeStart-1
DemoInstallCopy:
    lda DemoInstallImage,x
    sta DemoRuntimeStart,x
    dex
    bpl DemoInstallCopy
    rts
DemoInstallImage:
.logical $033c
DemoRuntimeStart:
.include "demo-resident.asm"
.include "demo-stage.asm"
DemoRuntimeEnd:
.cerror * > ScoreSave, "Demo code overwrites live score SAVE"
.cerror DemoRuntimeEnd-DemoRuntimeStart > 128, "Cold demo copy exceeds signed loop"
.here
DemoInstallImageEnd:
.cerror * > $0d00, "Cold demo installer overlaps menu output"
* = $7111
.include "demo-guard.asm"
.cerror * > $7138, "Demo guard overlaps packed reservation"
