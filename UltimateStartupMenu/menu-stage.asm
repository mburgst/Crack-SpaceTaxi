; Copy four packed setup fragments to the unused demo workspace.
; IRQ/$01 restored; all source bytes read as RAM, including I/O/KERNAL shadows.
* = $70da
TrainerStageMenu:
    php
    sei
    lda $01
    pha
    lda #<ResidentNMI
    sta $fffa
    lda #>ResidentNMI
    sta $fffb
    lda #$34
    sta $01
    ldx #0
TrainerStageLoop:
    lda Stream_menu_part0,x
    sta $0902,x
    lda Stream_menu_part1,x
    sta $0902+MenuSegmentLength,x
    lda Stream_menu_part2,x
    sta $0902+2*MenuSegmentLength,x
    lda Stream_menu_part3,x
    sta $0902+3*MenuSegmentLength,x
    inx
    cpx #MenuSegmentLength
    bne TrainerStageLoop
    pla
    sta $01
    plp
    rts
TrainerStageEnd:
.cerror * > $7111, "Menu staging exceeds reclaimed source region"
.cerror 4*MenuSegmentLength > $3fe, "Packed menu staging overlaps output"
