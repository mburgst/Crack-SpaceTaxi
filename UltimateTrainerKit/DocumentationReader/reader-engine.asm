// Independent 40-column C64 document reader, KickAssembler.
// generate_reader.py appends the literal document bytes and tables.
// No game, Nostalgia, Crest or other reader code/assets are used.
* = $0801
    .word BasicEnd
    .word 10
    .byte $9e
    .text "2064"
    .byte 0
BasicEnd:
    .word 0
* = $0810
ReaderStart:
    lda #$36                  // KERNAL/I/O visible, RAM documents above $a000.
    sta $01
    lda #3
    ora $dd00
    sta $dd00
    lda #$1b
    sta $d011
    lda #8
    sta $d016
    lda #$15
    sta $d018
    lda #0
    sta $d015
    sta $d021
    sta $c6
    sta $028a                 // Normal KERNAL cursor-key repeat, no letter repeat.
    sta ReaderTopic
    lda #6
    sta $d020
    lda #1
    sta $cc                   // Suppress the editor cursor without stopping IRQ.
    ldx #0
ReaderColors:
    lda #1
    sta $d800,x
    sta $d900,x
    sta $da00,x
    sta $db00,x
    inx
    bne ReaderColors
    ldx #39
ReaderAccent:
    lda #3
    sta $d800,x
    lda #12
    sta $d828,x
    sta $db70,x
    sta $db98,x
    dex
    bpl ReaderAccent
    cli
    jsr ReaderSelectTopic
ReaderPoll:
    jsr $ffe1                 // RUN/STOP is read through STOP, not GETIN.
    bne ReaderPollGet
    jmp ReaderExit
ReaderPollGet:
    jsr $ffe4
    beq ReaderPoll
ReaderDispatch:
    cmp #$30
    bcc ReaderNotDigit
    cmp #$3a
    bcs ReaderNotDigit
    sec
    sbc #$30
    sta ReaderTopic
    jsr ReaderSelectTopic
    jmp ReaderPoll
ReaderNotDigit:
    cmp #$51                  // Q
    beq ReaderExit
    cmp #3                    // RUN/STOP
    beq ReaderExit
    cmp #$43                  // C, contents
    bne ReaderNotContents
    lda #0
    sta ReaderTopic
    jsr ReaderSelectTopic
    jmp ReaderPoll
ReaderNotContents:
    cmp #13                   // RETURN: next topic, wraps to contents.
    bne ReaderNotNextTopic
    inc ReaderTopic
    lda ReaderTopic
    cmp #TopicCount
    bcc ReaderTopicValid
    lda #0
    sta ReaderTopic
ReaderTopicValid:
    jsr ReaderSelectTopic
    jmp ReaderPoll
ReaderNotNextTopic:
    cmp #19                   // HOME
    beq ReaderHome
    cmp #147                  // SHIFT+HOME: end
    beq ReaderEnd
    cmp #145                  // Cursor up
    beq ReaderUp
    cmp #17                   // Cursor down
    beq ReaderDown
    cmp #133                  // F1
    beq ReaderPageUp
    cmp #157                  // Cursor left
    beq ReaderPageUp
    cmp #134                  // F3
    beq ReaderPageDown
    cmp #29                   // Cursor right
    beq ReaderPageDown
    cmp #32                   // SPACE
    beq ReaderPageDown
    jmp ReaderPoll
ReaderExit:
    ldx #$ff
    txs                       // Dali SFX need not preserve BASIC SYS's stack.
    lda #$37
    sta $01                   // Restore BASIC ROM before its warm start.
    lda #0
    sta $c6
    jsr $ff81                 // Restore standard BASIC editor/VIC state.
    jmp $a474                 // BASIC warm start; valid for raw and packed PRGs.
ReaderHome:
    lda #0
    beq ReaderSetTop
ReaderEnd:
    lda ReaderMaximum
    jmp ReaderSetTop
ReaderUp:
    lda ReaderTop
    bne ReaderUpValid
    jmp ReaderPoll
