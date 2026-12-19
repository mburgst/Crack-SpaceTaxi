DemoStageIO:
    php
    sei
    lda $01
    pha
    lda #$34
    sta $01
    ldx #DemoIOSegmentLength-1
DemoStageCopy:
    lda Stream_demo_io_part0,x
    sta $0600,x
    lda Stream_demo_io_part1,x
    sta $0600+DemoIOSegmentLength,x
    lda Stream_demo_io_part2,x
    sta $0600+DemoIOSegmentLength*2,x
    lda Stream_demo_io_part3,x
    sta $0600+DemoIOSegmentLength*3,x
    lda Stream_demo_io_part4,x
    sta $0600+DemoIOSegmentLength*4,x
    lda Stream_demo_io_part5,x
    sta $0600+DemoIOSegmentLength*5,x
    lda Stream_demo_io_part6,x
    sta $0600+DemoIOSegmentLength*6,x
    lda Stream_demo_io_part7,x
    sta $0600+DemoIOSegmentLength*7,x
    dex
    bpl DemoStageCopy
    pla
    sta $01
    plp
    rts
.cerror DemoIOSegmentLength > 128, "Demo stream staging loop needs segments <=128 bytes"
.cerror 8*DemoIOSegmentLength > $1f8, "Packed demo I/O staging overlaps sprite pointers"
