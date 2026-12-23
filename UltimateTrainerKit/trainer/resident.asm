// Original-only modal setup dispatcher. This cold bootstrap gap is below the
// original $0902 demo buffer, outside screen $0400..07FF and all engine assets.
TrainerMenuInitialize:
    pha
    ldx #21
    lda #0
TrainerClearPermissions:
    sta TrainerPermissions,x
    dex
    bpl TrainerClearPermissions
    sta TrainerPreview
    // Choices from the TrainerMenuKit start menu (run before the packed game
    // was unpacked): $02C0=$A5 marks 22 values at $02C2. Read once at cold start.
    lda $02c0
    cmp #$a5
    bne TrainerHandoffDone
    ldx #21
TrainerHandoffCopy:
    lda $02c2,x
    sta TrainerPermissions,x
    dex
    bpl TrainerHandoffCopy
    stx $02c0
TrainerHandoffDone:
    lda $9813
    sta TrainerDetectedSID
    pla
    rts

// Shared modal display. Cold title entry and later-game setup both use it.

// Menu commit is distinct from runtime toggles: every YES starts active.
TrainerMenuCommit:
    ldx #13
TrainerCommitLoop:
    lda TrainerFlagLo,x
    sta TrainerCommitStore+1
    lda TrainerFlagHi,x
    sta TrainerCommitStore+2
    lda TrainerPermissions,x
TrainerCommitStore:
    sta $ffff
    dex
    bpl TrainerCommitLoop
    lda #0
    sta TrainerLastPetKey
    sta TrainerSkipPending
    sta $c6
    lda #$40
    sta TrainerPhysicalKey
    rts

TrainerInstructionKey:
    jsr $ffe4
    cmp #$2a
    bne TrainerInstructionDone
    ldx TrainerPermissions+16
    beq TrainerInstructionDone
    ldx $5566
    stx $5564
    ldx $5567
    stx $5565
TrainerInstructionDone:
    rts
TrainerSecretGate:
    lda TrainerPermissions+16
    beq TrainerSecretOriginal
    lda #$69
    rts
TrainerSecretOriginal:
    lda $4b7d
    rts

// The ORIGINAL ending removes its frame-call return before $5C21.
// During a setup preview, skip life consumption/cash-out and return to menu.
TrainerEndingFinish:
    lda TrainerPreview
    beq TrainerEndingOriginal
    lda #0
    sta TrainerPreview
    pla
    pla
    rts
TrainerEndingOriginal:
    jmp $5cf2
TrainerSecretLevelGate:
    lda TrainerPermissions+17
    beq TrainerSecretLevelOriginal
    lda #$69
    rts
TrainerSecretLevelOriginal:
    lda $4b7f
    rts
// KERNAL modifier bit1 is Commodore. One refill per physical rising edge.
TrainerCommodore:
    lda $028d
    and #2
    cmp TrainerCommodoreHeld
    beq TrainerCommodoreDone
    sta TrainerCommodoreHeld
    cmp #0                    // STA preserves CMP flags: test actual release value
    beq TrainerCommodoreDone
    lda TrainerPermissions+14
    beq TrainerCommodoreDone
    jmp TrainerRefill
TrainerCommodoreDone:
    rts
TrainerPermissions: .fill 22,0
TrainerDetectedSID: .byte 0
TrainerPreview: .byte 0
TrainerHelpersEnd:
.errorif * > $08ea, "Setup dispatcher overlaps original demo buffer"
