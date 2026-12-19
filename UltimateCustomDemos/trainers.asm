; Runtime trainers for ORIGINAL Space Taxi, 64tass syntax.
; Integrator places this block in reclaimed engine RAM at $7227.
; No borrowed crack/trainer code.
; Patch addresses and original opcodes are in tools/trainer_patches.json.
; Menu YES starts active and permits its hotkey. NO disables effect and key.
; Active-play controls: F1 gravity, F3 fuel, F5 fare, L lives, M mini, F7 refill, LEFT ARROW next.
; Green border flash = ON; red = OFF; cyan = fuel refill.
; Demo, recording, original pause/STOP, landing/collision and endings retained.

TrainerStart:
TrainerInitialize:
    php
    pha
    txa
    pha
    ldx #TrainerStateEnd-TrainerState-1
    lda #0
TrainerInitializeLoop:
    sta TrainerState,x
    dex
    bpl TrainerInitializeLoop
    jsr ExtrasInitialize
    jsr TrainerMenuInitialize
    sta $028a                   ; original repeat policy: letters/F keys do not repeat
    lda #$40
    sta TrainerPhysicalKey
    pla
    tax
    pla
    plp
    rts

; Replaces main-loop JSR $70B1 at $5FB2. Keyboard work preserves A/X/Y/P,
; including D. Normal exit tail-calls the original extra-life check so its
; result and stack behaviour remain unchanged. GETIN is called once per frame.
TrainerFrame:
    php
    pha
    txa
    pha
    tya
    pha
    cld
    jsr TrainerFeedbackTick
    lda $721c                   ; attract/ending flag
    ora $5e9d                   ; original demo recording mode
    bne TrainerFrameDone
    jsr TrainerCommodore
    jsr TrainerReadKey
    lda TrainerSkipPending
    beq TrainerFrameDone
    lda #0
    sta TrainerSkipPending
    jsr TrainerRestoreBorder
    pla
    tay
    pla
    tax
    pla
    plp
    pla                         ; remove precisely the main-loop JSR return
    pla                         ; same unwind as original $6BFB/$6BFC
    jmp $6bfd                   ; SID silence, score save, players/shift/secret ending
TrainerFrameDone:
    pla
    tay
    pla
    tax
    pla
    plp
    jmp $70b1                   ; original extra-life award check

TrainerReadKey:
    lda $c5                     ; KERNAL physical matrix key, $40 when released
    cmp TrainerPhysicalKey
    beq TrainerReadQueuedKey
    sta TrainerPhysicalKey
    lda #0
    sta TrainerLastPetKey       ; new physical key/release permits another event
TrainerReadQueuedKey:
    jsr $ffe4                   ; original KERNAL GETIN keyboard buffer
    bne TrainerHaveQueuedKey
    lda $c5
    cmp #$40
    bne TrainerKeyDone
    lda #0
    sta TrainerLastPetKey       ; rearm fast taps released between frame polls
    rts
TrainerHaveQueuedKey:
    cmp TrainerLastPetKey
    beq TrainerKeyDone          ; held/repeat events cannot toggle repeatedly
    sta TrainerLastPetKey
    ldx #15
TrainerFindKey:
    cmp TrainerHotkeys,x
    beq TrainerPermission
    dex
    bpl TrainerFindKey
    rts
TrainerPermission:
    lda TrainerPermissions,x
    beq TrainerKeyDone
    jsr ScoreMarkUsed
    cpx #14
    beq TrainerRefill
    cpx #15
    bne TrainerToggle
    lda #1
    sta TrainerSkipPending
TrainerKeyDone:
    rts
TrainerToggle:
    lda TrainerFlagLo,x
    sta TrainerToggleLoad+1
    sta TrainerToggleStore+1
    lda TrainerFlagHi,x
    sta TrainerToggleLoad+2
    sta TrainerToggleStore+2
TrainerToggleLoad:
    lda $ffff
    eor #1
TrainerToggleStore:
    sta $ffff
    beq TrainerToggleOff
    lda #5
    bne TrainerFeedback
TrainerToggleOff:
    lda #2
    bne TrainerFeedback
TrainerRefill:
    jsr ScoreMarkUsed
    lda #0
    sta $71c8                   ; reset original fuel-pad refill pacing
    jsr $68f2                   ; ORIGINAL full gauge + index + per-level countdown
    lda #14                     ; cyan = refill
TrainerFeedback:
    pha
    lda TrainerFeedbackFrames
    bne TrainerFeedbackActive
    lda $d020
    sta TrainerSavedBorder
TrainerFeedbackActive:
    lda #8
    sta TrainerFeedbackFrames
    pla
    sta $d020
    rts
TrainerFeedbackTick:
    lda TrainerFeedbackFrames
    beq TrainerFeedbackDone
    dec TrainerFeedbackFrames
    bne TrainerFeedbackDone
    jmp TrainerFeedbackExpired
TrainerRestoreBorder:
    lda TrainerFeedbackFrames
    beq TrainerFeedbackDone
    lda #0
    sta TrainerFeedbackFrames
TrainerFeedbackExpired:
    lda TrainerSavedBorder
    sta $d020
TrainerFeedbackDone:
    rts

; Disabled path restores entry A/P before original arithmetic. Enabled path
; skips only the level-gravity addition, retaining thrust, velocity and friction.
; The normal-play gate also protects the scripted secret/end sequence.
TrainerGravity:
    php
    pha
    lda $721c
    ora $5e9d
    bne TrainerGravityOriginal
    lda TrainerNoGravity
    beq TrainerGravityOriginal
    pla
    plp
    rts
TrainerGravityOriginal:
    pla
    plp
    jmp $4072

; Only the normal-play fare call is patched. The shared decimal decrementer
; remains intact for fuel-pad costs, collision penalties and the ending.
TrainerFare:
    php
    pha
    lda $721c
    ora $5e9d
    bne TrainerFareOriginal
    lda TrainerFreezeFare
    beq TrainerFareOriginal
    pla
    plp
    rts
TrainerFareOriginal:
    pla
    plp
    jmp $43e5

; Replaces DEC $71C7 at $6EB0 with JMP. The fuel-pad refill path is untouched.
; Disabled path reproduces the original countdown/branch exactly. Unlimited
; fuel holds the current quantity; use F7 for an immediate full refill.
TrainerFuel:
    php
    pha
    lda $721c
    ora $5e9d
    bne TrainerFuelOriginal
    lda TrainerUnlimitedFuel
    beq TrainerFuelOriginal
    pla
    plp
    rts
TrainerFuelOriginal:
    pla
    plp
    dec $71c7
    beq TrainerFuelGaugeStep
    rts
TrainerFuelGaugeStep:
    jmp $6eb6

; Replaces LDX $7214 at $6BBC. Compensate the following original DEC $71CF,X.
; This retains the death/respawn animation and all original collision/landing
; semantics, without affecting the secret-ending loop that consumes lives.
TrainerLives:
    php
    pha
    lda $721c
    ora $5e9d
    bne TrainerLivesDone
    lda TrainerUnlimitedLives
    beq TrainerLivesDone
    ldx $7214
    inc $71cf,x
TrainerLivesDone:
    pla
    plp
    ldx $7214                   ; original LDX result, including its N/Z flags
    rts

TrainerHotkeys:
    .byte $85,$86,$87,$4c,$4d,$46,$43,$31,$50,$4b,$49,$45,$53,$56,$88,$5f
TrainerFlagLo:
    .byte <TrainerNoGravity,<TrainerUnlimitedFuel,<TrainerFreezeFare,<TrainerUnlimitedLives,<TrainerSmallTaxi
    .byte <ExtrasFreeFuel,<ExtrasNoCollisions,<ExtrasOneFare,<ExtrasNoFarePenalties,<ExtrasCannotKillFares
    .byte <ExtrasNoControl,<ExtrasNoEnvironment,<ExtrasNoSpeed,<ExtrasNoMovingEnvironment
TrainerFlagHi:
    .byte >TrainerNoGravity,>TrainerUnlimitedFuel,>TrainerFreezeFare,>TrainerUnlimitedLives,>TrainerSmallTaxi
    .byte >ExtrasFreeFuel,>ExtrasNoCollisions,>ExtrasOneFare,>ExtrasNoFarePenalties,>ExtrasCannotKillFares
    .byte >ExtrasNoControl,>ExtrasNoEnvironment,>ExtrasNoSpeed,>ExtrasNoMovingEnvironment
TrainerState:
TrainerFlags:
TrainerNoGravity:      .byte 0
TrainerUnlimitedFuel:  .byte 0
TrainerFreezeFare:     .byte 0
TrainerUnlimitedLives: .byte 0
TrainerSmallTaxi:      .byte 0
TrainerPhysicalKey:    .byte $40
TrainerLastPetKey:     .byte 0
TrainerSkipPending:    .byte 0
TrainerFeedbackFrames:.byte 0
TrainerSavedBorder:    .byte 0
TrainerCommodoreHeld: .byte 0
TrainerStateEnd:
TrainerEnd:
    .cerror TrainerEnd-TrainerStart > $300, "Trainer code exceeds reserved size"
