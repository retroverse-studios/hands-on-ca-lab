; Read the cloth: a hidden rule weaves the top piece; the player sets the
; eight answers until their piece, from the same first row, is the same
; cloth. In the Loom's slice, and built from the Loom's routines. The rule
; book is sims/read_model.py; docs/rooms/read-the-cloth.md is the spec.

R_PIECE         = 30            ; rows in a piece
R_TOP           = 0             ; the picture row each piece starts on
R_BOTTOM        = 34

        SUBROUTINE
ReadInit
        lda #0
        sta LST
        sta LHELP
        sta LFRESH
        sta LDIRTY
        sta RPH
        lda #$E1
        sta LSEED
        lda #$AC
        sta LSEED+1
        rts

        SUBROUTINE
ReadWork
        ldx LST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room, and an easy puzzle
        sta LST
        lda #0
        jmp ReadNew
.help   lda LHELP
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda LHELP
        ldx #HELP_READ
        jsr HelpStep
        inc LHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne ReadUnits
        jsr ReadControls
ReadUnits
        lda LFRESH              ; a fresh start comes before anything
        beq .text
        TIME_LEFT 18
        bcc .out
        jsr LoomFreshStep
        jmp ReadUnits
.text   lda LDIRTY
        beq .steps
        TIME_LEFT TEXT_TICKS
        bcc .steps
        jsr ReadText
        jmp ReadUnits
.steps  ldx RPH
        beq .out
        lda INTIM               ; TIME_LEFT, with the step's own need
        bpl .t
        lda #0
.t      cmp ReadTicks,x
        bcc .out
        jsr ReadDo
        jmp ReadUnits
.out    rts
ReadDo  lda ReadHi,x            ; to step X, which returns to ReadWork
        pha
        lda ReadLo,x
        pha
        rts

; The steps of weaving both pieces, and the timer ticks each needs.
ReadTicks .byte 0, 45, 10, 10, 10, 13, 13, 13, 13, 12, 10, 13, 13, 13, 13, 14, 6, 6
ReadLo  .byte 0, <(ReadGen-1), <(ReadPutTop-1), <(ReadPutBot-1), <(ReadPrepT-1)
        .byte <(ReadWeave-1), <(ReadWeave-1), <(ReadWeave-1), <(ReadWeave-1), <(ReadKeepT-1), <(ReadPrepM-1)
        .byte <(ReadWeave-1), <(ReadWeave-1), <(ReadWeave-1), <(ReadWeave-1), <(ReadKeepM-1), <(ReadEnd-1), <(ReadPick-1)
ReadHi  .byte 0, >(ReadGen-1), >(ReadPutTop-1), >(ReadPutBot-1), >(ReadPrepT-1)
        .byte >(ReadWeave-1), >(ReadWeave-1), >(ReadWeave-1), >(ReadWeave-1), >(ReadKeepT-1), >(ReadPrepM-1)
        .byte >(ReadWeave-1), >(ReadWeave-1), >(ReadWeave-1), >(ReadWeave-1), >(ReadKeepM-1), >(ReadEnd-1), >(ReadPick-1)

; 17: pick a puzzle. The hidden rule is the register's next byte.
        SUBROUTINE
ReadPick
        jsr LoomRand
        sta RHID
        lda LSEED
        sta RSEED0
        lda LSEED+1
        sta RSEED0+1
        lda #1
        sta RDRAWT
        sta RPH
        rts

; 1: the first row, the same every time this puzzle is woven.
        SUBROUTINE
ReadGen lda RSEED0
        sta LSEED
        lda RSEED0+1
        sta LSEED+1
        ldy RKIND               ; LoomSeed: 1 is a dot, 0 a random row
        jsr LoomSeed
        ldx #11
.c      lda LNEW,x
        sta LROW,x
        sta RROW,x
        dex
        bpl .c
        lda #0
        sta RY
        sta RBAD
        inc RPH
        rts

; 2, 3: the first row at the top of each piece.
        SUBROUTINE
ReadPutTop
        lda RDRAWT
        beq .no
        ldy #79-R_TOP
        jsr CaPutRow
.no     inc RPH
        rts
ReadPutBot
        ldy #79-R_BOTTOM
        jsr CaPutRow
        inc RPH
        rts

; 4, 10: the answers of one rule, and its piece's last row made ready.
        SUBROUTINE
ReadPrepT
        lda RHID
        jsr LoomExpand
        LOOM_PREP RROW
        inc RPH
        rts
        SUBROUTINE
ReadPrepM
        lda LRULE
        jsr LoomExpand
        LOOM_PREP LROW
        inc RPH
        rts

; 5-8, 11-14: 24 cells of a new row.
ReadWeave
        jsr LoomWeave
        inc RPH
        rts

; 9: the hidden rule's new row kept, and drawn if the top piece is new.
        SUBROUTINE
ReadKeepT
        ldx #11
