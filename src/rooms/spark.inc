; Sparks: Brian's Brain. A dark cell lights if exactly two of its eight
; neighbours are lit; a lit cell fades; a faded cell goes dark. 48 cells by
; 32, edges joined, worked out eight cells at a time. The rule book is
; sims/spark_model.py; docs/rooms/sparks.md is the spec.

B_W             = 48
B_H             = 32

; The steps, in BPH.
B_BEGIN         = 1             ; a planted spark, if there is one
B_EDGE          = 2             ; rows 31 and 0 counted, ready for row 0
B_COUNT         = 3             ; the row below counted
B_RULE          = 4             ; the row's new cells, and into memory
B_TOP           = 5             ; its upper row of dots
B_BOT           = 6             ; its lower row; on to the next row
B_LAY           = 7             ; a fresh field: a row of random cells
B_LTOP          = 8
B_LBOT          = 9
B_KNOB1         = 10            ; the knob line, a half at a time
B_KNOB2         = 11
B_LABEL         = 12            ; "GENERATIONS "

B_HOLD          = 13            ; a fresh field, held until the next frame

; The timer ticks each step needs: its longest, measured, and two more.
; The last can never be met, so that step waits for SparkInput.
SparkTicks .byte 0, 38, 33, 14, 24, 16, 20, 44, 16, 16, 32, 32, 32, 255
SparkLo .byte 0, <(SparkBegin-1), <(SparkEdge-1), <(SparkCount-1), <(SparkRule-1), <(SparkTop-1), <(SparkBot-1)
        .byte <(SparkLay-1), <(SparkTop-1), <(SparkLBot-1), <(SparkKnob1-1), <(SparkKnob2-1), <(SparkLabel-1)
SparkHi .byte 0, >(SparkBegin-1), >(SparkEdge-1), >(SparkCount-1), >(SparkRule-1), >(SparkTop-1), >(SparkBot-1)
        .byte >(SparkLay-1), >(SparkTop-1), >(SparkLBot-1), >(SparkKnob1-1), >(SparkKnob2-1), >(SparkLabel-1)

; A nibble with every bit doubled: a cell is two dots wide.
SparkDbl .byte $00,$03,$0C,$0F,$30,$33,$3C,$3F,$C0,$C3,$CC,$CF,$F0,$F3,$FC,$FF
SparkPrev .byte 5,0,1,2,3,4     ; the byte to the left of each byte of a row, and to the right
SparkNext .byte 1,2,3,4,5,0
SparkBit  .byte $80,$40,$20,$10,$08,$04,$02,$01

        SUBROUTINE
SparkInit
        lda #0
        sta BST
        sta BHELP
        sta BPH
        sta BDIRTY
        lda #$E1
        sta BSEED
        lda #$AC
        sta BSEED+1
        rts

        SUBROUTINE
SparkWork
        ldx BST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta BST
        jmp SparkFresh
.help   lda BHELP
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda BHELP
        ldx #HELP_SPARK
        jsr HelpStep
        inc BHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne .units
        jsr SparkInput
.units  ldx BPH
        lda INTIM               ; TIME_LEFT, with the step's own need
        bpl .t
        lda #0
.t      cmp SparkTicks,x
        bcc .out
        jsr .do
        jmp .units
.out    rts
.do     lda SparkHi,x
        pha
        lda SparkLo,x
        pha
        rts

; SparkFresh: a new random field. The frame count stirs the register.
        SUBROUTINE
SparkFresh
        lda BSEED
        eor frame
        sta BSEED
        ora BSEED+1
        bne .ok
        inc BSEED
.ok     lda #0
        sta BROW
        sta BGEN
        sta BGEN+1
        sta BPLANT
        sta BDIRTY
        lda #B_W/2
        sta BCX
        lda #B_H/2
        sta BCY
        lda #B_HOLD             ; laid from the next frame on
        sta BPH
        lda #$FF
        sta cur
        rts

; The controls, once a frame. The stick moves the cursor a cell a push, and
; goes on while it is held; fire plants a spark; RESET is a new field.
        SUBROUTINE
SparkInput
        lda btnNew
        and #$01
        bne SparkFresh
        lda BPH
        cmp #B_HOLD
        bne .nh
        lda #B_LAY
        sta BPH
.nh     cmp #B_LAY
        bcs .done               ; nothing else until the field is laid
        lda btnNew
        bpl .nf
        lda #1
        sta BPLANT
.nf     lda joyNew
        bne .move
        lda frame               ; held: a cell every four frames
        and #3
        bne .done
        lda joy
        beq .done
.move   lda joy
        bpl .nrt                ; bit 7: right
        lda BCX
        cmp #B_W-2              ; a spark is two cells wide
        bcs .nrt
        inc BCX
.nrt    bit joy
        bvc .nl                 ; bit 6: left
        lda BCX
        beq .nl
        dec BCX
