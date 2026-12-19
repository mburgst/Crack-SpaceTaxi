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
    lda #$37
    sta $01
    jsr SidSpeechInit
    jsr TrainerInitialize
    jmp $4000

.include "includes/taxi-end.asm"
.include "includes/taxi-char.asm"
.include "includes/taxi-spri.asm"
.include "includes/taxi-inst.asm"
.include "generated/taxi-cmd.asm"
* = $6f55
.include "loader.asm"
ResidentCodeEnd:
.cerror * > $704e, "Resident loader exceeds reclaimed disk loader"
* = $7227
.include "trainers.asm"
.include "includes/dali-depacker.asm"
ResidentTailEnd:
.cerror * > $7530, "Trainers and depacker exceed reclaimed main tail"
* = $c000
.include "generated/directories.asm"
.cerror * != $c096, "Asset directories must contain 75 pointers"
.include "includes/taxi-title.asm"
.include "includes/taxi-voice.asm"
.include "includes/taxi-voc.asm"
.include "generated/taxi-music.asm"
* = $23c0
.include "generated/mini-taxi-sprites.asm"
.cerror * != $26c0, "Mini taxi sprite data must occupy exactly 768 reserved bytes"
.include "generated/packed-assets.asm"
