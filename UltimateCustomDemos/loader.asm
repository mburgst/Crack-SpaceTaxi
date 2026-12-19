; Original-only resident levels/sprites, with optional demo I/O at scene setup.
; Dali source is read with all RAM visible; IRQ, decimal flag, $01 and ZP
; workspace are restored before returning to the original engine.
MemoryLoadLevel:
    jsr TrainerRestoreBorder    ; finish old scene's hotkey flash before new colors
    lda $d015
    and #$f8
    sta $d015
    jsr $7085
    lda #0
    sta $5e9c
    lda $716b
    sec
    sbc #$41
    cmp #25
    bcc MemoryValidLevel
    lda #24
MemoryValidLevel:
    asl
    sta MemoryModuleIndex
    tax
    lda #$30
    sta PackedDestination
    lda #$75
    sta PackedDestination+1
    lda LevelStreams+1,x
    pha
    lda LevelStreams,x
    tax
    pla
    jsr DepackSafe
    ldx MemoryModuleIndex
    lda SpriteStreams+1,x
    beq MemoryDemo
    pha
    lda #0
    sta PackedDestination
    lda #$20
    sta PackedDestination+1
    lda SpriteStreams,x
    tax
    pla
    jsr DepackSafe
MemoryDemo:
    lda $721c
    beq MemoryDone
    lda $5e9d
    bne MemoryDone
    ldx MemoryModuleIndex
    lda DemoStreams+1,x
    beq MemoryDone
    jsr DemoBuiltinEnd
    lda #0
    jsr DemoIO
    lda DemoReadValid
    bne MemoryDemoReady
    ldx MemoryModuleIndex
    lda DemoStreams+1,x
    pha
    lda #2
    sta PackedDestination
    lda #9
    sta PackedDestination+1
    lda DemoStreams,x
    tax
    pla
    jsr DepackSafe
MemoryDemoReady:
    lda $0903
    sta $4740
MemoryDone:
    rts

DepackSafe:
    sta PackedSource+1
    stx PackedSource
    php
    sei
    cld
    lda $01
    pha
    ldx #5
DepackSaveZP:
    lda $f0,x
    pha
    dex
    bpl DepackSaveZP
    lda #<ResidentNMI
    sta $fffa
    lda #>ResidentNMI
    sta $fffb
    lda #$34
    sta $01
    lda PackedDestination
    sta lz_dst
    lda PackedDestination+1
    sta lz_dst+1
    ldx PackedSource
    lda PackedSource+1
    jsr DaliDepack
    ldx #0
DepackRestoreZP:
    pla
    sta $f0,x
    inx
    cpx #6
    bne DepackRestoreZP
    pla
    sta $01
    plp
    rts
PackedSource: .word 0
PackedDestination: .word 0
MemoryModuleIndex: .byte 0
ResidentNMI:
    rti

; At page $16, return neutral input and freeze the last complete event pair.
; The first protected asset byte is $1604. New pairs cannot grow into assets.
RecordingFrame:
    ldx $40
    cpx #$16
    bcc RecordingWithinBuffer
    lda #$80                  ; neutral, freeze the full pair buffer in place
    rts
RecordingWithinBuffer:
    and #$1f                  ; discard unused CIA keyboard-scan port bits
    ora #$80                  ; canonical original-demo joystick representation
    jmp $492c