.nl     lda joy
        and #$20                ; down
        beq .nd
        lda BCY
        cmp #B_H-1
        bcs .nd
        inc BCY
.nd     lda joy
        and #$10                ; up
        beq .nu
        lda BCY
        beq .nu
        dec BCY
.nu     jmp SparkCursor
.done   rts

        SUBROUTINE
SparkCursor
        lda BCY
        asl
        tay
        lda BCX
        asl
        jmp SetCursor

; 1: the start of a generation. A planted spark goes in first: two lit
; cells side by side under the cursor.
        SUBROUTINE
SparkBegin
        lda BDIRTY
        beq .plant
        lda #0                  ; the count of generations first
        sta BDIRTY
        lda #12
        sta tcol
        lda #ST_ROW
        sta trow
        lda BGEN+1
        jsr .two
        sta BTROW
        sty BTROW+1
        lda BGEN
        jsr .two
        sta BTROW+2
        sty BTROW+3
        lda #BTROW
        sta tptr
        lda #0
        sta tptr+1
        lda #4
        sta tlen
        jsr DrawStr
        STR SparkSBlank, 8
        rts
.two    pha                     ; A as two digits: A the high, Y the low
        and #$0F
        ora #"0"
        tay
        pla
        lsr
        lsr
        lsr
        lsr
        ora #"0"
        rts
.plant  lda BPLANT
        beq .none
        lda #0
        sta BPLANT
        lda BCY
        sta BROW
        asl
        asl
        asl
        tax
        jsr BbRow
        ldx #5
.c      lda BTROW,x             ; as it is: lit, and lit or faded
        sta BNEW,x
        lda BTROW+6,x
        sta BC,x
        dex
        bpl .c
        lda BCX
        jsr .lit
        ldx BCX
        inx
        txa
        jsr .lit
        lda BROW
        asl
        asl
        asl
        tax
        jsr BbPut
        jsr SparkDrawTop
        jmp SparkDrawBot
.none   lda #B_EDGE
        sta BPH
        rts
.lit    pha                     ; light cell A of the row in BNEW
        and #7
        tay
        pla
        lsr
        lsr
        lsr
        tax
        lda BNEW,x
        ora SparkBit,y
        sta BNEW,x
        rts

; 2: rows 31 and 0 counted, so that row 0 has a row above it.
        SUBROUTINE
SparkEdge
        ldx #(B_H-1)*8
        jsr BbRow
        jsr SparkSum
        jsr SparkShift
        ldx #0
        jsr BbRow
        ldx #5
.c      lda BTROW,x
        sta BFIRST,x
        dex
        bpl .c
        jsr SparkSum
        jsr SparkShift
        lda #0
        sta BROW
        lda #B_COUNT
        sta BPH
        rts

; 3: the row below counted. Below row 31 is row 0 as it was.
        SUBROUTINE
SparkCount
        lda BROW
        cmp #B_H-1
        bne .read
        ldx #5
.c      lda BFIRST,x
        sta BTROW,x
        dex
        bpl .c
        bmi .sum
.read   asl
        asl
        asl
        clc
        adc #8
        tax
        jsr BbRow
.sum    jsr SparkSum
        inc BPH
        rts

; SparkSum: for the row of lit cells in BTROW, each cell's count of itself
; and the cells to its left and right, 0 to 3, into BN0 and BN1.
        SUBROUTINE
SparkSum
        ldx #5
.b      ldy SparkPrev,x
        lda BTROW,y
        lsr                     ; the last cell of the byte to the left
        lda BTROW,x
        ror
        sta BT0                 ; the cells to the left
        ldy SparkNext,x
        lda BTROW,y
        asl                     ; the first cell of the byte to the right
        lda BTROW,x
        rol
        sta BT1                 ; the cells to the right
        eor BT0
        sta BT2
        eor BTROW,x
        sta BN0,x               ; the low bit: an odd number lit
        lda BT2
        and BTROW,x
        sta BT2
        lda BT0
        and BT1
        ora BT2
        sta BN1,x               ; the high bit: two or three lit
        dex
        bpl .b
        rts

; SparkShift: the counts move up a row.
        SUBROUTINE
SparkShift
        ldx #5
.c      lda BS0,x
        sta BP0,x
        lda BS1,x
        sta BP1,x
        lda BN0,x
        sta BS0,x
        lda BN1,x
        sta BS1,x
        dex
        bpl .c
        rts

; 4: the row's new cells. A cell lights if it is dark, not faded, and the
; three counts add to exactly two. A dark cell's own row counts only its
; two neighbours. The three low bits must add to an even number, and of
; their carry and the three high bits exactly one must be set.
        SUBROUTINE
SparkRule
        lda BROW
        asl
        asl
        asl
        tax
        jsr BbRow
        lda #0
        sta BANY
        ldx #5
