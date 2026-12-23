// Original-derived sprite display. Three normal gameplay callers use this entry.
// Engine pointers remain original. The active renderer maps a pointer before
// its hardware store, avoiding a temporary full-size sprite during VIC DMA.
MiniTaxiDisplay:
    php
    pha
    lda $721c
    ora $5e9d
    ora $7164
    bne MiniTaxiOriginalDisplay
    lda TrainerSmallTaxi
    beq MiniTaxiOriginalDisplay
    pla
    plp
    jmp MiniTaxiRender
MiniTaxiOriginalDisplay:
    pla
    plp
    jmp $4293

// Same register/position/color/enable contract as original $4293.
MiniTaxiRender:
    ldx #$0f
MiniTaxiCoordinates:
    lda $71a7,x
    sta $d000,x
    dex
    bpl MiniTaxiCoordinates
    ldx #$07
MiniTaxiPointers:
    lda $719f,x
    sta $d027,x
    lda $7197,x
    jsr MiniTaxiDisplayPointer
    sta $07f8,x
    dex
    bpl MiniTaxiPointers
    lda $718d
    sta $d010
    lda $7196
    sta $d015
    rts

// Return mapped A for channels0/2, preserving original X/Y/P. Stack scratch
// wraps correctly within page1 and leaves no extra mutable game/RAM state.
MiniTaxiDisplayPointer:
    php
    cpx #0
    beq MiniTaxiRemap
    cpx #2
    bne MiniTaxiPointerDone
MiniTaxiRemap:
    pha
    txa
    pha
    tya
    pha
    tsx
    inx
    inx
    inx
    lda $0100,x
    jsr MiniTaxiMapPointer
    sta $0100,x
    pla
    tay
    pla
    tax
    pla
MiniTaxiPointerDone:
    plp
    rts

// Input A is the original pointer; X is untouched and Y is scratch.
MiniTaxiMapPointer:
    ldy #11
MiniTaxiMapSearch:
    cmp MiniTaxiOriginalPointers,y
    beq MiniTaxiMapped
    dey
    bpl MiniTaxiMapSearch
    rts
MiniTaxiMapped:
    lda MiniTaxiSmallPointers,y
    rts

MiniTaxiOriginalPointers:
    .byte $c0,$c1,$dc,$dd,$d1,$d2,$d3,$d4,$d5,$d6,$d7,$d8
MiniTaxiSmallPointers:
    .byte $8f,$90,$91,$92,$93,$94,$95,$96,$97,$98,$99,$9a
MiniTaxiCodeEnd:
.errorif * > $5e2f, "Mini taxi renderer exceeds reclaimed disk validation"
