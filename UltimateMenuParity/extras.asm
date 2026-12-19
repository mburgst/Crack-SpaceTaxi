; ORIGINAL-only independently written extra trainers, 64tass syntax.
; Position independent: integrator chooses origin; no fixed .org in this file.
; All nine flags are active state. Menu/hotkey permission is owned by root's
; trainer menu: YES sets flag=1 and allows its key; NO sets0 and ignores its key.
; All effects bypassed during original attract/ending or demo-record mode.
; External dependency: TrainerGravity (existing F1 wrapper, original $4072 when OFF).

ExtrasStart:
ExtrasInitialize:
    php
    pha
    txa
    pha
    ldx #ExtrasStateEnd-ExtrasState-1
    lda #0
ExtrasInitializeLoop:
    sta ExtrasState,x
    dex
    bpl ExtrasInitializeLoop
    pla
    tax
    pla
    plp
    rts

; ORIGINAL $6048 JSR $7D72. J and K transform the raw control directions.
ExtrasControl:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasControlOriginal
    lda ExtrasNoControl
    beq ExtrasControlOriginal
    pla
    plp
    rts
ExtrasControlOriginal:
    pla
    plp
    jmp $7d72

; ORIGINAL $60F2 JSR $4072. Environment alone removes Black Hole attraction;
; Environment AND Speed uses ORIGINAL Beach's 17/17/1/0 force profile.
; The observed V4 combination removes wind globally; either flag OFF restores
; the original level fields (apart from Environment's own G/L/S behavior).
ExtrasWind:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasWindOriginal
    lda ExtrasNoEnvironment
    beq ExtrasWindOriginal
    lda ExtrasNoSpeed
    bne ExtrasWindSkip
    lda $716b
    cmp #'G'
    bne ExtrasWindOriginal
ExtrasWindSkip:
    pla
    plp
    rts
ExtrasWindOriginal:
    pla
    plp
    jmp $4072

; Integrator replaces gravity-call hook with ExtrasGravity rather than chaining
; two $4072 calls. F1 remains authoritative through TrainerGravity.
; NoEnvironment removes G variable attraction and L upward magnet gravity;
; all other original per-level base gravity stays intact.
ExtrasGravity:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasGravityOriginal
    lda ExtrasNoEnvironment
    beq ExtrasGravityOriginal
    lda ExtrasNoSpeed
    bne ExtrasGravityBeach
    lda $716b
    cmp #'G'
    beq ExtrasGravityBlackHole
    cmp #'L'
    bne ExtrasGravityOriginal
ExtrasGravityBeach:
    lda #1                      ; ORIGINAL Beach / observed V4 Magnets downward gravity
    bne ExtrasGravitySubstitute
ExtrasGravityBlackHole:
    lda #3                      ; ORIGINAL G header base gravity
ExtrasGravitySubstitute:
    sta $63
    lda #0
    sta $64
ExtrasGravityOriginal:
    pla
    plp
    jmp TrainerGravity

; ORIGINAL per-level thrust loads. Observed V4 normalization requires BOTH
; Environment and Speed. Use ORIGINAL Beach AX17/AY17; retain momentum and
; the original per-level words so either flag OFF restores live behavior.
ExtrasHorizontalLo:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasHorizontalLoOriginal
    lda ExtrasNoSpeed
    beq ExtrasHorizontalLoOriginal
    lda ExtrasNoEnvironment
    beq ExtrasHorizontalLoOriginal
    pla
    plp
    lda #17
    rts
ExtrasHorizontalLoOriginal:
    pla
    plp
    lda $7d91
    rts
ExtrasVerticalLo:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasVerticalLoOriginal
    lda ExtrasNoSpeed
    beq ExtrasVerticalLoOriginal
    lda ExtrasNoEnvironment
    beq ExtrasVerticalLoOriginal
    pla
    plp
    lda #17
    rts
ExtrasVerticalLoOriginal:
    pla
    plp
    lda $7d8f
    rts
; ORIGINAL wrong/rough landing calls $61D9/$6533 JSR $43A5.
; Normal post-payment/initialization/killed-fare display resets remain intact.
ExtrasFarePenalty:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasFarePenaltyOriginal
    lda ExtrasNoFarePenalties
    beq ExtrasFarePenaltyOriginal
    pla
    plp
    rts
ExtrasFarePenaltyOriginal:
    pla
    plp
    jmp $43a5
; ORIGINAL killed-passenger cash penalty $69EE JSR $43F3.
ExtrasCashPenalty:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasCashPenaltyOriginal
    lda ExtrasNoFarePenalties
    beq ExtrasCashPenaltyOriginal
    pla
    plp
    rts
ExtrasCashPenaltyOriginal:
    pla
    plp
    jmp $43f3

; ORIGINAL fuel-pad cost $6E48 JSR $440B. C=0 admits the original
; refill pacing/gauge/sound path even when cash is zero; no consumption change.
ExtrasFreeFuelCost:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasFreeFuelOriginal
    lda ExtrasFreeFuel
    beq ExtrasFreeFuelOriginal
    pla
    plp
    clc
    rts
ExtrasFreeFuelOriginal:
    pla
    plp
    jmp $440b

; Inline $69B4 LDA $7163 becomes JMP here. We are already in original
; collision handler with no simultaneous hostile sprite or background hit.
; Suppress only its passenger-killing branch; original landing still runs.
ExtrasFareCollision:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasFareCollisionOriginal
    lda ExtrasCannotKillFares
    beq ExtrasFareCollisionOriginal
    pla
    plp
    rts                         ; return from original $6966
ExtrasFareCollisionOriginal:
    pla
    plp
    lda $7163
    jmp $69b7

; Inline $6A2B LDA #$CC/STA $7197 becomes JMP+NOP2 here. Nonfatal original
; W portal/M switch contacts have already been processed before this point.
ExtrasCrash:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasCrashOriginal
    lda ExtrasNoCollisions
    beq ExtrasCrashOriginal
    pla
    plp
    rts                         ; do not start a harmful crash
ExtrasCrashOriginal:
    pla
    plp
    lda #$cc
    sta $7197
    jmp $6a30

; Inline ORIGINAL $6537 LDX $7D09 becomes JMP here. Observed V4 behavior
; limits passenger selection to pad1, but retains a day-start aboard fare's
; initial PAD1 destination. Reproduce that behavior without overwriting the
; original live pad count (Beanstalk grows it, and hotkey OFF must restore it).
; The first pickup uses the ORIGINAL marking/appearance path at $6559.
; Aboard with a selected pickup, use the ORIGINAL UP PLEASE path.
ExtrasChoosePad:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasChoosePadOriginal
    lda ExtrasOneFare
    beq ExtrasChoosePadOriginal
    lda $7163
    cmp #5
    beq ExtrasChoosePadAboard
    cmp #0
    bne ExtrasChoosePadOriginal
    lda $715c
    bne ExtrasChoosePadOriginal   ; live enable after earlier fares: safe pickup
    ldx #1
    pla
    plp
    sec                         ; ORIGINAL CPX limit1/count0 sets RNG entry carry
    jsr $4080                   ; same ORIGINAL RNG step, constrained to pad1
    tax
    jmp $6559                   ; ORIGINAL mark pad1, count, destination, return
ExtrasChoosePadAboard:
    lda $715c
    beq ExtrasChoosePadOriginal
    pla
    plp
    jmp $6cb8
ExtrasChoosePadOriginal:
    pla
    plp
    ldx $7d09
    jmp $653a

; ORIGINAL $6E2E CMP $7D09 excludes the final physical pad from refuelling
; when it is also a passenger pad. The observed one-fare limit also affects
; that comparison; preserve the original header for live hotkey OFF.
ExtrasFuelPadCompare:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasFuelPadOriginal
    lda ExtrasOneFare
    beq ExtrasFuelPadOriginal
    pla
    plp
    cmp #1
    rts
ExtrasFuelPadOriginal:
    pla
    plp
    cmp $7d09
    rts

; ORIGINAL $5F8E JSR $7D6C. Foreground freeze is partitioned by original
; module: T moving pads and U rows. B scroll belongs to the post callback.
; Preserve X mandatory growth, M switches and W interactive teleports.
; R collision immunity skips its bounce block but keeps hostile animation.
ExtrasLevelCallback:
    php
    pha
    txa
    pha
    tya
    pha
    jsr ExtrasGameplay
    beq ExtrasLevelNormal
    jmp ExtrasLevelOriginal
ExtrasLevelNormal:
    lda ExtrasOneFare
    beq ExtrasLevelAfterFare
    lda $7164
    bne ExtrasLevelAfterFare
    lda $715c                   ; day-start aboard fare has no selected pickup
    beq ExtrasLevelAfterFare
    lda $7163
    cmp #5
    bne ExtrasLevelAfterFare
    lda $7d8e
    cmp #11
    beq ExtrasLevelAfterFare
    jsr $6cb8
ExtrasLevelAfterFare:
    lda $716b
    cmp #'S'
    bne ExtrasLevelAfterS
    lda ExtrasNoEnvironment
    beq ExtrasLevelAfterS
    lda $7d9c                   ; original Fast Break gate state
    bne ExtrasLevelAfterS
    lda $717d
    cmp #79
    bcs ExtrasLevelAfterS
    jsr $7dfa                   ; bypass only velocity threshold/bounce branch
    jmp ExtrasLevelDone          ; retain original gate timing, drawing and SFX
ExtrasLevelAfterS:
    lda ExtrasNoCollisions
    beq ExtrasLevelAfterR
    lda $716b
    cmp #'R'
    bne ExtrasLevelAfterR
    pla
    tay
    pla
    tax
    pla
    plp
    jmp $7e60                   ; ORIGINAL R hazard loop after bounce handling
ExtrasLevelAfterR:
    lda ExtrasNoMovingEnvironment
    beq ExtrasLevelOriginal
    lda $716b
    cmp #'T'
    beq ExtrasLevelDone
    cmp #'U'
    beq ExtrasLevelDone
ExtrasLevelOriginal:
    pla
    tay
    pla
    tax
    pla
    plp
    jmp $7d6c
ExtrasLevelDone:
    pla
    tay
    pla
    tax
    pla
    plp
    rts

; ORIGINAL $5F9D JSR $7D6F. B's moving rows/glyph clock can be frozen;
; other callbacks remain intact (D doors, L glyphs, etc.).
ExtrasPostCallback:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasPostOriginal
    lda ExtrasNoMovingEnvironment
    beq ExtrasPostOriginal
    lda $716b
    cmp #'B'
    bne ExtrasPostOriginal
    pla
    plp
    rts
ExtrasPostOriginal:
    pla
    plp
    jmp $7d6f

ExtrasGameplay:
    lda $721c
    ora $5e9d
    rts

ExtrasState:
ExtrasFlags:
ExtrasNoCollisions:       .byte 0
ExtrasOneFare:            .byte 0
ExtrasNoFarePenalties:    .byte 0
ExtrasCannotKillFares:    .byte 0
ExtrasNoControl:          .byte 0
ExtrasNoEnvironment:      .byte 0
ExtrasNoSpeed:            .byte 0
ExtrasNoMovingEnvironment:.byte 0
ExtrasFreeFuel:           .byte 0
ExtrasStateEnd:
ExtrasEnd:
