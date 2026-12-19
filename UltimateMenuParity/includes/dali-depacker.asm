;
; (c) Copyright 2021 by Tobias Bindhammer. All rights reserved.
;
; Redistribution and use in source and binary forms, with or without
; modification, are permitted provided that the following conditions are met:
;     * Redistributions of source code must retain the above copyright
;       notice, this list of conditions and the following disclaimer.
;     * Redistributions in binary form must reproduce the above copyright
;       notice, this list of conditions and the following disclaimer in the
;       documentation and/or other materials provided with the distribution.
;     * The name of its author may not be used to endorse or promote products
;       derived from this software without specific prior written permission.
;
; THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
; ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
; WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
; DISCLAIMED. IN NO EVENT SHALL <COPYRIGHT HOLDER> BE LIABLE FOR ANY
; DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
; (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
; ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
; (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
; SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
;



LZ_BITS_LEFT		= 1
INPLACE			= 0
CONFIG_ZP_ADDR		= $f0

lz_bits			= CONFIG_ZP_ADDR + 0		;1 byte
lz_dst			= CONFIG_ZP_ADDR + 1		;2 byte
lz_src			= CONFIG_ZP_ADDR + 3		;2 byte
lz_len_hi		= CONFIG_ZP_ADDR + 5		;1 byte







DaliDepack:
			stx <lz_src + 0
			sta <lz_src + 1

			ldy #$00			;needs to be set in any case, also plain decomp enters here
			sty Dali_offset_lo + 1		;initialize offset with $0000
			sty Dali_offset_hi + 1
			lda #$01
			sec				;needs to be set, is set after send_byte but not if entering via link_decomp
			bcs Dali_start_depack		;start with a literal, X = 0, still annoying

			;------------------
			;SELDOM STUFF
			;------------------
Dali_inc_src_lit
			inc lz_src + 1
			bcs Dali_inc_src_lit_
Dali_dst_inc
			inc <lz_dst + 1
			bcs Dali_dst_inc_
Dali_clc
			clc
			bcc Dali_clc_back
Dali_cp_page						;if we enter from a literal, we take care that x = 0 (given after loop run, after length fetch, we force it to zero by tax here), so that we can distinguish the code path later on. If we enter from a match x = $b0 (elias fetch) or >lz_dst_hi + 1, so never zero.
			txa
Dali_cp_page_						;a is already 0 if entered here
			dec <lz_len_hi
			bne +
			jsr Dali_lenchk_dis
+
			tax				;check a/x
			beq Dali_l_page			;do another page
			tya				;if entered from a match, x is anything between $01 and $ff due to inx stx >lz_dst + 1, except if we would depack to zp on a wrap around?
			beq Dali_m_page			;as Y = 0 and A = 0 now, we can skip the part that does Y = A xor $ff

			;------------------
			;LITERAL
			;------------------
-
			asl lz_bits			;fetch payload bit
			rol				;can also moved to front and executed once on start
Dali_literal
			asl lz_bits			;fetch payload bit
			bcc -
+
			bne +
Dali_start_depack
			jsr Dali_refill_bits
			beq Dali_cp_page_		;handle special case of length being $xx00
+
			tax
Dali_l_page
Dali_cp_lit						;XXX TODO copy with Y += 1 but have lz_src + 0 eor #$ff in x and countdown x, so that lz_src + 1 can be incremented in time?
			lda (lz_src),y			;/!\ Need to copy this way, or we run into danger to copy from an area that is yet blocked by barrier, this totally sucks, loading in order reveals that
			sta (lz_dst),y

			inc <lz_src + 0
			beq Dali_inc_src_lit
Dali_inc_src_lit_
			inc <lz_dst + 0
			beq Dali_dst_inc
Dali_dst_inc_
			dex
			bne Dali_cp_lit

			;XXX TODO could be transformed to a lda #1, woudl even save more :-(
Dali_set1		lda #$01			;next page to copy, either enabled or disabled (bcc/nop #imm/bcs)

			;------------------
			;NEW OR OLD OFFSET
			;------------------
							;XXX TODO fetch length first and then decide if literal, match, repeat? But brings our checks for last bit to the end? need to check then on typebit? therefore entry for fetch is straight?
							;in case of type bit == 0 we can always receive length (not length - 1), can this used for an optimization? can we fetch length beforehand? and then fetch offset? would make length fetch simpler? place some other bit with offset?
			;lda #$01			;was A = 0, C = 1 -> A = 1 with rol, but not if we copy literal this way
			asl lz_bits
			bcs Dali_match			;either match with new offset or old offset

			;------------------
			;REPEAT LAST OFFSET
			;------------------
Dali_repeat
			asl lz_bits
			bcs +
-
			asl lz_bits			;fetch payload bit
			rol				;can also moved to front and executed once on start
			asl lz_bits			;cheaper with 2 branches, as initial branch to Dali_literal therefore is removed
			bcc -
+
			bne +
			jsr Dali_refill_bits		;fetch more bits
			beq Dali_cp_page			;handle special case of length being $xx00
+
			sbc #$01			;subtract 1, will be added again on adc as C = 1
Dali_match_big						;we enter with length - 1 here from normal match
			eor #$ff
			tay
Dali_m_page
			eor #$ff			;restore A
Dali_match_len2
			adc <lz_dst + 0			;add length
			sta <lz_dst + 0
			bcs Dali_clc			;/!\ branch happens very seldom, if so, clear carry, XXX TODO if we would branch to * + 3 and we use $18 as lz_dst, we have our clc there :-( but we want zp usage to be configureable
			dec <lz_dst + 1			;subtract one more in this case
Dali_clc_back
Dali_offset_lo		sbc #$00			;carry is cleared, subtract (offset + 1)
			sta Dali_msrcr + 0
			lax <lz_dst + 1
Dali_offset_hi		sbc #$00
			sta Dali_msrcr + 1
Dali_cp_match						;XXX TODO if repeated offset: add literal size to Dali_msrcr and done?
Dali_msrcr = * + 1
			lda $beef,y
			sta (lz_dst),y
			iny
			bne Dali_cp_match
			inx
			stx <lz_dst + 1			;cheaper to get lz_dst + 1 into x than lz_dst + 0 for upcoming compare

Dali_set2		lda #$01

			;------------------
			;ENTRY POINT DEPACKER
			;------------------
Dali_start_over
			;lda #$01			;we fall through this check on entry and start with literal
			asl lz_bits
			bcc Dali_literal

			;------------------
			;MATCH
			;------------------
Dali_match
			asl lz_bits
			bcs +
-
			asl lz_bits			;fetch payload bit
			rol				;add bit to number
			asl lz_bits			;fetch control bit
			bcc -				;not yet done, fetch more bits
+
			bne +				;last bit or bitbuffer empty? fetched 1 to 4 bits now
			jsr Dali_refill_bits		;refill bitbuffer
			beq Dali_eof			;so offset was $100 as lowbyte is $00, only here 4-8 bits are fetched
+
			sbc #$01			;subtract 1, elias numbers range from 1..256, we need 0..255
			lsr				;set bit 15 to 0 while shifting hibyte
			sta Dali_offset_hi + 1		;hibyte of offset

			lda (lz_src),y			;fetch another byte directly, same as refill_bits...
			ror				;and shift -> first bit for lenth is in carry, and we have %0xxxxxxx xxxxxxxx as offset
			sta Dali_offset_lo + 1		;lobyte of offset

			inc <lz_src + 0			;postponed, so no need to save A on next_page call
			beq Dali_inc_src_match
Dali_inc_src_match_
			lda #$01			;fetch new number, start with 1
			bcs Dali_match_big		;length = 1, do it the very short way
-
			asl lz_bits			;fetch more bits
			rol
			asl lz_bits
			bcc -
			bne Dali_match_big
			jsr Dali_refill_bits		;fetch remaining bits
			bcs Dali_match_big		;lobyte != 0? If zero, fall through


			;------------------
			;SELDOM STUFF
			;------------------
Dali_inc_src_refill
			inc lz_src + 1
			bne Dali_inc_src_refill_
Dali_inc_src_match
			inc lz_src + 1
			bne Dali_inc_src_match_

			;------------------
			;ELIAS FETCH
			;------------------
Dali_refill_bits
			tax				;save bits fetched so far
			lda (lz_src),y			;fetch another lz_bits byte from stream
			rol
			sta <lz_bits
			inc <lz_src + 0 		;postponed pointer increment, so no need to save A on next_page call
			beq Dali_inc_src_refill
Dali_inc_src_refill_
			txa				;restore fetched bits, also postponed, so A can be trashed on lz_inc_src above
			bcs Dali_lend			;last bit fetched?
Dali_get_loop
			asl lz_bits			;fetch payload bit
Dali_length_16_
			rol				;shift in new payload bit
			bcs Dali_length_16		;first 1 drops out from lowbyte, need to extend to 16 bit, unfortunatedly this does not work with inverted numbers
Dali_length
			asl lz_bits			;fetch control bit
			bcc Dali_get_loop		;need more bits
			beq Dali_refill_bits		;buffer is empty, fetch new bits
Dali_lend						;was the last bit
			rts
Dali_length_16						;this routine happens very rarely, so we can waste cycles
			pha				;save so far received lobyte
			tya				;was lda #$01, but A = 0 + upcoming rol makes this also start with A = 1
			jsr Dali_length_16_		;get up to 7 more bits
			sta <lz_len_hi			;and save hibyte
			ldx #$b0
			lda #((Dali_cp_page - Dali_set1 - 2) & $ff)
			ldy #((Dali_cp_page - Dali_set2 - 2) & $ff)
			bne +
Dali_lenchk_dis
Dali_eof
			pha
			ldx #$a9
			lda #$01
			tay
+
			stx Dali_set1
			stx Dali_set2
			sta Dali_set1 + 1
			sty Dali_set2 + 1
			ldy #$00
			pla
			rts