.c      lda LNEW,x
        sta RROW,x
        dex
        bpl .c
        lda RDRAWT
        beq .no
        lda #79-R_TOP-1
        sec
        sbc RY
        tay
        jsr CaPutRow
.no     inc RPH
        rts

; 15: the player's new row held against the hidden rule's, kept and drawn.
        SUBROUTINE
ReadKeepM
        ldx #11
.c      lda LNEW,x
        sta LROW,x
        eor RROW,x
        ora RBAD
        sta RBAD
        dex
        bpl .c
        lda #79-R_BOTTOM-1
        sec
        sbc RY
        tay
        jsr CaPutRow
        inc RY
        lda RY
        cmp #R_PIECE-1
        lda #16
        bcs .set
        lda #4
.set    sta RPH
        rts

; 16: both pieces woven. The same cloth? A puzzle that every answer off
; would solve is passed over for the next.
        SUBROUTINE
ReadEnd lda #0
        sta RPH
        lda RBAD
        bne .done
        lda LRULE
        ora RFLIPS
        bne .solved
        lda #17
        sta RPH
        rts
.solved lda #1
        sta RSOLVED
        lda #3
        sta LDIRTY
.done   lda #0
        sta RDRAWT
        rts

; ReadNew: a new puzzle. A = 0 a random first row, 1 one dot. The frame
; count stirs the register; the puzzle is picked once the panel is drawn.
        SUBROUTINE
ReadNew sta RKIND
        lda LSEED
        eor frame
        sta LSEED
        ora LSEED+1
        bne .ok
        inc LSEED
.ok     lda #17
        bne ReadClean
; ReadReset: the same puzzle, every answer off again.
ReadReset
        lda #1
ReadClean
        sta RPH
        lda #0
        sta LRULE
        sta RFLIPS
        sta RSOLVED
        sta LICON
        lda #1
        sta RDRAWT
        lda #3
        sta LDIRTY
        lda #L_FRESH
        sta LFRESH
        lda #$FF
        sta cur
        rts

; The controls, once a frame. Left and right choose a case, fire turns its
; answer over and the bottom piece is woven again. Up is a new puzzle, down
; a hard one, RESET this one again. Once it is solved, fire is the next.
        SUBROUTINE
ReadControls
        lda btnNew
        and #$01
        bne ReadReset
        lda LFRESH
        bne .done
        lda btnNew
        bpl .nf
        lda RSOLVED
        beq .flip
        lda RKIND
        jmp ReadNew
.flip   ldx LICON
        lda LRULE
        eor LoomMask,x
        sta LRULE
        lda LoomX,x
        tax
        ldy #L_ANS_ROW
        jsr FlipDot
        sed
        clc
        lda RFLIPS
        adc #1
        sta RFLIPS
        cld
        lda #3
        sta LDIRTY
        lda #1                  ; weave again from the first row
        sta RPH
.nf     lda joyNew
        and #$10                ; up
        beq .nu
        lda #0
        jmp ReadNew
.nu     lda joyNew
        and #$20                ; down
        beq .nd
        lda #1
        jmp ReadNew
.nd     lda joyNew
        bpl .nrt
        inc LICON
.nrt    bit joyNew
        bvc .nl
        dec LICON
.nl     lda joyNew
        and #$C0
        beq .done
        lda LICON
        and #7
        sta LICON
        jmp LoomCursor
.done   rts

; ReadText: half the text line a call. Unsolved: "FLIPS 07    " and "COPY
; THE TOP". Solved: "RULE 030    " and "IN 07 FLIPS ".
        SUBROUTINE
ReadText
        lda #KN_ROW
        sta trow
        lda RFLIPS              ; the flips as " 07 " and as "07"
        lsr
        lsr
        lsr
        lsr
        ora #"0"
        sta LNUM+1
        lda RFLIPS
        and #$0F
        ora #"0"
        sta LNUM+2
        lda #" "
        sta LNUM
        sta LNUM+3
        lda LDIRTY
        lsr
        bcc .right
        asl
        sta LDIRTY
        lda #0
        sta tcol
        lda RSOLVED
        bne .rule
        STR ReadSFlips, 6
        lda #LNUM+1
        sta tptr
        lda #0
        sta tptr+1
        lda #2
        sta tlen
        jsr DrawStr
        jmp .blank
.rule   STR LoomSRule, 4
        jsr LoomNum
.blank  STR LoomSBlank, 4
        rts
.right  lda #0
        sta LDIRTY
        lda #12
        sta tcol
        lda RSOLVED
        bne .in
        STR ReadSCopy, 12
        rts
.in     STR ReadSIn, 2
        jsr LoomNumDraw
        STR ReadSFlips2, 6
        rts

ReadSFlips  .byte "FLIPS "
ReadSFlips2 .byte "FLIPS "
ReadSCopy   .byte "COPY THE TOP"
ReadSIn     .byte "IN"
