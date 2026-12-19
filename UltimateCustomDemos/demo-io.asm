; Independent optional demo I/O. Temporary screen-RAM overlay, never resident
; in the original recording buffer. Only invoked before an original redraw.
* = $0400
DemoIOEntry:
    php
    sei
    cld
    lda $01
    pha
    lda #$37
    sta $01
    lda $d011
    and #$7f                  ; bit7 reads live raster, not the compare latch
    pha
    and #$ef
    sta $d011
    lda $d015
    pha
    lda #0
    sta $d015
    lda $0314
    pha
    lda $0315
    pha
    lda #$31
    sta $0314
    lda #$ea
    sta $0315
    ldx #5
DemoSaveHighZP:
    lda $fa,x
    pha
    dex
    bpl DemoSaveHighZP
    ldx #$f7
DemoSaveZP:
    lda $02,x
    sta $0700,x
    dex
    cpx #$ff
    bne DemoSaveZP
    cli
    lda $716b
    sta DemoFilename+12
    lda DemoOperation
    beq DemoRead
    cmp #2
    beq DemoScratch
DemoWrite:
    lda $3f
    clc
    adc #2
    sta DemoEnd
    lda $40
    adc #0
    sta DemoEnd+1
    lda #8
    ldx ScoreDevice
    ldy #$ff
    jsr $ffba
    lda #13
    ldx #<DemoFilename
    ldy #>DemoFilename
    jsr $ffbd
    lda #2
    sta $fb
    lda #9
    sta $fc
    ldx DemoEnd
    ldy DemoEnd+1
    lda #$fb
    jsr $ffd8
    bcs DemoSaveError
    jsr $ffb7
DemoSaveError:
    sta DemoStatus
    jmp DemoIOFinish
DemoScratch:
    lda #$53
    sta DemoFilename
    lda #3
    sta DemoSlot
DemoScratchNext:
    ldx DemoSlot
    lda DemoLetters,x
    sta DemoFilename+12
    lda #15
    ldx ScoreDevice
    ldy #15
    jsr $ffba
    lda #13
    ldx #<DemoFilename
    ldy #>DemoFilename
    jsr $ffbd
    jsr $ffc0
    jsr $ffcc
    lda #15
    jsr $ffc3
    dec DemoSlot
    bpl DemoScratchNext
    jmp DemoIOFinish
DemoRead:
    lda #2
    ldx ScoreDevice
    ldy #0
    jsr $ffba
    lda #11
    ldx #<DemoFilename+2
    ldy #>DemoFilename+2
    jsr $ffbd
    jsr $ffc0
    bcs DemoReadClose
    ldx #2
    jsr $ffc6
    bcs DemoReadClose
    jsr DemoReadByte
    cmp #2
    bne DemoReadClose
    lda DemoStatus
    bne DemoReadClose
    jsr DemoReadByte
    cmp #9
    bne DemoReadClose
    lda DemoStatus
    bne DemoReadClose
    lda #2
    sta $fb
    lda #9
    sta $fc
DemoReadLoop:
    ; Test BEFORE the next store, including an oversized file with no EOI.
    lda $fc
    cmp #$16
    bcc DemoReadSpace
    lda $fb
    cmp #2
    bcs DemoReadClose
DemoReadSpace:
    jsr DemoReadByte
    sta DemoByte
    lda DemoStatus
    and #$bf
    bne DemoReadClose
    lda $fb
    and #1
    bne DemoReadCount
    lda DemoByte
    and #$e0
    cmp #$80
    bne DemoReadClose
    beq DemoReadStore
DemoReadCount:
    lda DemoByte
    beq DemoReadClose
    cmp #201
    bcs DemoReadClose
DemoReadStore:
    ldy #0
    lda DemoByte
    sta ($fb),y
    inc $fb
    bne DemoReadAdvanced
    inc $fc
DemoReadAdvanced:
    lda DemoStatus
    beq DemoReadLoop
    lda $fb
    lsr
    bcs DemoReadClose          ; EOI after a control byte is an incomplete pair
    lda $fb
    sta DemoEnd
    lda $fc
    sta DemoEnd+1
    inc DemoReadValid
DemoReadClose:
    jsr $ffcc
    lda #2
    jsr $ffc3
DemoIOFinish:
    sei
    ldx #$f7
DemoRestoreZP:
    lda $0700,x
    sta $02,x
    dex
    cpx #$ff
    bne DemoRestoreZP
    ldx #0
DemoRestoreHighZP:
    pla
    sta $fa,x
    inx
    cpx #6
    bne DemoRestoreHighZP
    pla
    sta $0315
    pla
    sta $0314
    pla
    sta $d015
    pla
    sta $d011
    pla
    sta $01
    plp
    rts
DemoReadByte:
    jsr $ffcf
    pha
    jsr $ffb7
    sta DemoStatus
    pla
    rts
DemoFilename: .text "@:TAXI-DEMO-H"
DemoLetters: .text "HMST"
DemoSlot: .byte 0
DemoByte: .byte 0
DemoIOOverlayEnd:
.cerror * > $0600, "Demo I/O output overlaps its compressed staging input"
