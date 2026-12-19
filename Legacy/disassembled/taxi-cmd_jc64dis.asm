//****************************
//  JC64dis version 2.5
//  
//  Source in KickAssembler format
//****************************

      .cpu _6502


      *=$4000

      jmp  W5E9E+1                      

      jmp  W4056                        

      jmp  W4072                        

      jmp  W4080                        

      jmp  W4101                        

      jmp  W410A                        

      jmp  W411B                        

      jmp  W4113                        

      jmp  W4141                        

      jmp  W4187                        

      jmp  W419D                        

      jmp  W41A6                        

      jmp  W41C2                        

      jmp  W42BC                        

      jmp  W6565                        

      jmp  W42E9                        

      jmp  W41AD                        

      lda  $D011                        // VIC control register
      and  #$7F                         
      sta  $D011                        // VIC control register
      lda  #$FC                         
      sta  $D012                        // Reading/Writing IRQ balance value
W4040:
      lda  #$00                         
      sta  $D01A                        // IRQ mask register
      lda  #$01                         
      sta  $D019                        // Interrupt indicator register
      rts                               

W404B:
      lda  $D019                        // Interrupt indicator register
      and  #$01                         
      beq  W404B                        
      sta  $D019                        // Interrupt indicator register
      rts                               

W4056:
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $61                          // Floating point accumulator #1: Exponent
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$08                         
      sta  $66                          // Floating point accumulator #1: Sign
W4062:
      ror  $65                          // Floating point accumulator #1: Mantissa
      bcc  W4069                        
      jsr  W4072                        
W4069:
      asl  $63                          // Floating point accumulator #1: Mantissa
      rol  $64                          // Floating point accumulator #1: Mantissa
      dec  $66                          // Floating point accumulator #1: Sign
      bne  W4062                        
      rts                               

W4072:
      clc                               
      lda  $61                          // Floating point accumulator #1: Exponent
      adc  $63                          // Floating point accumulator #1: Mantissa
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  $62                          // Floating point accumulator #1: Mantissa
      adc  $64                          // Floating point accumulator #1: Mantissa
      sta  $62                          // Floating point accumulator #1: Mantissa
      rts                               

W4080:
      jsr  W44AF+1                      
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      txa                               
      jsr  W4056                        
      inc  $62                          // Floating point accumulator #1: Mantissa
      lda  $62                          // Floating point accumulator #1: Mantissa
      rts                               

W4092:
      lda  #$18                         
      sta  $D404                        // Voice 1: Control registers
      sta  $D40B                        // Voice 2: Control registers
      sta  $D412                        // Voice 3: Control registers
      lda  #$00                         
      ldx  #$00                         
      ldy  #$1D                         
W40A3:
      sta  $D400,x                      // Voice 1: Frequency control (lo byte)
      inx                               
      dey                               
      bne  W40A3                        
      lda  #$06                         
      sta  $D40F                        // Voice 3: Frequency control (hi byte)
      sta  W7171                        
      lda  #$17                         
      sta  $D40E                        // Voice 3: Frequency control (lo byte)
      sta  W7172                        
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      lda  #$64                         
      sta  $D414                        // Generator 3: Sustain/Release
      lda  #$0F                         
      sta  $D418                        // Select volume and filter mode
      rts                               

W40CA:
      lda  W71B6+1                      
      ldx  #$20                         
      jsr  W40DB                        
      lda  #$D8                         
      ldx  W7170                        
      jsr  W40DB                        
      rts                               

W40DB:
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  #$04                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$E8                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      ldy  #$00                         
W40EB:
      txa                               
      sta  ($61),y                      // Floating point accumulator #1: Exponent
      inc  $61                          // Floating point accumulator #1: Exponent
      bne  W40F4                        
      inc  $62                          // Floating point accumulator #1: Mantissa
W40F4:
      dec  $63                          // Floating point accumulator #1: Mantissa
      lda  $63                          // Floating point accumulator #1: Mantissa
      cmp  #$FF                         
      bne  W40EB                        
      dec  $64                          // Floating point accumulator #1: Mantissa
      bne  W40EB                        
      rts                               

W4101:
      ldy  #$FF                         
W4103:
      dey                               
      bne  W4103                        
W4106:
      dex                               
      bne  W4101                        
      rts                               

W410A:
      ldx  #$08                         
W410C:
      dex                               
      lda  W718E,x                      
      bne  W410C                        
      rts                               

W4113:
      clc                               
      adc  W717C+1,x                    
      sta  W717C+1,x                    
      rts                               

W411B:
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  W7175,x                      
W4120:
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  W7185,x                      
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  $63                          // Floating point accumulator #1: Mantissa
      bpl  W4133                        
      lda  #$FF                         
      sta  $64                          // Floating point accumulator #1: Mantissa
W4133:
      jsr  W4072                        
      lda  $61                          // Floating point accumulator #1: Exponent
      sta  W7175,x                      
      lda  $62                          // Floating point accumulator #1: Mantissa
      sta  W7185,x                      
      rts                               

W4141:
      jsr  W4155                        
W4144:
      lda  W71B6+1                      
W4147:
      sta  $64                          // Floating point accumulator #1: Mantissa
W4149:
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
W414D:
      jsr  W4072                        
      ldy  #$00                         
W4152:
      lda  ($61),y                      // Floating point accumulator #1: Exponent
W4154:
      rts                               

W4155:
      sty  $63                          // Floating point accumulator #1: Mantissa
W4157:
      lda  #$00                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$28                         
      jsr  W4056                        
      stx  $63                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      rts                               

W416A:
      lda  $D41B                        // Random numbers generator oscillator 3
      eor  W7171                        
      ror  W7172                        
      ror                               
      bcc  W417D                        
      asl  W7172                        
      sec                               
      ror  W7172                        
W417D:
      eor  W7172                        
      eor  $D41B                        // Random numbers generator oscillator 3
      sta  W7171                        
      rts                               

W4187:
      pha                               
      jsr  W4155                        
      lda  W71B6+1                      
W418E:
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      pla                               
      ldy  #$00                         
      sta  ($61),y                      // Floating point accumulator #1: Exponent
      rts                               

W419D:
      pha                               
      jsr  W4155                        
      lda  #$D8                         
      jmp  W418E                        

W41A6:
      iny                               
      sta  ($61),y                      // Floating point accumulator #1: Exponent
      dex                               
      bne  W41A6                        
      rts                               

W41AD:
      ldy  #$00                         
      pha                               
      lda  $61                          // Floating point accumulator #1: Exponent
      clc                               
      adc  #$28                         
      sta  $61                          // Floating point accumulator #1: Exponent
      bcc  W41BB                        
      inc  $62                          // Floating point accumulator #1: Mantissa
W41BB:
      pla                               
      sta  ($61),y                      // Floating point accumulator #1: Exponent
      dex                               
      bne  W41AD                        
      rts                               

W41C2:
      sta  $6A                          // Floating point accumulator #2: Mantissa
      jsr  W4155                        
      lda  $61                          // Floating point accumulator #1: Exponent
      sta  $FB                          // Free 0 page for user program
      sta  $FD                          
      lda  $62                          // Floating point accumulator #1: Mantissa
      clc                               
      adc  W71B6+1                      
      sta  $FC                          
      lda  $62                          // Floating point accumulator #1: Mantissa
      clc                               
      adc  #$D8                         
      sta  $FE                          // Free 0 page for user program
      ldy  W71B6+2                      
      ldx  #$00                         
      stx  W71BA                        
W41E4:
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      cmp  #$06                         
      bpl  W41EB                        
      rts                               

W41EB:
      and  W71BB                        
      ora  W71BB+1                      
      sty  W71B9                        
      ldy  W71BA                        
      sta  ($FB),y                      // Free 0 page for user program
      lda  $6A                          // Floating point accumulator #2: Mantissa
      sta  ($FD),y                      
      ldy  W71B9                        
      iny                               
      inc  W71BA                        
      jmp  W41E4                        

W4207:
      lda  #$04                         
      sta  W71B6+1                      
      ldx  #$03                         
      lda  #$06                         
W4210:
      sta  W71CF,x                      
      dex                               
      bpl  W4210                        
      ldx  #$08                         
      ldy  #$00                         
W421A:
      lda  #$66                         
      sta  W71D3,y                      
      iny                               
W4220:
      sta  W71D3,y                      
      iny                               
      sta  W71D3,y                      
      lda  #$74                         
      iny                               
      sta  W71D3,y                      
      lda  #$77                         
      iny                               
      sta  W71D3,y                      
      lda  #$74                         
      iny                               
      sta  W71D3,y                      
      iny                               
      sta  W71D3,y                      
      lda  #$00                         
      iny                               
      sta  W71D3,y                      
      iny                               
      dex                               
      bne  W421A                        
      rts                               

W4248:
      lda  #$00                         
      ldx  #$08                         
W424C:
      sta  W718E,x                      
      dex                               
      bpl  W424C                        
      rts                               

W4253:
      lda  #$71                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$8E                         
      sta  $61                          // Floating point accumulator #1: Exponent
      jsr  W427F                        
      lda  #$71                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$85                         
      sta  $61                          // Floating point accumulator #1: Exponent
      jsr  W427F                        
      ldy  #$0F                         
      ldx  #$07                         
W426D:
      lda  W717C+1,x                    
      sta  W71A7,y                      
      dey                               
      lda  W7175,x                      
      sta  W71A7,y                      
      dey                               
      dex                               
      bpl  W426D                        
      rts                               

W427F:
      ldy  #$07                         
W4281:
      clc                               
      lda  ($61),y                      // Floating point accumulator #1: Exponent
      beq  W4287                        
      sec                               
W4287:
      rol  $63                          // Floating point accumulator #1: Mantissa
      dey                               
      bpl  W4281                        
      ldy  #$08                         
      lda  $63                          // Floating point accumulator #1: Mantissa
      sta  ($61),y                      // Floating point accumulator #1: Exponent
      rts                               

W4293:
      ldx  #$0F                         
W4295:
      lda  W71A7,x                      
      sta  $D000,x                      // Position X sprite 0
      dex                               
      bpl  W4295                        
      ldx  #$07                         
W42A0:
      lda  W719E+1,x                    
      sta  $D027,x                      // Color sprite 0
      lda  W7195+2,x                    
      sta  $07F8,x                      // Pointer to data sprites
      dex                               
      bpl  W42A0                        
      lda  W718C+1                      
      sta  $D010                        // Position X MSB sprites 0..7
      lda  W7195+1                      
      sta  $D015                        // Sprites Abilitator
      rts                               

W42BC:
      lda  #$FF                         
      eor  $65                          // Floating point accumulator #1: Mantissa
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$FF                         
      eor  $66                          // Floating point accumulator #1: Sign
      sta  $66                          // Floating point accumulator #1: Sign
      inc  $65                          // Floating point accumulator #1: Mantissa
      bne  W42CE                        
      inc  $66                          // Floating point accumulator #1: Sign
W42CE:
      ldy  #$00                         
W42D0:
      lda  ($61),y                      // Floating point accumulator #1: Exponent
      sta  ($63),y                      // Floating point accumulator #1: Mantissa
      inc  $61                          // Floating point accumulator #1: Exponent
      bne  W42DA                        
      inc  $62                          // Floating point accumulator #1: Mantissa
W42DA:
      inc  $63                          // Floating point accumulator #1: Mantissa
      bne  W42E0                        
      inc  $64                          // Floating point accumulator #1: Mantissa
W42E0:
      inc  $65                          // Floating point accumulator #1: Mantissa
      bne  W42D0                        
      inc  $66                          // Floating point accumulator #1: Sign
      bne  W42D0                        
      rts                               

W42E9:
      ldy  #$08                         
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      sta  $6A                          // Floating point accumulator #2: Mantissa
      asl                               
      sta  $6B                          // Floating point accumulator #2: Mantissa
      asl                               
      clc                               
      adc  $6B                          // Floating point accumulator #2: Mantissa
      adc  $6A                          // Floating point accumulator #2: Mantissa
      sta  $6B                          // Floating point accumulator #2: Mantissa
      tax                               
      lda  #$00                         
      sta  $D404,x                      // Voice 1: Control registers
      ldx  $6A                          // Floating point accumulator #2: Mantissa
      ldy  #$04                         
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      sta  W7218,x                      
      ldx  $6B                          // Floating point accumulator #2: Mantissa
      ldy  #$00                         
W430D:
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      sta  $D400,x                      // Voice 1: Frequency control (lo byte)
      inx                               
      iny                               
      cpy  #$07                         
      bne  W430D                        
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      ldx  $6A                          // Floating point accumulator #2: Mantissa
      sta  W7216,x                      
      rts                               

W4320:
      lda  W7216                        
      beq  W4332                        
      dec  W7216                        
      bne  W4332                        
      lda  W7218                        
      and  #$FE                         
      sta  $D404                        // Voice 1: Control registers
W4332:
      lda  W7217                        
      beq  W4344                        
      dec  W7217                        
      bne  W4344                        
      lda  W7219                        
      and  #$FE                         
      sta  $D40B                        // Voice 2: Control registers
W4344:
      rts                               

W4345:
      cmp  #$66                         
      beq  W4351                        
W4349:
      sec                               
      sbc  #$6A                         
      cmp  #$0A                         
      beq  W4351                        
      rts                               

W4351:
      lda  #$00                         
W4353:
      rts                               

W4354:
      ldy  #$06                         
      lda  #$00                         
      sta  W721A                        
W435B:
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      jsr  W4345                        
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  $07C2,y                      // Video matrix (25*40)
      jsr  W4345                        
      clc                               
      adc  $6A                          // Floating point accumulator #2: Mantissa
      adc  W721A                        
      pha                               
      lda  #$00                         
      sta  W721A                        
      pla                               
      cmp  #$0A                         
      bmi  W437F                        
      inc  W721A                        
      sec                               
      sbc  #$0A                         
W437F:
      clc                               
      adc  #$6A                         
      cmp  #$6A                         
      bne  W4388                        
      lda  #$74                         
W4388:
      sta  $07C2,y                      // Video matrix (25*40)
W438B:
      dey                               
      bpl  W438F                        
      rts                               

W438F:
      cpy  #$04                         
      beq  W438B                        
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      cmp  #$66                         
      beq  W439C                        
      jmp  W435B                        

W439C:
      lda  W721A                        
      beq  W43A4                        
      jmp  W435B                        

W43A4:
      rts                               

W43A5:
      ldx  #$06                         
W43A7:
      lda  W43B1,x                      
      sta  $07E0,x                      // Video matrix (25*40)
      dex                               
      bpl  W43A7                        
      rts                               

W43B1:
      ror  $66                          // Floating point accumulator #1: Sign
      ror  $74                          // CHRGET (Introduce a char) subroutine
      rra  $74,x                        // CHRGET (Introduce a char) subroutine
      noop $00,x                        // Undocument command
      ror  $66                          // Floating point accumulator #1: Sign
      ror  $6F                          // Sign comparison result of #1 with #2
      rra  $74,x                        // CHRGET (Introduce a char) subroutine
      noop $00,x                        // Undocument command
      ror  $66                          // Floating point accumulator #1: Sign
      rra  ($6F),y                      // Sign comparison result of #1 with #2
      rra  $74,x                        // CHRGET (Introduce a char) subroutine
      noop $00,x                        // Undocument command
      ror  $66                          // Floating point accumulator #1: Sign
      rra  $7774                        
      noop $74,x                        // CHRGET (Introduce a char) subroutine
      brk                               
W43D1:
      jsr  W43A5                        
      ldx  #$0A                         
      jsr  W4080                        
      clc                               
      adc  #$6A                         
      sta  $07E3                        // Video matrix (25*40)
      lda  #$6B                         
      sta  $07E2                        // Video matrix (25*40)
      rts                               

W43E5:
      ldy  #$06                         
      lda  #$E0                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$07                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W440B                        
      rts                               

W43F3:
      lda  #$64                         
      sta  W7169                        
W43F8:
      ldy  #$05                         
      lda  #$C2                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$07                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W440B                        
      dec  W7169                        
      bne  W43F8                        
      rts                               

W440B:
      sty  $6A                          // Floating point accumulator #2: Mantissa
W440D:
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      cmp  #$66                         
      bne  W4415                        
      sec                               
      rts                               

W4415:
      cmp  #$74                         
      bne  W4421                        
W4419:
      dey                               
      cpy  #$04                         
      beq  W4419                        
W441E:
      jmp  W440D                        

W4421:
      ldy  $6A                          // Floating point accumulator #2: Mantissa
W4423:
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      cmp  #$74                         
      bne  W4435                        
      lda  #$73                         
      sta  ($68),y                      // Floating point accumulator #1: Overflow numeral
W442D:
      dey                               
      cpy  #$04                         
      beq  W442D                        
      jmp  W4423                        

W4435:
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
      clc                               
      adc  #$FF                         
      sta  ($68),y                      // Floating point accumulator #1: Overflow numeral
      cmp  #$6A                         
      beq  W4442                        
W4440:
      clc                               
W4441:
      rts                               

W4442:
      lda  #$74                         
W4444:
      sta  ($68),y                      // Floating point accumulator #1: Overflow numeral
      cpy  #$03                         
      bpl  W4440                        
      cpy  #$00                         
W444C:
      beq  W4456                        
      dey                               
W444F:
      lda  ($68),y                      // Floating point accumulator #1: Overflow numeral
W4451:
      cmp  #$66                         
      bne  W4440                        
      iny                               
W4456:
      lda  #$66                         
      sta  ($68),y                      // Floating point accumulator #1: Overflow numeral
      jmp  W4440                        

W445D:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$10                         
      beq  W445D                        
      ldx  #$64                         
      jsr  W4101                        
      rts                               

W446A:
      rla  ($25,x)                      // Utility programs pointers area
      ror  $C1,x                        // I/O starting address
      adc  $E7,x                        // Table of screen line/Transient editor
      rra  $132E,y                      
      ror                               
      ldy  $A6D4                        // BASIC ROM
      lda  $7AE9                        
      noop $E8,x                        // Table of screen line/Transient editor
      inc  $AC76                        // BASIC ROM
      rla  $27,x                        // Real product
      dcp  $E781,x                      // Undocument command
      noop $91C0,x                      
      isb  ($96,x)                      // Number (EOT) of cassette sincronism
      lsr                               
      adc  $59,x                        // Scratch for numeric operation
      cpx  #$7A                         
      ora  ($E9),y                      // Table of screen line/Transient editor
      lsr  $76F9,x                      
      and  #$93                         
      jmp  (W6CEE)                      

      tay                               
      dcp  ($E0,x)                      // Table of screen line/Transient editor
      lda  $81                          // CHRGET (Introduce a char) subroutine
      isb  ($3D,x)                      // Pointer: BASIC instruction for CONT
      dcp  W73A3,y                      
      isb  $16,x                        // Pointer: transient strings stack
      sre  $D89B,x                      // Color RAM
      noop W69C4,x                      
      jmp  $17B9                        

      slo  ($F0,x)                      // Table of screen line/Transient editor
W44AF:
      eor  $1CAD                        
      jam                               // Illegal instruction
      bne  W44B8                        
      jmp  W416A                        

W44B8:
      inc  W7171                        
      lda  W7171                        
      and  #$3F                         
      sta  W7171                        
      tay                               
      inc  W7172                        
      lda  W446A,y                      
      clc                               
      adc  W7172                        
      rts                               

W44CF:
      sta  $CB01                        
      jsr  $CB00                        
W44D5:
      lda  $CB81                        
      ora  $CB88                        
      bne  W44D5                        
      jsr  W4092                        
      rts                               

W44E1:
      lda  #$00                         
      sta  $CBFF                        
      sta  $CB81                        
      sta  $CB88                        
      sta  $CB8F                        
W44EF:
      lda  $CBFF                        
      beq  W44EF                        
      jsr  W4092                        
      rts                               

W44F8:
      ldy  #$1E                         
      jsr  W424C                        
      eor  $51                          // Scratch area
W44FF:
      jsr  W4157                        
      jmp  $344B                        

      jsr  $203B                        
W4508:
      brk                               
      brk                               
W450A:
      brk                               
W450B:
      brk                               
      brk                               
      asl  $06                          // Jump Vector: integer-real conversion
      asl  $FA                          // RS-232 output buffer pointer
      noop                              // Undocument command
      noop                              // Undocument command
      noop $00FC,x                      // Undocument command
      noop $04                          // Jump Vector: real-integer conversion
      brk                               
      noop W4141+2,x                    
      jam                               // Illegal instruction
      jam                               // Illegal instruction
      eor  #$45                         
W4520:
      jsr  $0058                        // Scratch for numeric operation
W4523:
      lda  #$C0                         
      sta  W719E                        
      lda  #$07                         
      sta  $D026                        // Multicolor animation 1 register
      lda  #$02                         
      sta  $D025                        // Multicolor animation 0 register
      lda  #$01                         
      sta  W7195                        
      lda  #$AA                         
      sta  W717C                        
      lda  #$00                         
      sta  W718C                        
W4541:
      lda  #$06                         
W4543:
      sta  W71A4+2                      
W4546:
      lda  #$E4                         
W4548:
      sta  W7184                        
W454B:
      lda  #$14                         
W454D:
      sta  W450B                        
W4550:
      lda  #$01                         
W4552:
      sta  W450A                        
W4555:
      ldx  #$06                         
      stx  $68                          // Floating point accumulator #1: Overflow numeral
W4559:
      lda  #$8C                         
      sta  W717C+1,x                    
      lda  #$00                         
      sta  W7185,x                      
      lda  #$AA                         
      sta  W7175,x                      
      lda  #$07                         
      sta  W719E+1,x                    
      lda  #$DA                         
      sta  W7195+2,x                    
      ldx  #$20                         
      jsr  W4080                        
      ldx  $68                          // Floating point accumulator #1: Overflow numeral
      sta  W44F8,x                      
      dex                               
      dec  $68                          // Floating point accumulator #1: Overflow numeral
      bpl  W4559                        
      lda  #$00                         
      sta  $D020                        // Border color
      sta  $D021                        // Background 0 color
      lda  #$80                         
      sta  $D01C                        // Set multicolor mode for sprite 0..7
      jsr  W4253                        
      jsr  W404B                        
      jsr  W4293                        
      jsr  W40CA                        
      lda  #$08                         
      jsr  $CB02                        
      lda  #$78                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$7D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      ldx  #$0A                         
      ldy  #$0C                         
      lda  #$03                         
      jsr  W41C2                        
      lda  W7212+1                      
      cmp  #$01                         
      beq  W45D1                        
      lda  W7214                        
      clc                               
      adc  #$31                         
      sta  W4520+1                      
      ldx  #$0F                         
      ldy  #$03                         
      lda  #$1A                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$45                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
