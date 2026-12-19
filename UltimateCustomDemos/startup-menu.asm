; Independent startup/menu routing in obsolete original disk-error text.
; The original initialization and saved title return stack are already ready
; at $474d. The original title remains $477a, and cabbie setup remains $5295.
TrainerStartupTitle:
    lda TrainerStartupMenuState
    bne TrainerOriginalTitle
    inc TrainerStartupMenuState
    jsr TrainerShowMenu
TrainerOriginalTitle:
    jmp $477a

; First title FIRE uses the choices just made. Later games retain the previous
; setup-menu access, with permissions and clean-run history committed anew.
TrainerMenuEntry:
    lda TrainerStartupMenuState
    cmp #1
    bne TrainerLaterGameMenu
    inc TrainerStartupMenuState
    jmp TrainerBeginGame
TrainerLaterGameMenu:
    jsr TrainerShowMenu
TrainerBeginGame:
    jsr TrainerMenuCommit
    jsr ScoreRunBegin
    jmp $5295

; Cold packed/raw image: 0=not shown, 1=awaiting first game, 2=first game used.
TrainerStartupMenuState: .byte 0
TrainerStartupRoutingEnd:
.cerror * > $5e89, "Startup routing exceeds obsolete disk-error text"
