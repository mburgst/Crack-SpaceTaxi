; Original PRGs contain one unpaired junk byte. Bound their complete pairs,
; so playback always returns safely even when its expected crash is missed.
DemoBuiltinEnd:
    ldx #3
DemoBuiltinFind:
    lda DemoBuiltinLetters,x
    cmp $716b
    beq DemoBuiltinFound
    dex
    bpl DemoBuiltinFind
    ldx #0
DemoBuiltinFound:
    lda DemoBuiltinEndLo,x
    sta DemoEnd
    lda DemoBuiltinEndHi,x
    sta DemoEnd+1
    rts
.cerror * > $4986, "Builtin demo bounds exceed reclaimed SAVE code"
* = $5f0a
DemoBuiltinLetters: .text "HMST"
DemoBuiltinEndLo: .byte <$0a50,<$0a2a,<$0a78,<$0b36
DemoBuiltinEndHi: .byte >$0a50,>$0a2a,>$0a78,>$0b36
.cerror * > $5f16, "Builtin demo lengths overlap original game entry"