W45D1:
      lda  W721C                        
      bne  W45D9                        
      jmp  W4662                        

W45D9:
      lda  W5E9D                        
      bne  W4603                        
      ldx  #$07                         
      ldy  #$03                         
      lda  #$24                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$46                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
      ldx  #$03                         
      ldy  #$18                         
      lda  #$3F                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$46                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$04                         
      jsr  W41C2                        
W4600:
      jmp  W4662                        

W4603:
      ldx  #$0E                         
      ldy  #$03                         
      lda  #$17                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$46                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
      jmp  W4662                        

      jam                               // Illegal instruction
      eor  $43                          // Vector: INPUT routine
      sre  W4451+1                      
      eor  #$4E                         
      sre  $2E                          // Pointer: BASIC starting variables
      rol  $002E                        // Pointer: BASIC starting variables
      noop $45                          // BASIC current variable name
      eor  $2C4F                        
      jsr  W5353+2                      
      eor  $20                          // Transient strings stack
      lsr                               
      sre  W5359                        
      noop $49,x                        // Pointer: variable for the FOR..NEXT
      sre  ($4B,x)                      // Scratch area BASIC pointer
      jsr  W4F53+1                      
      jsr  W5845                        
      eor  #$54                         
      brk                               
      noop $48,x                        // Pointer: BASIC current variable data
      eor  #$53                         
W4643:
      jsr  W5349                        
W4646:
      jsr  $2031                        
W4649:
      sre  $2046                        
      jam                               // Illegal instruction
      and  $20,x                        // Transient strings stack
W464F:
      noop $49                          // Pointer: variable for the FOR..NEXT
      lsr  $46                          // BASIC current variable name
      eor  $52                          // Scratch area
      eor  $4E                          // Scratch area
      noop $20,x                        // Transient strings stack
      sre  ($43),y                      // Vector: INPUT routine
      jam                               // Illegal instruction
      eor  $45                          // BASIC current variable name
      lsr  $2153                        
      brk                               
W4662:
      ldx  #$06                         
      stx  $68                          // Floating point accumulator #1: Overflow numeral
W4666:
      ldx  $68                          // Floating point accumulator #1: Overflow numeral
      lda  W44F8,x                      
      bne  W4670                        
      jmp  W4710+1                      

W4670:
      dec  W44F8,x                      
      bne  W46A0                        
      lda  #$01                         
      sta  W718E,x                      
W467A:
      lda  #$00                         
      sta  W7185,x                      
      lda  W717C+1                      
      and  #$07                         
      adc  #$A6                         
      ldx  $68                          // Floating point accumulator #1: Overflow numeral
      sta  W7175,x                      
      lda  W717C+1                      
      and  #$30                         
      lsr                               
      lsr                               
      lsr                               
      lsr                               
      adc  #$89                         
      ldx  $68                          // Floating point accumulator #1: Overflow numeral
      sta  W717C+1,x                    
      lda  #$20                         
      sta  W44FF+1,x                    
W46A0:
      dec  $68                          // Floating point accumulator #1: Overflow numeral
      bpl  W4666                        
      jsr  W4253                        
      jsr  W404B                        
      jsr  W4293                        
      lda  #$00                         
      sta  W7222                        
      jsr  W4FCB                        
      lda  W7222                        
      beq  W46BF                        
      lda  #$08                         
      jsr  $CB02                        
W46BF:
      inc  W4508                        
      lda  W4508                        
      and  #$03                         
      sta  W4508                        
      tax                               
      lda  W470D,x                      
      ldx  #$07                         
      jsr  W4113                        
      lda  W4508                        
      and  #$01                         
      bne  W46FC                        
      lda  W450A                        
      ldx  #$07                         
      jsr  W411B                        
      dec  W450B                        
      bne  W46FC                        
      lda  #$28                         
      sta  W450B                        
      lda  W719E                        
      eor  #$1C                         
      sta  W719E                        
      lda  W450A                        
      eor  #$FE                         
      sta  W450A                        
W46FC:
      lda  W7184                        
      cmp  #$94                         
      beq  W4706                        
      jmp  W4662                        

W4706:
      jsr  W4728                        
      jsr  W44E1                        
      rts                               

W470D:
      inc  $FF01,x                      
W4710:
      ora  ($BD,x)                      // RS-232 output parity/Transient cassette
      noop $2045                        
      slo  $BD41,y                      // BASIC ROM
      slo  ($45),y                      // BASIC current variable name
      jsr  W4113                        
      dec  W44FF+1,x                    
W4720:
      beq  W4725                        
      jmp  W46A0                        

W4725:
      jmp  W467A                        

W4728:
      ldx  #$07                         
      lda  #$00                         
W472C:
      sta  W718E,x                      
      dex                               
      bpl  W472C                        
      jsr  W4253                        
      jsr  W404B                        
      jsr  W4293                        
      rts                               

W473C:
      brk                               
W473D:
      brk                               
W473E:
      brk                               
W473F:
      brk                               
W4740:
      brk                               
W4741:
      pla                               
      sta  W473C                        
      pla                               
      sta  W473D                        
      tsx                               
      stx  W473E                        
      jsr  W477A                        
W4750:
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      lda  #$00                         
      sta  $D015                        // Sprites Abilitator
      sta  $D020                        // Border color
      sta  $D021                        // Background 0 color
      sta  $C6                          // Number of char in keyboard buffer
      jsr  W40CA                        
      lda  W721C                        
      bne  W476D                        
      jsr  W5295                        
W476D:
      ldx  W473E                        
      txs                               
      lda  W473D                        
      pha                               
      lda  W473C                        
      pha                               
      rts                               

W477A:
      lda  #$24                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  #$90                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  #$04                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$E8                         
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$03                         
      sta  $66                          // Floating point accumulator #1: Sign
      jsr  W42BC                        
      lda  #$0C                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  #$94                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  #$D8                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$E8                         
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$03                         
      sta  $66                          // Floating point accumulator #1: Sign
      jsr  W42BC                        
      jsr  W4861                        
      jsr  W4248                        
      lda  #$00                         
      sta  W48A5                        
      sta  $D020                        // Border color
      sta  $D021                        // Background 0 color
      jsr  W5289+1                      
      jsr  W49BC                        
      lda  #$02                         
      sta  W7163                        
      lda  #$5A                         
      sta  W473F                        
      lda  #$00                         
      sta  W7160                        
      lda  #$28                         
      sta  W715E+1                      
      lda  W715E                        
      sta  W715D                        
      jsr  W7308                        
W47E4:
      jsr  W4A03                        
      jsr  W4253                        
      jsr  W404B                        
      jsr  W4293                        
      jsr  W4827                        
      jsr  W404B                        
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$10                         
      bne  W47FE                        
      rts                               

W47FE:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$01                         
      bne  W480B                        
      jsr  W4C1F                        
      jmp  W477A                        

W480B:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$02                         
      bne  W4818                        
      jsr  W556A                        
      jmp  W477A                        

W4818:
      lda  W7163                        
      cmp  #$06                         
      bne  W47E4                        
W481F:
      lda  #$01                         
      sta  W721C                        
      jmp  W4750                        

W4827:
      inc  W48A6                        
      lda  W48A6                        
      and  #$03                         
      sta  W48A6                        
      beq  W4835                        
      rts                               

W4835:
      ldx  W48A5                        
      lda  W48A7,x                      
      asl                               
      asl                               
      asl                               
      tax                               
      ldy  #$00                         
W4841:
      lda  $2C20,x                      
      sta  $2C20,y                      
      inx                               
      iny                               
W4849:
      cpy  #$08                         
      bne  W4841                        
      inc  W48A5                        
      lda  W48A5                        
W4853:
      cmp  #$06                         
      bne  W485C                        
W4857:
      lda  #$00                         
      sta  W48A5                        
W485C:
      cmp  #$04                         
      beq  W4861                        
      rts                               

W4861:
      inc  W48A4                        
      lda  W48A4                        
      and  #$07                         
      sta  W48A4                        
      tax                               
      lda  W489C,x                      
      ldx  #$01                         
W4872:
      sta  $D828,x                      // Color RAM
      sta  $D850,x                      // Color RAM
      sta  $D878,x                      // Color RAM
      sta  $D8A0,x                      // Color RAM
      sta  $D8C8,x                      // Color RAM
      sta  $D8F0,x                      // Color RAM
      sta  $D918,x                      // Color RAM
      sta  $D940,x                      // Color RAM
      sta  $D968,x                      // Color RAM
      sta  $D990,x                      // Color RAM
      sta  $D9B8,x                      // Color RAM
      inx                               
      cpx  #$26                         
      bne  W4872                        
      jsr  W49F8                        
      rts                               

W489C:
      jam                               // Illegal instruction
      php                               
      slo  $05                          // Jump Vector: integer-real conversion
      asl  $0E                          // Data type: case 0x80=Intero, case 0x00=Reale
      slo  ($04,x)                      // Jump Vector: real-integer conversion
W48A4:
      brk                               
W48A5:
      brk                               
W48A6:
      brk                               
W48A7:
      ora  ($02,x)                      
      slo  ($04,x)                      // Jump Vector: real-integer conversion
      slo  ($02,x)                      // Undocument command
W48AD:
      lda  #$01                         
      sta  W7212+1                      
      sta  W721C                        
      sta  W7214                        
      sta  W7171                        
      sta  W7172                        
      dec  W7214                        
      lda  #$00                         
      sta  $3F                          // DATA current line number
      lda  #$09                         
      sta  $40                          // DATA current line number
      lda  #$00                         
      sta  W5569                        
      lda  #$20                         
      sta  W595A+2                      
      lda  #$2A                         
      sta  W5975                        
      lda  W5E9D                        
      bne  W48E4                        
      lda  #$02                         
      sta  $3F                          // DATA current line number
      jmp  W5F02                        

W48E4:
      ldy  #$00                         
      lda  #$00                         
      sta  ($3F),y                      // DATA current line number
      iny                               
      lda  #$FF                         
      sta  ($3F),y                      // DATA current line number
      jmp  W5F02                        

W48F2:
      ldx  W721C                        
      bne  W48F8                        
      rts                               

W48F8:
      ldx  W5E9D                        
      bne  W4924                        
      ldy  #$00                         
      lda  ($3F),y                      // DATA current line number
      pha                               
      iny                               
      lda  W4740                        
      sec                               
      sbc  #$01                         
      sta  W4740                        
      bne  W4922                        
      ldy  #$03                         
      lda  ($3F),y                      // DATA current line number
      sta  W4740                        
W4915:
      lda  $3F                          // DATA current line number
      clc                               
      adc  #$02                         
      sta  $3F                          // DATA current line number
      lda  $40                          // DATA current line number
      adc  #$00                         
W4920:
      sta  $40                          // DATA current line number
W4922:
      pla                               
      rts                               

W4924:
      ldx  $40                          // DATA current line number
      cpx  #$16                         
      bcc  W492C                        
      lda  #$00                         
W492C:
      ldy  #$00                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  ($3F),y                      // DATA current line number
      cmp  $61                          // Floating point accumulator #1: Exponent
      bne  W4944                        
      iny                               
      lda  ($3F),y                      // DATA current line number
      cmp  #$C8                         
      bcs  W4944                        
      adc  #$01                         
      sta  ($3F),y                      // DATA current line number
W4941:
      lda  $61                          // Floating point accumulator #1: Exponent
      rts                               

W4944:
      ldy  #$02                         
      lda  $61                          // Floating point accumulator #1: Exponent
W4948:
      sta  ($3F),y                      // DATA current line number
      iny                               
W494B:
      lda  #$01                         
W494D:
      sta  ($3F),y                      // DATA current line number
W494F:
      lda  $61                          // Floating point accumulator #1: Exponent
      pha                               
W4952:
      jmp  W4915                        

W4955:
      lda  #$00                         
      sta  $D404                        // Voice 1: Control registers
      sta  $D40B                        // Voice 2: Control registers
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      ldx  #$08                         
      lda  #$08                         
      ldy  #$FF                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      lda  #$08                         
      ldx  #$93                         
      ldy  #$5E                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$02                         
      sta  $FB                          // Free 0 page for user program
      lda  #$09                         
      sta  $FC                          
      lda  #$03                         
      clc                               
      adc  $3F                          // DATA current line number
      tax                               
      lda  $40                          // DATA current line number
      adc  #$00                         
      tay                               
      lda  #$FB                         
      jsr  $FFD8                        // Routine: Save the Ram to a device
      lda  #$00                         
      sta  W5E9D                        
      jmp  W5EC4                        

W4994:
      plp                               
      jam                               // Illegal instruction
      brk                               
      stx  $9C                          // Flag: Byte received from tape
      ldx  #$BA                         
W499B:
      noop $00,x                        // Undocument command
      ora  ($00,x)                      
      brk                               
      brk                               
      brk                               
      brk                               
      brk                               
W49A4:
      asl  $06                          // Jump Vector: integer-real conversion
      asl  $07                          // Search char
      slo  $07                          // Search char
      slo  $07                          // Search char
W49AC:
      sty  $84                          // CHRGET (Introduce a char) subroutine
      brk                               
      noop #$E2                         // Undocument command
      noop #$E2                         // Undocument command
W49B3:
      noop #$C1                         // Undocument command
      dcp  $00                          // Undocument command
      dcp  $DFDE,y                      // Undocument command
      cpx  #$E1                         
W49BC:
      ldx  #$07                         
W49BE:
      lda  #$01                         
      sta  W718E,x                      
      lda  W4994,x                      
      sta  W7175,x                      
      lda  W499B+1,x                    
      sta  W7185,x                      
      lda  W49AC,x                      
      sta  W717C+1,x                    
      lda  W49B3+1,x                    
      sta  W7195+2,x                    
      lda  W49A4,x                      
      sta  W719E+1,x                    
      dex                               
      bpl  W49BE                        
      lda  #$07                         
      sta  $D01C                        // Set multicolor mode for sprite 0..7
      sta  $D026                        // Multicolor animation 1 register
      lda  #$02                         
      sta  $D025                        // Multicolor animation 0 register
      jsr  W4253                        
      jsr  W4293                        
      rts                               

W49F8:
      ldx  #$07                         
W49FA:
      sta  W719E+1,x                    
      dex                               
      cpx  #$02                         
W4A00:
      bne  W49FA                        
      rts                               

W4A03:
      lda  W7163                        
      cmp  #$02                         
      beq  W4A17                        
      cmp  #$03                         
      beq  W4A24                        
      cmp  #$04                         
      beq  W4A45                        
      cmp  #$05                         
      beq  W4A48                        
      rts                               

W4A17:
      jsr  W66B7                        
      dec  W473F                        
      beq  W4A20                        
      rts                               

W4A20:
      inc  W7163                        
      rts                               

W4A24:
      dec  W715D                        
      beq  W4A2A                        
      rts                               

W4A2A:
      lda  W715E                        
      sta  W715D                        
      jsr  W6D0D                        
      lda  W7176                        
      cmp  #$28                         
      beq  W4A3B                        
      rts                               

W4A3B:
      lda  W7185+1                      
      beq  W4A41                        
      rts                               

W4A41:
      inc  W7163                        
      rts                               

W4A45:
      jmp  W67A6                        

W4A48:
      ldx  #$00                         
      lda  #$FE                         
      jsr  W4113                        
      lda  #$01                         
      sta  W716A                        
      lda  #$C0                         
      sta  W7195+2                      
      jsr  W6D6A                        
      lda  W717C+1                      
      cmp  #$14                         
      bcc  W4A64                        
      rts                               

W4A64:
      inc  W7163                        
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      rts                               

      pha                               
      eor  #$53                         
      sre  ($4F,x)                      // Scratch area
      jam                               // Illegal instruction
      eor  $53                          // Scratch area
      rla  W4154                        
      cli                               
      eor  #$40                         
      noop                              // Undocument command
      pha                               
      eor  #$53                         
      sre  ($4F,x)                      // Scratch area
      jam                               // Illegal instruction
      eor  $53                          // Scratch area
      rla  W4154                        
      cli                               
W4A88:
      eor  #$45                         
W4A8A:
      jsr  W4552                        
      sre  ($4F,x)                      // Scratch area
      jam                               // Illegal instruction
      noop $20                          // Transient strings stack
      sre  $2046                        
      eor  W4E3F+2                      
      brk                               
      ldx  $4A,y                        // Pointer: variable for the FOR..NEXT
      jsr  $2021                        
      jmp  W4144                        

      jsr  $3023                        
      jsr  $203B                        
      eor  $56                          // Vector of jump fusion
      eor  $52                          // Scratch area
      jsr  W503F+2                      
      bvc  W4AF4+1                      
      eor  ($52,x)                      // Scratch area
      eor  #$4E                         
      sre  $00                          // Undocument command
      dec  $4A                          // Pointer: variable for the FOR..NEXT
      rol                               
      and  ($20,x)                      // Transient strings stack
      sre  ($54),y                      // Vector of jump fusion
      eor  ($20,x)                      // Transient strings stack
      eor  $53,x                        // Scratch area
      eor  $44                          // Vector: INPUT routine
      bit  $0058                        // Scratch for numeric operation
      dec  $4A,x                        // Pointer: variable for the FOR..NEXT
      noop $21,x                        // Transient strings stack
      jsr  W5452+1                      
      eor  ($20,x)                      // Transient strings stack
      sre  W4C4B                        
      eor  ($4E,x)                      // Scratch area
      noop $00                          // Undocument command
      inc  $4A                          // Pointer: variable for the FOR..NEXT
      rol  $2021,x                      
      noop $45                          // BASIC current variable name
      sre  ($20,x)                      // Transient strings stack
      lsr  W4D55                        
      eor  $53,x                        // Scratch area
      noop $00                          // Undocument command
      isb  W4849+1                      
      and  ($20,x)                      // Transient strings stack
      jam                               // Illegal instruction
      noop $53,x                        // Scratch area
      brk                               
      slo  ($4B),y                      // Scratch area BASIC pointer
      jam                               // Illegal instruction
      and  ($57,x)                      // Scratch for numeric operation
W4AF4:
      eor  ($4C,x)                      // Scratch area BASIC pointer
      asr  #$31                         // Unusual operation
      eor  ($20,x)                      // Transient strings stack
      eor  #$4E                         
      sre  ($20,x)                      // Transient strings stack
      sre  $41,x                        // Pointer: DATA current element address
      jmp  $204B                        

      rla  W4E20,y                      
      eor  $58                          // Scratch for numeric operation
      noop $20,x                        // Transient strings stack
      sre  ($45),y                      // BASIC current variable name
      eor  ($55),y                      // Vector of jump fusion
      eor  $4E                          // Scratch area
      sre  ($45,x)                      // BASIC current variable name
      brk                               
      noop $4B,x                        // Scratch area BASIC pointer
      noop $2021,x                      
      sre  $50                          // Scratch area
      jam                               // Illegal instruction
      eor  #$4E                         
      noop $20,x                        // Transient strings stack
      and  ($34),y                      // Pointer: BASIC starting strings
      bit  $3432                        
      bit  W4548                        
      eor  W4F58+1,y                    
      eor  $2C,x                        // Pointer: BASIC starting programs
      and  ($20),y                      // Transient strings stack
      rla  W531E+2,y                    
      jsr  $0045                        // BASIC current variable name
      lsr  $4B,x                        // Scratch area BASIC pointer
      ror  $21                          // Transient strings stack
      jsr  W4154                        
      jmp  $204B                        

      lsr  $4F,x                        // Scratch area
W4B40:
      sre  ($48,x)                      // Pointer: BASIC current variable data
      noop $20,x                        // Transient strings stack
      rla  W541F+1,y                    
      eor  ($4C,x)                      // Scratch area BASIC pointer
      asr  #$20                         // Unusual operation
      jsr  W481F+1                      
W4B4E:
      eor  $59                          // Scratch for numeric operation
W4B50:
      jsr  W4154                        
      cli                               
      eor  #$00                         
      noop                              // Undocument command
      asr  #$70                         // Unusual operation
      and  ($20,x)                      // Transient strings stack
      lsr                               
      sre  ($52),y                      // Scratch area
      jsr  W4E52                        
      noop $54                          // Vector of jump fusion
      eor  #$50                         
      jsr  $203B                        
      bvc  W4BBF                        
      noop $20,x                        // Transient strings stack
      eor  $50,x                        // Scratch area
      jsr  $2041                        
      lsr  W4349                        
      eor  $20                          // Transient strings stack
      noop $49,x                        // Pointer: variable for the FOR..NEXT
      bvc  W4B7A                        
W4B7A:
      sax  ($4B,x)                      // Scratch area BASIC pointer
      noop                              // Undocument command
W4B7D:
      and  ($20,x)                      // Transient strings stack
W4B7F:
      jam                               // Illegal instruction
      noop $53,x                        // Scratch area
      brk                               
      noop #$4B                         // Undocument command
      sty  $21                          // Transient strings stack
      rla  W4F41+2,y                    
      lsr  W5247                        
      eor  ($54,x)                      // Vector of jump fusion
      eor  $4C,x                        // Scratch area BASIC pointer
      eor  ($54,x)                      // Vector of jump fusion
      eor  #$4F                         
      lsr  $2053                        
      sre  ($41,x)                      // Pointer: DATA current element address
      jam                               // Illegal instruction
      jam                               // Illegal instruction
      eor  #$45                         
W4B9E:
      jsr  $2C58                        
      brk                               
      tya                               
      eor  W554F,y                      
      jam                               // Illegal instruction
      jsr  W4353                        
      sre  W4552                        
      jsr  W4152                        
      lsr  W5349+2                      
      jsr  W4F58+1                      
      eor  $20,x                        // Transient strings stack
      eor  ($53,x)                      // Scratch area
      jsr  W4E4F                        
      eor  $20                          // Transient strings stack
W4BBF:
      sre  $0046                        // BASIC current variable name
      noop $48,x                        // Pointer: BASIC current variable data
      eor  $20                          // Transient strings stack
      noop $4F,x                        // Scratch area
      bvc  W4BEA                        
      noop $45,x                        // BASIC current variable name
      lsr  W4320                        
      eor  ($42,x)                      // Pointer: DATA current element address
      jam                               // Illegal instruction
      eor  #$45                         
      sre  ($20),y                      // Transient strings stack
      sre  $2046                        
      eor  ($4C,x)                      // Scratch area BASIC pointer
      jmp  W541F+1                      

      eor  #$4D                         
      eor  $00                          
      eor  $4E                          // Scratch area
      noop $45,x                        // BASIC current variable name
      jam                               // Illegal instruction
      jsr  W4F58+1                      
W4BEA:
      eor  $52,x                        // Scratch area
      jsr  W414D+1                      
      eor  $2045                        
      jam                               // Illegal instruction
      eor  $4C                          // Scratch area BASIC pointer
      sre  $0057                        // Scratch for numeric operation
W4BF8:
      lda  #$00                         
      sta  $DC03                        // Data direction register port B #1
      lda  #$FF                         
      sta  $DC02                        // Data direction register port A #1
      rts                               

W4C03:
      lda  #$08                         
      ldx  #$08                         
      ldy  #$00                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      lda  #$0D                         
      ldx  #$6D                         
      ldy  #$4A                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$89                         
      ldy  #$4A                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      rts                               

W4C1F:
      jsr  W40CA                        
      lda  #$00                         
      sta  $D015                        // Sprites Abilitator
      lda  #$07                         
      jsr  $CB02                        
      lda  #$03                         
      sta  $D020                        // Border color
      lda  #$0E                         
      sta  $D021                        // Background 0 color
      ldx  #$09                         
      ldy  #$01                         
      lda  #$2E                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4D                         
W4C40:
      sta  $69                          // Floating point accumulator #2: Exponent
W4C42:
      lda  #$06                         
      jsr  W41C2                        
      ldx  #$20                         
      ldy  #$03                         
W4C4B:
      lda  #$43                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
W4C4F:
      lda  #$4D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$0F                         
      jsr  W41C2                        
      ldy  #$04                         
      sty  W4D2B                        
W4C5D:
      lda  W71B6+2                      
      clc                               
      adc  #$06                         
      tay                               
      lda  W4A88+1,y                    
      cmp  #$30                         
      bcs  W4C6E                        
      jmp  W4CE7                        

W4C6E:
      lda  W71B6+2                      
      clc                               
      adc  #$17                         
      tay                               
      lda  W4A88+1,y                    
      clc                               
      adc  #$30                         
      ldx  #$22                         
      ldy  W4D2B                        
      jsr  W4187                        
      ldx  #$22                         
      ldy  W4D2B                        
      lda  #$0F                         
      jsr  W419D                        
      ldx  #$04                         
      ldy  W4D2B                        
      lda  #$24                         
      jsr  W4187                        
      ldx  #$04                         
      ldy  W4D2B                        
      lda  #$01                         
      jsr  W419D                        
      ldx  #$05                         
      ldy  W4D2B                        
      lda  #$89                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4A                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      lda  W71B6+2                      
      clc                               
      adc  #$08                         
      sta  W71B6+2                      
      ldx  #$0F                         
      ldy  W4D2B                        
      lda  #$89                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4A                         
W4CC7:
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      lda  W71B6+2                      
      clc                               
      adc  #$10                         
      sta  W71B6+2                      
      inc  W4D2B                        
      inc  W4D2B                        
      lda  W4D2B                        
      cmp  #$18                         
      beq  W4CE7                        
      jmp  W4C5D                        

W4CE7:
      lda  #$00                         
      sta  W71B6+2                      
      ldx  #$03                         
      ldy  #$18                         
      lda  #$08                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
W4CFD:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$10                         
      bne  W4CFD                        
      jsr  W44E1                        
      rts                               

      bvc  W4D5B+1                      
      eor  $53                          // Scratch area
      sre  ($20),y                      // Transient strings stack
      lsr  $49                          // Pointer: variable for the FOR..NEXT
      jam                               // Illegal instruction
      eor  $20                          // Transient strings stack
      noop $4F,x                        // Scratch area
      jsr  W4552                        
      noop $55,x                        // Vector of jump fusion
      jam                               // Illegal instruction
      lsr  W541F+1                      
W4D1E:
      sre  W541F+1                      
      eor  #$54                         
      jmp  $2045                        

      bvc  W4D68+1                      
      sre  $45                          // BASIC current variable name
      brk                               
W4D2B:
      noop $22,x                        // Utility programs pointers area
W4D2D:
      jsr  W4853+1                      
      eor  $20                          // Transient strings stack
      eor  #$4D                         
      eor  W524D+2                      
      noop $41,x                        // Pointer: DATA current element address
      jmp  W4320                        

      eor  ($42,x)                      // Pointer: DATA current element address
      jam                               // Illegal instruction
      eor  #$45                         
      sre  ($00),y                      // Undocument command
      sre  ($48),y                      // Pointer: BASIC current variable data
      eor  #$46                         
      noop $00,x                        // Undocument command
W4D49:
      rla  W4720,y                      
W4D4C:
      eor  $54                          // Vector of jump fusion
W4D4E:
      jsr  $2041                        
W4D51:
      brk                               
W4D52:
      lda  W7214                        
W4D55:
      asl                               
      asl                               
      asl                               
      tax                               
      ldy  #$00                         
W4D5B:
      lda  W71D3,x                      
      cmp  #$66                         
      beq  W4D6B                        
      jsr  W4345                        
      clc                               
      adc  #$30                         
W4D68:
      jmp  W4D6D                        

W4D6B:
      lda  #$20                         
W4D6D:
      sta  W4D49,y                      
      inx                               
      iny                               
      cpy  #$07                         
      bne  W4D5B                        
      lda  #$2E                         
      sta  W4D4C+1                      
      lda  #$00                         
      sta  W4D4E+2                      
      jsr  W4D92                        
      bcc  W4D86                        
      rts                               

W4D86:
      lda  W4D2B                        
      sta  W4D51                        
      jsr  W4E35                        
      jmp  W4E11                        

W4D92:
      lda  W4D49+1                      
      cmp  #$30                         
      bpl  W4DA2                        
      lda  W4D49+2                      
      cmp  #$35                         
      bpl  W4DA2                        
      sec                               
      rts                               

W4DA2:
      ldy  #$00                         
      sty  W4D2B                        
W4DA7:
      ldx  W4D2B                        
      ldy  #$00                         
W4DAC:
      lda  W4D49,y                      
      cmp  W4A88+1,x                    
      bpl  W4DC3                        
      lda  W4D2B                        
      clc                               
      adc  #$18                         
      sta  W4D2B                        
      cmp  #$F0                         
      bne  W4DA7                        
      sec                               
      rts                               

W4DC3:
      bne  W4DCC                        
      inx                               
      iny                               
      tya                               
      cmp  #$07                         
      bne  W4DAC                        
W4DCC:
      lda  W4D2B                        
      cmp  #$D8                         
      beq  W4DE5                        
      ldx  #$EF                         
      ldy  #$D7                         
W4DD7:
      lda  W4A88+1,y                    
      sta  W4A88+1,x                    
      dex                               
      dey                               
      tya                               
      cmp  W4D2B                        
      bne  W4DD7                        
W4DE5:
      ldx  #$07                         
      stx  W71BA                        
      ldx  #$00                         
      ldy  W4D2B                        
W4DEF:
      lda  W4D49,x                      
      sta  W4A88+1,y                    
      inx                               
      iny                               
      dec  W71BA                        
      bne  W4DEF                        
      iny                               
      lda  W7214                        
      sta  W4A88+1,y                    
      iny                               
      ldx  #$0E                         
      lda  #$20                         
W4E08:
      sta  W4A88+1,y                    
      iny                               
      dex                               
      bne  W4E08                        
      clc                               
      rts                               

W4E11:
      ldx  #$08                         
      lda  #$08                         
      ldy  #$FF                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      lda  #$0F                         
      ldx  #$7A                         
      ldy  #$4A                         
W4E20:
      jsr  $FFBD                        // Routine: Set file name
      lda  #$89                         
      sta  $FB                          // Free 0 page for user program
      lda  #$4A                         
      sta  $FC                          
      ldx  #$83                         
      ldy  #$4B                         
      lda  #$FB                         
      jsr  $FFD8                        // Routine: Save the Ram to a device
      rts                               

W4E35:
      jsr  W40CA                        
      lda  #$00                         
      sta  $0277                        // Keyboard buffer queue (FIFO)
      sta  $C6                          // Number of char in keyboard buffer
W4E3F:
      sta  $D015                        // Sprites Abilitator
W4E42:
      lda  #$02                         
W4E44:
      sta  $D020                        // Border color
W4E47:
      lda  #$0F                         
W4E49:
      sta  $D021                        // Background 0 color
      lda  W7214                        
W4E4F:
      clc                               
      adc  #$31                         
W4E52:
      sta  W4B9E+1                      
W4E55:
      ldx  #$07                         
      ldy  #$03                         
      lda  #$88                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4B                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$05                         
      ldy  #$05                         
      lda  #$A3                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4B                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$04                         
      ldy  #$07                         
      lda  #$C2                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4B                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$09                         
      ldy  #$09                         
      lda  #$E2                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4B                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$10                         
      ldy  #$00                         
      lda  #$49                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$4D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      lda  #$24                         
      sta  $040F                        // Video matrix (25*40)
      lda  #$06                         
      sta  $D80F                        // Color RAM
      lda  #$06                         
      jsr  $CB02                        
      lda  W4D51                        
      clc                               
      adc  #$08                         
      tay                               
      lda  #$2A                         
      sta  W4A88+1,y                    
      lda  W4D2B                        
      clc                               
      adc  #$08                         
      sta  W4D2B                        
      lda  #$00                         
      sta  W4D2B+1                      
      lda  #$25                         
      sta  W4F4D                        
W4ED8:
      lda  W4F4D                        
      eor  #$05                         
      sta  W4F4D                        
      ldx  W4D2B+1                      
      sta  $0664,x                      // Video matrix (25*40)
      lda  #$06                         
      sta  $DA64,x                      // Color RAM
      ldx  #$1E                         
      jsr  W4101                        
      jsr  W4BF8                        
      jsr  $FFE4                        // Routine: Take the char from keyboard buffer
      cmp  #$20                         
      bne  W4EFD                        
W4EFA:
      jmp  W4F25                        

W4EFD:
      cmp  #$2E                         
      bne  W4F04                        
      jmp  W4F25                        

W4F04:
      cmp  #$21                         
      bne  W4F0B                        
      jmp  W4F25                        

W4F0B:
      cmp  #$2C                         
      bne  W4F12                        
      jmp  W4F25                        

W4F12:
      cmp  #$14                         
      beq  W4F4D+1                      
      cmp  #$0D                         
      bne  W4F1D                        
      jmp  W4F72                        

W4F1D:
      cmp  #$41                         
W4F1F:
      bmi  W4ED8                        
      cmp  #$5B                         
      bpl  W4ED8                        
W4F25:
      sta  W4D2D                        
      ldx  W4D2B+1                      
      txa                               
      cmp  #$0F                         
      bne  W4F33                        
      jmp  W4ED8                        

W4F33:
      lda  W4D2D                        
      ldy  W4D2B                        
      sta  W4A88+1,y                    
      sta  $0664,x                      // Video matrix (25*40)
      lda  #$06                         
W4F41:
      sta  $DA64,x                      // Color RAM
W4F44:
      inc  W4D2B                        
W4F47:
      inc  W4D2B+1                      
      jmp  W4ED8                        

W4F4D:
      bvc  W4EFA+2                      
      bit  $C94D                        
      brk                               
W4F53:
      bne  W4F58                        
      jmp  W4ED8                        

W4F58:
      ldx  W4D2B+1                      
      lda  #$20                         
      sta  $0664,x                      // Video matrix (25*40)
      ldy  W4D2B                        
      dey                               
      lda  #$00                         
      sta  W4A88+1,y                    
      dec  W4D2B+1                      
      dec  W4D2B                        
      jmp  W4ED8                        

W4F72:
      ldx  W4D2B+1                      
      lda  #$20                         
      sta  $0664,x                      // Video matrix (25*40)
      cpx  #$00                         
      bne  W4F8B                        
      ldy  W4D2B                        
      lda  #$2A                         
      sta  W4A88+1,y                    
      lda  #$00                         
      sta  W4A8A,y                      
W4F8B:
      lda  W4D51                        
      clc                               
      adc  #$17                         
      tay                               
      lda  W7221                        
      sta  W4A88+1,y                    
      jsr  W44E1                        
      rts                               

W4F9C:
      lda  #$0A                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      ldx  #$00                         
W4FA2:
      ldy  #$07                         
      lda  #$20                         
W4FA6:
      sta  W4A88+1,x                    
      inx                               
      dey                               
      bne  W4FA6                        
      lda  #$00                         
      sta  W4A88+1,x                    
      inx                               
      ldy  #$0F                         
      lda  #$20                         
W4FB7:
      sta  W4A88+1,x                    
      inx                               
      dey                               
      bne  W4FB7                        
      lda  #$00                         
      sta  W4A88+1,x                    
      inx                               
      dec  $68                          // Floating point accumulator #1: Overflow numeral
      bne  W4FA2                        
      jmp  W4E11                        

W4FCB:
      lda  $028D                        // Flag: Key SHIFT/CTRL/Commodore
      and  #$01                         
      beq  W4FED                        
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      sta  W7222                        
      lda  #$00                         
      sta  $D40B                        // Voice 2: Control registers
      sta  $D404                        // Voice 1: Control registers
      lda  $CB81                        
      beq  W4FCB                        
      jsr  W44E1                        
      jmp  W4FCB                        

W4FED:
      lda  W5E9D                        
      beq  W4FF3                        
      rts                               

W4FF3:
      lda  W721C                        
      bne  W5006                        
W4FF8:
      jsr  $FFE1                        // Routine: Terminate the keyboard scan
      beq  W4FFE                        
      rts                               

W4FFE:
      pla                               
      pla                               
      jsr  W44E1                        
      jmp  W5EC4                        

W5006:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      cmp  #$7F                         
      bne  W4FFE                        
      jmp  W4FF8                        

W5010:
      lda  W5E9D                        
      beq  W5018                        
      jmp  W505A                        

W5018:
      lda  W721C                        
      beq  W5020                        
      jmp  W50C6                        

W5020:
      lda  W7215                        
      cmp  #$18                         
      bne  W502A                        
      jmp  W5167                        

W502A:
      cmp  #$19                         
      bne  W5031                        
      jmp  W602F                        

W5031:
      lda  W7221                        
      cmp  #$01                         
      bne  W503B                        
      jmp  W517D                        

W503B:
      cmp  #$02                         
      bne  W5042                        
W503F:
      jmp  W517D                        

W5042:
      cmp  #$03                         
      bne  W5049                        
W5046:
      jmp  W517D                        

W5049:
      cmp  #$04                         
      bne  W5050                        
W504D:
      jmp  W519C                        

W5050:
      cmp  #$05                         
      bne  W5057                        
W5054:
      jmp  W51A6                        

W5057:
      jmp  W5EC4                        

W505A:
      lda  #$00                         
      sta  $D021                        // Background 0 color
      sta  $D020                        // Border color
      sta  $C6                          // Number of char in keyboard buffer
      ldx  #$02                         
      ldy  #$0A                         
      lda  #$A1                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$50                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$04                         
      jsr  W41C2                        
W5075:
      ldx  #$02                         
      ldy  #$0C                         
      lda  #$C1                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$50                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
W5086:
      jsr  $FFE4                        // Routine: Take the char from keyboard buffer
      cmp  W50C1                        
      beq  W509D                        
      cmp  W50C1+1                      
      beq  W509D                        
      cmp  W50C1+2                      
      beq  W509D                        
      cmp  W50C4                        
      bne  W5086                        
W509D:
      sta  W716B                        
      rts                               

      eor  W4B40+1                      
      eor  $20                          // Transient strings stack
      eor  ($20,x)                      // Transient strings stack
      noop $45                          // BASIC current variable name
      eor  $204F                        
      lsr  $4F                          // Scratch area
      jam                               // Illegal instruction
      jsr  W4857                        
      eor  #$43                         
      pha                               
      jsr  W464F                        
      jsr  W4853+1                      
      eor  $53                          // Scratch area
      eor  $3A                          // BASIC current line number
      brk                               
W50C1:
      eor  W5347+1                      
W50C4:
      noop $00,x                        // Undocument command
W50C6:
      ldx  #$0A                         
      ldy  #$08                         
      lda  #$15                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$51                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
      ldx  #$0A                         
      ldy  #$0A                         
      lda  #$2C                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$51                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
      lda  W5568                        
      beq  W5105                        
      ldx  #$02                         
      ldy  #$0A                         
      lda  #$44                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$51                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      lda  #$00                         
      sta  $C6                          // Number of char in keyboard buffer
      jmp  W5075                        

W5105:
      inc  W5143                        
      lda  W5143                        
      and  #$03                         
      tax                               
      lda  W50C1,x                      
      sta  W716B                        
      rts                               

      jsr  W4546+1                      
      noop $20,x                        // Transient strings stack
      jam                               // Illegal instruction
      eor  $41                          // Pointer: DATA current element address
      noop $59                          // Scratch for numeric operation
      jsr  W4F44+2                      
      jam                               // Illegal instruction
      jsr  $2041                        
      jam                               // Illegal instruction
      eor  #$44                         
      eor  $20                          // Transient strings stack
      brk                               
      jsr  W4F1F+1                      
      lsr  W541F+1                      
      pha                               
      eor  $20                          // Transient strings stack
      sre  ($50),y                      // Scratch area
      eor  ($43,x)                      // Vector: INPUT routine
      eor  $20                          // Transient strings stack
      noop $41,x                        // Pointer: DATA current element address
      cli                               
      eor  #$21                         
      jsr  $0020                        // Transient strings stack
W5143:
      brk                               
      sre  ($45),y                      // BASIC current variable name
      jmp  W4345                        

      noop $20,x                        // Transient strings stack
      sre  W454D+1                      
      jsr  W464F                        
      jsr  W4853+1                      
      eor  $53                          // Scratch area
      eor  $20                          // Transient strings stack
      noop $45                          // BASIC current variable name
      eor  W534F                        
      jsr  W4F53+1                      
      jsr  W4C4F+1                      
      eor  ($59,x)                      // Scratch for numeric operation
      noop                              // Undocument command
      brk                               
W5167:
      lda  W5569                        
      beq  W516F                        
      jmp  W602F                        

W516F:
      lda  #$59                         
      sta  W716B                        
      lda  #$69                         
      sta  W4B7D                        
      jsr  W4E11                        
      rts                               

W517D:
      lda  W7215                        
      cmp  #$08                         
      bne  W5187                        
      jmp  W602F                        

W5187:
      lda  W7221                        
      sec                               
      sbc  #$01                         
      asl                               
      asl                               
      asl                               
      clc                               
      adc  W7215                        
      tax                               
      lda  W5272,x                      
      sta  W716B                        
      rts                               

W519C:
      ldx  W7215                        
      lda  W5272,x                      
      sta  W716B                        
      rts                               

W51A6:
      lda  W5568                        
      bne  W51AE                        
      jmp  W521A                        

W51AE:
      lda  #$00                         
      sta  $C6                          // Number of char in keyboard buffer
      sta  $D020                        // Border color
      sta  $D021                        // Background 0 color
      sta  $D015                        // Sprites Abilitator
      lda  #$03                         
      sta  W7170                        
      jsr  W40CA                        
      ldx  #$02                         
      ldy  #$0A                         
      lda  #$37                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$52                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
      lda  W4B7F                        
      cmp  #$69                         
      beq  W51E0                        
      lda  #$01                         
      sta  W526B+1                      
W51E0:
      ldx  #$18                         
      ldy  #$59                         
W51E4:
      lda  W5254,x                      
      bne  W51F0                        
      tya                               
      sta  $05E4,x                      // Video matrix (25*40)
      jmp  W51F5                        

W51F0:
      lda  #$2E                         
      sta  $05E4,x                      // Video matrix (25*40)
W51F5:
      dey                               
      dex                               
      bpl  W51E4                        
W51F9:
      jsr  $FFE4                        // Routine: Take the char from keyboard buffer
      cmp  #$41                         
      bmi  W51F9                        
      cmp  #$5A                         
      bpl  W51F9                        
      sec                               
      sbc  #$41                         
      tax                               
      lda  W5254,x                      
      bne  W51F9                        
      lda  #$01                         
      sta  W5254,x                      
      txa                               
      clc                               
      adc  #$41                         
      sta  W716B                        
      rts                               

W521A:
      ldx  #$18                         
      jsr  W4080                        
      tax                               
W5220:
      dex                               
      bpl  W5225                        
      ldx  #$17                         
W5225:
      lda  W5254,x                      
      bne  W5220                        
      lda  #$01                         
      sta  W5254,x                      
      txa                               
      clc                               
      adc  #$41                         
      sta  W716B                        
      rts                               

      sre  ($45),y                      // BASIC current variable name
      jmp  W4345                        

      noop $20,x                        // Transient strings stack
      sre  W454D+1                      
W5241:
      jsr  W464F                        
W5244:
      jsr  W4853+1                      
W5247:
      eor  $53                          // Scratch area
      eor  $20                          // Transient strings stack
      noop $4F,x                        // Scratch area
W524D:
      jsr  W4C4F+1                      
W5250:
      eor  ($59,x)                      // Scratch for numeric operation
      noop                              // Undocument command
      brk                               
W5254:
      jam                               // Illegal instruction
W5255:
      and  $20                          // Transient strings stack
      sre  ($4D,x)                      // Accumulator for the simbols compare
      bvc  W5279+2                      
      rla  ($31,x)                      // Pointer: BASIC ending arrays
      jsr  $203B                        
      bvc  W52AA                        
      eor  ($53,x)                      // Scratch area
      eor  $53                          // Scratch area
      jsr  $2032                        
      rol  $20                          // Transient strings stack
W526B:
      and  $20,x                        // Transient strings stack
      sre  $48,x                        // Pointer: BASIC current variable data
      eor  #$43                         
      pha                               
W5272:
      eor  ($4F),y                      // Scratch area
      eor  #$41                         
      cli                               
      eor  $57                          // Scratch for numeric operation
W5279:
      eor  W4643                        
      jmp  W5646+1                      

      lsr  W5042                        
      asr  #$44                         // Unusual operation
      lsr                               
      sre  ($52),y                      // Scratch area
      eor  $48,x                        // Pointer: BASIC current variable data
W5289:
      noop $A2,x                        // Real time clock HMS (1/60 sec)
      clc                               
W528C:
      lda  #$00                         
      sta  W5254,x                      
      dex                               
      bpl  W528C                        
      rts                               

W5295:
      ldx  #$0D                         
      ldy  #$00                         
      lda  #$47                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$05                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$02                         
W52AA:
      lda  #$57                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$07                         
      jsr  W41C2                        
      ldx  #$05                         
      ldy  #$04                         
      lda  #$79                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$0B                         
      jsr  W41C2                        
      ldx  #$13                         
      ldy  #$05                         
      lda  #$96                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$0B                         
      jsr  W41C2                        
      ldx  #$00                         
      stx  W7212+1                      
      jsr  W445D                        
W52E1:
      ldx  #$1C                         
      ldy  #$02                         
      lda  #$71                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      lda  #$03                         
      jsr  W533C                        
W52F7:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      sta  W7169                        
      and  #$10                         
      beq  W532B                        
      ldx  #$82                         
      jsr  W4101                        
      jsr  W4FCB                        
      lda  W7169                        
      and  #$08                         
      bne  W531E                        
      inc  W7212+1                      
W5313:
      lda  W7212+1                      
      and  #$03                         
      sta  W7212+1                      
      jmp  W52E1                        

W531E:
      lda  W7169                        
      and  #$04                         
      bne  W52F7                        
      dec  W7212+1                      
      jmp  W5313                        

W532B:
      lda  #$01                         
      jsr  W533C                        
      lda  W7212+1                      
      sta  W7214                        
      inc  W7212+1                      
      jmp  W545E                        

W533C:
      pha                               
      lda  W7212+1                      
      asl                               
W5341:
      tay                               
      pla                               
W5343:
      sta  $D86C,y                      // Color RAM
      rts                               

W5347:
      sre  $41                          // Pointer: DATA current element address
W5349:
      eor  $2045                        
      lsr  $41,x                        // Pointer: DATA current element address
W534E:
      jam                               // Illegal instruction
W534F:
      eor  #$41                         
      noop $49,x                        // Pointer: variable for the FOR..NEXT
W5353:
      sre  W534E                        
      brk                               
      sre  ($45),y                      // BASIC current variable name
W5359:
      jmp  W4345                        

      noop $20,x                        // Transient strings stack
      lsr  W4D55                        
      jam                               // Illegal instruction
      eor  $52                          // Scratch area
      jsr  W464F                        
      jsr  W4141+2                      
      jam                               // Illegal instruction
      jam                               // Illegal instruction
      eor  #$45                         
      sre  ($3A),y                      // BASIC current line number
      brk                               
      and  ($20),y                      // Transient strings stack
      jam                               // Illegal instruction
      jsr  $2033                        
      noop $00,x                        // Undocument command
      eor  $53,x                        // Scratch area
      eor  $20                          // Transient strings stack
      lsr                               
      sre  W5359                        
      noop $49,x                        // Pointer: variable for the FOR..NEXT
      sre  ($4B,x)                      // Scratch area BASIC pointer
      noop                              // Undocument command
      jsr  W454B+1                      
      lsr  $54                          // Vector of jump fusion
      jsr  W524D+2                      
      jsr  W4952                        
      sre  $48                          // Pointer: BASIC current variable data
      noop $2C,x                        // Pointer: BASIC starting programs
      brk                               
      lsr  $49                          // Pointer: variable for the FOR..NEXT
      jam                               // Illegal instruction
      eor  $20                          // Transient strings stack
      noop $4F,x                        // Scratch area
      jsr  W4552+1                      
      jmp  W4345                        

      noop $00,x                        // Undocument command
      sre  ($45),y                      // BASIC current variable name
      jmp  W4345                        

      noop $20,x                        // Transient strings stack
      sre  ($48),y                      // Pointer: BASIC current variable data
      eor  #$46                         
      noop $3A,x                        // BASIC current line number
      brk                               
      and  ($2E),y                      // Pointer: BASIC starting variables
      jsr  W4F4D                        
      jam                               // Illegal instruction
      lsr  W4E49                        
      sre  $20                          // Transient strings stack
      sre  ($48),y                      // Pointer: BASIC current variable data
      eor  #$46                         
      noop $20,x                        // Transient strings stack
      and  W4220                        
      eor  $47                          // Pointer: BASIC current variable data
      eor  #$4E                         
      lsr  W5244+1                      
      brk                               
      jam                               // Illegal instruction
      rol  W441E+2                      
      eor  ($59,x)                      // Scratch for numeric operation
      jsr  W4853                        
      eor  #$46                         
      noop $20,x                        // Transient strings stack
      and  W4920                        
      lsr  W4552+2                      
      jam                               // Illegal instruction
      eor  W4444+1                      
      eor  #$41                         
      noop $45,x                        // BASIC current variable name
      brk                               
      rla  ($2E),y                      // Pointer: BASIC starting variables
      jsr  W494D+1                      
      sre  $48                          // Pointer: BASIC current variable data
      noop $20,x                        // Transient strings stack
      sre  ($48),y                      // Pointer: BASIC current variable data
      eor  #$46                         
      noop $20,x                        // Transient strings stack
      and  W4520                        
      cli                               
      bvc  W5445                        
      jam                               // Illegal instruction
      noop $00,x                        // Undocument command
      noop $2E,x                        // Pointer: BASIC starting variables
      jsr  W5452+1                      
      eor  ($4E,x)                      // Scratch area
      noop $41                          // Pointer: DATA current element address
      jam                               // Illegal instruction
      noop $20                          // Transient strings stack
      jam                               // Illegal instruction
      noop $20,x                        // Transient strings stack
      pha                               
      sre  W5255                        
      jsr  W4853                        
      eor  #$46                         
      noop $00,x                        // Undocument command
      and  $2E,x                        // Pointer: BASIC starting variables
W541F:
      jsr  W4152                        
      lsr  W4F44                        
      eor  $3220                        
      noop $20,x                        // Transient strings stack
      pha                               
      sre  W5255                        
      jsr  W4853                        
      eor  #$46                         
      noop $00,x                        // Undocument command
      eor  $53,x                        // Scratch area
      eor  $20                          // Transient strings stack
      lsr                               
      sre  W5359                        
      noop $49,x                        // Pointer: variable for the FOR..NEXT
      sre  ($4B,x)                      // Scratch area BASIC pointer
W5441:
      noop                              // Undocument command
      jsr  W5054+1                      
W5445:
      jsr  W524D+2                      
      jsr  W4F44                        
      sre  $4E,x                        // Scratch area
W544D:
      bit  W4600                        
      eor  #$52                         
W5452:
      eor  $20                          // Transient strings stack
W5454:
      noop $4F,x                        // Scratch area
      jsr  W4552+1                      
      jmp  W4345                        

      noop $00,x                        // Undocument command
W545E:
      ldx  #$01                         
      ldy  #$08                         
      lda  #$A5                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$07                         
      jsr  W41C2                        
      ldx  #$02                         
      ldy  #$0A                         
W5473:
      lda  #$B3                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      ldx  #$02                         
      ldy  #$0C                         
      lda  #$CF                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      ldx  #$02                         
      ldy  #$0E                         
      lda  #$EB                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$53                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      ldx  #$02                         
      ldy  #$10                         
      lda  #$03                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$54                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      ldx  #$02                         
      ldy  #$12                         
      lda  #$1D                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$54                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      ldx  #$05                         
      ldy  #$15                         
      lda  #$35                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$54                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$0B                         
      jsr  W41C2                        
      ldx  #$13                         
      ldy  #$16                         
      lda  #$4F                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$54                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$0B                         
      jsr  W41C2                        
      jsr  W445D                        
      ldx  #$32                         
      jsr  W4101                        
      ldx  #$00                         
      stx  W7221                        
W54F3:
      lda  #$03                         
      jsr  W554F                        
W54F8:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      sta  W7169                        
      and  #$10                         
      beq  W5541                        
      ldx  #$82                         
      jsr  W4101                        
      jsr  W4FCB                        
      lda  W7169                        
      and  #$02                         
      bne  W5528                        
      lda  #$06                         
      jsr  W554F                        
      inc  W7221                        
      lda  W7221                        
      cmp  #$05                         
      bmi  W54F3                        
W5520:
      lda  #$00                         
      sta  W7221                        
      jmp  W54F3                        

W5528:
      lda  W7169                        
      and  #$01                         
      bne  W54F8                        
      lda  #$06                         
      jsr  W554F                        
      dec  W7221                        
      bpl  W54F3                        
      lda  #$04                         
      sta  W7221                        
      jmp  W54F3                        

W5541:
      lda  #$01                         
      jsr  W554F                        
      inc  W7221                        
      ldx  #$A0                         
W554B:
      jsr  W4101                        
W554E:
      rts                               

W554F:
      pha                               
W5550:
      lda  W7221                        
      asl                               
W5554:
      clc                               
      adc  #$0A                         
      tay                               
      ldx  #$02                         
      pla                               
      jsr  W419D                        
      ldx  #$23                         
      jsr  W41A6                        
      rts                               

W5564:
      brk                               
W5565:
      brk                               
W5566:
      brk                               
W5567:
      brk                               
W5568:
      brk                               
W5569:
      brk                               
W556A:
      lda  #$F6                         
      sta  $D018                        // VIC memory control register
      lda  #$00                         
      sta  $D015                        // Sprites Abilitator
      sta  $D412                        // Voice 3: Control registers
      sta  $D40B                        // Voice 2: Control registers
      sta  $D404                        // Voice 1: Control registers
      sta  W5565                        
      sta  W5564                        
      sta  W7170                        
      jsr  W40CA                        
      lda  #$0F                         
      sta  $D021                        // Background 0 color
      lda  #$0C                         
      sta  $D020                        // Border color
      jsr  W445D                        
      ldx  #$05                         
      jsr  W4080                        
      sta  W5566                        
      ldx  #$05                         
      jsr  W4080                        
      sta  W5567                        
      lda  #$00                         
      sta  $C6                          // Number of char in keyboard buffer
W55AA:
      ldx  #$5A                         
      jsr  W4101                        
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$10                         
      bne  W55B9                        
      jmp  W5612                        

W55B9:
      jsr  $FFE4                        // Routine: Take the char from keyboard buffer
      cmp  #$4A                         
      bne  W55C3                        
      jmp  W5618                        

W55C3:
      cmp  #$8C                         
      bne  W55CA                        
      jmp  W561E                        

W55CA:
      cmp  #$DE                         
      bne  W55D1                        
      jmp  W562A                        

W55D1:
      cmp  #$5E                         
      bne  W55D8                        
      jmp  W72FF+1                      

W55D8:
      ldx  W5564                        
      cpx  W5566                        
      bne  W55AA                        
      pha                               
      ldx  #$0A                         
      ldy  #$18                         
      lda  #$0B                         
      jsr  W419D                        
      ldx  #$03                         
      jsr  W41A6                        
      pla                               
      ldx  W5565                        
      cpx  W5567                        
      bne  W55AA                        
      pha                               
      ldx  #$0A                         
      ldy  #$18                         
      lda  #$00                         
      jsr  W419D                        
      ldx  #$03                         
      jsr  W41A6                        
      pla                               
      cmp  #$2A                         
      bne  W55AA                        
      jsr  W57CB                        
      jmp  W556A                        

W5612:
      lda  #$1A                         
      sta  $D018                        // VIC memory control register
      rts                               

W5618:
      jsr  W5630                        
      jmp  W556A                        

W561E:
      jsr  W4F9C                        
      jmp  W55AA                        

      inc  W5565                        
      jmp  W55AA                        

W562A:
      inc  W5564                        
      jmp  W55AA                        

W5630:
      jsr  W40CA                        
      lda  #$1A                         
      sta  $D018                        // VIC memory control register
      lda  #$01                         
      sta  $D021                        // Background 0 color
      lda  #$03                         
      sta  $D020                        // Border color
      ldx  #$01                         
      ldy  #$05                         
W5646:
      lda  #$D5                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$56                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$0D                         
      ldy  #$07                         
      lda  #$FB                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$56                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$06                         
      jsr  W41C2                        
      ldx  #$0D                         
      ldy  #$09                         
      lda  #$0B                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$57                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$00                         
      ldy  #$0B                         
      lda  #$17                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$57                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$00                         
      ldy  #$0D                         
      lda  #$3B                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$57                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$00                         
      ldy  #$0F                         
      lda  #$5E                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$57                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$16                         
      lda  #$80                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$57                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      ldx  #$02                         
      ldy  #$18                         
      lda  #$A6                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$57                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$00                         
      jsr  W41C2                        
      jsr  W445D                        
W56CD:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$10                         
      bne  W56CD                        
      rts                               

      noop $48,x                        // Pointer: BASIC current variable data
      eor  #$53                         
      jsr  W5250                        
      sre  W5247                        
      eor  ($4D,x)                      // Accumulator for the simbols compare
      jsr  W4543+1                      
      lsr  $45,x                        // BASIC current variable name
      jmp  W504D+2                      

      eor  $44                          // Vector: INPUT routine
      jsr  W4E3F+2                      
      noop $20                          // Transient strings stack
      sre  $52,x                        // Scratch area
      eor  #$54                         
      noop $45,x                        // BASIC current variable name
      lsr  W4220                        
      eor  W4A00,y                      
      sre  W4E47+1                      
      jsr  $2E46                        
      jsr  W554B                        
      noop $43,x                        // Vector: INPUT routine
      pha                               
      eor  $52                          // Scratch area
      brk                               
      jsr  $2020                        
      and  ($31),y                      // Pointer: BASIC ending arrays
      rla  $3132                        
      rla  $3536                        
      brk                               
      jsr  $2020                        
      jsr  W4320                        
      eor  $52,x                        // Scratch area
      jam                               // Illegal instruction
W5720:
      eor  $4E                          // Scratch area
      noop $4C,x                        // Scratch area BASIC pointer
      eor  $202C,y                      
      eor  ($53,x)                      // Scratch area
      jsr  W464F                        
      jsr  W4149+1                      
      lsr  W4155                        
      jam                               // Illegal instruction
      eor  $3120,y                      
      and  $3438,y                      
      bit  $2000                        
      jsr  $2020                        
      jsr  W4548                        
      jsr  W5349                        
      jsr  W5441                        
      noop $45,x                        // BASIC current variable name
      lsr  W4944                        
W574D:
      lsr  $2047                        
      lsr                               
      sre  W4E47+1                      
      sre  ($20),y                      // Transient strings stack
      pha                               
      sre  W4B50                        
      eor  #$4E                         
      sre  ($00),y                      // Undocument command
      jsr  $2020                        
      jsr  $2020                        
      eor  $4E,x                        // Scratch area
      eor  #$56                         
      eor  $52                          // Scratch area
      sre  ($49),y                      // Pointer: variable for the FOR..NEXT
      noop $59,x                        // Scratch for numeric operation
      jsr  W4E49                        
      jsr  W4141+1                      
      jmp  W4952+2                      

      eor  W524D+2                      
      eor  $2C                          // Pointer: BASIC starting programs
      jsr  W444C+1                      
      brk                               
      eor  ($4C,x)                      // Scratch area BASIC pointer
      sre  ($4F),y                      // Scratch area
      jsr  W5254                        
      eor  W5220,y                      
      eor  $53                          // Scratch area
      sre  ($55,x)                      // Vector of jump fusion
      eor  $20                          // Transient strings stack
      sre  ($51),y                      // Scratch area
      eor  $41,x                        // Pointer: DATA current element address
      noop $20                          // Transient strings stack
      jam                               // Illegal instruction
      eor  W4A20,y                      
      sre  W4E47+1                      
      jsr  W554B                        
      noop $43,x                        // Vector: INPUT routine
      pha                               
      eor  $52                          // Scratch area
      brk                               
      bvc  W57F8+2                      
      eor  $53                          // Scratch area
      sre  ($20),y                      // Transient strings stack
      lsr  $49                          // Pointer: variable for the FOR..NEXT
      jam                               // Illegal instruction
      eor  $20                          // Transient strings stack
      noop $4F,x                        // Scratch area
      jsr  W4552                        
      noop $55,x                        // Vector of jump fusion
      jam                               // Illegal instruction
      lsr  W541F+1                      
      sre  W4920                        
      lsr  W5452+1                      
      jam                               // Illegal instruction
      eor  $43,x                        // Vector: INPUT routine
      noop $49,x                        // Pointer: variable for the FOR..NEXT
      sre  W534E                        
      brk                               
W57CB:
      lda  W4B7D                        
      cmp  #$69                         
      beq  W57D3                        
      rts                               

W57D3:
      lda  #$1A                         
      sta  $D018                        // VIC memory control register
      lda  #$02                         
      sta  $D021                        // Background 0 color
      lda  #$07                         
      sta  $D020                        // Border color
      lda  #$00                         
      sta  W7170                        
      jsr  W40CA                        
      ldx  #$01                         
      ldy  #$01                         
      lda  #$08                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
W57F8:
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$03                         
      lda  #$2B                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$05                         
      lda  #$42                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$06                         
      lda  #$5C                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$07                         
      lda  #$75                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$08                         
W5843:
      lda  #$97                         
W5845:
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$09                         
      lda  #$BC                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$0A                         
      lda  #$E3                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$01                         
      ldy  #$0B                         
      lda  #$FB                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$59                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      lda  #$00                         
      sta  $C6                          // Number of char in keyboard buffer
W5887:
      jsr  $FFE4                        // Routine: Take the char from keyboard buffer
      cmp  #$31                         
      beq  W58AE                        
      cmp  #$32                         
      beq  W58B9                        
      cmp  #$33                         
      beq  W58CB                        
      cmp  #$34                         
      beq  W58DD                        
      cmp  #$35                         
      beq  W58EF                        
      cmp  #$36                         
      beq  W5901                        
      cmp  #$37                         
      beq  W5907                        
      ldx  #$5A                         
      jsr  W4101                        
      jmp  W5887                        

W58AE:
      lda  #$01                         
      sta  W5E9D                        
      sta  W721C                        
      jmp  W4750                        

W58B9:
      lda  #$01                         
      sta  W5569                        
      lda  #$20                         
      sta  W5975                        
      lda  #$2A                         
      sta  W595A+2                      
      jmp  W57CB                        

W58CB:
      lda  #$00                         
      sta  W5569                        
      lda  #$20                         
      sta  W595A+2                      
      lda  #$2A                         
      sta  W5975                        
      jmp  W57CB                        

W58DD:
      lda  #$01                         
      sta  W5568                        
      lda  #$20                         
      sta  W59BA+2                      
      lda  #$2A                         
      sta  W5997                        
      jmp  W57CB                        

W58EF:
      lda  #$00                         
      sta  W5568                        
      lda  #$20                         
      sta  W5997                        
      lda  #$2A                         
      sta  W59BA+2                      
      jmp  W57CB                        

W5901:
      jsr  W5630                        
      jmp  W57CB                        

W5907:
      rts                               

      jsr  $2020                        
      jsr  W5720                        
      eor  $4C                          // Scratch area BASIC pointer
      sre  ($4F,x)                      // Scratch area
      eor  $2045                        
      noop $4F,x                        // Scratch area
      jsr  W4853+1                      
      eor  $20                          // Transient strings stack
      sre  ($45),y                      // BASIC current variable name
      sre  ($52,x)                      // Scratch area
      eor  $54                          // Vector of jump fusion
      jsr  W454D                        
      lsr  $2155                        
      and  ($21,x)                      // Transient strings stack
      brk                               
      pha                               
      eor  $52                          // Scratch area
      eor  $20                          // Transient strings stack
      eor  ($52,x)                      // Scratch area
      eor  $20                          // Transient strings stack
      eor  W554F,y                      
      jam                               // Illegal instruction
      jsr  W504D+2                      
      noop $49,x                        // Pointer: variable for the FOR..NEXT
      sre  W534E                        
      noop                              // Undocument command
W5941:
      brk                               
W5942:
      jsr  $3120                        
      rol  W5220                        
      eor  $43                          // Vector: INPUT routine
      sre  W4451+1                      
      jsr  W4F58+1                      
      eor  $52,x                        // Scratch area
      jsr  W574D+2                      
      lsr  W441E+2                      
      eor  $4D                          // Accumulator for the simbols compare
W595A:
      sre  $2000                        
      jsr  $2E32                        
      jsr  W4944                        
      sre  ($41),y                      // Pointer: DATA current element address
      jam                               // Illegal instruction
      jmp  $2045                        

      sre  ($50),y                      // Scratch area
      jam                               // Illegal instruction
      eor  #$54                         
      eor  $20                          // Transient strings stack
      asr  #$49                         // Unusual operation
      jmp  $004C                        // Scratch area BASIC pointer

W5975:
      rol                               
      jsr  $2E33                        
      jsr  W4E44+1                      
      eor  ($42,x)                      // Pointer: DATA current element address
      jmp  $2045                        

      sre  ($50),y                      // Scratch area
      jam                               // Illegal instruction
      eor  #$54                         
      eor  $20                          // Transient strings stack
      asr  #$49                         // Unusual operation
      jmp  $204C                        

      plp                               
      noop $45                          // BASIC current variable name
      lsr  $41                          // Pointer: DATA current element address
      eor  $4C,x                        // Scratch area BASIC pointer
      noop $29,x                        // Real product
      brk                               
W5997:
      jsr  $3420                        
      rol  W4D1E+2                      
      eor  ($4E,x)                      // Scratch area
      eor  $41,x                        // Pointer: DATA current element address
      jmp  W531E+2                      

      eor  $4C                          // Scratch area BASIC pointer
      eor  $43                          // Vector: INPUT routine
      noop $20,x                        // Transient strings stack
      lsr  $4F                          // Scratch area
      jam                               // Illegal instruction
      jsr  W4543+1                      
      eor  $204F                        
      rla  W5220                        
      eor  ($4E,x)                      // Scratch area
      noop $4F                          // Scratch area
W59BA:
      eor  $2A00                        
      jsr  $2E35                        
      jsr  W5541                        
      noop $4F,x                        // Scratch area
      eor  W5441                        
      eor  #$43                         
      jsr  W4353                        
      jam                               // Illegal instruction
      eor  $45                          // BASIC current variable name
      lsr  W531E+2                      
      eor  $4C                          // Scratch area BASIC pointer
      eor  $43                          // Vector: INPUT routine
      noop $20,x                        // Transient strings stack
      plp                               
      noop $45                          // BASIC current variable name
      lsr  $41                          // Pointer: DATA current element address
      eor  $4C,x                        // Scratch area BASIC pointer
      noop $29,x                        // Real product
      brk                               
      jsr  $3620                        
      rol  W4120                        
      eor  $54,x                        // Vector of jump fusion
      pha                               
      sre  $2052                        
      eor  #$4E                         
      lsr  $4F                          // Scratch area
      jam                               // Illegal instruction
      eor  W5441                        
      eor  #$4F                         
      lsr  $2000                        
      jsr  $2E37                        
      jsr  W5845                        
      eor  #$54                         
      jsr  W4552+1                      
      sre  ($52,x)                      // Scratch area
      eor  $54                          // Vector of jump fusion
      jsr  W454D                        
      lsr  $0055                        // Vector of jump fusion
W5A11:
      lda  W7221                        
      cmp  #$01                         
      bne  W5A1B                        
      jmp  W5A3A                        

W5A1B:
      cmp  #$02                         
      bne  W5A22                        
      jmp  W5A3A                        

W5A22:
      cmp  #$03                         
      bne  W5A29                        
      jmp  W5A3A                        

W5A29:
      cmp  #$04                         
      bne  W5A30                        
      jmp  W5A47                        

W5A30:
      cmp  #$05                         
      bne  W5A37                        
      jmp  W5A47                        

W5A37:
      jmp  W5F02                        

W5A3A:
      lda  W7215                        
      cmp  #$08                         
      bne  W5A44                        
      jmp  W5A67                        

W5A44:
      jmp  W5F02                        

W5A47:
      lda  W5569                        
      bne  W5A59                        
      lda  W7215                        
      cmp  #$19                         
      bne  W5A56                        
      jmp  W5A67                        

W5A56:
      jmp  W5F02                        

W5A59:
      lda  W7215                        
      cmp  #$18                         
      bne  W5A63                        
      jmp  W5A67                        

W5A63:
      jmp  W5F02                        

W5A66:
      brk                               
W5A67:
      lda  #$70                         
      sta  $3F                          // DATA current line number
      lda  #$17                         
      sta  $40                          // DATA current line number
      lda  $1771                        
      sta  W4740                        
      lda  #$01                         
      sta  W721C                        
      lda  #$00                         
      sta  $7D61                        
      sta  $7D63                        
      sta  $7D64                        
      lda  #$1B                         
      sta  $7D65                        
      lda  #$AF                         
      sta  $7D62                        
      lda  $7D8F                        
      sta  W5CEB                        
      lda  $7D90                        
      sta  W5CEC                        
      lda  $7D91                        
      sta  W5CE9                        
      lda  $7D92                        
      sta  W5CEA                        
      lda  $7D95                        
      sta  W5CED                        
      lda  $7D96                        
      sta  W5CEE                        
      lda  $7D93                        
      sta  W5CEF                        
      lda  $7D94                        
      sta  W5CF0                        
      lda  #$60                         
      sta  $7D72                        
      sta  $7D75                        
      sta  $7D66                        
      sta  $7D69                        
      sta  $7D6C                        
      sta  $7D6F                        
      lda  #$05                         
      sta  W7163                        
      lda  #$00                         
      sta  W716A                        
      sta  W7167                        
      sta  W7150                        
      sta  W7164                        
      sta  W715E+1                      
      sta  W7160                        
      lda  #$07                         
      sta  $D01C                        // Set multicolor mode for sprite 0..7
      lda  #$14                         
      sta  $7D8F                        
      lda  #$00                         
      sta  $7D90                        
      lda  #$14                         
      sta  $7D91                        
      lda  #$00                         
      sta  $7D92                        
      lda  #$00                         
      sta  $7D95                        
      lda  #$00                         
      sta  $7D96                        
      lda  #$06                         
      sta  $7D93                        
      lda  #$00                         
      sta  $7D94                        
      lda  #$00                         
      sta  W714E                        
      lda  #$00                         
      sta  W714F                        
      lda  #$00                         
      sta  W714C                        
      lda  #$00                         
      sta  W714D                        
      lda  #$00                         
      sta  W5CF1                        
      lda  #$2E                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  #$18                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  #$04                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$E8                         
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$03                         
      sta  $66                          // Floating point accumulator #1: Sign
      jsr  W42BC                        
      lda  #$16                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  #$1C                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  #$D8                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$E8                         
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$03                         
      sta  $66                          // Floating point accumulator #1: Sign
      jsr  W42BC                        
      jsr  W634D                        
      lda  #$00                         
      sta  $D021                        // Background 0 color
      lda  #$06                         
      sta  $D020                        // Border color
      jsr  W4248                        
      jsr  W6946                        
      lda  #$01                         
      sta  W718E                        
      lda  #$C0                         
      sta  W7195+2                      
W5B85:
      jsr  W5BBB                        
      jsr  W6419                        
      jsr  W63DD                        
      lda  W7150                        
      bne  W5B96                        
      jsr  W6D6A                        
W5B96:
      jsr  W619B                        
      jsr  W6DFE+1                      
      jsr  W4320                        
      lda  W7163                        
      cmp  #$05                         
      bmi  W5BA9                        
      jsr  W65C1                        
W5BA9:
      jsr  W4253                        
      jsr  W404B                        
      jsr  W4293                        
      jsr  W404B                        
      jsr  W43E5                        
      jmp  W5B85                        

W5BBB:
      lda  W5CF1                        
      bne  W5BC3                        
      jmp  W5C2C                        

W5BC3:
      cmp  #$01                         
      bne  W5BCA                        
      jmp  W5C91                        

W5BCA:
      cmp  #$02                         
      bne  W5BD1                        
      jmp  W5CB9                        

W5BD1:
      lda  W5CEB                        
      sta  $7D8F                        
      lda  W5CEC                        
      sta  $7D90                        
      lda  W5CE9                        
      sta  $7D91                        
      lda  W5CEA                        
      sta  $7D92                        
      lda  W5CED                        
      sta  $7D95                        
      lda  W5CEE                        
      sta  $7D96                        
      lda  W5CEF                        
      sta  $7D93                        
      lda  W5CF0                        
      sta  $7D94                        
      lda  #$4C                         
      sta  $7D72                        
      sta  $7D75                        
      sta  $7D66                        
      sta  $7D69                        
      sta  $7D6C                        
      sta  $7D6F                        
      lda  #$00                         
      sta  W721C                        
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      pla                               
      pla                               
      jsr  W5CF2                        
      lda  #$05                         
      jsr  W44CF                        
      jmp  W6BD0                        

W5C2C:
      jsr  W6032                        
      lda  W717C+1                      
      cmp  #$D4                         
      beq  W5C37                        
      rts                               

W5C37:
      lda  #$00                         
      sta  W714E                        
      lda  #$00                         
      sta  W714F                        
      lda  #$00                         
      sta  W714C                        
      lda  #$00                         
      sta  W714D                        
      lda  W7175                        
      sta  W7176                        
      lda  W717C+1                      
      sta  W717E                        
      lda  #$00                         
      sta  W7185+1                      
      lda  #$01                         
      sta  W718E+1                      
      sta  W7150                        
      sta  W7151                        
      lda  #$CB                         
      sta  W7198                        
      inc  W7163                        
      inc  W5CF1                        
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      lda  #$E0                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$07                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W4354                        
      lda  #$C9                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$43                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W4354                        
      jsr  W43A5                        
      rts                               

W5C91:
      jsr  W6032                        
      lda  W717C+1                      
      cmp  #$87                         
      bcc  W5C9C                        
      rts                               

W5C9C:
      inc  W5CF1                        
      lda  #$E2                         
      sta  W7195+2                      
      lda  #$00                         
      sta  W5A66                        
      lda  #$03                         
      sta  W5CE8                        
      lda  #$81                         
      sta  $D412                        // Voice 3: Control registers
      lda  #$01                         
      sta  W7150                        
      rts                               

W5CB9:
      inc  W5A66                        
W5CBC:
      lda  W5A66                        
      and  W5CE8                        
      beq  W5CC5                        
      rts                               

W5CC5:
      inc  W7175                        
      dec  W717C+1                      
      inc  W7195+2                      
      lda  W7195+2                      
      cmp  #$E5                         
      bne  W5CDA                        
      lda  #$0F                         
      sta  W5CE8                        
W5CDA:
      cmp  #$E9                         
      beq  W5CDF                        
      rts                               

W5CDF:
      inc  W5CF1                        
      lda  #$00                         
      sta  W718E                        
      rts                               

W5CE8:
      brk                               
W5CE9:
      brk                               
W5CEA:
      brk                               
W5CEB:
      brk                               
W5CEC:
      brk                               
W5CED:
      brk                               
W5CEE:
      brk                               
W5CEF:
      brk                               
W5CF0:
      brk                               
W5CF1:
      brk                               
W5CF2:
      ldx  W7214                        
      dec  W71CF,x                      
      beq  W5D30                        
      lda  W71CF,x                      
      tax                               
      lda  #$66                         
      sta  $0799,x                      // Video matrix (25*40)
      lda  #$C1                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$43                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W4354                        
      lda  #$34                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$5D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      ldx  #$46                         
      jsr  W4101                        
      lda  #$10                         
      sta  $D404                        // Voice 1: Control registers
      ldx  #$FF                         
      jsr  W4101                        
      ldx  #$FF                         
      jsr  W4101                        
      jmp  W5CF2                        

W5D30:
      jsr  W704E                        
      rts                               

      plp                               
      plp                               
      brk                               
      brk                               
      ora  ($10),y                      // Flag: Index/Call reference of user function
      isb  $00,x                        // Undocument command
      brk                               
W5D3D:
      rts                               

      rts                               

      sta  W5D3D                        
      lda  #$00                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$0F                         
      ldx  #$08                         
      ldy  #$0F                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      jsr  $FFC0                        // Routine: Open a logical file
      lda  #$01                         
      ldx  #$A8                         
      ldy  #$5D                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$05                         
      ldx  #$08                         
      ldy  #$05                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      jsr  $FFC0                        // Routine: Open a logical file
      lda  #$A9                         
      sta  $FB                          // Free 0 page for user program
      lda  #$5D                         
      sta  $FC                          
      jsr  W5DD0+2                      
      jsr  W5DF0                        
      sta  W5DD0                        
      lda  #$B6                         
      sta  $FB                          // Free 0 page for user program
      lda  #$5D                         
      sta  $FC                          
      jsr  W5DD0+2                      
      nop                               
      lda  #$70                         
      sta  W5DD0+1                      
      lda  #$C3                         
      sta  $FB                          // Free 0 page for user program
      lda  #$5D                         
      sta  $FC                          
      jsr  W5DD0+2                      
      jsr  W5DF0                        
      asl                               
      clc                               
      adc  W5DD0+1                      
      asl                               
      clc                               
      adc  W5DD0                        
      sta  $11                          // Flag: case 0x00=INPUT, case 0x40=GET, case 0x98=READ
      jsr  $FFE7                        // Routine: Close all canals and files
      rts                               

      rla  ($44,x)                      // Vector: INPUT routine
      rla  $3C54                        
      rla  $2E,x                        // Pointer: BASIC starting variables
      jam                               // Illegal instruction
      rol  $2E34                        
      rla  ($0F),y                      // Flag for DATA/LIST
      brk                               
      noop $2F                          // Pointer: BASIC starting arrays
      noop $3C,x                        // BASIC precedent line number
      rla  $2E,x                        // Pointer: BASIC starting variables
      jam                               // Illegal instruction
      rol  $2E35                        
      rla  ($0F),y                      // Flag for DATA/LIST
      brk                               
      noop $2F                          // Pointer: BASIC starting arrays
      noop $3C,x                        // BASIC precedent line number
      rla  $2E,x                        // Pointer: BASIC starting variables
      jam                               // Illegal instruction
      rol  $2E36                        
W5DCD:
      rla  ($0F),y                      // Flag for DATA/LIST
      brk                               
W5DD0:
      jmp  $A241                        // BASIC ROM

      slo  $C920                        
W5DD6:
      isb  $00A0,x                      // Real time clock HMS (1/60 sec)
      lda  ($FB),y                      // Free 0 page for user program
      bne  W5DE1                        
      jsr  $FFCC                        // Routine: Close the input and output channel
      rts                               

W5DE1:
      sec                               
      sbc  #$02                         
      jsr  $FFD2                        // Routine: Send a char in the channel
      inc  $FB                          // Free 0 page for user program
      bne  W5DD6+1                      
      inc  $FC                          
      jmp  W5DD6+1                      

W5DF0:
      ldx  #$0F                         
      jsr  $FFC6                        // Routine: Open an input canal
      ldy  #$00                         
W5DF7:
      jsr  $FFE4                        // Routine: Take the char from keyboard buffer
      beq  W5DF7                        
      cmp  #$0D                         
      beq  W5E07                        
      sta  $033C,y                      // Tape I/O buffer
      iny                               
      jmp  W5DF7                        

W5E07:
      jsr  $FFCC                        // Routine: Close the input and output channel
      lda  $033C                        // Tape I/O buffer
      cmp  #$32                         
      bcs  W5E19                        
      lda  #$30                         
      sta  $033C                        // Tape I/O buffer
      sta  $033D                        // Tape I/O buffer
W5E19:
      lda  $033D                        // Tape I/O buffer
      sec                               
      sbc  #$30                         
      asl                               
      asl                               
      sta  $FB                          // Free 0 page for user program
      asl                               
      clc                               
      adc  $FB                          // Free 0 page for user program
      clc                               
      adc  $033C                        // Tape I/O buffer
      sec                               
      sbc  #$2E                         
      rts                               

      noop $49                          // Pointer: variable for the FOR..NEXT
      sre  ($4B),y                      // Scratch area BASIC pointer
      eor  $54                          // Vector of jump fusion
      noop $45,x                        // BASIC current variable name
      jsr  W4552                        
      eor  ($44,x)                      // Vector: INPUT routine
      jsr  W5244+1                      
      jam                               // Illegal instruction
      sre  $2152                        
      and  ($20,x)                      // Transient strings stack
      jsr  W5554                        
      jam                               // Illegal instruction
      lsr  W4F1F+1                      
      lsr  $46                          // BASIC current variable name
      jsr  W4F41+2                      
      eor  W5550                        
      noop $45,x                        // BASIC current variable name
      jam                               // Illegal instruction
      brk                               
      eor  ($4E,x)                      // Scratch area
      noop $20                          // Transient strings stack
      noop $52,x                        // Scratch area
      eor  W4C1F+1,y                    
      sre  W4441                        
      eor  #$4E                         
      sre  $20                          // Transient strings stack
      sre  $41                          // Pointer: DATA current element address
      eor  $2045                        
      eor  ($47,x)                      // Pointer: BASIC current variable data
      eor  ($49,x)                      // Pointer: variable for the FOR..NEXT
      lsr  $202E                        
      jsr  W5250                        
      eor  $53                          // Scratch area
      sre  ($20),y                      // Transient strings stack
      lsr  $49                          // Pointer: variable for the FOR..NEXT
      jam                               // Illegal instruction
      eor  $00                          
      noop $41,x                        // Pointer: DATA current element address
      cli                               
      eor  #$2F                         
      eor  W444F                        
W5E88:
      rla  W5341                        
      bvc  W5EDD+2                      
      eor  #$54                         
      eor  $53                          // Scratch area
W5E91:
      rla  W4040+1                      
      noop                              // Undocument command
      noop $45                          // BASIC current variable name
      eor  $2F4F                        
W5E9A:
      eor  ($00,x)                      
W5E9C:
      brk                               
W5E9D:
      brk                               
W5E9E:
      asl  $20,x                        // Transient strings stack
      rla  ($40),y                      // DATA current line number
      jsr  $FFE7                        // Routine: Close all canals and files
      lda  #$00                         
      sta  $9D                          // Flag: 80=direct mode 00=program mode
      sta  $028A                        // Flag: repeat pressed key, case 0x80=all keys
      ldx  #$80                         
      stx  $0291                        // Flag: mode SHIFT: 00=Disable case 0x80=Enable
      lda  #$A9                         
      sta  W5CBC+1,x                    
      jsr  W6F55                        
      jsr  W4C03                        
      lda  #$1A                         
      sta  $D018                        // VIC memory control register
      jsr  $CC00                        
W5EC4:
      lda  #$64                         
      sta  W71CC                        
      jsr  W40CA                        
      jsr  W4092                        
      jsr  W4207                        
      lda  #$00                         
      sta  W7163                        
      sta  W721C                        
      sta  W7215                        
W5EDD:
      sta  W7223                        
      sta  W7223+1                      
      sta  W7223+2                      
      sta  W7226                        
      sta  W71CE                        
      jsr  W5289+1                      
      lda  W5E9D                        
      beq  W5EF7                        
      jmp  W48AD                        

W5EF7:
      jsr  W4741                        
      lda  W721C                        
      beq  W5F02                        
      jmp  W48AD                        

W5F02:
      lda  W721C                        
      bne  W5F18                        
      lda  W5E9E                        
      clc                               
      adc  $11                          // Flag: case 0x00=INPUT, case 0x40=GET, case 0x98=READ
      beq  W5F18                        
      jsr  W40CA                        
      inc  W721C                        
      jmp  W48AD                        

W5F18:
      jsr  W61FB                        
      jsr  W4248                        
      jsr  W6946                        
      jsr  $7D66                        
      jsr  W6F18                        
W5F27:
      jsr  W6888                        
      jsr  $7D69                        
      jsr  W6906                        
      lda  W71CD                        
      beq  W5F40                        
      lda  #$72                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
W5F40:
      lda  W7164                        
      bne  W5F48                        
      jsr  W6032                        
W5F48:
      lda  W7164                        
      bne  W5F50                        
      jsr  W63DD                        
W5F50:
      lda  W7164                        
      bne  W5F58                        
      jsr  W6D6A                        
W5F58:
      lda  W7164                        
      bne  W5F60                        
      jsr  W645C                        
W5F60:
      lda  W7164                        
      bne  W5F68                        
      jsr  W619B                        
W5F68:
      lda  W7164                        
      bne  W5F70                        
      jsr  W6BE7                        
W5F70:
      lda  W7164                        
      bne  W5F78                        
      jsr  W6DFE+1                      
W5F78:
      lda  W7164                        
      bne  W5F80                        
      jsr  W6E23                        
W5F80:
      lda  W7164                        
      bne  W5F88                        
      jsr  W61BD                        
W5F88:
      jsr  W67E3                        
      jsr  W65C1                        
      jsr  $7D6C                        
      jsr  W4253                        
      jsr  W404B                        
      jsr  W4293                        
      jsr  W63D0                        
      jsr  $7D6F                        
      jsr  W6419                        
      jsr  W404B                        
      jsr  W6966                        
      jsr  W43E5                        
      jsr  W4320                        
      jsr  W4FCB                        
      jsr  W70B1                        
      jsr  W4BF8                        
      jmp  W5F40                        

W5FBB:
      ldx  #$0E                         
      ldy  #$0A                         
      lda  #$38                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$0E                         
      ldy  #$0B                         
      lda  #$52                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      ldx  #$0E                         
      ldy  #$0C                         
      lda  #$38                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      lda  #$FF                         
      sta  $D01B                        // Sprite-background screen priority
      lda  #$00                         
      sta  $D404                        // Voice 1: Control registers
      sta  $D40B                        // Voice 2: Control registers
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      ldx  #$FF                         
      jsr  W4101                        
      ldx  #$FF                         
      jsr  W4101                        
      ldx  #$FF                         
      jsr  W4101                        
      ldx  #$FF                         
      jsr  W4101                        
      ldx  #$FF                         
      jsr  W4101                        
      ldx  #$FF                         
      jsr  W4101                        
      lda  #$00                         
      sta  $D01B                        // Sprite-background screen priority
      sta  $D015                        // Sprites Abilitator
      lda  W5569                        
      bne  W602E                        
      jsr  W4D52                        
W602E:
      rts                               

W602F:
      jmp  W5EC4                        

W6032:
      lda  #$00                         
      sta  W7148                        
      sta  W7149                        
      sta  W714A                        
      sta  W714B                        
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      eor  #$FF                         
      jsr  W48F2                        
      jsr  $7D72                        
      sta  W7169                        
      lda  W7150                        
      beq  W6056                        
      jmp  W657B                        

W6056:
      lda  $07A6                        // Video matrix (25*40)
      cmp  #$7B                         
      bne  W6068                        
      lda  W7169                        
      and  #$10                         
      sta  W7169                        
      jmp  W60D6                        

W6068:
      lda  W7169                        
      and  #$0C                         
      beq  W60A4                        
      lda  W7195+2                      
      and  #$01                         
      beq  W6079                        
      jmp  W6190                        

W6079:
      lda  $7D91                        
      sta  W7148                        
      lda  $7D92                        
      sta  W7149                        
      lda  W7169                        
      and  #$08                         
      bne  W60A4                        
      lda  #$FF                         
      eor  W7148                        
      sta  W7148                        
      lda  #$FF                         
      eor  W7149                        
      sta  W7149                        
      inc  W7148                        
      bne  W60A4                        
      inc  W7149                        
W60A4:
      lda  W7169                        
      and  #$03                         
      beq  W60D6                        
      lda  $7D8F                        
      sta  W714A                        
      lda  $7D90                        
      sta  W714B                        
      lda  W7169                        
      and  #$02                         
      bne  W60D6                        
      lda  #$FF                         
      eor  W714A                        
      sta  W714A                        
      lda  #$FF                         
      eor  W714B                        
      sta  W714B                        
      inc  W714A                        
      bne  W60D6                        
      inc  W714B                        
W60D6:
      lda  W7169                        
      and  #$0F                         
      sta  W716A                        
      lda  W7148                        
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  W7149                        
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  $7D95                        
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  $7D96                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      lda  W714C                        
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  W714D                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      lda  $61                          // Floating point accumulator #1: Exponent
      sta  W714C                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      sta  W714D                        
      jsr  W6112                        
      jmp  W6145                        

W6112:
      lda  W714D                        
      sta  $66                          // Floating point accumulator #1: Sign
      lda  $7D61                        
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  $7D62                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      lda  #$00                         
      adc  $7D63                        
      rol  $66                          // Floating point accumulator #1: Sign
      adc  #$00                         
      and  #$01                         
      sta  $7D63                        
      sta  W7185                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      sta  W7175                        
      lda  $61                          // Floating point accumulator #1: Exponent
      sta  $7D61                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      sta  $7D62                        
      rts                               

W6145:
      lda  W714A                        
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  W714B                        
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  $7D93                        
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  $7D94                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      lda  W714E                        
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  W714F                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      lda  $61                          // Floating point accumulator #1: Exponent
      sta  W714E                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      sta  W714F                        
      lda  $7D64                        
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  $7D65                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W4072                        
      lda  $61                          // Floating point accumulator #1: Exponent
      sta  $7D64                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      sta  $7D65                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      sta  W717C+1                      
      rts                               

W6190:
      lda  W7169                        
      and  #$13                         
      sta  W7169                        
      jmp  W60A4                        

W619B:
      lda  W7195+2                      
      and  #$01                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  W716A                        
      and  #$04                         
      bne  W61B5                        
      lda  W716A                        
      and  #$08                         
      beq  W61BC                        
      lda  #$C0                         
      jmp  W61B7                        

W61B5:
      lda  #$DC                         
W61B7:
      ora  $61                          // Floating point accumulator #1: Exponent
      sta  W7195+2                      
W61BC:
      rts                               

W61BD:
      lda  W716F                        
      beq  W61C3                        
      rts                               

W61C3:
      lda  W71CD                        
      bne  W61C9                        
      rts                               

W61C9:
      cmp  #$01                         
      bne  W61D9                        
      lda  #$6C                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      rts                               

W61D9:
      jsr  W43A5                        
      lda  W71CD                        
      cmp  #$02                         
      bne  W61EF                        
      lda  #$7A                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      rts                               

W61EF:
      lda  #$7D                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      rts                               

W61FB:
      inc  W7214                        
      lda  W7214                        
      cmp  W7212+1                      
      bne  W6214                        
      lda  #$00                         
      sta  W7214                        
      jsr  W5010                        
      jsr  W621F                        
      inc  W7215                        
W6214:
      ldx  W7214                        
      lda  W71CF,x                      
      beq  W61FB                        
      jmp  W62F0                        

W621F:
      lda  $D015                        // Sprites Abilitator
      and  #$F8                         
      sta  $D015                        // Sprites Abilitator
      jsr  W7085                        
      lda  #$00                         
      sta  W5E9C                        
W622F:
      jsr  W706A                        
      lda  #$08                         
      ldx  #$08                         
      ldy  #$00                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      lda  W716B                        
      sta  W5E88+1                      
      sta  W5E91+1                      
      sta  W5E9A                        
      lda  #$0A                         
      ldx  #$80                         
      ldy  #$5E                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$30                         
      ldy  #$75                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  W721C                        
      beq  W6261                        
      jmp  W62B6                        

W6261:
      jsr  $FFB7                        // Routine: Read the I/O state word
      and  #$02                         
      beq  W62B6                        
      inc  W5E9C                        
      lda  W5E9C                        
      cmp  #$03                         
      bne  W622F                        
      lda  #$1A                         
      sta  $D018                        // VIC memory control register
      jsr  W40CA                        
      lda  #$00                         
      sta  $D021                        // Background 0 color
      sta  $D020                        // Border color
      ldx  #$00                         
      ldy  #$0A                         
      lda  #$2F                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$5E                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$07                         
      jsr  W41C2                        
      ldx  #$00                         
      ldy  #$0C                         
      lda  #$58                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$5E                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$07                         
      jsr  W41C2                        
      jsr  W445D                        
W62A7:
      lda  $DC00                        // Data port A #1: keyboard, joystick, paddle, optical pencil
      and  #$10                         
      bne  W62A7                        
      lda  #$16                         
      sta  $D018                        // VIC memory control register
      jmp  ($A000)                      // Routine Vector: set BASIC vector and start write

W62B6:
      lda  $7D97                        
      beq  W62CD                        
      lda  #$09                         
      ldx  #$8A                         
      ldy  #$5E                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$00                         
      ldy  #$20                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
W62CD:
      lda  W721C                        
      beq  W62EF                        
      lda  W5E9D                        
      bne  W62EF                        
      lda  #$06                         
      ldx  #$95                         
      ldy  #$5E                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$02                         
      ldy  #$09                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  $0903                        
      sta  W4740                        
W62EF:
      rts                               

W62F0:
      jsr  W4523                        
      lda  #$30                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  #$75                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  #$04                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$E8                         
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$03                         
      sta  $66                          // Floating point accumulator #1: Sign
      jsr  W42BC                        
      lda  #$18                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  #$79                         
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  #$00                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  #$D8                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  #$E8                         
      sta  $65                          // Floating point accumulator #1: Mantissa
      lda  #$03                         
      sta  $66                          // Floating point accumulator #1: Sign
      jsr  W42BC                        
      ldx  #$06                         
W632B:
      lda  $7D00,x                      
      sta  $D020,x                      // Border color
      dex                               
      bpl  W632B                        
      lda  $7D07                        
      sta  W719E+1                      
      lda  $7D08                        
      sta  W71A0                        
      ldx  #$09                         
      lda  #$00                         
W6344:
      sta  W7152,x                      
      dex                               
      bpl  W6344                        
      sta  W715C                        
W634D:
      lda  W7214                        
      asl                               
      asl                               
      asl                               
      tax                               
      ldy  #$00                         
W6356:
      lda  W71D3,x                      
      sta  $07C2,y                      // Video matrix (25*40)
      lda  W71F3,x                      
      sta  $07E0,y                      // Video matrix (25*40)
      inx                               
      iny                               
      cpy  #$07                         
      bne  W6356                        
      ldx  #$06                         
      lda  #$66                         
W636C:
      sta  $0799,x                      // Video matrix (25*40)
      dex                               
      bpl  W636C                        
      ldx  W7214                        
      lda  W71CF,x                      
      tax                               
W6379:
      dex                               
      beq  W6384                        
      lda  #$C8                         
      sta  $0799,x                      // Video matrix (25*40)
      jmp  W6379                        

W6384:
      lda  W7215                        
      cmp  #$19                         
      bcc  W639A                        
      ldy  #$CF                         
      ldx  #$04                         
W638F:
      tya                               
      sta  $07B8,x                      // Video matrix (25*40)
      dey                               
      dex                               
      bpl  W638F                        
      jmp  W63CF                        

W639A:
      lda  #$CA                         
      sta  $07BA                        // Video matrix (25*40)
      lda  #$74                         
      sta  $07BB                        // Video matrix (25*40)
      sta  $07BC                        // Video matrix (25*40)
      lda  W7215                        
      ldx  #$00                         
W63AC:
      sec                               
      sbc  #$0A                         
      bcc  W63B4                        
      inx                               
      bne  W63AC                        
W63B4:
      adc  #$0A                         
      beq  W63BD                        
      clc                               
      adc  #$6A                         
      bne  W63BF                        
W63BD:
      lda  #$74                         
W63BF:
      sta  $07B9                        // Video matrix (25*40)
      txa                               
      beq  W63CA                        
      clc                               
      adc  #$6A                         
      bne  W63CC                        
W63CA:
      lda  #$66                         
W63CC:
      sta  $07B8                        // Video matrix (25*40)
W63CF:
      rts                               

W63D0:
      ldx  #$07                         
W63D2:
      lda  $2B38,x                      
      ror                               
      ror  $2B38,x                      
      dex                               
      bpl  W63D2                        
      rts                               

W63DD:
      lda  W7150                        
      beq  W63E3                        
      rts                               

W63E3:
      lda  W71BB+2                      
      beq  W63F1                        
      lda  W7169                        
      and  #$10                         
      sta  W71BB+2                      
      rts                               

W63F1:
      lda  W7169                        
      and  #$10                         
      bne  W63F9                        
      rts                               

W63F9:
      sta  W71BB+2                      
      lda  W7195+2                      
      eor  #$01                         
      sta  W7195+2                      
      lda  #$10                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$64                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      rts                               

      jsr  $FF20                        
      slo  ($61,x)                      // Floating point accumulator #1: Exponent
      brk                               
      inc  $07,x                        // Search char
      brk                               
W6419:
      lda  #$0B                         
      sta  $DBA2                        // Color RAM
      sta  $DBA3                        // Color RAM
      sta  $DBCA                        // Color RAM
      sta  $DBCB                        // Color RAM
      inc  W71BE                        
      lda  W71BE                        
      and  #$07                         
      sta  W71BE                        
      cmp  #$05                         
      bpl  W645B                        
      lda  W714F                        
      bmi  W6449                        
      beq  W6444                        
      lda  #$02                         
      ldx  #$28                         
      jmp  W6454                        

W6444:
      lda  W714E                        
      bmi  W6450                        
W6449:
      lda  #$03                         
      ldx  #$00                         
      jmp  W6454                        

W6450:
      lda  #$07                         
      ldx  #$00                         
W6454:
      sta  $DBA2,x                      // Color RAM
      sta  $DBA3,x                      // Color RAM
      rts                               

W645B:
      rts                               

W645C:
      lda  W7150                        
      beq  W6462                        
      rts                               

W6462:
      lda  W7195+2                      
      and  #$01                         
      bne  W646A                        
      rts                               

W646A:
      lda  W714F                        
      beq  W6470                        
      rts                               

W6470:
      ldx  $7D5A                        
      stx  $68                          // Floating point accumulator #1: Overflow numeral
W6475:
      dec  $68                          // Floating point accumulator #1: Overflow numeral
      bpl  W647A                        
      rts                               

W647A:
      lda  $68                          // Floating point accumulator #1: Overflow numeral
      asl                               
      asl                               
      asl                               
      tax                               
      lda  W717C+1                      
      cmp  $7D0E,x                      
      bne  W6475                        
      lda  $7D62                        
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  $7D63                        
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  $7D0B,x                      
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  $7D0A,x                      
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W6565                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      bmi  W6475                        
      lda  $7D62                        
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  $7D63                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      lda  $7D0D,x                      
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  $7D0C,x                      
      sta  $62                          // Floating point accumulator #1: Mantissa
      jsr  W6565                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      bmi  W6475                        
      ldx  $68                          // Floating point accumulator #1: Overflow numeral
      inx                               
      stx  W7150                        
      stx  W7151                        
      lda  #$00                         
      sta  W71CD                        
      cpx  $7D8E                        
      beq  W64F8                        
      lda  W7163                        
      cmp  #$05                         
      bne  W64EF                        
      lda  $7D8E                        
      cmp  #$0B                         
      beq  W64E7                        
      lda  #$02                         
      sta  W71CD                        
      jmp  W64F8                        

W64E7:
      lda  #$03                         
      sta  W71CD                        
      jmp  W64F8                        

W64EF:
      cmp  #$02                         
      bne  W64F8                        
      lda  #$01                         
      sta  W71CD                        
W64F8:
      lda  #$00                         
      sta  W716A                        
      lda  #$01                         
      sta  W7167                        
      jsr  W6866                        
      lda  #$02                         
      sta  W716F                        
      lda  W714E                        
      bmi  W651B                        
      lda  #$E8                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      rts                               

W651B:
      lda  #$08                         
      sta  W716F                        
      lda  #$D6                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      lda  W7163                        
      cmp  #$05                         
      beq  W6533                        
      rts                               

W6533:
      jsr  W43A5                        
      rts                               

W6537:
      ldx  $7D09                        
      cpx  W715C                        
      bne  W6542                        
      jmp  W6CB8                        

W6542:
      jsr  W4080                        
      tax                               
W6546:
      lda  W7152,x                      
      beq  W6559                        
      cpx  $7D09                        
      beq  W6554                        
      inx                               
      jmp  W6546                        

W6554:
      ldx  #$01                         
      jmp  W6546                        

W6559:
      inc  W715C                        
      stx  $7D8E                        
      lda  #$01                         
      sta  W7152,x                      
      rts                               

W6565:
      lda  $63                          // Floating point accumulator #1: Mantissa
      eor  #$FF                         
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  $64                          // Floating point accumulator #1: Mantissa
      eor  #$FF                         
      sta  $64                          // Floating point accumulator #1: Mantissa
      inc  $63                          // Floating point accumulator #1: Mantissa
      bne  W6577                        
      inc  $64                          // Floating point accumulator #1: Mantissa
W6577:
      jsr  W4072                        
      rts                               

W657B:
      lda  W7151                        
      beq  W658E                        
      lda  W7169                        
      and  #$01                         
      beq  W6588                        
      rts                               

W6588:
      lda  #$00                         
      sta  W7151                        
      rts                               

W658E:
      lda  W7167                        
      beq  W6594                        
      rts                               

W6594:
      lda  W7169                        
      and  #$01                         
      bne  W659C                        
      rts                               

W659C:
      lda  #$00                         
      sta  W714F                        
      sta  W714E                        
      sta  W714C                        
      sta  W714D                        
      sta  W7150                        
      lda  W7195+2                      
      and  #$FE                         
      sta  W7195+2                      
      lda  W7163                        
      cmp  #$03                         
      beq  W65BD                        
      rts                               

W65BD:
      dec  W7163                        
      rts                               

W65C1:
      lda  W7163                        
      beq  W660B                        
      cmp  #$01                         
      bne  W65CD                        
      jmp  W665F                        

W65CD:
      cmp  #$02                         
      bne  W65D4                        
      jmp  W66B7                        

W65D4:
      cmp  #$03                         
      bne  W65DB                        
      jmp  W66D8+2                      

W65DB:
      cmp  #$04                         
      bne  W65E2                        
      jmp  W66DC+1                      

W65E2:
      cmp  #$05                         
      bne  W65E9                        
      jmp  W6739                        

W65E9:
      cmp  #$06                         
      bne  W65F0                        
      jmp  W6742                        

W65F0:
      cmp  #$07                         
      bne  W65F7                        
      jmp  W67A3                        

W65F7:
      cmp  #$08                         
      bne  W65FE                        
      jmp  W67A6                        

W65FE:
      cmp  #$09                         
      bne  W6605                        
      jmp  W67C6                        

W6605:
      lda  #$00                         
      sta  W7163                        
      rts                               

W660B:
      ldx  #$64                         
      jsr  W4080                        
      cmp  #$03                         
      bmi  W661A                        
      dec  W71CC                        
      beq  W661A                        
      rts                               

W661A:
      lda  W7164                        
      beq  W6620                        
      rts                               

W6620:
      lda  #$64                         
      sta  W71CC                        
      jsr  W6537                        
      dex                               
      txa                               
      asl                               
      asl                               
      asl                               
      tax                               
      lda  $7D0F,x                      
      sta  W7185+1                      
      lda  $7D10,x                      
      sta  W7176                        
      lda  $7D0E,x                      
      sta  W717E                        
      lda  #$01                         
      sta  W718E+1                      
      sta  W7163                        
      lda  W715E                        
      sta  W715D                        
      lda  #$CB                         
      sta  W7198                        
      ldx  #$03                         
      jsr  W4080                        
      clc                               
      adc  #$02                         
      jsr  $9802                        
      rts                               

W665F:
      dec  W715D                        
      beq  W6665                        
      rts                               

W6665:
      lda  W715E                        
      sta  W715D                        
      dec  W7198                        
      lda  W7198                        
      cmp  #$C7                         
      beq  W6676                        
      rts                               

W6676:
      lda  W7164                        
      beq  W6694                        
      lda  #$08                         
      sta  W7163                        
      lda  #$C7                         
      sta  W7198                        
      ldx  $7D8E                        
      lda  #$00                         
      sta  W7152,x                      
      sta  $7D8E                        
      dec  W715C                        
      rts                               

W6694:
      inc  W7163                        
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$45                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      lda  #$6C                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      jsr  W43D1                        
      rts                               

W66B7:
      dec  W715D                        
      beq  W66BD                        
      rts                               

W66BD:
      lda  W715E                        
      sta  W715D                        
      inc  W716E                        
      lda  W716E                        
      and  #$03                         
      sta  W716E                        
      tax                               
      lda  W66D6,x                      
      sta  W7198                        
      rts                               

W66D6:
      dec  $C7                          // Flag: Write inverse chars: 1=yes 0=not used
W66D8:
      cmp  W4CC7,y                      
      inx                               
W66DC:
      jmp  (W5DCD+1)                    

      adc  ($F0),y                      // Table of screen line/Transient editor
      ora  ($60,x)                      // Scratch for numeric operation
      lda  W715E                        
      sta  W715D                        
      inc  W7198                        
      lda  W7198                        
      cmp  #$CC                         
      beq  W66F4                        
      rts                               

W66F4:
      lda  #$00                         
      sta  W718E+1                      
      inc  W7163                        
      lda  W7150                        
      sta  W716D                        
      jsr  W6537                        
      lda  $7D8E                        
      cmp  #$0B                         
      bne  W670D                        
      rts                               

W670D:
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$1E                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      lda  $7D8E                        
      clc                               
      adc  #$30                         
      sta  $07D2                        // Video matrix (25*40)
      sta  W6C72+1                      
      sta  W6C7A+1                      
      lda  #$72                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      rts                               

W6739:
      lda  #$00                         
      sta  W7167                        
      jsr  W6877                        
      rts                               

W6742:
      dec  W715D                        
      beq  W6748                        
      rts                               

W6748:
      lda  W715E                        
      sta  W715D                        
      dec  W7198                        
      lda  W7198                        
      cmp  #$C7                         
      beq  W6759                        
      rts                               

W6759:
      inc  W7163                        
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$5F                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      lda  #$76                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      lda  #$B9                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$43                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W4354                        
      lda  #$E0                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$07                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W4354                        
      jsr  W43A5                        
      lda  W715C                        
      beq  W6797                        
      rts                               

W6797:
      lda  #$B9                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$43                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W4354                        
      rts                               

W67A3:
      jmp  W6CE8                        

W67A6:
      dec  W715D                        
      beq  W67AC                        
      rts                               

W67AC:
      lda  W715E                        
      sta  W715D                        
      inc  W7198                        
      lda  W7198                        
      cmp  #$CC                         
      beq  W67BD                        
      rts                               

W67BD:
      lda  #$00                         
      sta  W718E+1                      
      inc  W7163                        
      rts                               

W67C6:
      lda  #$00                         
      sta  W7167                        
      sta  W7163                        
      jsr  W6877                        
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$38                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      rts                               

W67E3:
      lda  W7150                        
      bne  W67E9                        
      rts                               

W67E9:
      cmp  $7D8E                        
      beq  W67EF                        
      rts                               

W67EF:
      lda  W7163                        
      beq  W6810                        
      cmp  #$01                         
      beq  W6810                        
      cmp  #$02                         
      beq  W6811                        
      cmp  #$05                         
      beq  W6823                        
      cmp  #$07                         
      beq  W6810                        
      cmp  #$03                         
      beq  W6810                        
W6808:
      lda  #$01                         
      sta  W7167                        
      jsr  W6866                        
W6810:
      rts                               

W6811:
      inc  W7163                        
      lda  W7185                        
      sta  W7160                        
      lda  W7175                        
      sta  W715E+1                      
      jmp  W6808                        

W6823:
      lda  W716F                        
      beq  W6829                        
      rts                               

W6829:
      inc  W7163                        
      lda  #$01                         
      sta  W718E+1                      
      lda  W7185                        
      sta  W7185+1                      
      lda  W7175                        
      sta  W7176                        
      lda  W717C+1                      
      sta  W717E                        
      lda  #$CB                         
      sta  W7198                        
      lda  W715E                        
      sta  W715D                        
      ldx  $7D8E                        
      dex                               
      txa                               
      asl                               
      asl                               
      asl                               
      tax                               
      lda  $7D0F,x                      
      sta  W7160                        
      lda  $7D10,x                      
      sta  W715E+1                      
      jmp  W6808                        

W6866:
      lda  #$0B                         
      sta  $DBB4                        // Color RAM
      sta  $DBB5                        // Color RAM
      lda  #$02                         
      sta  $DBDC                        // Color RAM
W6873:
      sta  $DBDD                        // Color RAM
      rts                               

W6877:
      lda  #$0B                         
      sta  $DBDC                        // Color RAM
      sta  $DBDD                        // Color RAM
      lda  #$07                         
      sta  $DBB4                        // Color RAM
      sta  $DBB5                        // Color RAM
      rts                               

W6888:
      lda  #$01                         
      sta  W718E                        
      lda  #$07                         
      sta  $D01C                        // Set multicolor mode for sprite 0..7
      lda  #$C0                         
      sta  W7195+2                      
      lda  $7D5E                        
      sta  $7D64                        
      lda  $7D5F                        
      sta  $7D65                        
      lda  $7D5B                        
      sta  $7D61                        
      lda  $7D5C                        
      sta  $7D62                        
      lda  $7D5D                        
      sta  $7D63                        
      sta  W7185                        
      lda  $7D62                        
      sta  W7175                        
      lda  $7D65                        
      sta  W717C+1                      
      lda  #$00                         
      sta  W714C                        
      lda  #$00                         
      sta  W714D                        
      lda  #$00                         
      sta  W714E                        
      lda  #$00                         
      sta  W714F                        
      lda  #$00                         
      sta  W7167                        
      sta  W716A                        
      sta  W7169                        
      sta  W7150                        
      sta  W7164                        
      sta  W71C8                        
      jsr  W6877                        
      jsr  W6419                        
      ldx  #$0B                         
      stx  W71C9                        
      lda  #$66                         
W68F9:
      sta  $07A6,x                      // Video matrix (25*40)
      dex                               
      bpl  W68F9                        
      lda  $7D60                        
      sta  W71C6+1                      
      rts                               

W6906:
      jsr  W4253                        
      lda  #$00                         
      sta  $D404                        // Voice 1: Control registers
      sta  $D40B                        // Voice 2: Control registers
      sta  W7216                        
      sta  W7217                        
      jsr  W404B                        
      jsr  W4293                        
      jsr  W404B                        
      lda  $D01E                        // Animations contact
      lda  $D01F                        // Animation/background contact
      lda  #$00                         
      sta  W71CA                        
      sta  W71CB                        
      lda  W7215                        
      cmp  #$19                         
      bne  W693A                        
      lda  #$04                         
      jmp  W6942                        

