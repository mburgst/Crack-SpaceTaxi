// Space Taxi on EasyFlash: replaces the disk code in the cassette buffer. High scores and own
// demo recordings are kept in the flash. The savers are two small files that are fetched from
// the cartridge when they are needed (overlay-score.asm, overlay-demo.asm).
// DemoIO and ScoreMarkUsed keep their addresses: the trainers call them.
#import "ef-resident.asm"
.encoding "petscii_upper"
.label ScoreTainted    = $7081          // game variables, checked by build_easyflash.py
.label ScoreForceReset = $7082
.const OVERLAY_LO = $10               // also in ef-labels.asm
.const SCORE_HI   = $0e                 // in the recording buffer, which is unused then
.const DEMO_HI    = $07                 // in the screen, which is redrawn afterwards
.const ZP_BYTES   = 10                  // $f0-$f9

* = $033c
DemoIO:                                 // A: 0 read, 1 save, 2 remove all four
    sta DemoOperation
    lda #0
    sta DemoReadValid
    ldx #<DemoOverlayName
    lda #DEMO_HI
Overlay:
    sta call+2
    php
    sei
    lda $01
    pha
    lda #$35
    sta $01
    lda $d015
    pha
    lda $d011
    and #$7f                            // bit 7 reads the beam, not the compare value
    pha
    and #$ef
    sta $d011
    ldy #ZP_BYTES-1
!:  lda $00f0,y
    pha
    dey
    bpl !-
    ldy #>DemoOverlayName
    clc
    jsr EfLoad
call:
    jsr $ff00+OVERLAY_LO
    ldy #0
!:  pla
    sta $00f0,y
    iny
    cpy #ZP_BYTES
    bne !-
    pla
    sta $d011
    pla
    sta $d015
    pla
    sta $01
    plp
    rts
ScoreSave:
    lda ScoreForceReset
    bne !+
    lda ScoreTainted
    bne done
!:  lda #0
    sta ScoreForceReset
    ldx #<ScoreOverlayName
    lda #SCORE_HI
    bne Overlay
done:
    rts
    EfRawLoader()
DemoOperation: .byte 0
DemoReadValid: .byte 0
DemoEnd:       .word $1602
DemoOverlayName:  .text "1"
                  .byte 0
ScoreOverlayName: .text "2"
                  .byte 0
ScoreName:        .text "R"
                  .byte 0
.errorif (ScoreName>>8) != (DemoOverlayName>>8), "names must be in one page"
.errorif * > $03ec, "resident part too long"
.fill $03ec-*, 0
ScoreMarkUsed:
    lda #1
    sta ScoreTainted
    rts
ScoreResetBegin:                        // as on the disk version
    lda #1
    sta ScoreForceReset
    lda #10
    sta $68
    rts
ResidentEnd:
