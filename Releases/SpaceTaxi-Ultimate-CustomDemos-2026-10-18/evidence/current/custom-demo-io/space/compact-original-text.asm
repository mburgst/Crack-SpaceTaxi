; Diagnostic proposal only: original UI strings/pointers stay in place.
; Replace $5642..$56C9 and $57EA..$5882; preserve next instructions.
* = $5642
CompactCreditsDraw:
    lda #<$56d5
    sta $68
    lda #>$56d5
    sta $69
    ldx #0
    jsr CompactTextSeries
    jmp $56ca

; All seventeen original strings are in two contiguous NUL-terminated lists.
; The original text primitive returns Y at the terminating NUL.
; Every row keeps its original X, Y and colour and uses original $41C2.
CompactTextSeries:
    txa
    pha
    lda CompactTextRows,x
    tay
    lda CompactTextXColors,x
    pha
    and #$0f
    tax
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
    inx
    cpx #8
    beq CompactTextDone
    cpx #17
    bne CompactTextSeries
CompactTextDone:
    rts
CompactTextRows:
    .byte 5,7,9,11,13,15,22,24
    .byte 1,3,5,6,7,8,9,10,11
CompactTextXColors:
    .byte $01,$6d,$0d,$00,$00,$00,$01,$02
    .fill 9,$11
CompactCreditsEnd:
.cerror * > $56ca, "Compact credits overlap original key wait"

* = $57ea
CompactSecretDraw:
    lda #<$5908
    sta $68
    lda #>$5908
    sta $69
    ldx #8
    jsr CompactTextSeries
    jmp $5883
CompactSecretEnd:
.cerror * > $5883, "Compact secret draw overlaps original key poll"
