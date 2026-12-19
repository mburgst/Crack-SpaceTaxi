* = $5642
CompactCreditsDraw:
    lda #<$56d5
    sta $68
    lda #>$56d5
    sta $69
    ldx #0
    jsr CompactTextSeries
    jmp $56ca
CompactTextSeries:
    txa
    pha
    lda CompactTextRows,x
    and #$7f
    tay
    lda CompactTextXColors,x
    pha
    and #$0f
    tax
    cpx #3
    bne CompactTextXReady
    ldx #19                 ; X-code3 means19; no row in these lists usesX3
CompactTextXReady:
    pla
    lsr
    lsr
    lsr
    lsr
    jsr $41c2
    tya
    sec
    adc $68
    sta $68
    bcc CompactTextNoCarry
    inc $69
CompactTextNoCarry:
    pla
    tax
    cpx #25
    bne CompactTextNoGap
    inc $68                 ; original prompt has one extra NUL at $4BA2
CompactTextNoGap:
    lda CompactTextRows,x
    bmi CompactTextDone
    inx
    jmp CompactTextSeries
CompactTextDone:
    rts
CompactTextRows:
    .byte 5,7,9,11,13,15,22,$80+24
    .byte 1,3,5,6,7,8,9,10,$80+11
    .byte 8,10,12,14,16,18,21,$80+22
    .byte 3,5,7,$80+9
CompactTextXColors:
    .byte $01,$6d,$0d,$00,$00,$00,$01,$02
    .fill 9,$11
    .byte $71,$62,$62,$62,$62,$62,$b5,$b3
    .byte $07,$05,$04,$09
CompactCreditsEnd:
.cerror * > $56ca, "Compact text code overlaps original key wait"

