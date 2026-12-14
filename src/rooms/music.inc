; Music box. Conway's Life on a board 16 cells by 8, edges joined. A bar
; crosses it a column every M_TEMPO frames and plays the cells it meets:
; the lowest on one voice, the highest on the other. After the last column
; Life moves on a generation. The rule book is sims/music_model.py;
; docs/rooms/music-box.md is the spec.

M_W             = 16
M_H             = 8
M_TEMPO         = 8             ; frames a column
M_VOL           = 10            ; a note starts this loud and drops 1 a frame
M_BOARDS        = 4

MusicBit .byte $80,$40,$20,$10,$08,$04,$02,$01

        include "music_tab.inc"

        SUBROUTINE
MusicInit
        lda #0
        sta MST
        sta MHELP
        sta MTXT
        sta MDIRTY
        sta MVOL0
        sta MVOL1
        lda #M_H
        sta MLROW
        lda #$FF                ; so that the first board is board 0
        sta MKIND
        sta MCOL
        sta MBDRAWN
        rts

        SUBROUTINE
MusicWork
        ldx MST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta MST
        jmp MusicFresh
.help   lda MHELP
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda MHELP
        ldx #HELP_MUSIC
        jsr HelpStep
        inc MHELP
        jmp .help
.room   cmp #0
        bne .units
        jsr MusicInput          ; once a frame: the controls, then the music
        jsr MusicTick
; The work, most pressing first. Each asks for its longest time, measured,
; and two ticks more: the next generation, so that it is ready
; when the bar gets to the end; text; the bar; the cells.
.units  lda MLROW
        cmp #M_H
        bcs .text
        TIME_LEFT 15
        bcc .out
        jsr MusicLife
        jmp .units
.text   lda MTXT
        beq .bar
        TIME_LEFT TEXT_TICKS
        bcc .out
        jsr MusicText
        jmp .units
.bar    lda MBDRAWN
        cmp MCOL
        beq .rows
        TIME_LEFT 28
        bcc .out
        jsr MusicBar
        jmp .units
.rows   lda MDIRTY
        beq .out
        TIME_LEFT 36
        bcc .out
        jsr MusicRow
        jmp .units
.out    rts

; MusicFresh: the next board.
        SUBROUTINE
MusicFresh
        ldx MKIND
        inx
        cpx #M_BOARDS
        bcc .k
        ldx #0
.k      stx MKIND
        txa
        asl
        asl
        asl
        asl
        tax                     ; sixteen bytes a board
        ldy #0
.c      lda MusicPats,x
        sta MCELL,y
        inx
        iny
        cpy #16
        bne .c
        lda #0
        sta MLROW
        sta MHALF
        sta MGEN
        sta MGEN+1
        sta MVOL0
        sta MVOL1
        sta AUDV0
        sta AUDV1
        lda #$FF
        sta MDIRTY
        sta MCOL                ; the bar starts at the next move
        sta MBDRAWN             ; and the cells are drawn without it
        sta cur
        lda #M_TEMPO
        sta MTICK
        lda #4
        sta MTXT
        lda #M_W/2
        sta MCX
        lda #M_H/2
        sta MCY
        rts

; The controls, once a frame. The stick moves the cursor a cell a push, and
; goes on while it is held; fire turns the cell over; RESET is the next
; board.
        SUBROUTINE
MusicInput
        lda btnNew
        and #$01
        bne MusicFresh
        lda btnNew
        bpl .nf
        lda MCX                 ; fire: the cell under the cursor
        and #7
        tay
        lda MCX
        lsr
        lsr
        lsr
        sta MT0
        lda MCY
        asl
        ora MT0
        tax
        lda MCELL,x
        eor MusicBit,y
        sta MCELL,x
        ldx MCY
        lda MDIRTY
        ora MusicBit,x
        sta MDIRTY
        lda #0
        sta MLROW               ; the next generation is worked out again
        sta MHALF
.nf     lda joyNew
        bne .move
        lda frame               ; held: a cell every four frames
        and #3
        bne .done
        lda joy
        beq .done
.move   lda joy
        bpl .nrt                ; bit 7: right
        lda MCX
        cmp #M_W-1
        bcs .nrt
        inc MCX
.nrt    bit joy
        bvc .nl                 ; bit 6: left
        lda MCX
        beq .nl
        dec MCX
.nl     lda joy
        and #$20                ; down
        beq .nd
        lda MCY
        cmp #M_H-1
        bcs .nd
        inc MCY
.nd     lda joy
        and #$10                ; up
        beq .nu
        lda MCY
        beq .nu
        dec MCY
.nu     jmp MusicCursor
.done   rts

; The cursor, in the middle of its cell.
        SUBROUTINE
MusicCursor
        lda MCY
        asl
        asl
        asl
        clc
        adc #3
        tay
        lda MCX
        asl
        adc MCX
        asl
        adc #2
        jmp SetCursor

; MusicTick: once a frame. Both notes fade. Every M_TEMPO frames the bar
; moves a column and plays it. After the last column the next generation
; takes the board; if it is not worked out yet, because a cell was just
; changed, the bar waits a frame.
        SUBROUTINE
MusicTick
        lda MVOL0
        beq .v1
        dec MVOL0
        lda MVOL0
        sta AUDV0
.v1     lda MVOL1
        beq .v2
        dec MVOL1
        lda MVOL1
        sta AUDV1
.v2     dec MTICK
        bne .out
        lda #M_TEMPO
        sta MTICK
        lda MCOL
        cmp #M_W-1
        bne .adv
        lda MLROW
        cmp #M_H
        bcs .wrap
        lda #1
        sta MTICK
.out    rts
.wrap   ldx #15
.c      lda MNEXT,x
        sta MCELL,x
        dex
        bpl .c
        inc MGEN
        bne .g
        inc MGEN+1
.g      lda #0
        sta MLROW
        sta MHALF
        lda #$FF
        sta MDIRTY
        sta MCOL
.adv    inc MCOL
        lda MCOL                ; the cells in this column
        and #7
        tax
        lda MusicBit,x
        sta MT0
        lda MCOL
        lsr
        lsr
        lsr
        tax                     ; the column's byte of each row
        ldy #$FF
        sty MT2                 ; the highest note's row: the first found
        sty MT3                 ; the lowest note's: the last
        iny
.r      lda MCELL,x
        and MT0
        beq .n
        sty MT3
        lda MT2
        bpl .n
        sty MT2
.n      inx
        inx
        iny
        cpy #M_H
        bne .r
        ldx MT3
        bmi .out                ; no cell: the last notes fade out
        lda MusicNoteC,x
        sta AUDC0
        lda MusicNoteF,x
        sta AUDF0
        lda #M_VOL
        sta AUDV0
        sta MVOL0
        ldx MT2
        cpx MT3
        beq .one
        lda MusicNoteC,x
        sta AUDC1
        lda MusicNoteF,x
        sta AUDF1
        lda #M_VOL
        sta AUDV1
        sta MVOL1
        rts
.one    lda #0                  ; one cell: one voice
        sta AUDV1
        sta MVOL1
        rts

; MusicLife: a row of the next generation. A cell is alive next if it and
; its eight neighbours hold three live cells, or four and it is one of them.
        SUBROUTINE
MusicLife
        lda MLROW
        sec
        sbc #1
        and #M_H-1              ; the row above, round the edge
        asl
        tax
        ldy #0
        jsr MusicSum
        lda MLROW
        asl
        tax
        ldy #4
        jsr MusicSum
        lda MLROW
        clc
        adc #1
        and #M_H-1
        asl
        tax
        ldy #8
        jsr MusicSum
        lda MLROW
        asl
        tay                     ; the cell's own byte
        ldx #0
.b      lda MSUM,x
        eor MSUM+4,x
        sta MT1
        eor MSUM+8,x
        sta MT0                 ; the low bits' sum: its low bit
        lda MT1
        and MSUM+8,x
        sta MT1
        lda MSUM,x
        and MSUM+4,x
        ora MT1
        sta MT1                 ; and its carry
        lda MSUM+2,x
        eor MSUM+6,x
        sta MT2
        eor MSUM+10,x
        sta MT3                 ; the high bits' sum: its low bit
        lda MT2
        and MSUM+10,x
        sta MT2
        lda MSUM+2,x
        and MSUM+6,x
        ora MT2
        sta MT2                 ; and its carry: worth four
        lda MT1
        and MT3
        sta MT4                 ; worth four as well
        lda MT1
        eor MT3
        sta MT1                 ; worth two
        lda MT4
        ora MT2
        eor #$FF
        and MT0
        and MT1
        sta MT3                 ; three: one, two and no four
        lda MT0
        ora MT1
        eor #$FF
        sta MT0
        lda MT4
        eor MT2
        and MT0                 ; four: no one, no two, a single four
        and MCELL,y             ; and the cell alive
        ora MT3
        sta MNEXT,y
        iny
        inx
        cpx #2
        bne .b
        inc MLROW
        rts

; MusicSum: for the row of cells at MCELL+X, each cell's count of itself
; and the cells to its left and right, round the edge: the low bits to
; MSUM+Y and MSUM+1+Y, the high bits to MSUM+2+Y and MSUM+3+Y.
        SUBROUTINE
MusicSum
        lda MCELL+1,x
        lsr                     ; the row's last cell is left of its first
        lda MCELL,x
        ror
        sta MT0
        lda MCELL+1,x
        asl
        lda MCELL,x
        rol
        sta MT1
        eor MT0
        sta MT2
        eor MCELL,x
        sta MSUM,y
        lda MT2
        and MCELL,x
        sta MT2
        lda MT0
        and MT1
        ora MT2
        sta MSUM+2,y
        lda MCELL,x
        lsr
        lda MCELL+1,x
        ror
        sta MT0
        lda MCELL,x
        asl                     ; and its first is right of its last
        lda MCELL+1,x
        rol
        sta MT1
        eor MT0
        sta MT2
        eor MCELL+1,x
        sta MSUM+1,y
        lda MT2
        and MCELL+1,x
        sta MT2
        lda MT0
        and MT1
        ora MT2
        sta MSUM+3,y
        rts

; MusicText: a half line: the board's name, then the knob line.
        SUBROUTINE
MusicText
        lda #4
        sec
        sbc MTXT
        tax                     ; 0 to 3
        and #1
        beq .c0
        lda #12
.c0     sta tcol
        cpx #2
        bcs .knob
        lda #ST_ROW
        sta trow
        lda MKIND
        asl
        asl
        asl
        sta MT0
        asl
        adc MT0                 ; 24 characters a name
        adc tcol
        adc #<MusicNames
        sta tptr
        lda #>MusicNames
        adc #0
        sta tptr+1
        jmp .draw
.knob   lda #KN_ROW
        sta trow
        lda tcol
        clc
        adc #<MusicSKnob
        sta tptr
        lda #>MusicSKnob
        adc #0
        sta tptr+1
.draw   lda #12
        sta tlen
        jsr DrawStr
        dec MTXT
        bne .out
        jmp MusicCursor
.out    rts

MusicSKnob .byte "FIRE: CELL  RESET: NEXT "

; MusicBar: the bar on screen moves to the bar's column, in two calls: the
; old one off, then the new one on.
        SUBROUTINE
MusicBar
        ldx MBDRAWN
        bmi .on
        lda MusicBarMask,x
        eor #$FF
        sta g1
        lda #0
        sta g2
        lda MusicBarStrip,x
        tax
        jsr CaBar
        lda #$FF
        sta MBDRAWN
        rts
.on     ldx MCOL
        stx MBDRAWN
        lda #$FF
        sta g1
        lda MusicBarMask,x
        sta g2
        lda MusicBarStrip,x
        tax
        jmp CaBar

; MusicRow: half of a row of cells drawn: the first row that needs it. A
; cell is 5 dots by 7 in a space of 6 by 8.
        SUBROUTINE
MusicRow
        ldx #0
        lda MDIRTY
.f      asl
        bcs .got
        inx
        bne .f
.got    stx MROW
        txa
        asl
        tax
        lda MCELL,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda MusicPat0,y
        sta MTROW
        lda MusicPat1,y
        sta MTROW+1
        lda MusicPat2,y
        sta MTROW+2
        lda MCELL,x
        and #$0F
        tay
        lda MusicPat0,y
        sta MTROW+3
        lda MusicPat1,y
        sta MTROW+4
        lda MusicPat2,y
        sta MTROW+5
        lda MCELL+1,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda MusicPat0,y
        sta MTROW+6
        lda MusicPat1,y
        sta MTROW+7
        lda MusicPat2,y
        sta MTROW+8
        lda MCELL+1,x
        and #$0F
        tay
        lda MusicPat0,y
        sta MTROW+9
        lda MusicPat1,y
        sta MTROW+10
        lda MusicPat2,y
        sta MTROW+11
        jsr .bar
        lda MROW
        asl
        asl
        asl
        eor #$FF
        sec
        adc #79                 ; 79 - the cells' first row of dots
        tay
        lda MHALF
        bne .second
        jsr CaPutRow            ; four rows of dots
        dey
        jsr CaPutRow
        dey
        jsr CaPutRow
        dey
        jsr CaPutRow
        inc MHALF
        rts
.second tya
        sec
        sbc #4
        tay
        jsr CaPutRow            ; three more
        dey
        jsr CaPutRow
        dey
        jsr CaPutRow
        dey
        sty MT0
        ldx #11                 ; and the row of dots between rows of cells
        lda #0
.z      sta MTROW,x
        dex
        bpl .z
        jsr .bar
        ldy MT0
        jsr CaPutRow
        ldx MROW
        lda MusicBit,x
        eor #$FF
        and MDIRTY
        sta MDIRTY
        lda #0
        sta MHALF
        rts
.bar    ldx MBDRAWN             ; the bar's dot, if the bar is on screen
        bmi .nb
        ldy MusicBarStrip,x
        lda MTROW,y
        ora MusicBarMask,x
        sta MTROW,y
.nb     rts
