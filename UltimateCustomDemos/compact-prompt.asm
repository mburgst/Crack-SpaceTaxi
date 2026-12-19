* = $4e55
CompactPromptDraw:
    lda #<$4b88
    sta $68
    lda #>$4b88
    sta $69
    ldx #25
    jsr CompactTextSeries
    jmp $4e99
CompactPromptEnd:

