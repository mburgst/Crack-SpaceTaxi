; Space Taxi disk-free original-derived successor.
; 64tass -i --cbm-prg -o build/SpaceTaxi-Ultimate.prg SpaceTaxi.asm
; Build.cmd regenerates original-only streams and creates Dali runnable output.
* = $0801
    .word BasicEnd
    .word 10
    .byte $9e
    .text "2064"
    .byte 0
BasicEnd:
    .word 0
* = $0810
UltimateStart:
    jsr ScoreInstall
    jsr SidSpeechInit
    jsr TrainerInitialize
    jmp $4000

* = $081d
.include "menu-resident.asm"

.include "includes/taxi-end.asm"
.include "includes/taxi-char.asm"
.include "includes/taxi-spri.asm"
.include "includes/taxi-inst.asm"
.include "generated/taxi-cmd.asm"
.include "scores.asm"
.include "demo-install.asm"
* = $6f55
.include "loader.asm"
ResidentCodeEnd:
.cerror * > $704e, "Resident loader exceeds reclaimed disk loader"
 .include "menu-stage.asm"
* = $7227
.include "trainers.asm"

ResidentTailEnd:
.cerror * > $73d0, "Runtime trainers exceed menu stream allocation"
* = $80e8
.include "extras.asm"
.cerror * > $8300, "Extra trainers exceed resident reservation"
* = $fef4
.include "includes/dali-depacker.asm"
.cerror * > $fffa, "Depacker overlaps NMI vectors"
* = $c000
.include "generated/preflight-directories.asm"
.cerror * != $c096, "Asset directories must contain 75 pointers"
.include "includes/taxi-title.asm"
.include "includes/taxi-voice.asm"
.include "includes/taxi-voc.asm"
; Original music emitted after preflight
* = $23c0
.include "generated/mini-taxi-sprites.asm"
.cerror * != $26c0, "Mini taxi sprite data must occupy exactly 768 reserved bytes"
.include "generated/preflight-streams.asm"