W693A:
      inc  W5E9A+1                      
      lda  W5E9A+1                      
      and  #$03                         
W6942:
      jsr  W44CF                        
      rts                               

W6946:
      lda  #$00                         
      sta  $D015                        // Sprites Abilitator
      jsr  W404B                        
      jsr  W404B                        
      lda  $D01E                        // Animations contact
      lda  $D01F                        // Animation/background contact
      lda  #$00                         
      sta  W71CB                        
      sta  W71CA                        
      sta  W7150                        
      sta  $7D8E                        
      rts                               

W6966:
      lda  $D01E                        // Animations contact
      sta  W71CA                        
      lda  $D01F                        // Animation/background contact
      sta  W71CB                        
      lda  W7164                        
      beq  W698D                        
      cmp  #$01                         
      bne  W697E                        
      jmp  W6A72                        

W697E:
      cmp  #$02                         
      bne  W6985                        
      jmp  W6B24                        

W6985:
      cmp  #$03                         
      bne  W698C                        
      jmp  W6B4C                        

W698C:
      rts                               

W698D:
      jsr  W6EF0                        
      lda  W71CB                        
      and  #$01                         
      bne  W6A01                        
      lda  W71CA                        
      and  #$01                         
      bne  W699F                        
      rts                               

W699F:
      lda  W7167                        
      beq  W69A5                        
      rts                               

W69A5:
      lda  W71CA                        
W69A8:
      and  #$02                         
      beq  W69F9                        
      lda  W71CA                        
      and  #$F8                         
      beq  W69B4                        
      rts                               

W69B4:
      lda  W7163                        
      cmp  #$08                         
      bpl  W69F9                        
      cmp  #$06                         
      bpl  W69DE                        
      ldx  $7D8E                        
      lda  #$00                         
W69C4:
      sta  W7152,x                      
      sta  $7D8E                        
      dec  W715C                        
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$38                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
W69DE:
      lda  #$08                         
      sta  W7163                        
      lda  #$78                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      jsr  W43F3                        
      lda  #$C7                         
      sta  W7198                        
      jsr  W43A5                        
W69F9:
      lda  W71CA                        
      and  #$F8                         
      bne  W6A01                        
      rts                               

W6A01:
      lda  #$01                         
      jsr  $7D75                        
      sta  W721D                        
      lda  W71CB                        
      and  #$01                         
      bne  W6A1E                        
      lda  W5569                        
      beq  W6A16                        
      rts                               

W6A16:
      lda  W721D                        
      cmp  #$00                         
      bne  W6A1E                        
      rts                               

W6A1E:
      lda  W4B7D+1                      
      cmp  #$69                         
      bne  W6A2B                        
      lda  W721C                        
      bne  W6A2B                        
      rts                               

W6A2B:
      lda  #$CC                         
      sta  W7195+2                      
      inc  W7164                        
      lda  #$02                         
      sta  W7165                        
      sta  W7166                        
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      lda  #$00                         
      sta  W71CD                        
      sta  W7150                        
      sta  W7190                        
      sta  W717E+1                      
      lda  #$03                         
      sta  W714F                        
      sta  W714E                        
      lda  #$F1                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      lda  #$A0                         
      sta  W721B                        
      lda  W7163                        
      cmp  #$03                         
      beq  W6A6E                        
      rts                               

W6A6E:
      dec  W7163                        
      rts                               

W6A72:
      lda  W721D                        
      bmi  W6AD6                        
      dec  W7165                        
      beq  W6A7D                        
      rts                               

W6A7D:
      lda  W7166                        
      sta  W7165                        
      dec  W721B                        
      lda  W721B                        
      lsr                               
      sta  $D401                        // Voice 1: Frequency control (hi byte)
      sta  $D400                        // Voice 1: Frequency control (lo byte)
      lda  W7195+2                      
      eor  #$01                         
      sta  W7195+2                      
      ldx  #$05                         
      jsr  W4080                        
      sec                               
      sbc  #$03                         
      ldx  #$00                         
      jsr  W411B                        
      jsr  W6AED                        
      lda  W714C                        
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  W714D                        
      sta  $62                          // Floating point accumulator #1: Mantissa
      jsr  W6112                        
      lda  #$28                         
      adc  W714E                        
      sta  W714E                        
      lda  W714F                        
      adc  #$00                         
      sta  W714F                        
      clc                               
      adc  W717C+1                      
      sta  W717C+1                      
      cmp  #$DA                         
      bcs  W6AD1                        
      rts                               

W6AD1:
      lda  #$DA                         
      sta  W717C+1                      
W6AD6:
      inc  W7164                        
      lda  #$02                         
      sta  W7166                        
      sta  W7165                        
      lda  #$DF                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      rts                               

W6AED:
      lda  W7185                        
      bne  W6B17                        
      lda  W714D                        
      bpl  W6B16                        
      lda  W7175                        
      cmp  #$17                         
      bcs  W6B16                        
W6AFE:
      lda  #$FF                         
      eor  W714C                        
      sta  W714C                        
      lda  #$FF                         
      eor  W714D                        
      sta  W714D                        
      inc  W714C                        
      bne  W6B16                        
      inc  W714D                        
W6B16:
      rts                               

W6B17:
      lda  W714D                        
      bmi  W6B16                        
      lda  W7175                        
      cmp  #$41                         
      bcs  W6AFE                        
      rts                               

W6B24:
      dec  W7165                        
      beq  W6B2A                        
      rts                               

W6B2A:
      inc  W7166                        
      lda  W7166                        
      sta  W7165                        
      inc  W7195+2                      
      lda  W7195+2                      
      cmp  #$D1                         
      beq  W6B3E                        
      rts                               

W6B3E:
      lda  #$00                         
      sta  W718E                        
      inc  W7164                        
      lda  #$46                         
      sta  W7165                        
      rts                               

W6B4C:
      dec  W7165                        
      beq  W6B52                        
      rts                               

W6B52:
      lda  W721C                        
      beq  W6B64                        
      pla                               
      pla                               
      lda  W5E9D                        
      bne  W6B61                        
      jmp  W5EC4                        

W6B61:
      jmp  W4955                        

W6B64:
      lda  W7163                        
      cmp  #$05                         
      bne  W6BBA                        
      jsr  W43A5                        
      lda  W715C                        
      beq  W6BA1                        
      ldx  W716D                        
      lda  #$00                         
      sta  W7152,x                      
      dec  W715C                        
      lda  $7D8E                        
      cmp  #$0B                         
      bne  W6B96                        
      lda  #$67                         
      sta  $0412                        // Video matrix (25*40)
      sta  $0413                        // Video matrix (25*40)
      sta  $0414                        // Video matrix (25*40)
      sta  $0415                        // Video matrix (25*40)
      jmp  W6BA1                        

W6B96:
      ldx  $7D8E                        
      lda  #$00                         
      sta  W7152,x                      
      dec  W715C                        
W6BA1:
      lda  #$00                         
      sta  $7D8E                        
      sta  W7163                        
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$38                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
W6BBA:
      pla                               
      pla                               
      ldx  W7214                        
      dec  W71CF,x                      
      beq  W6BD0                        
      lda  W71CF,x                      
      tax                               
      lda  #$66                         
      sta  $0799,x                      // Video matrix (25*40)
      jmp  W5F27                        

W6BD0:
      jsr  W704E                        
      jsr  W5FBB                        
      inc  W71CE                        
      lda  W71CE                        
      cmp  W7212+1                      
      bne  W6BE4                        
      jmp  W602F                        

W6BE4:
      jmp  W5F02                        

W6BE7:
      lda  $028D                        // Flag: Key SHIFT/CTRL/Commodore
      cmp  #$04                         
      bne  W6BF3                        
      lda  W5569                        
      bne  W6BFB                        
W6BF3:
      lda  $7D65                        
      cmp  #$1B                         
      bcc  W6BFB                        
      rts                               

W6BFB:
      pla                               
      pla                               
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      lda  #$00                         
      sta  $D404                        // Voice 1: Control registers
      sta  $D40B                        // Voice 2: Control registers
      sta  W7216                        
      sta  W7217                        
      jsr  W704E                        
      lda  W721C                        
      bne  W6C1B                        
      jmp  W5A11                        

W6C1B:
      jmp  W6B52                        

      bvc  W6C5F+2                      
      noop $20                          // Transient strings stack
W6C22:
      cli                               
      jsr  W4C4F+1                      
      eor  $41                          // Pointer: DATA current element address
      sre  ($45),y                      // BASIC current variable name
      brk                               
      jsr  W5054+1                      
      jsr  W4C4F+1                      
      eor  $41                          // Pointer: DATA current element address
      sre  ($45),y                      // BASIC current variable name
      and  ($20,x)                      // Transient strings stack
      brk                               
      jsr  $2020                        
      jsr  $2020                        
      jsr  $2020                        
      jsr  $2020                        
      brk                               
      jsr  W4548                        
      eor  $202C,y                      
      noop $41,x                        // Pointer: DATA current element address
      cli                               
      eor  #$21                         
      jsr  $2000                        
      sre  $41                          // Pointer: DATA current element address
      eor  $2045                        
      sre  W4555+1                      
      jam                               // Illegal instruction
      and  ($20,x)                      // Transient strings stack
      brk                               
W6C5F:
      jsr  $2020                        
      noop $48,x                        // Pointer: BASIC current variable data
      eor  ($4E,x)                      // Scratch area
      asr  #$53                         // Unusual operation
      jsr  $2020                        
      brk                               
      pha                               
      noop $00,x                        // Undocument command
      eor  $3F,x                        // DATA current line number
      brk                               
W6C72:
      bvc  W6CCB+1                      
      rla  $2100,x                      
      brk                               
      pha                               
      brk                               
W6C7A:
      bvc  W6CD3+1                      
      brk                               
      eor  $00,x                        
W6C7F:
      jsr  W4253                        
      jsr  W4293                        
      lda  #$01                         
      sta  W7216                        
      sta  W7217                        
      jsr  W4320                        
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
      ldy  #$00                         
      sty  $63                          // Floating point accumulator #1: Mantissa
      sty  W71CD                        
W6C9C:
      lda  ($6A),y                      // Floating point accumulator #2: Mantissa
      beq  W6CAA                        
      jsr  $9802                        
      inc  $63                          // Floating point accumulator #1: Mantissa
      ldy  $63                          // Floating point accumulator #1: Mantissa
      jmp  W6C9C                        

W6CAA:
      lda  #$00                         
      sta  $D404                        // Voice 1: Control registers
      sta  $D417                        // Filter resonance control/voice input control
      lda  #$0F                         
      sta  $D418                        // Select volume and filter mode
      rts                               

W6CB8:
      lda  #$0B                         
      sta  $7D8E                        
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$2B                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
W6CCB:
      jsr  W41C2                        
      lda  #$20                         
      sta  $0414                        // Video matrix (25*40)
W6CD3:
      sta  $0413                        // Video matrix (25*40)
      sta  $0415                        // Video matrix (25*40)
      sta  $0412                        // Video matrix (25*40)
      lda  #$6F                         
      sta  $6A                          // Floating point accumulator #2: Mantissa
      lda  #$6C                         
      sta  $6B                          // Floating point accumulator #2: Mantissa
      jsr  W6C7F                        
      rts                               

W6CE8:
      dec  W715D                        
      beq  W6CEE                        
      rts                               

W6CEE:
      lda  W715E                        
      sta  W715D                        
      lda  W7176                        
      and  #$FE                         
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  W715E+1                      
      and  #$FE                         
      cmp  $61                          // Floating point accumulator #1: Exponent
      bne  W6D0D                        
      lda  #$C7                         
      sta  W7198                        
      inc  W7163                        
      rts                               

W6D0D:
      lda  W7161                        
      eor  #$01                         
      sta  W7161                        
      lda  W7185+1                      
      sta  $62                          // Floating point accumulator #1: Mantissa
      lda  W7176                        
      sta  $61                          // Floating point accumulator #1: Exponent
      lda  W715E+1                      
      sta  $63                          // Floating point accumulator #1: Mantissa
      lda  W7160                        
      sta  $64                          // Floating point accumulator #1: Mantissa
      jsr  W6565                        
      lda  $62                          // Floating point accumulator #1: Mantissa
      bpl  W6D4B                        
      ldx  W7161                        
      lda  W6D66,x                      
      sta  W7198                        
      lda  W7176                        
      clc                               
      adc  #$02                         
      sta  W7176                        
      lda  W7185+1                      
      adc  #$00                         
      sta  W7185+1                      
      rts                               

W6D4B:
      ldx  W7161                        
      lda  W6D68,x                      
      sta  W7198                        
      lda  W7176                        
      clc                               
      adc  #$FE                         
      sta  W7176                        
      lda  W7185+1                      
      adc  #$FF                         
      sta  W7185+1                      
      rts                               

W6D66:
      noop #$C3                         // Undocument command
W6D68:
      cpy  $C5                          // Key current handled: CHRcase 0x(n) 0=no key
W6D6A:
      lda  W716A                        
      beq  W6DA5                        
      lda  #$81                         
      sta  $D412                        // Voice 3: Control registers
      clc                               
      lda  W7175                        
      adc  #$FE                         
      sta  W7177                        
      lda  W7185                        
      adc  #$FF                         
      sta  W7187                        
      lda  W717C+1                      
      sta  W717E+1                      
      lda  W716C                        
      eor  #$01                         
      sta  W716C                        
      beq  W6DAA                        
      lda  W716A                        
      tax                               
      lda  W6DB0,x                      
      sta  W7198+1                      
      lda  #$01                         
      sta  W7190                        
      rts                               

W6DA5:
      lda  #$80                         
      sta  $D412                        // Voice 3: Control registers
W6DAA:
      lda  #$00                         
W6DAC:
      sta  W7190                        
      rts                               

W6DB0:
      brk                               
      cld                               
      noop $00,x                        // Undocument command
      cmp  $D2,x                        // Pointer: current screen line address
      cmp  ($00),y                      
      dcp  $D3,x                        // Column of cursor on the current line
      dec  $04,x                        // Jump Vector: real-integer conversion
      noop $FF                          // Transient data area of BASIC
      slo  $41                          // Pointer: DATA current element address
      lsr  $58                          // Scratch for numeric operation
      ora  $00                          
      sei                               
      sei                               
      brk                               
      brk                               
      and  ($00,x)                      
      sbc  $0006,y                      // Jump Vector: integer-real conversion
      noop                              // Undocument command
      noop                              // Undocument command
      brk                               
      brk                               
      and  ($10,x)                      // Flag: Index/Call reference of user function
      sbc  $000A,y                      // Flag: 0=LOAD, 1=VERIFY
      noop #$01                         // Undocument command
      stx  $02,y                        
      eor  ($20,x)                      // Transient strings stack
      sed                               
      asl                               
      brk                               
      jam                               // Illegal instruction
      jam                               // Illegal instruction
      brk                               
      brk                               
      sta  ($30,x)                      // Pointer: BASIC starting arrays
      isb  $0003,y                      // Jump Vector: real-integer conversion
      jam                               // Illegal instruction
      jam                               // Illegal instruction
      isb  W4103,x                      
      brk                               
      isb  $03,x                        // Jump Vector: real-integer conversion
      brk                               
      bvc  W6E42+1                      
W6DF3:
      isb  W4106,x                      
      bvc  W6DF3                        
      asl  $00                          
W6DFA:
      noop $05                          // Jump Vector: integer-real conversion
      slo  $0A                          // Flag: 0=LOAD, 1=VERIFY
W6DFE:
      bpl  W6DAC+1                      
      rra  $D071                        // Undocument command
      ora  ($60,x)                      // Scratch for numeric operation
      dec  W716F                        
      lda  W716F                        
      and  #$01                         
      bne  W6E1F                        
      inc  W717C+1                      
      lda  W716F                        
      beq  W6E18                        
      rts                               

W6E18:
      sta  W7167                        
      jsr  W6877                        
      rts                               

W6E1F:
      dec  W717C+1                      
      rts                               

W6E23:
      lda  W7150                        
      cmp  $7D5A                        
      beq  W6E2E                        
      jmp  W6EAA                        

W6E2E:
      cmp  $7D09                        
      bne  W6E36                        
      jmp  W6EAA                        

W6E36:
      lda  $07B1                        // Video matrix (25*40)
      cmp  #$66                         
      bne  W6E3E                        
      rts                               

W6E3E:
      ldy  #$05                         
      lda  #$C2                         
W6E42:
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$07                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W440B                        
      bcc  W6E4E                        
      rts                               

W6E4E:
      inc  W71C8                        
      lda  W71C8                        
      and  #$07                         
      sta  W71C8                        
      bne  W6E69                        
      lda  #$BB                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      jmp  W6E77                        

W6E69:
      cmp  #$05                         
      bpl  W6E77                        
      tax                               
      lda  W6DFA,x                      
      sta  $D400                        // Voice 1: Frequency control (lo byte)
      sta  $D401                        // Voice 1: Frequency control (hi byte)
W6E77:
      lda  W71C8                        
      beq  W6E7D                        
      rts                               

W6E7D:
      ldx  W71C9                        
      lda  $07A6,x                      // Video matrix (25*40)
      cmp  #$66                         
      bne  W6E91                        
      inx                               
      stx  W71C9                        
      lda  #$7B                         
      sta  $07A6,x                      // Video matrix (25*40)
      rts                               

W6E91:
      lda  #$66                         
      sta  $07A6,x                      // Video matrix (25*40)
      lda  $07B1                        // Video matrix (25*40)
      cmp  #$66                         
      beq  W6E9E                        
      rts                               

W6E9E:
      lda  #$CD                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
      rts                               

W6EAA:
      lda  W7150                        
      beq  W6EB0                        
      rts                               

W6EB0:
      dec  W71C6+1                      
      beq  W6EB6                        
      rts                               

W6EB6:
      lda  W71C9                        
      cmp  #$03                         
      bpl  W6EC8                        
      lda  #$C4                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6D                         
      sta  $69                          // Floating point accumulator #2: Exponent
      jsr  W42E9                        
W6EC8:
      lda  $7D60                        
      sta  W71C6+1                      
      ldx  W71C9                        
      lda  $07A6                        // Video matrix (25*40)
      cmp  #$7B                         
      bne  W6ED9                        
      rts                               

W6ED9:
      lda  $07A6,x                      // Video matrix (25*40)
      cmp  #$7B                         
      bne  W6EEA                        
      lda  #$7A                         
      sta  $07A6,x                      // Video matrix (25*40)
      dex                               
      stx  W71C9                        
      rts                               

W6EEA:
      lda  #$7B                         
      sta  $07A6,x                      // Video matrix (25*40)
      rts                               

W6EF0:
      lda  W7163                        
      cmp  #$03                         
      beq  W6F00                        
      cmp  #$07                         
      beq  W6F00                        
      cmp  #$08                         
      beq  W6F00                        
      rts                               

W6F00:
      lda  W7150                        
      bne  W6F06                        
      rts                               

W6F06:
      lda  W71CA                        
      and  #$02                         
      sta  W7167                        
      beq  W6F14                        
      jsr  W6866                        
      rts                               

W6F14:
      jsr  W6877                        
      rts                               

W6F18:
      lda  #$00                         
      sta  W71CD                        
      sta  W7163                        
      lda  W7215                        
      cmp  #$02                         
      bcs  W6F28                        
      rts                               

W6F28:
      lda  #$05                         
      sta  W7163                        
      lda  #$01                         
      sta  $7D8E                        
      sta  W716D                        
      lda  #$31                         
      sta  W6C22                        
      sta  W6C72+1                      
      sta  W6C7A+1                      
      ldx  #$0E                         
      ldy  #$18                         
      lda  #$1E                         
      sta  $68                          // Floating point accumulator #1: Overflow numeral
      lda  #$6C                         
      sta  $69                          // Floating point accumulator #2: Exponent
      lda  #$01                         
      jsr  W41C2                        
      inc  W71CD                        
      rts                               

W6F55:
      lda  #$08                         
      ldx  #$08                         
      ldy  #$00                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      lda  #$0A                         
      ldx  #$05                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$00                         
      ldy  #$98                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  #$08                         
      ldx  #$0F                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$00                         
      ldy  #$9B                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  #$0A                         
      ldx  #$17                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$24                         
      ldy  #$90                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  #$09                         
      ldx  #$21                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$00                         
      ldy  #$3C                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  #$0A                         
      ldx  #$32                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$00                         
      ldy  #$C0                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  #$08                         
      ldx  #$2A                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$70                         
      ldy  #$17                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  #$09                         
      ldx  #$45                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$00                         
      ldy  #$28                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      lda  #$09                         
      ldx  #$3C                         
      ldy  #$70                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$00                         
      ldx  #$00                         
      ldy  #$30                         
      jsr  $FFD5                        // Routine: Load the Ram from a device
      jsr  W5D3D                        
      lda  W50C1                        
      sta  W716B                        
      lda  #$01                         
      sta  W721C                        
      jsr  W621F                        
      lda  #$04                         
      jsr  $9802                        
      rts                               

      noop $41,x                        // Pointer: DATA current element address
      cli                               
      eor  #$2F                         
      lsr  $4F,x                        // Scratch area
      eor  #$43                         
      eor  $54                          // Vector of jump fusion
      eor  ($58,x)                      // Scratch for numeric operation
      eor  #$2F                         
      lsr  $4F,x                        // Scratch area
      sre  ($54,x)                      // Vector of jump fusion
      eor  ($58,x)                      // Scratch for numeric operation
      eor  #$2F                         
      noop $49,x                        // Pointer: variable for the FOR..NEXT
      noop $4C,x                        // Scratch area BASIC pointer
      eor  $54                          // Vector of jump fusion
      eor  ($58,x)                      // Scratch for numeric operation
      eor  #$2F                         
      eor  #$4E                         
      sre  ($54),y                      // Vector of jump fusion
      noop $41,x                        // Pointer: DATA current element address
      cli                               
      eor  #$2F                         
      eor  $4E                          // Scratch area
      noop $54                          // Vector of jump fusion
      eor  ($58,x)                      // Scratch for numeric operation
      eor  #$2F                         
      eor  W5353+2                      
      eor  #$43                         
      noop $41,x                        // Pointer: DATA current element address
      cli                               
      eor  #$2F                         
      sre  ($50),y                      // Scratch area
      jam                               // Illegal instruction
      eor  #$54                         
      eor  ($58,x)                      // Scratch for numeric operation
      eor  #$2F                         
      sre  ($48,x)                      // Pointer: BASIC current variable data
      eor  ($52,x)                      // Scratch area
