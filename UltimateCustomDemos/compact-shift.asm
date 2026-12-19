* = $545e
CompactShiftDraw:
    lda #<$53a5
    sta $68
    lda #>$53a5
    sta $69
    ldx #17
    jsr CompactTextSeries
    jmp $54e6
CompactShiftEnd:

