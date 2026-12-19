; Original local D64/taxi-voice.prg payload, byte for byte.
; Exported as assembly data; no binary imports.
* = $9800
Original_voice_start:
    .byte $a9, $00, $08, $78, $48, $a9, $00, $8d, $17, $d4, $8d, $ad, $98, $a9, $00, $8d
    .byte $05, $d4, $a9, $60, $8d, $06, $d4, $a9, $ff, $8d, $03, $d4, $8d, $02, $d4, $a9
    .byte $49, $8d, $04, $d4, $a9, $0f, $8d, $18, $d4, $a9, $06, $85, $01, $68, $c9, $09
    .byte $b0, $08, $29, $0f, $8d, $a2, $98, $4c, $4f, $98, $8d, $47, $98, $a0, $00, $b9
    .byte $00, $9b, $d0, $02, $f0, $09, $c9, $c1, $f0, $15, $c8, $c8, $c8, $d0, $f0, $48
    .byte $a9, $07, $85, $01, $ad, $0e, $dc, $09, $01, $8d, $0e, $dc, $68, $28, $60, $c8
    .byte $b9, $00, $9b, $8d, $7b, $98, $c8, $b9, $00, $9b, $8d, $7c, $98, $a9, $49, $8d
    .byte $04, $d4, $ad, $0e, $dc, $29, $fe, $8d, $0e, $dc, $ad, $ac, $98, $c9, $fe, $90
    .byte $1d, $d0, $16, $ad, $11, $d0, $8d, $92, $98, $30, $03, $20, $ea, $ff, $ad, $11
    .byte $d0, $49, $00, $29, $80, $f0, $f7, $d0, $1d, $a9, $ff, $4c, $4f, $98, $8d, $c0
    .byte $98, $a2, $03, $ca, $d0, $fd, $ea, $ce, $c0, $98, $d0, $f5, $a9, $01, $49, $01
    .byte $8d, $17, $d4, $8d, $ad, $98, $ee, $7b, $98, $d0, $bf, $ee, $7c, $98, $d0, $ba
    .byte $03
Original_voice_end:
