; Original-only cold-start SID speech gain adapter.
; The original driver starts with $9813=$60. Only a strict 8580 oscillator
; pair ($02,$0a) changes that immediate to $f0 before original configuration4.
; Original waveform, routing, samples, sample delays and voices1/2 remain.
;
; Caller: cold startup with $01 I/O enabled and no pre-existing sprite DMA
; (KERNAL/BASIC startup has $d015=0). This is not a mid-game SID-mode switch.
; A/X/Y and hardware P flags are preserved, including decimal and IRQ state.
; $d011 controls and $d015 are saved/restored. D011 bit7 is a live raster
; read, not the unreadable raster-compare MSB; startup raster IRQ is unused.
* = $5dce
SidSpeechInit:
    php
    sei
    pha
    txa
    pha
    tya
    pha
    lda $d015
    pha
    lda #$00
    sta $d015
    sta $d418
    lda $d011
    pha
    and #$6f
    sta $d011
    ; Drain the current raster/badline after disabling display. Startup
    ; sprites were already disabled; no active21-row sprite DMA is assumed.
    lda $d012
SidSpeechRasterWait:
    cmp $d012
    beq SidSpeechRasterWait
    lda #$28
    sta $d412
    lda #$ff
    sta $d40e
    sta $d40f
    lda #$20
SidSpeechReleaseStore:
    sta $d412
SidSpeechFirstRead:
    lda $d41b
    sta SidSpeechFirstValue
SidSpeechSecondRead:
    lda $d41b
    cmp #$0a
    bne SidSpeechRestore
SidSpeechFirstValue = *+1
    lda #$00
    cmp #$02
    bne SidSpeechRestore
    lda #$f0
    sta $9813
SidSpeechRestore:
    pla
    sta $d011
    pla
    sta $d015
    ; Reinitialize original SID voices, including original voice3 noise RNG.
    jsr $4092
    pla
    tay
    pla
    tax
    pla
    plp
    rts
SidSpeechCodeEnd:
.cerror SidSpeechCodeEnd > $5e2f, "SID cold-start adapter exceeds reserved range"
