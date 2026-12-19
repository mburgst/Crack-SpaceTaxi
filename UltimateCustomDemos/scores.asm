; Cold bootstrap image in the original demo workspace. Copy once to the
; cassette buffer, which this disk-only I/O never uses. Original demos/menu
; may then freely overwrite this source image. No packed asset RAM is lost.
* = $0902
ScoreInstall:
    lda #$37
    sta $01
    cld
    ldx #ScoreRuntimeEnd-ScoreRuntimeStart-1
ScoreInstallCopy:
    lda ScoreInstallImage,x
    sta ScoreRuntimeStart,x
    dex
    cpx #$ff
    bne ScoreInstallCopy
    rts
ScoreInstallImage:
.logical $033c
ScoreRuntimeStart:
; Independently written score I/O and eligibility; original table/filenames.
; Only the cold start and original score/reset boundaries touch the disk.
; Read sequentially into dead demo workspace: a corrupt/long file cannot
; overwrite engine/assets. Exactly the original 250 bytes are accepted.
ScoreLoad:
    lda #0
    sta ScoreDevice
    sta ScoreReadValid
    lda $ba                    ; device used to load the runnable PRG
    cmp #8
    bcc ScoreLoadDone
    cmp #31
    bcs ScoreLoadDone
    sta ScoreDevice
    lda #2
    ldx ScoreDevice
    ldy #0                     ; PRG read channel, as original LOAD
    jsr $ffba
    lda #13
    ldx #<$4a6d                ; our slash-free "TAXI-HISCORES"
    ldy #>$4a6d
    jsr $ffbd
    jsr $ffc0
    bcs ScoreReadClose
    ldx #2
    jsr $ffc6
    bcs ScoreReadClose
    ldx #0
ScoreReadByte:
    jsr $ffcf
    sta $0902,x
    jsr $ffb7
    bne ScoreReadStatus
    inx
    cpx #252
    bne ScoreReadByte
    beq ScoreReadClose         ; too long: never copy partial/extra data
ScoreReadStatus:
    cmp #$40                   ; EOI only, no serial error/STOP
    bne ScoreReadClose
    cpx #251
    bne ScoreReadClose
    lda $0902
    cmp #$89
    bne ScoreReadClose
    lda $0903
    cmp #$4a
    bne ScoreReadClose
    inc ScoreReadValid
ScoreReadClose:
    jsr $ffcc
    lda #2
    jsr $ffc3
    lda ScoreReadValid
    beq ScoreLoadDone
    ldx #6                     ; biased X gives exactly250 copies, then wraps0
ScoreReadCopy:
    lda $08fe,x
    sta $4a83,x
    inx
    bne ScoreReadCopy
ScoreLoadDone:
    rts

ScoreSave:
    lda ScoreForceReset
    bne ScoreSaveAllowed
    lda ScoreTainted
    bne ScoreSaveDone
ScoreSaveAllowed:
    lda #0
    sta ScoreForceReset
    ldx ScoreDevice
    beq ScoreSaveDone
    lda #8
    ldy #$ff
    jsr $ffba
    lda #15
    ldx #<$4a7a                ; overwrite "@:TAXI-HISCORES"
    ldy #>$4a7a
    jsr $ffbd
    lda #$89
    sta $fb
    lda #$4a
    sta $fc
    ldx #$83
    ldy #$4b
    lda #$fb
    jsr $ffd8                  ; ORIGINAL 250-byte table, exclusive end $4B83
ScoreSaveDone:
    rts

ScoreMarkUsed:
    lda #1
    sta ScoreTainted
    rts

; All original reset routes remain valid, including the secret menu. A reset
; writes the clean table even when the preceding game was trained.
ScoreResetBegin:
    lda #1
    sta ScoreForceReset
    lda #10
    sta $68
    rts

ScoreRuntimeEnd:
.cerror * > $03fc, "Score runtime exceeds disk-only cassette buffer"
.here
ScoreInstallImageEnd:
* = $706b
ScoreRunBegin:
    lda #0
    sta ScoreTainted
    ldx #13
ScoreRunCheck:
    ora TrainerPermissions,x
    dex
    bpl ScoreRunCheck
    ora $5569                  ; ORIGINAL secret-menu disable-sprite-kill cheat
    beq ScoreRunReady
    inc ScoreTainted
ScoreRunReady:
    rts
ScoreTainted: .byte 0
ScoreForceReset: .byte 0
ScoreDevice: .byte 0
ScoreReadValid: .byte 0
.cerror * > $7085, "Score eligibility overlaps original engine"

* = $4e14
ScoreEntryGate:
    lda ScoreTainted
    beq ScoreEntryOriginal
    rts
ScoreEntryOriginal:
    lda $7214
    jmp $4d55

; The original manual random-shift selector is itself a gameplay shortcut.
ScoreManualSelector:
    lda $5568
    beq ScoreManualOriginal
    sta ScoreTainted            ; original mode byte is nonzero; retain A/flags
ScoreManualOriginal:
    jmp $51a9
ScoreGateEnd:
.cerror * > $4e35, "Score gates overlap original name entry"
