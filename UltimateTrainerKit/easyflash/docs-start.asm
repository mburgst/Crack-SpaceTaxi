// Starts TAXI DOCS from the cartridge, and the way back: a start of the cartridge.
.encoding "petscii_upper"
* = $0340
    sei
    lda #$37
    sta $01
    lda #4
    ldx #<name
    ldy #>name
    jsr $ffbd
    lda #1
    ldx #8
    tay
    jsr $ffba
    lda #0
    jsr $ffd5
    stx $2d
    sty $2e
    jsr $ff8a
    jsr $ff84
    jsr $ff81
    cli
    jmp $080d
name: .text "DOCS"
.errorif * > $0380, "reaches the cartridge's KERNAL LOAD"
