; Space Taxi ORIGINAL source baseline. Assemble with Build.cmd.
; All game bytes come from the local original D64 exports.
; This runnable baseline still reads original levels, sprites, demos and scores
; from drive 8. It is not the final disk-free onefile.

* = $0801
    .word BasicEnd
    .word 10
    .byte $9e
    .text "2064"
    .byte 0
BasicEnd:
    .word 0

* = $0810
SourceBaselineStart:
    lda #$37
    sta $01
    jsr $4033              ; original raster/IRQ initialization
    jsr $ffe7              ; close files, as original startup does
    lda #0
    sta $9d                ; original silent KERNAL messages
    sta $028a
    sta $11                ; no disk validation result from skipped asset loads
    ldx #$80
    stx $0291              ; original keyboard repeat configuration
    jsr $4c03              ; original high-score load from attached drive 8
    jmp $5ebc              ; original title/music/menu entry with resident assets

.include "includes/taxi-end.asm"
.include "includes/taxi-char.asm"
.include "includes/taxi-spri.asm"
.include "includes/taxi-inst.asm"
.include "includes/taxi-cmd.asm"
.include "includes/taxi-title.asm"
.include "includes/taxi-voice.asm"
.include "includes/taxi-voc.asm"
.include "includes/taxi-music.asm"
