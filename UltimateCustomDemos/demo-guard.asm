DemoPlaybackFrame:
    ldx $5e9d
    beq DemoPlaybackCheck
    jmp RecordingFrame
DemoPlaybackCheck:
    pha
    lda $3f
    cmp DemoEnd
    lda $40
    sbc DemoEnd+1
    bcs DemoPlaybackEnd
    pla
    jmp $48fd                 ; original pair playback, original caller stack
DemoPlaybackEnd:
    lda #3
    sta $7164                 ; original death-wait dispatcher
    lda #1
    sta $7165
    pla
    lda #$80
    rts
