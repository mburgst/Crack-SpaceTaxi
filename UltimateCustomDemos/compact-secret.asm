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
