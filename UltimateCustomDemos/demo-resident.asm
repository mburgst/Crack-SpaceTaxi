; Screen overlay dispatcher, installed over the completed cold score reader.
DemoIOEntry = $0400
DemoIO:
    sta DemoOperation
    lda #0
    sta DemoReadValid
    lda ScoreDevice
    beq DemoNoDevice
    jsr DemoStageIO
    lda #0
    sta PackedDestination
    lda #4
    sta PackedDestination+1
    ldx #0
    lda #6
    jsr DepackSafe
    jmp DemoIOEntry
DemoNoDevice:
    rts
DemoOperation: .byte 0
DemoReadValid: .byte 0
DemoStatus: .byte 0
DemoEnd: .word $1602
