; Original-only setup menu; temporary overlay in original demo workspace.
* = $0d00
TrainerMenuOverlay:
    jsr $445d
    lda #0
    sta MenuRow
    lda #$ff
    sta MenuJoy
MenuRedraw:
    lda #0
    sta $d015
    sta $d021
    lda #6
    sta $d020
    ldx #0
MenuCopyImage:
    lda MenuImage,x
    sta $0400,x
    lda MenuImage+$100,x
    sta $0500,x
    lda MenuImage+$200,x
    sta $0600,x
    lda MenuImage+$300,x
    sta $0700,x
    lda #12
    sta $d800,x
    sta $d900,x
    sta $da00,x
    sta $db00,x
    inx
    bne MenuCopyImage
    ; Section headings are fixed rows and cannot be selected.
    ldx #39
    lda #7
MenuHeadingColor:
    sta $d828,x
    sta $dad0,x
    dex
    bpl MenuHeadingColor
    lda #<$0472
    sta MenuValue+1
    lda #>$0472
    sta MenuValue+2
    lda #<$d850
    sta MenuColor+1
    lda #>$d850
    sta MenuColor+2
    lda #0
    sta MenuIndex
MenuDrawRow:
    ldx MenuIndex
    lda TrainerPermissions,x
    asl
    clc
    adc TrainerPermissions,x
    tax
    lda MenuIndex
    cmp #21
    bne MenuHaveValue
    txa
    clc
    adc #9
    tax
MenuHaveValue:
    ldy #0
MenuWriteValue:
    lda MenuValues,x
MenuValue:
    sta $ffff,y
    inx
    iny
    cpy #3
    bne MenuWriteValue
    lda MenuIndex
    cmp MenuRow
    bne MenuAdvance
    lda #5
    ldy #39
MenuWriteColor:
MenuColor:
    sta $ffff,y
    dey
    bpl MenuWriteColor
MenuAdvance:
    clc
    lda MenuValue+1
    adc #40
    sta MenuValue+1
    bcc MenuValueNoCarry
    inc MenuValue+2
MenuValueNoCarry:
    clc
    lda MenuColor+1
    adc #40
    sta MenuColor+1
    bcc MenuColorNoCarry
    inc MenuColor+2
MenuColorNoCarry:
    inc MenuIndex
    ; Permission indices 0..15 are trainers; 16..21 are setup/utilities.
    ; Skip the visible OPTIONS heading without changing permission ordering.
    lda MenuIndex
    cmp #16
    bne MenuRowReady
    clc
    lda MenuValue+1
    adc #40
    sta MenuValue+1
    bcc MenuGroupValueNoCarry
    inc MenuValue+2
MenuGroupValueNoCarry:
    clc
    lda MenuColor+1
    adc #40
    sta MenuColor+1
    bcc MenuRowReady
    inc MenuColor+2
MenuRowReady:
    lda MenuIndex
    cmp #22
    beq MenuPoll
    jmp MenuDrawRow
MenuPoll:
    jsr $404b
    jsr $ffe4
    cmp #$0d
    beq MenuStart
    cmp #$20
    beq MenuToggle
    cmp #$11
    beq MenuDown
    cmp #$91
    beq MenuUp
    lda $dc00
    cmp MenuJoy
    beq MenuPoll
    sta MenuJoy
    and #$10
    beq MenuStart
    lda MenuJoy
    and #1
    beq MenuUp
    lda MenuJoy
    and #2
    beq MenuDown
    lda MenuJoy
    and #12
    cmp #12
    beq MenuPoll
MenuToggle:
    ldx MenuRow
    lda TrainerPermissions,x
    cpx #21
    beq MenuSIDToggle
    eor #1
    bne MenuSave
    beq MenuSave
MenuSIDToggle:
    clc
    adc #1
    cmp #3
    bcc MenuSave
    lda #0
MenuSave:
    sta TrainerPermissions,x
    jmp MenuRedraw
MenuUp:
    dec MenuRow
    bpl MenuMoveDone
    lda #21
    sta MenuRow
    bne MenuMoveDone
MenuDown:
    inc MenuRow
    lda MenuRow
    cmp #22
    bcc MenuMoveDone
    lda #0
    sta MenuRow
MenuMoveDone:
    jmp MenuRedraw
MenuStart:
    jsr $445d
    ; Apply gameplay flags at actual new-game setup, after the title. This
    ; keeps attract demos and the clean-run latch independent of this screen.
    lda #0
    sta $c6
    lda TrainerPermissions+21
    beq MenuSIDAuto
    ldx #$60
    cmp #1
    beq MenuSetSID
    ldx #$f0
    bne MenuSetSID
MenuSIDAuto:
    ldx TrainerDetectedSID
MenuSetSID:
    stx $9813
    lda TrainerPermissions+19
    beq MenuNoScoreReset
    jsr $4f9c
MenuNoScoreReset:
    lda TrainerPermissions+20
    beq MenuNoDemoReset
    lda #2
    jsr DemoIO
    lda #0
    sta $5e9d
    sta $5564
    sta $5565
MenuNoDemoReset:
    lda TrainerPermissions+18
    beq MenuFinish
    lda #1
    sta TrainerPreview
    jsr $5a67
MenuFinish:
    rts
MenuRow: .byte 0
MenuJoy: .byte $ff
MenuIndex: .byte 0
MenuCount: .byte 0
.encode
.enc "screen"
MenuValues: .text "NO YESYESAUT658858"
MenuImage:
    .text "SPACE TAXI  UP/DOWN SELECT  FIRE START  "
    .text "TRAINERS: YES=ACTIVE / NO=KEY DISABLED  "
    .text "F1 NO GRAVITY                           "
    .text "F3 INFINITE FUEL                        "
    .text "F5 FREEZE FARE TIMER                    "
    .text "L  INFINITE CABS                        "
    .text "M  SMALL TAXI                           "
    .text "F  FREE FUEL                            "
    .text "C  NO COLLISIONS                        "
    .text "1  ONE FARE PER LEVEL                   "
    .text "P  NO FARE PENALTIES                    "
    .text "K  CANNOT KILL FARES                    "
    .text "I  NO CONTROL EFFECTS                   "
    .text "E  NO ENVIRONMENT EFFECTS               "
    .text "S  NO SPEED MODIFIERS                   "
    .text "V  FREEZE MOVING TERRAIN                "
    .text "C= REFILL FUEL HOTKEY                   "
    .text "<- LEVEL SKIP HOTKEY                    "
    .text "OPTIONS / UTILITIES: L/R/SPACE CHANGE   "
    .text "*  EASY SECRET MENU                     "
    .text "SECRET LEVEL IN SELECTOR                "
    .text "SEE END FIRST                           "
    .text "RESET SCORES                            "
    .text "RESET DEMO FILES                        "
    .text "SID SPEECH MODE                         "
.fill 24,$20
.endencode
TrainerMenuOverlayEnd:
.cerror * > $1604, "Setup overlay exceeds original demo workspace"
