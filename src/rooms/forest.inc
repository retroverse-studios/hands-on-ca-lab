; Forest fire. A burning cell becomes empty; a tree catches if a cell
; beside it (above, below, left, right) burns; four cells picked at random
; grow a tree each generation if they are empty; fire is lightning. 48
; cells by 32, the edges walls. The rule book is sims/forest_model.py;
; docs/rooms/forest-fire.md is the spec.

F_W             = 48
F_H             = 32
F_GROWS         = 4             ; cells picked for growth each generation

; The steps, in FPH.
F_BEGIN         = 1             ; lightning, if fire was pressed
F_GROW          = 2             ; a cell picked for growth, F_GROWS times
F_NUM1          = 3             ; the count of trees drawn, if it changed
F_NUM2          = 4             ; the count of the burnt
F_START         = 5             ; row 0 read
F_COUNT         = 6             ; the row below read: is there fire near this row?
F_FULL          = 7             ; if there is, its new cells, and into memory
F_TOP           = 8             ; its upper row of dots
F_BOT           = 9             ; its lower row; on to the next row
F_LAY           = 10            ; a new forest: a row of it into memory
F_LTOP          = 11
F_LBOT          = 12
F_TXT1          = 13            ; the status line's words, and the knob line, a half at a time
F_TXT2          = 14
F_TXT3          = 15
F_TXT4          = 16
F_HOLD          = 17            ; a new forest, held until the next frame

; The timer ticks each step needs: its longest, measured, and two more.
; The last can never be met, so that step
; waits for ForestInput.
ForestTicks .byte 0, 20, 14, 13, 13, 11, 11, 23, 19, 18, 31, 19, 15, 32, 32, 32, 32, 255
ForestLo .byte 0, <(ForestBegin-1), <(ForestGrow-1), <(ForestNum1-1), <(ForestNum2-1), <(ForestStart-1)
        .byte <(ForestCount-1), <(ForestFull-1), <(ForestTop-1), <(ForestBot-1)
        .byte <(ForestLay-1), <(ForestTop-1), <(ForestLBot-1), <(ForestTxt1-1), <(ForestTxt2-1), <(ForestTxt3-1), <(ForestTxt4-1), 0
ForestHi .byte 0, >(ForestBegin-1), >(ForestGrow-1), >(ForestNum1-1), >(ForestNum2-1), >(ForestStart-1)
        .byte >(ForestCount-1), >(ForestFull-1), >(ForestTop-1), >(ForestBot-1)
        .byte >(ForestLay-1), >(ForestTop-1), >(ForestLBot-1), >(ForestTxt1-1), >(ForestTxt2-1), >(ForestTxt3-1), >(ForestTxt4-1), 0

; A nibble with every bit doubled, a cell being two dots wide: both dots,
; and the left dot only.
ForestDbl  .byte $00,$03,$0C,$0F,$30,$33,$3C,$3F,$C0,$C3,$CC,$CF,$F0,$F3,$FC,$FF
ForestDblL .byte $00,$02,$08,$0A,$20,$22,$28,$2A,$80,$82,$88,$8A,$A0,$A2,$A8,$AA
ForestBit  .byte $80,$40,$20,$10,$08,$04,$02,$01
ForestPop  .byte 0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4     ; the bits set in a nibble
ForestBcd  .byte $00,$01,$02,$03,$04,$05,$06,$07,$08,$09,$10,$11,$12,$13,$14,$15,$16,$17,$18,$19,$20,$21,$22,$23,$24,$25,$26,$27,$28,$29,$30,$31,$32,$33,$34,$35,$36,$37,$38,$39,$40,$41,$42,$43,$44,$45,$46,$47,$48     ; 0 to 48 in decimal

        SUBROUTINE
ForestInit
        lda #0
        sta FST
        sta FHELP
        sta FPH
        lda #$E1
        sta FSEED
        lda #$AC
        sta FSEED+1
        rts

        SUBROUTINE
ForestWork
        ldx FST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta FST
        jmp ForestFresh
.help   lda FHELP
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda FHELP
        ldx #HELP_FOREST
        jsr HelpStep
        inc FHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne .units
        jsr ForestInput
.units  ldx FPH
        lda INTIM               ; TIME_LEFT, with the step's own need
        bpl .t
        lda #0
.t      cmp ForestTicks,x
        bcc .out
        jsr .do
        jmp .units
.out    rts
.do     lda ForestHi,x
        pha
        lda ForestLo,x
        pha
        rts

