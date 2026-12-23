// Space Taxi start menu stage (KickAssembler). Runs before the packed game:
// the TrainerMenuKit pages and the game instructions (key D) sit behind the
// packed game in the loaded file.
// Choices go to $02C2..$02D7 ($02C0=$A5 marks them valid); the game copies
// them once at cold start and keeps them for every later game.
.encoding "petscii_upper"
#import "stage-symbols.asm"
#import "guide-config.asm"
.const GUIDE_SCREEN = $bc00     // same screen and colours as the menu pages
.const GUIDE_COLOR_TITLE = 7
.const GUIDE_COLOR_LINE = 9
.const GUIDE_COLOR_HEAD = 8
.const GUIDE_COLOR_TEXT = 15
.label HANDOFF = $02c0
.const game = LoadBinary("game.dali.prg", BF_C64FILE)
.const SFX_PAGES = ceil(game.getSize() / 256)

* = $0801
        .word basic_end, 10
        .byte $9e
        .text "2061"
        .byte 0
basic_end: .word 0
* = $080d
        sei
        lda #$36                // stage and page 1 lie under the BASIC ROM
        sta $01
        jmp stage
* = $0900 "packed game"
sfx:    .fill game.getSize(), game.get(i)
* = $0900 + SFX_PAGES * 256 "stage"
stage:
        sei
        lda #0
        ldx #21
!:      sta HANDOFF+2,x
        dex
        bpl !-
        sta page2_seen
        jsr P1_COLD
page1_result:
        cmp #P1_RET_DOCS
        bne !+
        jsr guide_show
        jsr P1_RESUME
        jmp page1_result
!:      cmp #P1_RET_PAGE
        bne start_game
        lda page2_seen
        bne !+
        inc page2_seen
        jsr P2_COLD
        jmp page2_result
!:      jsr P2_RESUME
page2_result:
        cmp #P2_RET_PAGE
        bne start_game
        jsr P1_RESUME
        jmp page1_result
start_game:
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
!:      lda ($fb),y
        sta ($fd),y
        iny
        bne !-
        inc $fc
        inc $fe
        dex
        bne !-
        lda #$1b                // display back on, as after a normal RUN
        sta $d011
        jmp $080d
page2_seen: .byte 0
stage_end:
        .errorif stage_end > P1_BASE, "stage overlaps menu page 1"
* = P1_BASE "menu page 1"
        .import binary "page1/trainer-menu.bin"
#import "guide-text1.asm"
        .errorif * > $bb80, "menu page 1 and instructions overlap sprite/screen"
* = P2_BASE "menu page 2"
        .import binary "page2/trainer-menu.bin"
#import "guide-reader.asm"
#import "guide-tables.asm"
#import "guide-text2.asm"
        .errorif * > $d000, "menu page 2 and instructions must stay below $D000"
