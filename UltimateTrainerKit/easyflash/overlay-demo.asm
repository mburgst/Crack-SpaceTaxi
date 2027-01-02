// Own demo recordings H, M, S, T. Flash file: exclusive end address (0 = no recording), then the
// pairs from $0902. Only data of this saver gets there, so there is nothing else to check.
#import "ef-resident.asm"
#import "ef-labels.asm"
.encoding "petscii_upper"
* = DEMO_HI*256+OVERLAY_LO
    lda $0900
    pha
    lda $0901
    pha
    ldx #0
    stx $d015
    lda $716b                           // letter of the current level
    sta name
    lda DemoOperation
    beq Read
    cmp #2
    beq Remove
    clc
    lda $3f                             // last pair of the recorder
    adc #2
    sta DemoEnd
    sta $0900
    sta length
    lda $40
    adc #0
    sta DemoEnd+1
    sta $0901
    sbc #9-1                            // C is clear: -9
    sta length+1
    jsr Save
    jmp Finish
Remove:
    stx $0900
    stx $0901
    ldx #3
!:  lda Letters,x
    sta name
    txa
    pha
    jsr Save
    pla
    tax
    dex
    bpl !-
    bmi Finish
Read:
    ldx #<name
    ldy #>name
    clc
    jsr LoadFile
    bcs Finish
    lda $0901
    beq Finish
    sta DemoEnd+1
    lda $0900
    sta DemoEnd
    inc DemoReadValid
Finish:
    pla
    sta $0901
    pla
    sta $0900
    rts
Save:
    ldx #<params
    ldy #>params
    EfSaver()                           // EfSave starts here
name:    .byte 0, 0
Letters: .text "HMST"
params:  .word name, $0900
length:  .word 2
.errorif * > $07f8, "overlay reaches the sprite pointers"
