; Growing maze: the Maze rule, B3/S12345. An empty cell with three live
; neighbours is born; a live cell with one to five stays. 48 cells by 32,
; edges joined. It lives in Sparks' slice and uses Sparks' variables, its
; counting of neighbours and its drawing; only the rule, the boards and
; fire are its own. The rule book is sims/maze_model.py;
; docs/rooms/growing-maze.md is the spec.

MZ_KINDS        = 3             ; the seed, a random board, an empty one

; The steps are Sparks', B_BEGIN to B_HOLD. The timer ticks each needs:
MazeTicks .byte 0, 39, 33, 14, 32, 16, 20, 46, 16, 16, 32, 32, 32, 255
MazeLo  .byte 0, <(MazeBegin-1), <(SparkEdge-1), <(SparkCount-1), <(MazeRule-1), <(SparkTop-1), <(SparkBot-1)
        .byte <(MazeLay-1), <(SparkTop-1), <(SparkLBot-1), <(MazeKnob1-1), <(MazeKnob2-1), <(SparkLabel-1)
MazeHi  .byte 0, >(MazeBegin-1), >(SparkEdge-1), >(SparkCount-1), >(MazeRule-1), >(SparkTop-1), >(SparkBot-1)
        .byte >(MazeLay-1), >(SparkTop-1), >(SparkLBot-1), >(MazeKnob1-1), >(MazeKnob2-1), >(SparkLabel-1)

; The seed: rows 15, 16 and 17, columns 16 to 31, two bytes a row.
MazeSeed .byte $00,$00, $01,$C0, $01,$00

        SUBROUTINE
MazeInit
        jsr SparkInit
        lda #$FF                ; so that the first board is the seed
        sta BKIND
        rts

        SUBROUTINE
MazeWork
        ldx BST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta BST
        jmp MazeFresh
.help   lda BHELP
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda BHELP
        ldx #HELP_MAZE
        jsr HelpStep
        inc BHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne .units
        jsr MazeInput
.units  ldx BPH
        lda INTIM               ; TIME_LEFT, with the step's own need
        bpl .t
        lda #0
.t      cmp MazeTicks,x
        bcc .out
        jsr .do
        jmp .units
.out    rts
.do     lda MazeHi,x
        pha
        lda MazeLo,x
        pha
        rts

; MazeFresh: the next board. The frame count stirs the register.
        SUBROUTINE
MazeFresh
        ldx BKIND
        inx
        cpx #MZ_KINDS
        bcc .k
        ldx #0
.k      stx BKIND
        jmp SparkFresh

; The controls, once a frame. The stick moves the cursor a cell a push, and
; goes on while it is held; fire plants a seed; RESET is the next board.
        SUBROUTINE
MazeInput
        lda btnNew
        and #$01
        bne MazeFresh
        lda BPH
        cmp #B_HOLD
        bne .nh
        lda #B_LAY
        sta BPH
.nh     cmp #B_LAY
        bcs .done               ; nothing else until the board is laid
        lda btnNew
        bpl .nf
        lda BPLANT
        bne .nf                 ; a seed is still going in
        lda #2                  ; fire: a seed, two rows of it, where the cursor is now
        sta BPLANT
        lda BCX
        sta BPX
        lda BCY
        sta BPY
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
        cmp #B_W-3              ; a seed is three cells wide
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
        cmp #B_H-2              ; and two tall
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

; 1: the start of a generation. The count is drawn first, by Sparks. Then,
; if fire was pressed, a seed goes in, a row of it a call: three cells in
; a row, then one under the first. Each cell is turned over.
        SUBROUTINE
MazeBegin
        lda BDIRTY
        beq .edit
        jmp SparkBegin
.edit   ldx BPLANT
        beq .none
        dec BPLANT
        lda BPY
        cpx #2
        beq .r                  ; first its row of three
        clc
        adc #1                  ; then the one cell under the first
.r      sta BROW
        asl
        asl
        asl
        tax
        jsr BbRow
        ldx #5
.c      lda BTROW,x
        sta BNEW,x
        lda #0
        sta BC,x
        dex
        bpl .c
        lda BPX
        jsr .flip
        lda BPLANT
        beq .put
        ldx BPX
        inx
        txa
        jsr .flip
        ldx BPX
        inx
        inx
        txa
        jsr .flip
.put    lda BROW
        asl
        asl
        asl
        tax
        jsr BbPut
        jsr SparkDrawTop
        jmp SparkDrawBot
.flip   pha                     ; turn cell A of the row in BNEW over
        and #7
        tay
        pla
        lsr
        lsr
        lsr
        tax
        lda BNEW,x
        eor SparkBit,y
        sta BNEW,x
        rts
.none   lda #B_EDGE
        sta BPH
        rts

; 4: the row's new cells. The three counts add to T, the live cells among
; a cell and its eight neighbours: one, two and four at a time. An empty
; cell is born if T is 3. A live cell stays if T is 2 to 6, itself being
; one of them.
        SUBROUTINE
MazeRule
        lda BROW
        asl
        asl
        asl
        tax
        jsr BbRow
        lda #0
        sta BANY
        ldx #5
.b      lda BP0,x
        eor BS0,x
        sta BT1
        eor BN0,x
        sta BT0                 ; T's ones
        lda BT1
        and BN0,x
        sta BT1
        lda BP0,x
        and BS0,x
        ora BT1
        sta BT1                 ; the low bits' carry
        lda BP1,x
        eor BS1,x
        sta BT2
        eor BN1,x
        sta BC,x                ; the high bits' sum
        lda BT2
        and BN1,x
        sta BT2
        lda BP1,x
        and BS1,x
        ora BT2
        sta BT2                 ; a four
        lda BT1
        and BC,x
        sta BTROW+6,x           ; another four
        lda BT1
        eor BC,x
        sta BT1                 ; T's twos
        lda BTROW+6,x
        ora BT2
        eor #$FF
        and BT1
        sta BC,x                ; T is 2 or 3: a two and no four
        lda BT0
        and BT1
        eor #$FF
        sta BT1                 ; T is not 3 or 7
        lda BTROW+6,x
        eor BT2                 ; a single four
        and BT1                 ; T is 4, 5 or 6
        ora BC,x
        and BTROW,x
        sta BT2                 ; alive, and stays
        lda BTROW,x
        eor #$FF
        and BC,x
        and BT0                 ; empty, and T is 3: born
        ora BT2
        sta BNEW,x
        eor BTROW,x
        ora BANY
        sta BANY                ; did anything in the row change?
        lda #0
        sta BC,x                ; nothing fades here
        dex
        bmi .done
        jmp .b
.done   lda BROW
        asl
        asl
        asl
        tax
        jsr BbPut
        lda BANY
        bne .draw
        jmp SparkAdvance        ; nothing changed: nothing to draw
.draw   inc BPH
        rts

; 7: a row of a new board.
        SUBROUTINE
MazeLay
        ldx #11                 ; empty
        lda #0
.z      sta BNEW,x
        dex
        bpl .z
        lda BKIND
        beq .seed
        cmp #1
        bne .put
        ldx #0                  ; random: about one cell in four
.b      jsr SparkRand
        sta BT0
        jsr SparkRand
        and BT0
        sta BNEW,x
        inx
        cpx #6
        bne .b
        beq .put
.seed   lda BROW
        sec
        sbc #15
        cmp #3
        bcs .put
        asl
        tax
        lda MazeSeed,x
        sta BNEW+2
        lda MazeSeed+1,x
        sta BNEW+3
.put    lda BROW
        asl
        asl
        asl
        tax
        jsr BbPut
        inc BPH
        rts

; 10, 11: the knob line. Sparks draws the status line's label after it.
        SUBROUTINE
MazeKnob1
        lda #0
        sta tcol
        lda #KN_ROW
        sta trow
        STR MazeSKnob, 12
        inc BPH
        rts
MazeKnob2
        lda #12
        sta tcol
        lda #KN_ROW
        sta trow
        STR MazeSKnob2, 12
        inc BPH
        rts

MazeSKnob  .byte "FIRE: SEED  "
MazeSKnob2 .byte "RESET: NEXT "
