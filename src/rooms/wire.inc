; Wire: Wireworld. A head becomes a tail; a tail becomes wire; wire becomes
; a head if one or two of its eight neighbours are heads. 48 cells by 32,
; the edges walls, worked out eight cells at a time. The rule book is
; sims/wire_model.py; docs/rooms/wire.md is the spec.

W_W             = 48
W_H             = 32
W_BOARDS        = 3
W_BLANK         = 2             ; the empty board has no table

; The steps, in WPH.
W_BEGIN         = 1             ; fire's change, if there is one; or row 0 counted
W_COUNT         = 2             ; the row below read: has it a head?
W_SUM           = 3             ; if it has, its heads counted
W_RULE          = 4             ; the row read: can anything in it change?
W_FULL          = 5             ; if it can, its new cells, and into memory
W_TOP           = 6             ; its upper row of dots
W_BOT           = 7             ; its lower row; on to the next row
W_LAY           = 8             ; a board: a row of it into memory
W_LTOP          = 9
W_LBOT          = 10
W_TXT1          = 11            ; the board's name, and the knob line, a half at a time
W_TXT2          = 12
W_TXT3          = 13
W_TXT4          = 14

; The timer ticks each step needs: its longest, measured, and two more.
; A quiet row costs two cheap steps, so most of a frame gets used.
WireTicks .byte 0, 44, 8, 11, 12, 27, 20, 20, 15, 20, 15, 32, 32, 32, 32
WireLo  .byte 0, <(WireBegin-1), <(WireCount-1), <(WireSumStep-1), <(WireRule-1), <(WireFull-1), <(WireTop-1), <(WireBot-1)
        .byte <(WireLay-1), <(WireTop-1), <(WireLBot-1), <(WireTxt1-1), <(WireTxt2-1), <(WireTxt3-1), <(WireTxt4-1)
WireHi  .byte 0, >(WireBegin-1), >(WireCount-1), >(WireSumStep-1), >(WireRule-1), >(WireFull-1), >(WireTop-1), >(WireBot-1)
        .byte >(WireLay-1), >(WireTop-1), >(WireLBot-1), >(WireTxt1-1), >(WireTxt2-1), >(WireTxt3-1), >(WireTxt4-1)

; A nibble with every bit doubled, a cell being two dots wide: both dots,
; the left dot only, the right dot only.
WireDbl  .byte $00,$03,$0C,$0F,$30,$33,$3C,$3F,$C0,$C3,$CC,$CF,$F0,$F3,$FC,$FF
WireDblL .byte $00,$02,$08,$0A,$20,$22,$28,$2A,$80,$82,$88,$8A,$A0,$A2,$A8,$AA
WireDblR .byte $00,$01,$04,$05,$10,$11,$14,$15,$40,$41,$44,$45,$50,$51,$54,$55
WireBit  .byte $80,$40,$20,$10,$08,$04,$02,$01
WireTabLo .byte <WireTab0, <WireTab1
WireTabHi .byte >WireTab0, >WireTab1

        include "wire_tab.inc"

        SUBROUTINE
WireInit
        lda #0
        sta WST
        sta WHELP
        sta WPH
        lda #$FF                ; so that the first board is board 0
        sta WKIND
        rts

        SUBROUTINE
WireWork
        ldx WST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta WST
        jmp WireFresh
.help   lda WHELP
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda WHELP
        ldx #HELP_WIRE
        jsr HelpStep
        inc WHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne .units
        jsr WireInput
.units  ldx WPH
        lda INTIM               ; TIME_LEFT, with the step's own need
        bpl .t
        lda #0
.t      cmp WireTicks,x
        bcc .out
        jsr .do
        jmp .units
.out    rts
.do     lda WireHi,x
        pha
        lda WireLo,x
        pha
        rts

; WireFresh: the next board.
        SUBROUTINE
WireFresh
        ldx WKIND
        inx
        cpx #W_BOARDS
        bcc .k
        ldx #0
.k      stx WKIND
        lda WireSparkAt,x
        sta WLP
        lda #0
        sta WROW
        sta WGEN
        sta WGEN+1
        sta WPEND
        lda #W_W/2
        sta WCX
        lda #W_H/2
        sta WCY
        lda #W_LAY
        sta WPH
        lda #$FF
        sta cur
        rts

; The controls, once a frame. The stick moves the cursor a cell a push, and
; goes on while it is held; fire changes the cell; RESET is the next board.
        SUBROUTINE
WireInput
        lda btnNew
        and #$01
        bne WireFresh
        lda WPH
        cmp #W_LAY
        bcs .done               ; nothing else until the board is laid
        lda btnNew
        bpl .nf
        lda #1
        sta WPEND
.nf     lda joyNew
        bne .move
        lda frame               ; held: a cell every four frames
        and #3
        bne .done
        lda joy
        beq .done
.move   lda joy
        bpl .nrt                ; bit 7: right
        lda WCX
        cmp #W_W-1
        bcs .nrt
        inc WCX
.nrt    bit joy
        bvc .nl                 ; bit 6: left
        lda WCX
        beq .nl
        dec WCX
.nl     lda joy
        and #$20                ; down
        beq .nd
        lda WCY
        cmp #W_H-1
        bcs .nd
        inc WCY
.nd     lda joy
        and #$10                ; up
        beq .nu
        lda WCY
        beq .nu
        dec WCY
.nu     jmp WireCursor
.done   rts

        SUBROUTINE
WireCursor
        lda WCY
        asl
        tay
        lda WCX
        asl
        jmp SetCursor

; 1: the start of a generation. If fire was pressed, the cell under the
; cursor changes first, and the generation starts at the next call: an
; empty cell becomes wire, wire a head, and a head or a tail is taken
; away, wire and all.
        SUBROUTINE
WireBegin
        lda WPEND
        beq .gen
        lda #0
        sta WPEND
        lda WCY
        sta WROW
        asl
        asl
        asl
        tax
        jsr WwRow
        ldx #5
.c      lda WTROW,x
        sta WNEW,x
        lda WTROW+6,x
        sta WC,x
        dex
        bpl .c
        lda WCX
        and #7
        tay
        lda WCX
        lsr
        lsr
        lsr
        tax
        lda WireBit,y
        sta WT0
        and WWIRE,x
        bne .has
        lda WWIRE,x             ; empty: wire
        ora WT0
        sta WWIRE,x
        bne .put
.has    lda WNEW,x
        ora WC,x
        and WT0
        bne .clear
        lda WNEW,x              ; wire: a head
        ora WT0
        sta WNEW,x
        bne .put
.clear  lda WT0                 ; a head or a tail: empty
        eor #$FF
        sta WT0
        and WWIRE,x
        sta WWIRE,x
        lda WNEW,x
        and WT0
        sta WNEW,x
        lda WC,x
        and WT0
        sta WC,x
.put    lda WROW
        asl
        asl
        asl
        tax
        jsr WwPut
        jsr WireDrawTop
        jmp WireDrawBot
.gen    ldx #11                 ; above row 0 there is nothing
        lda #0
.z      sta WS0,x
        dex
        bpl .z
        sta WZS
        ldx #0
        jsr BbRow               ; row 0's heads
        jsr WireSumRow
        jsr WireShift
        lda #0
        sta WROW
        lda #W_COUNT
        sta WPH
        rts

; 2: the row below read. Below the last row there is nothing.
        SUBROUTINE
WireCount
        lda WROW
        cmp #W_H-1
        bcc .read
        lda #0
        sta WZN
.quiet  jsr WireZeroN
        lda #W_RULE
        sta WPH
        rts
.read   asl
        asl
        asl
        adc #8
        tax
        jsr BbRow
        jsr WireAnyHead
        beq .quiet
        inc WPH                 ; it has: count them, at the next step
        rts

; 3: the row below's heads counted. They are still in WTROW.
WireSumStep
        jsr WireSum
        inc WPH
        rts

; WireAnyHead: has the row of heads in WTROW a head at all? Into WZN and A.
WireAnyHead
        lda WTROW
        ora WTROW+1
        ora WTROW+2
        ora WTROW+3
        ora WTROW+4
        ora WTROW+5
        sta WZN
        rts

; WireSumRow: for the row of heads in WTROW, each cell's count of itself
; and the cells to its left and right, 0 to 3, into WN0 and WN1; and
; whether the row has a head at all into WZN.
        SUBROUTINE
WireSumRow
        jsr WireAnyHead
        bne WireSum
WireZeroN
        ldx #11
        lda #0
.z      sta WN0,x
        dex
        bpl .z
        rts
WireSum ldx #5
.b      lda #0
        cpx #0
        beq .l                  ; nothing is left of the first byte
        lda WTROW-1,x
.l      lsr                     ; the last cell of the byte to the left
        lda WTROW,x
        ror
        sta WT0                 ; the cells to the left
        lda #0
        cpx #5
        beq .r                  ; nor right of the last
        lda WTROW+1,x
.r      asl                     ; the first cell of the byte to the right
        lda WTROW,x
        rol
        sta WT1                 ; the cells to the right
        eor WT0
        sta WT2
        eor WTROW,x
        sta WN0,x               ; the low bit: an odd number of heads
        lda WT2
        and WTROW,x
        sta WT2
        lda WT0
        and WT1
        ora WT2
        sta WN1,x               ; the high bit: two or three
        dex
        bpl .b
        rts

; WireShift: the counts move up a row.
        SUBROUTINE
WireShift
        ldx #11
.c      lda WS0,x
        sta WP0,x
        lda WN0,x
        sta WS0,x
        dex
        bpl .c
        lda WZS
        sta WZP
        lda WZN
        sta WZS
        rts

; 4: the row read. If none of the three rows has a head and this one has
; no tail, nothing in it changes. Otherwise wire becomes a head if the
; three counts add to one or two.
        SUBROUTINE
WireRule
        lda WROW
        asl
        asl
        asl
        tax
        jsr WwRow
        lda WZP
        ora WZS
        ora WZN
        ora WTROW+6
        ora WTROW+7
        ora WTROW+8
        ora WTROW+9
        ora WTROW+10
        ora WTROW+11
        bne .full
        jmp WireAdvance
.full   inc WPH                 ; it can: at the next step. The row stays in WTROW and WWIRE
        rts

; 5: the row's new cells.
        SUBROUTINE
WireFull
        lda #0
        sta WANY
        ldx #5
.b      lda WP0,x
        eor WS0,x
        sta WT1
        eor WN0,x
        sta WT0                 ; the low bits add to an odd number
        lda WT1
        and WN0,x
        sta WT1
        lda WP0,x
        and WS0,x
        ora WT1
        sta WT1                 ; their carry
        and WP1,x
        sta WT2
        lda WS1,x
        and WN1,x
        ora WT2
        eor #$FF
        sta WT2                 ; of the carry and the three high bits, not two together
        lda WT1
        ora WP1,x
        ora WS1,x
        ora WN1,x
        eor #$FF
        and WT0
        sta WT3                 ; one head: odd, and none of the four
        lda WT1
        eor WP1,x
        eor WS1,x
        eor WN1,x
        and WT2
        sta WT1                 ; exactly one of the four
        lda WT0
        eor #$FF
        and WT1                 ; two heads: even, and one of the four
        ora WT3
        and WWIRE,x
        sta WT1
        lda WTROW,x
        sta WC,x                ; the heads become tails
        ora WTROW+6,x
        sta WT0
        eor #$FF
        and WT1                 ; a head or a tail cannot light
        sta WNEW,x
        ora WT0
        ora WANY
        sta WANY
        dex
        bmi .done
        jmp .b
.done   lda WROW
        asl
        asl
        asl
        tax
        jsr WwPut
        lda WANY
        beq WireAdvance         ; no spark there, before or after: nothing to draw
        inc WPH
        rts

; 7: the lower dots, and on to the next row. After the last, a generation
; is done.
WireBot
        jsr WireDrawBot
        SUBROUTINE
WireAdvance
        jsr WireShift
        inc WROW
        lda WROW
        cmp #W_H
        lda #W_COUNT
        bcc .set
        inc WGEN
        bne .g
        inc WGEN+1
.g      lda #W_BEGIN
.set    sta WPH
        rts

; 6, 9: the row's upper dots: the left dot of every cell that is not empty,
; the right dot of every head and tail.
WireTop
        jsr WireDrawTop
        inc WPH
        rts
        SUBROUTINE
WireDrawTop
        ldx #5
        ldy #11
.b      sty WT1
        lda WNEW,x
        ora WC,x
        and #$0F
        tay
        lda WireDblR,y
        sta WT0
        lda WWIRE,x
        and #$0F
        tay
        lda WireDblL,y
        ora WT0
        ldy WT1
        sta WTROW,y
        dey
        sty WT1
        lda WNEW,x
        ora WC,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda WireDblR,y
        sta WT0
        lda WWIRE,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda WireDblL,y
        ora WT0
        ldy WT1
        sta WTROW,y
        dey
        dex
        bpl .b
        lda WROW
        asl
        eor #$FF
        sec
        adc #79                 ; 79 - twice the row
        tay
        jmp CaPutRow

; The row's lower dots: the heads only.
        SUBROUTINE
WireDrawBot
        ldx #5
        ldy #11
.b      lda WNEW,x
        and #$0F
        sty WT1
        tay
        lda WireDbl,y
        ldy WT1
        sta WTROW,y
        dey
        lda WNEW,x
        lsr
        lsr
        lsr
        lsr
        sty WT1
        tay
        lda WireDbl,y
        ldy WT1
        sta WTROW,y
        dey
        dex
        bpl .b
        lda WROW
        asl
        eor #$FF
        sec
        adc #78                 ; the row of dots under that
        tay
        jmp CaPutRow

; 8: a board: a row of its wire, and its sparks if the row has any.
        SUBROUTINE
WireLay
        ldx #17                 ; no wire, no heads, no tails
        lda #0
.z      sta WNEW,x
        dex
        bpl .z
        ldx WKIND
        cpx #W_BLANK
        beq .put
        lda WireTabLo,x
        sta WT0
        lda WireTabHi,x
        sta WT1
        lda WROW
        asl
        sta WT2
        asl
        clc
        adc WT2                 ; six bytes a row
        tay
        ldx #0
.w      lda (WT0),y
        sta WWIRE,x
        iny
        inx
        cpx #6
        bne .w
        ldy WLP
        lda WireSparks,y
        cmp WROW
        bne .put
        iny
        ldx #0
.l      lda WireSparks,y
        sta WNEW,x
        iny
        inx
        cpx #12
        bne .l
        sty WLP
.put    lda WROW
        asl
        asl
        asl
        tax
        jsr WwPut
        inc WPH
        rts

; 10: its lower dots, and the next row. After the last, the text.
        SUBROUTINE
WireLBot
        jsr WireDrawBot
        inc WROW
        lda WROW
        cmp #W_H
        lda #W_LAY
        bcc .set
        lda #W_TXT1
.set    sta WPH
        rts

; 11 to 14: the board's name on the status line, then the knob line.
        SUBROUTINE
WireTxt1
        ldy #0
        beq .name
WireTxt2
        ldy #12
.name   sty tcol
        lda #ST_ROW
        sta trow
        lda WKIND
        asl
        asl
        asl
        sta WT2
        asl
        adc WT2                 ; 24 characters a name
        adc tcol
        adc #<WireNames
        sta tptr
        lda #>WireNames
        adc #0
        sta tptr+1
        lda #12
        sta tlen
        jsr DrawStr
        inc WPH
        rts
WireTxt3
        lda #0
        sta tcol
        lda #KN_ROW
        sta trow
        STR WireSKnob, 12
        inc WPH
        rts
WireTxt4
        lda #12
        sta tcol
        lda #KN_ROW
        sta trow
        STR WireSKnob2, 12
        lda #W_BEGIN
        sta WPH
        jmp WireCursor

WireSKnob  .byte "FIRE: WIRE, "
WireSKnob2 .byte "SPARK, NONE "
