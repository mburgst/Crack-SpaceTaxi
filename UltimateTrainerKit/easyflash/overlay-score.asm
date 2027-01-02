// Saves the high score table, with the display off. The saver's work area is the screen: kept at $0a00 meanwhile.
#import "ef-resident.asm"
#import "ef-labels.asm"
.encoding "petscii_upper"
* = SCORE_HI*256+OVERLAY_LO
    ldy #0
!:  .for (var i = 0; i < 4; i++) {
        lda $0400+i*$100,y
        sta $0a00+i*$100,y
    }
    iny
    bne !-
    ldx #<params
    ldy #>params
    jsr EfSave
    ldy #0
!:  .for (var i = 0; i < 4; i++) {
        lda $0a00+i*$100,y
        sta $0400+i*$100,y
    }
    iny
    bne !-
    rts
params: .word ScoreName, $4a89, 250
    EfSaver()
.errorif EF_WORK != $0400, "work area moved"