ReaderUpValid:
    sec
    sbc #1
    jmp ReaderSetTop
ReaderDown:
    lda ReaderTop
    cmp ReaderMaximum
    bcc ReaderDownValid
    jmp ReaderPoll
ReaderDownValid:
    clc
    adc #1
    jmp ReaderSetTop
ReaderPageUp:
    lda ReaderTop
    sec
    sbc #20
    bcs ReaderSetTop
    lda #0
    beq ReaderSetTop
ReaderPageDown:
    lda ReaderTop
    clc
    adc #20
    cmp ReaderMaximum
    bcc ReaderSetTop
    lda ReaderMaximum
ReaderSetTop:
    sta ReaderTop
    jsr ReaderRender
    jmp ReaderPoll

ReaderSelectTopic:
    lda #0
    sta ReaderTop
    ldx ReaderTopic
    lda TopicLines,x
    sta ReaderLength
    sec
    sbc #20
    bcs ReaderSetMaximum
    lda #0
ReaderSetMaximum:
    sta ReaderMaximum
    txa
    asl
    tax
    lda TopicTitles,x
    sta $fb
    lda TopicTitles+1,x
    sta $fc
    ldy #39
ReaderTitleCopy:
    lda ($fb),y
    sta $0400,y
    lda #$40                  // C64 horizontal line.
    sta $0428,y
    lda ReaderFooter1,y
    sta $0798,y
    lda ReaderFooter2,y
    sta $07c0,y
    dey
    bpl ReaderTitleCopy
    jmp ReaderRender

ReaderRender:
    lda ReaderTopic
    asl
    tax
    lda TopicBodies,x
    sta $fb
    lda TopicBodies+1,x
    sta $fc
    ldx ReaderTop
    beq ReaderSourceReady
ReaderSeekLine:
    clc
    lda $fb
    adc #40
    sta $fb
    bcc ReaderSeekNoCarry
    inc $fc
ReaderSeekNoCarry:
    dex
    bne ReaderSeekLine
ReaderSourceReady:
    lda #<$0450
    sta $fd
    lda #>$0450
    sta $fe
    lda #20
    sta ReaderRows
ReaderCopyRow:
    ldy #39
ReaderCopyColumn:
    lda ($fb),y
    sta ($fd),y
    dey
    bpl ReaderCopyColumn
    clc
    lda $fb
    adc #40
    sta $fb
    bcc ReaderSourceNoCarry
    inc $fc
ReaderSourceNoCarry:
    clc
    lda $fd
    adc #40
    sta $fd
    bcc ReaderDestNoCarry
    inc $fe
ReaderDestNoCarry:
    dec ReaderRows
    bne ReaderCopyRow
    ldx #39
ReaderStatusCopy:
    lda ReaderStatusText,x
    sta $0770,x
    dex
    bpl ReaderStatusCopy
    lda ReaderTopic
    clc
    adc #$30
    sta $0777
    lda ReaderTop
    clc
    adc #1
    ldx #20
    jsr ReaderPrintDecimal
    lda ReaderLength
    ldx #24
    jsr ReaderPrintDecimal
ReaderRendered:
    rts

ReaderPrintDecimal:           // A=0..255, X=offset on status row; three digits.
    ldy #$30
ReaderHundreds:
    cmp #100
    bcc ReaderHundredsDone
    sec
    sbc #100
    iny
    bne ReaderHundreds
ReaderHundredsDone:
    pha
    tya
    sta $0770,x
    pla
    inx
    ldy #$30
ReaderTens:
    cmp #10
    bcc ReaderTensDone
    sec
    sbc #10
    iny
    bne ReaderTens
ReaderTensDone:
    pha
    tya
    sta $0770,x
    pla
    inx
    clc
    adc #$30
    sta $0770,x
    rts
ReaderTopic: .byte 0
ReaderTop: .byte 0
ReaderLength: .byte 0
ReaderMaximum: .byte 0
ReaderRows: .byte 0