; ForestFresh: a new forest. The frame count stirs the register.
        SUBROUTINE
ForestFresh
        lda FSEED
        eor frame
        sta FSEED
        ora FSEED+1
        bne .ok
        inc FSEED
.ok     lda #0
        sta FROW
        sta FGEN
        sta FGEN+1
        sta FPEND
        sta FTREES
        sta FTREES+1
        sta FBURNT
        sta FBURNT+1
        lda #F_W/2
        sta FCX
        lda #F_H/2
        sta FCY
        lda #F_HOLD             ; laid from the next frame on
        sta FPH
        lda #$FF
        sta cur
        rts

; The controls, once a frame. The stick moves the cursor a cell a push, and
; goes on while it is held; fire is lightning; RESET is a new forest.
        SUBROUTINE
ForestInput
        lda btnNew
        and #$01
        bne ForestFresh
        lda FPH
        cmp #F_HOLD
        bne .nh
        lda #F_LAY
        sta FPH
.nh     cmp #F_LAY
        bcs .done               ; nothing else until the forest is laid
        lda btnNew
        bpl .nf
        lda #1
        sta FPEND
.nf     lda joyNew
        bne .move
        lda frame               ; held: a cell every four frames
        and #3
        bne .done
        lda joy
        beq .done
.move   lda joy
        bpl .nrt                ; bit 7: right
        lda FCX
        cmp #F_W-1
        bcs .nrt
        inc FCX
.nrt    bit joy
        bvc .nl                 ; bit 6: left
        lda FCX
        beq .nl
        dec FCX
.nl     lda joy
        and #$20                ; down
        beq .nd
        lda FCY
        cmp #F_H-1
        bcs .nd
        inc FCY
.nd     lda joy
        and #$10                ; up
        beq .nu
        lda FCY
        beq .nu
        dec FCY
.nu     jmp ForestCursor
.done   rts

        SUBROUTINE
ForestCursor
        lda FCY
        asl
        tay
        lda FCX
        asl
        jmp SetCursor

; ForestRand: the next random byte: eight steps of the register. Changes Y.
        SUBROUTINE
ForestRand
        ldy #8
.st     lsr FSEED+1
        ror FSEED
        bcc .nt
        lda FSEED+1
        eor #$B4
        sta FSEED+1
.nt     dey
        bne .st
        lda FSEED
        rts

; 1: the start of a generation. If fire was pressed and the cell under the
; cursor is a tree, it is alight, and the count of the burnt starts again.
        SUBROUTINE
ForestBegin
        lda #0
        sta FK
        lda FPEND
        beq .go
        lda #0
        sta FPEND
        lda FCX
        and #7
        tay
        lda FCX
        lsr
        lsr
        lsr
        sta FT1
        lda FCY
        asl
        asl
        asl
        ora FT1
        tax
        lda ForestBit,y
        jsr FfStrike
        lda FTROW
        beq .go
        lda FCY                 ; the cell's other three dots
        asl
        tay
        lda FCX
        asl
        tax
        inx
        jsr Plot
        lda FCY
        asl
        tay
        iny
        lda FCX
        asl
        tax
        jsr Plot
        lda FCY
        asl
        tay
        iny
        lda FCX
        asl
        tax
        inx
        jsr Plot
        sed
        sec
        lda FTREES
        sbc #1
        sta FTREES
        lda FTREES+1
        sbc #0
        sta FTREES+1
        cld
        lda #1
        sta FBURNT
        sta FDIRTY
        lda #0
        sta FBURNT+1
.go     inc FPH
        rts

; 2: a cell picked at random; a tree grows there if it is empty. The row
; is the first random byte's low five bits, the column three sixteenths of
; the second.
        SUBROUTINE
ForestGrow
        jsr ForestRand
        and #31
        sta FT2                 ; the row
        jsr ForestRand
        sta FT0
        lda #0
        sta FT1
        lda FT0
        asl
        rol FT1
        clc
        adc FT0
        bcc .n
        inc FT1
.n      lsr FT1                 ; three times the byte, over sixteen
        ror
        lsr FT1
        ror
        lsr FT1
        ror
        lsr FT1
        ror
        sta FT0                 ; the column
        and #7
        tay
        lda FT0
        lsr
        lsr
        lsr
        sta FT1
        lda FT2
        asl
        asl
        asl
        ora FT1
        tax
        lda ForestBit,y
        jsr FfGrow
        lda FTROW
        beq .no
        lda FT2                 ; the tree's dot
        asl
        tay
        lda FT0
        asl
        tax
        jsr Plot
        sed
        clc
        lda FTREES
        adc #1
        sta FTREES
        lda FTREES+1
        adc #0
        sta FTREES+1
        cld
        lda #1
        sta FDIRTY
.no     inc FK
        lda FK
        cmp #F_GROWS
        bcc .out
        inc FPH
.out    rts

; 3, 4: the counts on the status line, if either changed.
        SUBROUTINE
ForestNum1
        lda FDIRTY
        beq .skip
        lda #6
        sta tcol
        lda FTREES+1
        ldx FTREES
        jsr ForestNum
.skip   inc FPH
        rts
ForestNum2
        lda FDIRTY
        beq .skip
        lda #0
        sta FDIRTY
        lda #18
        sta tcol
        lda FBURNT+1
        ldx FBURNT
        jsr ForestNum
        jmp .skip
; Four digits at tcol on the status line: A the high two, X the low two.
ForestNum
        jsr .two
        sta FTROW
        sty FTROW+1
        txa
        jsr .two
        sta FTROW+2
        sty FTROW+3
        lda #ST_ROW
        sta trow
        lda #FTROW
        sta tptr
        lda #0
        sta tptr+1
        lda #4
        sta tlen
        jmp DrawStr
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

; 5: row 0 read. Above it there is nothing.
        SUBROUTINE
ForestStart
        ldx #5
        lda #0
.z      sta FS,x
        dex
        bpl .z
        sta FZS
        ldx #0
        jsr BbRow
        jsr ForestToN
        jsr ForestShift
        lda #0
        sta FROW
        inc FPH
        rts

; ForestToN: the row of burning cells in FTROW into FN, and whether it has
; any into FZN.
        SUBROUTINE
ForestToN
        lda #0
        sta FZN
        ldx #5
.c      lda FTROW,x
        sta FN,x
        ora FZN
        sta FZN
        dex
        bpl .c
        rts

; ForestShift: the rows move up one.
        SUBROUTINE
ForestShift
        ldx #5
.c      lda FS,x
        sta FP,x
        lda FN,x
        sta FS,x
        dex
        bpl .c
        lda FZS
        sta FZP
        lda FZN
        sta FZS
        rts

; 6: the row below read. Below the last row there is nothing. If there is
; no fire in the three rows, nothing in this one changes.
        SUBROUTINE
ForestCount
        lda FROW
        cmp #F_H-1
        bcc .read
        ldx #5
        lda #0
        sta FZN
.z      sta FN,x
        dex
        bpl .z
        bmi .chk
.read   asl
        asl
        asl
        adc #8
        tax
        jsr BbRow
        jsr ForestToN
.chk    lda FZP
        ora FZS
        ora FZN
        bne .full
        jmp ForestAdvance
.full   inc FPH
        rts

; 7: the row's new cells. A tree catches if the cell above, below, left or
; right burns. What was burning is empty.
        SUBROUTINE
ForestFull
        lda FROW
        asl
        asl
        asl
        tax
        jsr BbRow               ; its trees, in FTROW+6
        lda #0
        sta FANY
        ldx #5
.b      lda #0
        cpx #0
        beq .l                  ; nothing is left of the first byte
        lda FS-1,x
.l      lsr                     ; the last cell of the byte to the left
        lda FS,x
        ror
        sta FT0                 ; fire to the left
        lda #0
        cpx #5
        beq .r                  ; nor right of the last
        lda FS+1,x
.r      asl                     ; the first cell of the byte to the right
        lda FS,x
        rol                     ; fire to the right
        ora FT0
        ora FP,x                ; above
        ora FN,x                ; below
        and FTROW+6,x
        sta FNEW,x              ; the trees that catch
        eor FTROW+6,x
        sta FC,x                ; the trees left
        lda FNEW,x
        ora FS,x
        ora FANY
        sta FANY
        dex
        bpl .b
        lda FROW
        asl
        asl
        asl
        tax
        jsr WwPut
        lda FANY
        bne .count
        jmp ForestAdvance       ; fire near, but none here before or after
.count  ldx #5                  ; how many caught
        lda #0
        sta FT0
.p      lda FNEW,x
        and #$0F
        tay
        lda ForestPop,y
        clc
        adc FT0
        sta FT0
        lda FNEW,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda ForestPop,y
        clc
        adc FT0
        sta FT0
        dex
        bpl .p
        tay
        beq .none
        sed
        clc
        lda FBURNT
        adc ForestBcd,y
        sta FBURNT
        lda FBURNT+1
        adc #0
        sta FBURNT+1
        sec
        lda FTREES
        sbc ForestBcd,y
        sta FTREES
        lda FTREES+1
        sbc #0
        sta FTREES+1
        cld
        lda #1
        sta FDIRTY
.none   inc FPH
        rts

; 9: the lower dots, and on to the next row. After the last, a generation
; is done.
ForestBot
        jsr ForestDrawBot
        SUBROUTINE
ForestAdvance
        jsr ForestShift
        inc FROW
        lda FROW
        cmp #F_H
        lda #F_COUNT
        bcc .set
        inc FGEN
        bne .g
        inc FGEN+1
.g      lda #F_BEGIN
.set    sta FPH
        rts

; 8, 11: the row's upper dots: the left dot of every tree, both dots of
; every burning cell.
ForestTop
        jsr ForestDrawTop
        inc FPH
        rts
        SUBROUTINE
ForestDrawTop
        ldx #5
        ldy #11
.b      sty FT1
        lda FC,x
        and #$0F
        tay
        lda ForestDblL,y
        sta FT0
        lda FNEW,x
        and #$0F
        tay
        lda ForestDbl,y
        ora FT0
        ldy FT1
        sta FTROW,y
        dey
        sty FT1
        lda FC,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda ForestDblL,y
        sta FT0
        lda FNEW,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda ForestDbl,y
        ora FT0
        ldy FT1
        sta FTROW,y
        dey
        dex
        bpl .b
        lda FROW
        asl
        eor #$FF
        sec
        adc #79                 ; 79 - twice the row
        tay
        jmp CaPutRow

; The row's lower dots: the burning cells only.
        SUBROUTINE
ForestDrawBot
        ldx #5
        ldy #11
.b      lda FNEW,x
        and #$0F
        sty FT1
        tay
        lda ForestDbl,y
        ldy FT1
        sta FTROW,y
        dey
        lda FNEW,x
        lsr
        lsr
        lsr
        lsr
        sty FT1
        tay
        lda ForestDbl,y
        ldy FT1
        sta FTROW,y
        dey
        dex
        bpl .b
        lda FROW
        asl
        eor #$FF
        sec
        adc #78                 ; the row of dots under that
        tay
        jmp CaPutRow

; 10: a new forest: a row of random cells, a tree in about every other
; one, and the trees counted.
        SUBROUTINE
ForestLay
        ldx #0
        stx FT0
.b      jsr ForestRand
        sta FC,x
        and #$0F
        tay
        lda ForestPop,y
        clc
        adc FT0
        sta FT0
        lda FC,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda ForestPop,y
        clc
        adc FT0
        sta FT0
        lda #0
        sta FNEW,x
        inx
        cpx #6
        bne .b
        ldy FT0
        sed
        clc
        lda FTREES
        adc ForestBcd,y
        sta FTREES
        lda FTREES+1
        adc #0
        sta FTREES+1
        cld
        lda FROW
        asl
        asl
        asl
        tax
        jsr WwPut
        inc FPH
        rts

; 12: its lower dots, and the next row. After the last, the text.
        SUBROUTINE
ForestLBot
        jsr ForestDrawBot
        inc FROW
        lda FROW
        cmp #F_H
        lda #F_LAY
        bcc .set
        lda #F_TXT1
.set    sta FPH
        rts

; 13 to 16: the status line's words, then the knob line.
        SUBROUTINE
ForestTxt1
        lda #0
        sta tcol
        lda #ST_ROW
        sta trow
        STR ForestSTrees, 12
        inc FPH
        rts
ForestTxt2
        lda #12
        sta tcol
        lda #ST_ROW
        sta trow
        STR ForestSBurnt, 12
        inc FPH
        rts
ForestTxt3
        lda #0
        sta tcol
        lda #KN_ROW
        sta trow
        STR ForestSKnob, 12
        inc FPH
        rts
ForestTxt4
        lda #12
        sta tcol
        lda #KN_ROW
        sta trow
        STR ForestSKnob2, 12
        lda #1
        sta FDIRTY
        lda #F_BEGIN
        sta FPH
        jmp ForestCursor

ForestSTrees .byte "TREES       "
ForestSBurnt .byte "BURNT       "
ForestSKnob  .byte "FIRE: STRIKE"
ForestSKnob2 .byte " RESET: NEW "
