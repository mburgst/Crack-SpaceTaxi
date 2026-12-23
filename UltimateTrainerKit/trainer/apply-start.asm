// The packed $0D00 setup overlay is no longer used: the TrainerMenuKit
// start menu runs before the game. Its part-0 space holds the one-shot
// settings that the overlay applied when the menu was accepted.
TrainerApplyStart:
    jsr $445d
    lda #0
    sta $c6
    lda TrainerPermissions+21
    beq TrainerSIDAuto
    ldx #$60
    cmp #1
    beq TrainerSetSID
    ldx #$f0
    bne TrainerSetSID
TrainerSIDAuto:
    ldx TrainerDetectedSID
TrainerSetSID:
    stx $9813
    lda TrainerPermissions+19
    beq TrainerNoScoreReset
    jsr $4f9c
TrainerNoScoreReset:
    lda TrainerPermissions+20
    beq TrainerNoDemoReset
    lda #2
    jsr DemoIO
    lda #0
    sta $5e9d
    sta $5564
    sta $5565
TrainerNoDemoReset:
    lda TrainerPermissions+18
    beq TrainerApplyDone
    lda #1
    sta TrainerPreview
    jsr $5a67
TrainerApplyDone:
    jmp $40ca
