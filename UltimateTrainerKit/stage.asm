; Space Taxi start menu stage (64tass). Runs before the packed game:
; the TrainerMenuKit pages sit behind the packed game in the loaded file.
; Choices go to $02C2..$02D7 ($02C0=$A5 marks them valid); the game copies
; them once at cold start and keeps them for every later game.
        .include "build/stage-symbols.inc"
HANDOFF = $02c0
* = $0801
        .word basic_end, 10
        .byte $9e
        .text "2061"
        .byte 0
basic_end .word 0
* = $080d
        sei
        lda #$36                ; stage and page 1 lie under the BASIC ROM
        sta $01
        jmp stage
* = $0900
sfx     .binary "build/game.dali.prg", 2
sfx_end
SFX_PAGES = (sfx_end - sfx + 255) / 256
* = $0900 + SFX_PAGES * 256
stage
        sei
        lda #0
        ldx #21
-       sta HANDOFF+2,x
        dex
        bpl -
        sta page2_seen
        jsr P1_COLD
page1_result
        cmp #P1_RET_PAGE
        bne start_game
        lda page2_seen
        bne +
        inc page2_seen
        jsr P2_COLD
        jmp page2_result
+       jsr P2_RESUME
page2_result
        cmp #P2_RET_PAGE
        bne start_game
        jsr P1_RESUME
        jmp page1_result
start_game
        sei
        lda #$a5
        sta HANDOFF
        lda #<sfx
        sta $fb
        lda #>sfx
        sta $fc
        lda #$01
        sta $fd
        lda #$08
        sta $fe
        ldx #SFX_PAGES
        ldy #0
-       lda ($fb),y
        sta ($fd),y
        iny
        bne -
        inc $fc
        inc $fe
        dex
        bne -
        lda #$1b                ; display back on, as after a normal RUN
        sta $d011
        jmp $080d
page2_seen .byte 0
stage_end
        .cerror stage_end > P1_BASE, "stage overlaps menu page 1"
* = P1_BASE
        .binary "build/page1/trainer-menu.bin"
        .cerror * > $bb80, "menu page 1 overlaps sprite/screen"
* = P2_BASE
        .binary "build/page2/trainer-menu.bin"
        .cerror * > $d000, "menu page 2 must stay below $D000"
