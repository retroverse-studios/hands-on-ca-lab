; This cartridge's own routines for the fixed slice. Only what must run
; while cartridge RAM is in the window goes here.

; CaPutRow: the twelve bytes at CAROW to a row of the picture.
; CaBlankRow: twelve zeros to it.
; Y = 79 - the row. Use A, X and wp. About 380 cycles.
        SUBROUTINE
CaBlankRow
        sec
        bcs .go
CaPutRow
        clc
.go     lda #RAM_PIC
        sta $3E
        ldx #11
.l      lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        lda #0
        bcs .z                  ; nothing in the loop changes the carry
        lda CAROW,x
.z      sta (wp),y
        dex
        bpl .l
        lda curslice
        sta $3F
        rts

; CaMask: one byte of the picture, changed in place: kept where g1 has a 1,
; then g2 put in. X = the strip, 0 to 11. Y = 79 - the row, and is kept.
        SUBROUTINE
CaMask  lda ColWLo,x
        sta wp
        lda ColWHi,x
        and #$FB                ; the read port
        sta wp+1
        lda #RAM_PIC
        sta $3E
        lda (wp),y
        and g1
        ora g2
        tax
        lda wp+1
        ora #$04                ; the write port
        sta wp+1
        txa
        sta (wp),y
        lda curslice
        sta $3F
        rts

; The Sandpile's grains: 32 rows of 32 cells, a byte a cell, in RAM bank
; SP_BANK. Row r is at offset r * 32, so a row never crosses a page.
; SpPtr: wp = where row X is read. Uses A.
        SUBROUTINE
SpPtr   txa
        lsr
        lsr
        lsr
        ora #$F0
        sta wp+1
        txa
        and #7
        asl
        asl
        asl
        asl
        asl
        sta wp
        rts

; SpRd: A = the grains in row X, column Y. Changes X.
SpRd    jsr SpPtr
        lda #SP_BANK
        sta $3E
        lda (wp),y
        ldx curslice
        stx $3F
        rts

; SpWr: A to row X, column Y. Changes X.
SpWr    pha
        jsr SpPtr
        lda wp+1
        ora #$04
        sta wp+1
        lda #SP_BANK
        sta $3E
        pla
        sta (wp),y
        ldx curslice
        stx $3F
        rts

; SpFind: Y = the first column of row X, from column Y on, that holds four
; grains or more. 32 if none does. Changes X.
        SUBROUTINE
SpFind  jsr SpPtr
        lda #SP_BANK
        sta $3E
.l      lda (wp),y
        cmp #4
        bcs .f
        iny
        cpy #32
        bne .l
.f      ldx curslice
        stx $3F
        rts

; SpFillRow: row X from the eight bytes at CAROW+2, two bits a cell, the
; first cell in the highest bits. Uses g1. About 14 ticks.
        SUBROUTINE
SpFillRow
        jsr SpPtr
        lda wp+1
        ora #$04
        sta wp+1
        lda #SP_BANK
        sta $3E
        ldy #0
        ldx #0
.b      lda CAROW+2,x
        sta g1
        REPEAT 4
        lda #0
        asl g1
        rol
        asl g1
        rol
        sta (wp),y
        iny
        REPEND
        inx
        cpx #8
        bne .b
        lda curslice
        sta $3F
        rts

; Sparks' cells: for each of 32 rows, six bytes of lit cells at offset
; row * 8 of RAM bank SP_BANK, and six of cells lit or faded a page above.
; BbRow: row X / 8 into CAROW: the lit cells, then the lit or faded.
; X = the row times 8. Changes A, X and Y.
        SUBROUTINE
BbRow   lda #SP_BANK
        sta $3E
        ldy #0
.a      lda $F000,x
        sta CAROW,y
        lda $F100,x
        sta CAROW+6,y
        inx
        iny
        cpy #6
        bne .a
        lda curslice
        sta $3F
        rts

; BbPut: a row's new cells. Lit: the six bytes at BBNEW. Lit or faded:
; those and the six at BBC. X = the row times 8. Changes A, X and Y.
        SUBROUTINE
BbPut   lda #SP_BANK
        sta $3E
        ldy #0
.a      lda BBNEW,y
        sta $F400,x
        ora BBC,y
        sta $F500,x
        inx
        iny
        cpy #6
        bne .a
        lda curslice
        sta $3F
        rts

; Wire's cells: for each of 32 rows, at offset row * 8 of RAM bank SP_BANK,
; six bytes of heads, six of tails a page above, and six of wire (every
; cell that is not empty) a page above that.
; WwRow: a row into CAROW (heads), CAROW+6 (tails) and WWW (wire).
; X = the row times 8. Changes A, X and Y.
        SUBROUTINE
WwRow   lda #SP_BANK
        sta $3E
        ldy #0
.a      lda $F000,x
        sta CAROW,y
        lda $F100,x
        sta CAROW+6,y
        lda $F200,x
        sta WWW,y
        inx
        iny
        cpy #6
        bne .a
        lda curslice
        sta $3F
        rts

; WwPut: a row from BBNEW (heads), BBC (tails) and WWW (wire).
; X = the row times 8. Changes A, X and Y.
        SUBROUTINE
WwPut   lda #SP_BANK
        sta $3E
        ldy #0
.a      lda BBNEW,y
        sta $F400,x
        lda BBC,y
        sta $F500,x
        lda WWW,y
        sta $F600,x
        inx
        iny
        cpy #6
        bne .a
        lda curslice
        sta $3F
        rts

; Forest fire's cells: for each of 32 rows, at offset row * 8 of RAM bank
; SP_BANK, six bytes of burning cells and six of trees a page above. Whole
; rows go through BbRow and WwPut. These two change one cell.
; FfGrow: a tree in the cell, if it is empty. X = the row times 8 plus the
; cell's byte, A = its bit. CAROW is left 0 if it was not empty. Changes A.
        SUBROUTINE
FfGrow  sta CAROW
        lda #SP_BANK
        sta $3E
        lda $F000,x
        ora $F100,x
        and CAROW
        beq .ok
        lda #0
        sta CAROW
        beq .out
.ok     lda $F100,x
        ora CAROW
        sta $F500,x
.out    lda curslice
        sta $3F
        rts

; FfStrike: the cell alight, if it is a tree. X and A as FfGrow. CAROW is
; left 0 if it was not a tree. Changes A.
        SUBROUTINE
FfStrike
        sta CAROW
        lda #SP_BANK
        sta $3E
        lda $F100,x
        and CAROW
        bne .ok
        sta CAROW
        beq .out
.ok     eor $F100,x             ; the tree's bit off
        sta $F500,x
        lda $F000,x
        ora CAROW
        sta $F400,x
.out    lda curslice
        sta $3F
        rts

; CaBar: the same change to one strip of the picture in rows 0 to 63: each
; byte kept where g1 has a 1, then g2 put in. X = the strip, 0 to 11.
; Uses A, Y, wp and the two bytes at CAROW.
        SUBROUTINE
CaBar   lda ColWLo,x
        sta wp
        sta CAROW
        lda ColWHi,x
        sta wp+1
        and #$FB                ; the read port
        sta CAROW+1
        lda #RAM_PIC
        sta $3E
        ldy #79
.l      lda (CAROW),y
        and g1
        ora g2
        sta (wp),y
        dey
        cpy #16
        bcs .l
        lda curslice
        sta $3F
        rts
