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

; ORIGINAL $6048 JSR $7D72. Only K has a nonempty control transform.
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

; ORIGINAL $60F2 JSR $4072: omit only wind/attraction addition.
ExtrasWind:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasWindOriginal
    lda ExtrasNoEnvironment
    beq ExtrasWindOriginal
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
    lda $716b
    cmp #'G'
    beq ExtrasGravityBlackHole
    cmp #'L'
    bne ExtrasGravityOriginal
    lda #6                      ; original Trainer A normal downward gravity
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

; ORIGINAL engine LDA per-level thrust operands. Normalize to original A's
; ordinary thrust (AY20/256, AX17/256). Gravity and current momentum retained.
ExtrasHorizontalLo:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasHorizontalLoOriginal
    lda ExtrasNoSpeed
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
    pla
    plp
    lda #20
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

; Inline $6537 LDX $7D09 becomes JMP here. First pickup uses original
; random/unvisited pad selection. Once aboard, carry this fare to UP PLEASE.
; Per-frame path below covers day-shift's already-aboard initial fare and
; runtime enabling; it does not depend on Beanstalk's changing pad count.
ExtrasChoosePad:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasChoosePadOriginal
    lda ExtrasOneFare
    beq ExtrasChoosePadOriginal
    lda $7163
    cmp #5
    bne ExtrasChoosePadOriginal
    pla
    plp
    jmp $6cb8
ExtrasChoosePadOriginal:
    pla
    plp
    ldx $7d09
    jmp $653a

; ORIGINAL $5F24 JSR $6F18. Reset private per-turn transition state and
; install only original Y's safe partition hook after its own $7D66 init.
; Build asserts the Y original displaced instruction INC $7F10 ($EE107F).
ExtrasNewTurn:
    php
    pha
    lda #0
    sta ExtrasSBypassed
    lda $716b
    cmp #'Y'
    bne ExtrasNewTurnDone
    lda #$4c
    sta $7ecd
    lda #<ExtrasMysteryTerrain
    sta $7ece
    lda #>ExtrasMysteryTerrain
    sta $7ecf
ExtrasNewTurnDone:
    pla
    plp
    jmp $6f18

; ORIGINAL Y $7ECD INC $7F10 -> JMP here, retains original hostile patrol
; and attack $7FF8. Freeze only ticker/barrier clock and drawing when active.
ExtrasMysteryTerrain:
    php
    pha
    jsr ExtrasGameplay
    bne ExtrasMysteryTerrainOriginal
    lda ExtrasNoMovingEnvironment
    beq ExtrasMysteryTerrainOriginal
    pla
    plp
    jmp $7ff8
ExtrasMysteryTerrainOriginal:
    pla
    plp
    inc $7f10
    jmp $7ed0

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
    beq ExtrasLevelSOriginal
    jsr ExtrasOpenSGates
    lda #1
    sta ExtrasSBypassed
    jmp ExtrasLevelDone
ExtrasLevelSOriginal:
    lda ExtrasSBypassed
    beq ExtrasLevelAfterS
    lda #0
    sta ExtrasSBypassed
    jsr $7dc4                   ; ORIGINAL gate reset, once when toggled OFF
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

ExtrasOpenSGates:
    ldx #3
    lda #$20
ExtrasOpenSGatesLoop:
    sta $0479,x
    sta $048a,x
    sta $049b,x
    dex
    bpl ExtrasOpenSGatesLoop
    rts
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
ExtrasSBypassed:          .byte 0
ExtrasStateEnd:
ExtrasEnd:
