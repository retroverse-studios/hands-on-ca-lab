; The Loom: one-dimensional cellular automata. Each row of the picture is
; woven from the row above by a rule of eight answers, and the player turns
; the answers over. The weaving sweeps down the 64 rows and round again.
; The rule book is sims/loom_model.py; docs/rooms/the-loom.md is the spec.

L_SPEED         = 4             ; frames a row: 15 rows a second
L_ANS_ROW       = 69            ; the picture row of an answer's middle dot
L_CUR_ROW       = 71            ; and of the cursor under it
L_FRESH         = 28            ; steps in a fresh start: 12 columns, 7 panel rows, 1 dark row, 8 answers

        include "loom_tab.inc"

; Called once when the room is entered. The picture is already clear.
        SUBROUTINE
LoomInit
        lda #0
        sta LST
        sta LHELP
        sta LFRESH
        sta LPH
        sta LDIRTY
        sta LSOW
        lda #$E1
        sta LSEED
        lda #$AC
        sta LSEED+1
        rts

; Called twice a frame. A = 0 the first time, when the controls are fresh.
        SUBROUTINE
LoomWork
        ldx LST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta LST
        jmp LoomFresh
.help   lda LHELP               ; a help page is 14 half lines
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda LHELP
        ldx #HELP_LOOM
        jsr HelpStep
        inc LHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne .units
        jsr LoomInput
.units  lda LFRESH              ; a fresh start comes before anything
        beq .gen
        TIME_LEFT 18            ; its longest step is a column cleared, 14 ticks
        bcc .out
        jsr LoomFreshStep
        jmp .units
.gen    lda LPH
        bne .phase
        lda LWAIT               ; between rows
        bne .text
        TIME_LEFT 43            ; a random seed is the long one: 40.4 ticks measured
        bcc .out
        jsr LoomStart
        jmp .units
.phase  cmp #6
        bcs .put
        TIME_LEFT 13
        bcc .out
        jsr LoomWeave
        inc LPH
        jmp .units
.put    bne .gap
        TIME_LEFT 12
        bcc .out
        jsr LoomPut
        jmp .units
.gap    TIME_LEFT 10
        bcc .out
        jsr LoomGap
        jmp .units
.text   lda LDIRTY
        beq .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        jsr LoomText
        jmp .units
.out    rts

; LoomFresh: Rule 30 from one dot on clear cloth. The clearing and the
; panel are drawn a step a unit by LoomFreshStep.
        SUBROUTINE
LoomFresh
        lda #30
        sta LRULE
        lda #0
        sta LY
        sta LPH
        sta LICON
        sta LGEN
        lda #1
        sta LSOW
        sta LWAIT
        lda #3
        sta LDIRTY
        lda #L_FRESH
        sta LFRESH
        lda #$FF                ; no cursor until the panel is drawn
        sta cur
        rts

; LoomFreshStep: one step of a fresh start, counted down in LFRESH.
; 27-16 clear a column; 15-9 a row of the panel; 8 the dark row under it;
; 7-0 the middle dot of an answer that is on. After the last, the cursor.
        SUBROUTINE
LoomFreshStep
        dec LFRESH
        ldx LFRESH
        cpx #16
        bcc .panel
        txa
        sbc #16                 ; carry is set
        tax
        jmp ClearCol
.panel  cpx #9
        bcc .dark
        txa
        sbc #9                  ; the panel's row, 0 to 6
        sta LT
        asl
        asl
        sta LB
        asl
        adc LB                  ; times 12; carry is clear
        tay
        ldx #0
.c      lda LoomIcons,y
        sta LNEW,x
        iny
        inx
        cpx #12
        bne .c
        lda #79-64
        sec
        sbc LT
        tay
        jmp CaPutRow
.dark   cpx #8
        bne .dot
        ldy #79-L_CUR_ROW
        jmp CaBlankRow
.dot    lda LRULE
        and LoomMask,x
        beq .last
        lda LoomX,x
        tax
        ldy #L_ANS_ROW
        jsr Plot
.last   lda LFRESH
        bne .done
        jmp LoomCursor
.done   rts

; The cursor under the chosen icon.
        SUBROUTINE
LoomCursor
        ldx LICON
        lda LoomX,x
        ldy #L_CUR_ROW
        jmp SetCursor

; The controls, once a frame. Left and right choose a case, fire turns its
; answer over, up sows a dot, down a random row, RESET starts again. A
; changed rule or a seed takes effect when the next row starts.
        SUBROUTINE
LoomInput
        lda LWAIT
        beq .w
        dec LWAIT
.w      lda btnNew
        and #$01                ; RESET
        beq .nr
        jmp LoomFresh
.nr     lda LFRESH
        bne .done               ; nothing else until the panel is drawn
        lda btnNew
        bpl .nf
        ldx LICON               ; fire: the answer over, and its dot
        lda LRULE
        eor LoomMask,x
        sta LRULE
        lda LoomX,x
        tax
        ldy #L_ANS_ROW
        jsr FlipDot
        lda #3
        sta LDIRTY
.nf     lda joyNew
        and #$10                ; up: one dot
        beq .nu
        lda #1
        sta LSOW
.nu     lda joyNew
        and #$20                ; down: a random row. The frame count stirs the register
        beq .nd
        lda #2
        sta LSOW
        lda LSEED
        eor frame
        sta LSEED
        ora LSEED+1
        bne .nd
        inc LSEED               ; a register of all zeros would stay so