.b      lda BTROW,x
        sta BC,x                ; the lit cells, which fade
        lda BP0,x
        eor BS0,x
        sta BT1
        eor BN0,x
        sta BT0                 ; the low bits' sum is odd
        lda BT1
        and BN0,x
        sta BT1
        lda BP0,x
        and BS0,x
        ora BT1
        sta BT1                 ; their carry
        and BP1,x
        sta BT2
        lda BS1,x
        and BN1,x
        ora BT2                 ; two of the four set: too many
        ora BT0
        ora BTROW+6,x           ; or the cell is lit or faded
        eor #$FF
        sta BT2
        lda BT1
        eor BP1,x
        eor BS1,x
        eor BN1,x               ; an odd number of the four
        and BT2
        sta BNEW,x
        ora BC,x
        ora BTROW+6,x
        ora BANY
        sta BANY                ; is anything in this row, or was anything?
        dex
        bpl .b
        lda BROW
        asl
        asl
        asl
        tax
        jsr BbPut
        lda BANY
        beq SparkAdvance        ; a dark row that was dark: nothing to draw
        inc BPH
        rts

; 5, 8: the row's upper dots: every cell lit or fading.
SparkTop
        jsr SparkDrawTop
        inc BPH
        rts
        SUBROUTINE
SparkDrawTop
        ldx #5
        ldy #11
.b      lda BNEW,x
        ora BC,x
        sta BT0
        and #$0F
        sty BT1
        tay
        lda SparkDbl,y
        ldy BT1
        sta BTROW,y
        dey
        lda BT0
        lsr
        lsr
        lsr
        lsr
        sty BT1
        tay
        lda SparkDbl,y
        ldy BT1
        sta BTROW,y
        dey
        dex
        bpl .b
        lda BROW
        asl
        eor #$FF
        sec
        adc #79                 ; 79 - twice the row
        tay
        jmp CaPutRow

; The row's lower dots: the lit cells only.
        SUBROUTINE
SparkDrawBot
        ldx #5
        ldy #11
.b      lda BNEW,x
        and #$0F
        sty BT1
        tay
        lda SparkDbl,y
        ldy BT1
        sta BTROW,y
        dey
        lda BNEW,x
        lsr
        lsr
        lsr
        lsr
        sty BT1
        tay
        lda SparkDbl,y
        ldy BT1
        sta BTROW,y
        dey
        dex
        bpl .b
        lda BROW
        asl
        eor #$FF
        sec
        adc #78                 ; the row of dots under that
        tay
        jmp CaPutRow

; 6: the lower dots, and on to the next row. After the last, a generation
; is done.
        SUBROUTINE
SparkBot
        jsr SparkDrawBot
SparkAdvance
        jsr SparkShift
        inc BROW
        lda BROW
        cmp #B_H
        lda #B_COUNT
        bcc .set
        sed
        clc
        lda BGEN
        adc #1
        sta BGEN
        lda BGEN+1
        adc #0
        sta BGEN+1
        cld
        lda #1
        sta BDIRTY
        lda #B_BEGIN
.set    sta BPH
        rts

; 7: a fresh field: a row of random cells, about one in four lit.
        SUBROUTINE
SparkLay
        ldx #0
.b      jsr SparkRand
        sta BT0
        jsr SparkRand
        and BT0
        sta BNEW,x
        lda #0
        sta BC,x
        inx
        cpx #6
        bne .b
        lda BROW
        asl
        asl
        asl
        tax
        jsr BbPut
        inc BPH
        rts
SparkRand
        ldy #8                  ; eight steps of the register. Changes Y
.st     lsr BSEED+1
        ror BSEED
        bcc .nt
        lda BSEED+1
        eor #$B4
        sta BSEED+1
.nt     dey
        bne .st
        lda BSEED
        rts

; 9: its lower dots, and the next row. After the last, the text.
        SUBROUTINE
SparkLBot
        jsr SparkDrawBot
        inc BROW
        lda BROW
        cmp #B_H
        lda #B_LAY
        bcc .set
        lda #B_KNOB1
.set    sta BPH
        rts

; 10, 11, 12: the knob line, and the status line's label.
        SUBROUTINE
SparkKnob1
        lda #0
        sta tcol
        lda #KN_ROW
        sta trow
        STR SparkSKnob, 12
        inc BPH
        rts
SparkKnob2
        lda #12
        sta tcol
        lda #KN_ROW
        sta trow
        STR SparkSKnob2, 12
        inc BPH
        rts
SparkLabel
        lda #0
        sta tcol
        lda #ST_ROW
        sta trow
        STR SparkSGens, 12
        lda #1
        sta BDIRTY
        lda #B_BEGIN
        sta BPH
        jmp SparkCursor

SparkSKnob  .byte "FIRE PLANTS "
SparkSKnob2 .byte "A SPARK     "
SparkSBlank .byte "        "
SparkSGens .byte "GENERATIONS "