W704E:
      lda  W7214                        
      asl                               
      asl                               
      asl                               
      tax                               
      ldy  #$00                         
W7057:
      lda  $07C2,y                      // Video matrix (25*40)
      sta  W71D3,x                      
      lda  $07E0,y                      // Video matrix (25*40)
      sta  W71F3,x                      
      inx                               
      iny                               
      cpy  #$07                         
      bne  W7057                        
      rts                               

W706A:
      lda  #$01                         
      ldy  #$72                         
      ldx  #$1E                         
      jsr  $FFBD                        // Routine: Set file name
      lda  #$0F                         
      ldx  #$08                         
      ldy  #$0F                         
      jsr  $FFBA                        // Routine: Set primary, secondary and logical addresses
      jsr  $FFC0                        // Routine: Open a logical file
      lda  #$0F                         
      jsr  $FFC3                        // Routine: Close a specified logical file
      rts                               

W7085:
      lda  #$E8                         
      sta  W7169                        
W708A:
      inc  W7169                        
      lda  W7169                        
      cmp  #$EC                         
      beq  W70AB                        
      sta  $07FB                        // Pointer to data sprites
      sta  $07FC                        // Pointer to data sprites
      sta  $07FD                        // Pointer to data sprites
      sta  $07FE                        // Pointer to data sprites
      sta  $07FF                        // Pointer to data sprites
      ldx  #$80                         
      jsr  W4101                        
      jmp  W708A                        

W70AB:
      lda  #$00                         
      sta  $D015                        // Sprites Abilitator
      rts                               

W70B1:
      ldx  W7214                        
      lda  W7223,x                      
      beq  W70BA                        
      rts                               

W70BA:
      lda  $07C3                        // Video matrix (25*40)
      cmp  #$6D                         
      bcs  W70C2                        
      rts                               

W70C2:
      lda  W71CF,x                      
      clc                               
      adc  #$01                         
      sta  W71CF,x                      
      sta  W7223,x                      
      tax                               
      lda  #$C8                         
      sta  $0798,x                      // Video matrix (25*40)
      lda  #$04                         
      jsr  W44CF                        
      rts                               

      jam                               // Illegal instruction
      jsr  W4543+1                      
      sre  ($20,x)                      // Transient strings stack
      lsr  W4D55                        
      eor  $53,x                        // Scratch area
      noop $20                          // Transient strings stack
      rla  W5020,y                      
      eor  ($44,x)                      // Vector: INPUT routine
      jsr  W494F+1                      
      sre  ($4B,x)                      // Scratch area BASIC pointer
      eor  $44                          // Vector: INPUT routine
      jsr  W5054+1                      
      jsr  W5244+2                      
      sre  $004D                        // Accumulator for the simbols compare
      asl  $3271,x                      
      jam                               // Illegal instruction
      jsr  W444C                        
      eor  ($20,x)                      // Transient strings stack
      sre  W4C4B                        
      eor  ($4E,x)                      // Scratch area
      noop $20                          // Transient strings stack
      rla  W531E+2,y                    
      eor  $45                          // BASIC current variable name
      jsr  W4649                        
      jsr  W4543+1                      
      sre  ($54),y                      // Vector of jump fusion
      and  W5520,x                      
      bvc  W711E                        
W711E:
      anc  #$71                         // Unusual operation
      noop $2032,x                      
      sre  ($4D,x)                      // Accumulator for the simbols compare
      bvc  W7146+1                      
      rla  ($31,x)                      // Pointer: BASIC ending arrays
      and  ($00),y                      
      lsr  W4670+1                      
      jam                               // Illegal instruction
      jsr  W4E42                        
      eor  $20                          // Transient strings stack
      sre  ($52,x)                      // Scratch area
      eor  ($53,x)                      // Scratch area
      pha                               
      rla  $20,x                        // Transient strings stack
      rla  W4920,y                      
      lsr  $20                          // Transient strings stack
      eor  W5343+2,y                    
      jsr  W4853+1                      
W7146:
      eor  $4E                          // Scratch area
W7148:
      brk                               
W7149:
      brk                               
W714A:
      brk                               
W714B:
      brk                               
W714C:
      brk                               
W714D:
      brk                               
W714E:
      brk                               
W714F:
      brk                               
W7150:
      brk                               
W7151:
      brk                               
W7152:
      brk                               
      brk                               
      brk                               
      brk                               
      brk                               
      brk                               
      brk                               
      brk                               
      brk                               
      brk                               
W715C:
      brk                               
W715D:
      brk                               
W715E:
      slo  ($00,x)                      // Undocument command
W7160:
      brk                               
W7161:
      brk                               
      brk                               
W7163:
      brk                               
W7164:
      brk                               
W7165:
      brk                               
W7166:
      jam                               // Illegal instruction
W7167:
      brk                               
      brk                               
W7169:
      brk                               
W716A:
      brk                               
W716B:
      brk                               
W716C:
      brk                               
W716D:
      brk                               
W716E:
      brk                               
W716F:
      brk                               
W7170:
      brk                               
W7171:
      brk                               
W7172:
      brk                               
      brk                               
      brk                               
W7175:
      noop                              // Undocument command
W7176:
      jam                               // Illegal instruction
W7177:
      jsr  W5452+1                      
      eor  ($20,x)                      // Transient strings stack
W717C:
      lsr  $49,x                        // Pointer: variable for the FOR..NEXT
W717E:
      noop $45                          // BASIC current variable name
      sre  $312B                        
      sec                               
W7184:
      brk                               
W7185:
      sax  $71,y                        // Pointer: cassette buffer
W7187:
      noop $32                          // Pointer: BASIC ending arrays
      jsr  W5452+1                      
W718C:
      eor  ($20,x)                      // Transient strings stack
W718E:
      lsr  $49,x                        // Pointer: variable for the FOR..NEXT
W7190:
      noop $45                          // BASIC current variable name
      sre  $312B                        
W7195:
      and  $A900,y                      // BASIC ROM
W7198:
      adc  ($6E),y                      // Floating point accumulator #2: Sign
      jam                               // Illegal instruction
      jsr  W5452+1                      
W719E:
      eor  ($20,x)                      // Transient strings stack
W71A0:
      lsr  $49,x                        // Pointer: variable for the FOR..NEXT
      noop $45                          // BASIC current variable name
W71A4:
      sre  $322B                        
W71A7:
      bmi  W71A9                        
W71A9:
      las  $7871,y                      
      jam                               // Illegal instruction
      jsr  W5452+1                      
      eor  ($20,x)                      // Transient strings stack
      lsr  $49,x                        // Pointer: variable for the FOR..NEXT
      noop $45                          // BASIC current variable name
W71B6:
      sre  $0004                        // Jump Vector: real-integer conversion
W71B9:
      brk                               
W71BA:
      brk                               
W71BB:
      isb  $0000,x                      // Undocument command
W71BE:
      brk                               
      ora  ($02,x)                      
      noop $08                          // Flag: search the quotation marks at the end of one string
      bpl  W71E4+1                      
      rti                               

W71C6:
      noop #$00                         // Undocument command
W71C8:
      brk                               
W71C9:
      brk                               
W71CA:
      brk                               
W71CB:
      brk                               
W71CC:
      brk                               
W71CD:
      brk                               
W71CE:
      brk                               
W71CF:
      sre  ($52,x)                      // Scratch area
      eor  ($53,x)                      // Scratch area
W71D3:
      pha                               
      rla  $20,x                        // Transient strings stack
      jmp  W5843+1                      

      jsr  W4B4E+1                      
      jmp  W4E3F+2                      

      noop $20                          // Transient strings stack
      rla  W4920,y                      
W71E4:
      lsr  $20                          // Transient strings stack
      lsr  W544D+2                      
      jsr  W4520                        
      jam                               // Illegal instruction
      eor  ($53,x)                      // Scratch area
      eor  $00                          
      asl  $72,x                        // Pointer: cassette buffer
W71F3:
      stx  $32,y                        // Pointer: BASIC ending arrays
      jsr  W444C                        
      eor  ($20,x)                      // Transient strings stack
      rla  ($30,x)                      // Pointer: BASIC starting arrays
      jsr  $203B                        
      sre  ($52,x)                      // Scratch area
      eor  $44                          // Vector: INPUT routine
      eor  #$54                         
      jsr  W4F44+2                      
      jam                               // Illegal instruction
      jsr  W4543+1                      
      sre  ($54),y                      // Vector of jump fusion
      eor  #$4E                         
      eor  ($54,x)                      // Vector of jump fusion
W7212:
      eor  #$00                         
W7214:
      brk                               
W7215:
      brk                               
W7216:
      brk                               
W7217:
      brk                               
W7218:
      brk                               
W7219:
      brk                               
W721A:
      brk                               
W721B:
      brk                               
W721C:
      brk                               
W721D:
      brk                               
      eor  #$55                         
      lsr                               
W7221:
      brk                               
W7222:
      brk                               
W7223:
      bit  $0058                        // Scratch for numeric operation
W7226:
      rol  $72,x                        // Pointer: cassette buffer
      tax                               
      jam                               // Illegal instruction
      jsr  W4543+1                      
      sre  ($20,x)                      // Transient strings stack
      lsr  W4D55                        
      eor  $53,x                        // Scratch area
      noop $00                          // Undocument command
      noop $B472,x                      // BASIC ROM
      jam                               // Illegal instruction
      sre  ($52,x)                      // Scratch area
      eor  ($53,x)                      // Scratch area
      pha                               
      rol  $20,x                        // Transient strings stack
      jmp  W4144                        

      jsr  $3023                        
      jsr  $203B                        
      jam                               // Illegal instruction
      eor  $53                          // Scratch area
      eor  $54                          // Vector of jump fusion
      jsr  W4543+1                      
      sre  ($54),y                      // Vector of jump fusion
      rla  W531E+2                      
      sre  W5255                        
      sre  ($00,x)                      // Undocument command
      jmp  ($BE72)                      // BASIC ROM

      jam                               // Illegal instruction
      jsr  W5452+1                      
      eor  ($20,x)                      // Transient strings stack
      sre  W4C4B                        
      eor  ($4E,x)                      // Scratch area
      noop $00                          // Undocument command
      sty  $C872                        
      jam                               // Illegal instruction
      jsr  W5452+1                      
W7273:
      eor  ($20,x)                      // Transient strings stack
      sre  $41,x                        // Pointer: DATA current element address
      jmp  $204B                        

      rla  $2620,y                      
      jsr  W4157                        
      jmp  $204B                        

      sre  ($45),y                      // BASIC current variable name
      eor  ($55),y                      // Vector of jump fusion
      eor  $4E                          // Scratch area
      sre  ($45,x)                      // BASIC current variable name
      brk                               
      lax  $72                          // Pointer: cassette buffer
      jam                               // Illegal instruction
      jam                               // Illegal instruction
      jsr  W5046+1                      
      jam                               // Illegal instruction
      eor  #$4E                         
      noop $20,x                        // Transient strings stack
      and  ($34),y                      // Pointer: BASIC starting strings
      bit  $3432                        
      bit  W4C42                        
      eor  ($4E,x)                      // Scratch area
      asr  #$53                         // Unusual operation
      bit  $0031                        // Pointer: BASIC ending arrays
      cpy  $DC72                        
      jam                               // Illegal instruction
      sre  ($52,x)                      // Scratch area
      eor  ($53,x)                      // Scratch area
      pha                               
      and  $20,x                        // Transient strings stack
      bvc  W72FF+1                      
      eor  ($20,x)                      // Transient strings stack
      rla  W5020,y                      
      eor  $4C,x                        // Scratch area BASIC pointer
      jmp  W5220                        

      noop $53,x                        // Scratch area
      jsr  W4441                        
      jam                               // Illegal instruction
      eor  $53                          // Scratch area
      sre  ($20),y                      // Transient strings stack
      sre  W4646                        
      brk                               
      sbc  ($72),y                      // Pointer: cassette buffer
      inc  $32                          // Pointer: BASIC ending arrays
      jsr  W4C4F+1                      
      eor  ($20,x)                      // Transient strings stack
      rla  W4720,y                      
      sre  W4F53+1                      
      jsr  W5452+1                      
      eor  ($52,x)                      // Scratch area
      noop $30,x                        // Pointer: BASIC starting arrays
      jsr  $2820                        
      eor  ($46,x)                      // BASIC current variable name
      noop $45,x                        // BASIC current variable name
      jam                               // Illegal instruction
      jsr  W494B                        
      jmp  $294C                        

      brk                               
      anc  #$73                         // Unusual operation
      beq  W7327                        
      jsr  W444C                        
      cli                               
      jsr  W4857                        
      sre  $3B20                        
W72FF:
      jsr  W69A8+1                      
      sta  W4B7D                        
      jmp  W57D3                        

W7308:
      lda  #$0C                         
      ldx  #$26                         
W730C:
      sta  $DA08,x                      // Color RAM
      sta  $DA30,x                      // Color RAM
      sta  $DA58,x                      // Color RAM
      sta  $DA80,x                      // Color RAM
      sta  $DAA8,x                      // Color RAM
      sta  $DAD0,x                      // Color RAM
      sta  $DAF8,x                      // Color RAM
      dex                               
      bne  W730C                        
      jmp  W445D                        

W7327:
      jsr  W414D                        
      lsr  W4A00                        
      rra  ($04),y                      // Jump Vector: real-integer conversion
      rla  ($20),y                      // Transient strings stack
      jam                               // Illegal instruction
      eor  $51                          // Scratch area
      jsr  W5241+2                      
      eor  ($53,x)                      // Scratch area
      pha                               
      and  $3B20,y                      
      jsr  W4F4D+1                      
      jsr  W4F4D                        
      jam                               // Illegal instruction
      eor  $20                          // Transient strings stack
      eor  W4E44+1                      
      brk                               
      pla                               
      rra  ($0E),y                      // Data type: case 0x80=Intero, case 0x00=Reale
      rla  ($20),y                      // Transient strings stack
      jmp  W4144                        

      jsr  W554E                        
      eor  W4154                        
      cli                               
      bit  $2058                        
      rla  W4720,y                      
      eor  $54                          // Vector of jump fusion
      jsr  W4F41+2                      
      eor  $4E,x                        // Scratch area
      noop $00,x                        // Undocument command
      noop #$73                         // Undocument command
      clc                               
      rla  ($20),y                      // Transient strings stack
      noop $41,x                        // Pointer: DATA current element address
      cli                               
      jsr  $203B                        
      eor  $53,x                        // Scratch area
      eor  $20                          // Transient strings stack
      eor  ($53,x)                      // Scratch area
      jsr  W4E49                        
      noop $45                          // BASIC current variable name
      cli                               
      brk                               
      ldy  #$73                         
      jam                               // Illegal instruction
      rla  ($20),y                      // Transient strings stack
      jmp  W4144                        

      jsr  $3123                        
      bmi  W73BE+1                      
      jsr  $203B                        
      jam                               // Illegal instruction
      jmp  W4E3F+2                      

      asr  #$20                         // Unusual operation
      sre  W5454+1                      
      jsr  $2041                        
      eor  W4E3F+2                      
      brk                               
      lda  $2C73,x                      
W73A3:
      rla  ($20),y                      // Transient strings stack
      sre  ($54),y                      // Vector of jump fusion
      eor  ($20,x)                      // Transient strings stack
      noop $41,x                        // Pointer: DATA current element address
      cli                               
      eor  #$53                         
      bit  $2058                        
      rla  W4F1F+1,y                    
      lsr  W531E+2                      
      sre  ($52,x)                      // Scratch area
      eor  $45                          // BASIC current variable name
      lsr  $DF00                        
W73BE:
      rra  ($36),y                      // Pointer: strings for auxiliari programs
      rla  ($20),y                      // Transient strings stack
      lsr                               
      eor  $2050                        
      sre  ($54),y                      // Vector of jump fusion
      eor  ($52,x)                      // Scratch area
      noop $30,x                        // Pointer: BASIC starting arrays
      jsr  $203B                        
      sre  $4F                          // Scratch area
      noop $4F,x                        // Scratch area
      jsr  W4546+1                      
      noop $20,x                        // Transient strings stack
      jam                               // Illegal instruction
      eor  $41                          // Pointer: DATA current element address
      noop $59                          // Scratch for numeric operation
      and  ($00,x)                      
      jam                               // Illegal instruction
      noop $40,x                        // DATA current line number
      rla  ($43),y                      // Vector: INPUT routine
      jam                               // Illegal instruction
      eor  ($53,x)                      // Scratch area
      pha                               
      and  W4A20,y                      
      sre  ($52),y                      // Scratch area
      jsr  W4152+1                      
      lsr  $53,x                        // Scratch area
      sre  ($4F,x)                      // Scratch area
      jsr  $203B                        
      sre  ($41),y                      // Pointer: DATA current element address
      lsr  $45,x                        // BASIC current variable name
      jsr  W4353                        
      sre  W4552                        
      brk                               
      plp                               
      noop $4A,x                        // Pointer: variable for the FOR..NEXT
      rla  ($20),y                      // Transient strings stack
      lsr                               
      sre  ($52),y                      // Scratch area
      jsr  W5942                        
      eor  $42                          // Pointer: DATA current element address
      eor  $2045,y                      
      rla  W4320,y                      
      pha                               
      eor  $43                          // Vector: INPUT routine
      asr  #$20                         // Unusual operation
      lsr  $4F                          // Scratch area
      jam                               // Illegal instruction
      jsr  W4948                        
      sre  $48                          // Pointer: BASIC current variable data
      jsr  W4353                        
      sre  $0052                        // Scratch area
      lsr  W5473+1                      
      rla  ($20),y                      // Transient strings stack
      eor  #$4E                         
      sre  ($20,x)                      // Transient strings stack
      lsr  W4D55                        
      sre  $4F                          // Scratch area
      lsr  $3B20                        
      jsr  W4E3F+2                      
      sre  W4853+1                      
      eor  $52                          // Scratch area
      jsr  W4E4F                        
      eor  $20                          // Transient strings stack
      jam                               // Illegal instruction
      eor  #$54                         
      sre  ($20),y                      // Transient strings stack
      eor  #$54                         
      brk                               
      rra  ($74),y                      // CHRGET (Introduce a char) subroutine
      lsr  $2033,x                      
      jmp  W4144                        

      jsr  W554E                        
      eor  W4F47                        
      lsr  $3B20                        
      jsr  W4552+1                      
      eor  $20                          // Transient strings stack
      eor  #$46                         
      jsr  W4C40+1                      
      jmp  W5020                        

      jmp  W5941                        

      eor  $52                          // Scratch area
      sre  ($00),y                      // Undocument command
      sta  W6873+1,y                    
      rla  ($20),y                      // Transient strings stack
      sre  ($4D,x)                      // Accumulator for the simbols compare
      bvc  W749C                        
      lsr  W4D55                        
      bvc  W74CB+2                      
      eor  $3B20,y                      
      jsr  W4147+1                      
      lsr  $45,x                        // BASIC current variable name
      jsr  W4941+1                      
      noop $20,x                        // Transient strings stack
      noop $48,x                        // Pointer: BASIC current variable data
      eor  $20                          // Transient strings stack
      jam                               // Illegal instruction
      eor  #$47                         
      jsr  W4E55                        
      brk                               
      ldy  W7273+1,x                    
W749C:
      rla  ($20),y                      // Transient strings stack
      jmp  W4541+1                      

      eor  ($20),y                      // Transient strings stack
      sre  $41                          // Pointer: DATA current element address
      eor  W4E44+1                      
      noop $20                          // Transient strings stack
      rla  W4920,y                      
      lsr  $20                          // Transient strings stack
      sre  ($4F),y                      // Scratch area
      bit  W4120                        
      jmp  $204C                        

      noop $4F                          // Scratch area
      lsr  $0045                        // BASIC current variable name
      noop $7C74,x                      
      rla  ($20),y                      // Transient strings stack
      lsr                               
      eor  $2050                        
      sre  ($54),y                      // Vector of jump fusion
      eor  ($52,x)                      // Scratch area
      noop $31,x                        // Pointer: BASIC ending arrays
W74CB:
      jsr  $203B                        
      eor  $4C                          // Scratch area BASIC pointer
      sre  ($45),y                      // BASIC current variable name
      jsr  W454D+1                      
      cli                               
      noop $20,x                        // Transient strings stack
      sre  $55                          // Vector of jump fusion
      eor  $E200,y                      
      noop $86,x                        // CHRGET (Introduce a char) subroutine
      rla  ($3B),y                      // BASIC precedent line number
      brk                               
      noop $74,x                        // CHRGET (Introduce a char) subroutine
      bcc  W7517+2                      
      pha                               
      eor  W4550,y                      
      jam                               // Illegal instruction
      jsr  W444C                        
      eor  ($20,x)                      // Transient strings stack
      rol  $35,x                        // Pointer: strings for auxiliari programs
      rla  ($00),y                      // Undocument command
      brk                               
      adc  $9A,x                        // Output device (CMD=3)
      rla  ($20),y                      // Transient strings stack
      sre  ($4D,x)                      // Accumulator for the simbols compare
      bvc  W751D                        
      rla  ($34,x)                      // Pointer: BASIC starting strings
      brk                               
      bit  $75                          // CHRGET (Introduce a char) subroutine
      ldy  $33                          // Pointer: BASIC starting strings
      jsr  W4E42                        
      eor  $20                          // Transient strings stack
      pha                               
      eor  W5250,y                      
      eor  $47                          // Pointer: BASIC current variable data
      jsr  $203B                        
      eor  #$46                         
      jsr  W4F4D+1                      
W7517:
      jsr  W4F41+2                      
      lsr  W5254                        
W751D:
      sre  $204C                        
      asr  #$45                         // Unusual operation
      eor  $3400,y                      
      adc  $AE,x                        // Addresses of Tape end/Program end
      rla  ($20),y                      // Transient strings stack
      jmp  W4144                        

      jsr  W4E3F+2                      
      noop $??,x                        // Undocument command