.nd     lda joyNew
        bpl .nrt                ; bit 7: right
        inc LICON
.nrt    bit joyNew
        bvc .nl                 ; bit 6: left
        dec LICON
.nl     lda joyNew
        and #$C0
        beq .done
        lda LICON
        and #7                  ; past either end goes round
        sta LICON
        jmp LoomCursor
.done   rts

; LOOM_PREP row: make ready to weave from the twelve bytes at {1}. LTMP is
; that row turned one cell left, so its bits come out as cells 1, 2 ... 95,
; 0; the window starts as cell 95 and cell 0.
        MAC LOOM_PREP
        lda {1}
        asl
        ldx #11
.r      lda {1},x
        rol
        sta LTMP,x
        dex
        bpl .r
        lda {1}+11
        lsr
        lda #0
        rol
        sta LWIN
        lda {1}
        asl
        rol LWIN
        lda #0
        sta LB
        ENDM

; LoomExpand: the eight answers of rule A into LANS, answer x from bit x.
        SUBROUTINE
LoomExpand
        sta LT
        ldx #0
.e      lda #0
        lsr LT
        rol
        sta LANS,x
        inx
        cpx #8
        bne .e
        rts

; LoomRand: eight steps of the shift register. A = its low byte. Keeps X.
        SUBROUTINE
LoomRand
        ldy #8
.step   lsr LSEED+1
        ror LSEED
        bcc .nt
        lda LSEED+1
        eor #$B4
        sta LSEED+1
.nt     dey
        bne .step
        lda LSEED
        rts

; LoomSeed: a first row into LNEW. Y = 1 one dot, anything else a random row.
        SUBROUTINE
LoomSeed
        dey
        bne .random
        ldx #11
        lda #0
.z      sta LNEW,x
        dex
        bpl .z
        lda #$80                ; one dot: cell 48
        sta LNEW+6
        rts
.random ldx #0
.byte   jsr LoomRand
        sta LNEW,x
        inx
        cpx #12
        bne .byte
        rts

; LoomStart: begin a row. The rule's answers are laid out afresh, so a
; flip never lands in the middle of a row. Then either a seed, which goes
; straight to LoomPut, or the row above made ready to weave from.
        SUBROUTINE
LoomStart
        lda #L_SPEED
        sta LWAIT
        lda LRULE
        jsr LoomExpand
        ldy LSOW
        beq .weave
        lda #0
        sta LSOW
        jsr LoomSeed
        lda #6
        sta LPH
        rts
.weave  LOOM_PREP LROW
        lda #2
        sta LPH
        rts

; LoomWeave: three bytes of the new row, 24 cells. For each cell the next
; cell of the row above is shifted into the window, the window picks the
; answer, and the answer is shifted into the new row.
        SUBROUTINE
LoomWeave
        lda #3
        sta LT
        ldx LB
        lda LWIN
.byte
        REPEAT 8
        asl LTMP,x
        rol
        and #7
        tay
        lda LANS,y
        lsr
        rol LNEW,x
        tya
        REPEND
        inx
        dec LT
        bne .byte
        sta LWIN
        stx LB
        rts

; LoomPut: the new row onto the picture, and kept as the row above the next.
        SUBROUTINE
LoomPut
        lda #79
        sec
        sbc LY
        tay
        jsr CaPutRow
        ldx #11
.c      lda LNEW,x
        sta LROW,x
        dex
        bpl .c
        inc LPH
        rts

; LoomGap: on to the next row, and a dark row there, ahead of the weaving.
        SUBROUTINE
LoomGap
        lda LY
        clc
        adc #1
        and #63
        sta LY
        lda #79
        sec
        sbc LY
        tay
        jsr CaBlankRow
        inc LGEN
        lda #0
        sta LPH
        rts

; LoomText: one piece of the text line a call. "RULE 030" and four spaces,
; then the rule's name, if it has one.
        SUBROUTINE
LoomText
        lda #KN_ROW
        sta trow
        lda LDIRTY
        lsr
        bcc .name
        asl                     ; bit 0 off
        sta LDIRTY
        lda #0
        sta tcol
        STR LoomSRule, 4
        jsr LoomNum
        STR LoomSBlank, 4
        rts
.name   lda #0
        sta LDIRTY
        lda #12
        sta tcol
        ldx #LOOM_NAMES-1
.f      lda LoomNameRule,x
        cmp LRULE
        beq .found
        dex
        bpl .f
        ldx #LOOM_NAMES         ; no name: twelve spaces
.found  lda LoomNameLo,x
        sta tptr
        lda LoomNameHi,x
        sta tptr+1
        lda #12
        sta tlen
        jmp DrawStr

; LoomNum: the rule in LRULE as " 030", drawn at tcol, trow.
        SUBROUTINE
LoomNum lda LRULE
        ldx #"0"
.h      cmp #100
        bcc .t0
        sbc #100
        inx
        bne .h
.t0     stx LNUM+1
        ldx #"0"
.t      cmp #10
        bcc .o
        sbc #10
        inx
        bne .t
.o      stx LNUM+2
        ora #"0"
        sta LNUM+3
        lda #" "
        sta LNUM
LoomNumDraw
        lda #LNUM
        sta tptr
        lda #0
        sta tptr+1
        lda #4
        sta tlen
        jmp DrawStr

LoomSRule .byte "RULE"
LoomSBlank .byte "    "
