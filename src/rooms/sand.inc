; The Sandpile: Bak, Tang and Wiesenfeld's. A cell with four grains gives
; one to each neighbour; grains pushed off the table are lost. The grains
; are kept a byte a cell in cartridge RAM, and drawn two dots by two: a
; cell's lit dots are its grains. The rule book is sims/sand_model.py;
; docs/rooms/the-sandpile.md is the spec.

S_N             = 32            ; cells each way
S_LEFT          = 16            ; the pile's left edge on the picture

        include "sand_tab.inc"

        SUBROUTINE
SandInit
        lda #0
        sta SST
        sta SHELP
        sta SFR
        sta SDIRTY
        sta SUN
        sta SUN+1
        sta SBUSY
        sta SKIND
        lda #$E1
        sta SSEED
        lda #$AC
        sta SSEED+1
        rts

        SUBROUTINE
SandWork
        ldx SST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta SST
        jmp SandFresh
.help   lda SHELP
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda SHELP
        ldx #HELP_SAND
        jsr HelpStep
        inc SHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne SandUnits
        jsr SandInput
SandUnits
        lda SFR                 ; a fresh start comes before anything
        beq .text
        TIME_LEFT 34
        bcc .out
        jsr SandFreshStep
        jmp SandUnits
.text   lda SDIRTY
        beq .pile
        TIME_LEFT TEXT_TICKS
        bcc .pile
        jsr SandText
        jmp SandUnits
.pile   lda SPH                 ; a cell half toppled comes first
        bne .spill
        lda SUN
        ora SUN+1
        bne .slide
        lda SBUSY               ; the pile is still: was it sliding?
        beq .out
        lda #0
        sta SBUSY
        lda SSL+1               ; the most so far
        cmp SMO+1
        bcc .show
        bne .more
        lda SSL
        cmp SMO
        bcc .show
.more   lda SSL
        sta SMO
        lda SSL+1
        sta SMO+1
.show   lda #3
        sta SDIRTY
        jmp SandUnits
.slide  TIME_LEFT 24
        bcc .out
        jsr SandTopple
        jmp SandUnits
.spill  TIME_LEFT 30
        bcc .out
        jsr SandSpill
        jmp SandUnits
.out    rts

; SandFresh: a new pile of the kind in SKIND. The frame count stirs the register.
        SUBROUTINE
SandFresh
        lda SSEED
        eor frame
        sta SSEED
        ora SSEED+1
        bne .ok
        inc SSEED
.ok     lda #0
        sta SUN
        sta SUN+1
        sta SPH
        sta SBUSY
        sta SSL
        sta SSL+1
        sta SMO
        sta SMO+1
        sta SDIRTY
        ldx #11
.z      sta SROWBUF,x           ; the picture's margins stay dark
        dex
        bpl .z
        lda #S_N/2
        sta SX
        sta SY
        lda #1
        sta SFR
        lda #12
        sta SCNT
        lda #$FF
        sta cur
        rts

; SandFreshStep: one step of a fresh start.
        SUBROUTINE
SandFreshStep
        ldx SFR
        dex
        bne .fill
        dec SCNT                ; 1: clear a column
        ldx SCNT
        bne .col
        lda #2
        sta SFR
        lda #0
        sta SFROW
        sta SFSUB
.col    jmp ClearCol
.fill   dex
        beq .row
        jmp .knob
.row    ldx SFSUB               ; 2: a row of the pile, in three parts
        bne .mem
        ldx #0                  ; the cells, two bits each
.g      ldy SKIND
        beq .rand
        lda #$FF                ; full: three grains everywhere
        dey
        beq .put
        lda #0                  ; empty
        beq .put
.rand   ldy #8                  ; eight steps of the register
.st     lsr SSEED+1
        ror SSEED
        bcc .nt
        lda SSEED+1
        eor #$B4
        sta SSEED+1
.nt     dey
        bne .st
        lda SSEED               ; each pair of bits becomes 1, 2, 2 or 3:
        sta ST0                 ; one more than the bits set in it
        and #$55
        sta ST1
        lda ST0
        and #$AA
        lsr
        eor ST1
        eor #$FF
        and #$55
        sta ST2
        lda ST1
        asl
        ora ST0
        and #$AA
        ora ST2
.put    sta SROWBUF+2,x
        inx
        cpx #8
        bne .g
        inc SFSUB
        rts
.mem    dex
        bne .pic
        ldx SFROW               ; into memory
        jsr SpFillRow
        inc SFSUB
        rts
.pic    ldx #7                  ; onto the picture: the dots of 0 to 3 grains
.d      lda SROWBUF+2,x
        sta ST0
        lsr
        and #$55
        sta SBOT,x              ; the lower right dot: 2 grains or more
        and ST0
        sta ST1                 ; the upper right: 3
        lda ST0
        and #$55
        asl
        ora ST0
        and #$AA                ; the upper left: 1 or more
        ora ST1
        sta SROWBUF+2,x
        dex
        bpl .d
        lda SFROW
        asl
        eor #$FF
        sec
        adc #79                 ; 79 - twice the row
        sta ST3
        tay
        jsr CaPutRow
        ldx #7
.b      lda SBOT,x
        sta SROWBUF+2,x
        dex
        bpl .b
        ldy ST3
        dey
        jsr CaPutRow
        ldx SFROW
        lda #0
        sta SFULL,x
        sta SFSUB
        inx
        stx SFROW
        cpx #S_N
        bne .done
        lda #3
        sta SFR
        lda #2
        sta SCNT
.done   rts
.knob   lda #KN_ROW             ; 3: the knob line, a half at a time
        sta trow
        dec SCNT
        bne .first
        lda #12
        sta tcol
        STR SandSKnob2, 12
        lda #0
        sta SFR
        lda #3
        sta SDIRTY
        jmp SandCursor
.first  lda #0
        sta tcol
        STR SandSKnob, 12
        rts

; The cursor on its cell.
        SUBROUTINE
SandCursor
        lda SY
        asl
        tay
        lda SX
        asl
        clc
        adc #S_LEFT
        jmp SetCursor

; The controls, once a frame. The stick moves the cursor a cell a push;
; fire drops a grain once the pile is still, and goes on dropping while it
; is held; RESET makes the next kind of pile.
        SUBROUTINE
SandInput
        lda btnNew
        and #$01
        beq .nr
        ldx SKIND
        inx
        cpx #3
        bcc .k
        ldx #0
.k      stx SKIND
        jmp SandFresh
.nr     lda SFR
        beq .go
        rts
.go     lda joyNew
        beq .fire
        bpl .nrt                ; bit 7: right
        lda SX
        cmp #S_N-1
        bcs .nrt
        inc SX
.nrt    bit joyNew
        bvc .nl                 ; bit 6: left
        lda SX
        beq .nl
        dec SX
.nl     lda joyNew
        and #$20                ; down
        beq .nd
        lda SY
        cmp #S_N-1
        bcs .nd
        inc SY
.nd     lda joyNew
        and #$10                ; up
        beq .nu
        lda SY
        beq .nu
        dec SY
.nu     jsr SandCursor
.fire   lda SBUSY               ; a grain only onto a still pile
        bne .tick
        bit btnNew
        bmi .drop
        bit btn                 ; held: one every eight frames
        bpl .tick
        lda frame
        and #7
        bne .tick
.drop   lda #0
        sta SSL
        sta SSL+1
        sta SPH
        lda #1
        sta SBUSY
        lda SX
        sta SCX
        lda SY
        sta SCY
        sta SROW
        jsr SandAdd
.tick   lda frame               ; while it slides, the count is drawn every 16 frames
        and #15
        bne .done
        lda SBUSY
        beq .done
        lda SDIRTY
        ora #1
        sta SDIRTY
.done   rts

; SandAdd: a grain to the cell SCX, SCY.
        SUBROUTINE
SandAdd ldx SCY
        ldy SCX
        jsr SpRd
        clc
        adc #1
        sta ST3
        ldx SCY
        ldy SCX
        jsr SpWr
        lda ST3
        cmp #4
        bne .n
        ldx SCY                 ; it has just become one that must topple
        inc SFULL,x
        inc SUN
        bne .n
        inc SUN+1
.n      cmp #5
        bcs SandRts             ; five or more looks the same as four
; SandDraw: the cell SCX, SCY drawn with A grains, 0 to 4.
SandDraw
        asl
        asl
        sta ST0
        lda SCX
        and #3
        tax
        ora ST0
        sta ST0                 ; grains times 4, plus the cell's place in its byte
        lda SNotPair,x
        sta g1
        ldx ST0
        lda STopPat,x
        sta g2
        lda SCY
        asl
        eor #$FF
        sec
        adc #79                 ; 79 - twice the row
        tay
        lda SCX
        lsr
        lsr
        clc
        adc #S_LEFT/8
        sta ST1                 ; the strip
        tax
        jsr CaMask
        ldx ST0
        lda SBotPat,x
        sta g2
        dey
        ldx ST1
        jmp CaMask
SandRts rts

; SandTopple: find a cell with four grains or more and take four from it.
; Its neighbours get theirs in SandSpill.
        SUBROUTINE
SandTopple
        ldx SROW
.s      lda SFULL,x
        bne .got
        inx
        cpx #S_N
        bcc .s
        ldx #0
        beq .s
.got    stx SROW
        stx STY
        stx SCY
        ldy #0
        jsr SpFind
        sty STX
        sty SCX
        ldx STY
        jsr SpRd
        sec
        sbc #4
        sta ST3
        ldx STY
        ldy STX
        jsr SpWr
        lda ST3
        cmp #4
        bcs .still
        ldx STY                 ; it need not topple again
        dec SFULL,x
        lda SUN
        bne .d
        dec SUN+1
.d      dec SUN
        lda ST3
        jsr SandDraw
.still  lda SSL                 ; count it, up to 9999
        and SSL+1
        cmp #$99
        beq .max
        sed
        clc
        lda SSL
        adc #1
        sta SSL
        lda SSL+1
        adc #0
        sta SSL+1
        cld
.max    lda #1
        sta SPH
        rts

; SandSpill: a grain to each neighbour of the cell STX, STY that is on the
; table. Then the search goes back a row, where a cell may now be full.
        SUBROUTINE
SandSpill
        lda STY
        sta SCY
        ldx STX
        inx
        cpx #S_N
        bcs .nr
        stx SCX
        jsr SandAdd
.nr     ldx STX
        dex
        bmi .nl
        stx SCX
        jsr SandAdd
.nl     lda STX
        sta SCX
        ldx STY
        inx
        cpx #S_N
        bcs .nd
        stx SCY
        jsr SandAdd
.nd     ldx STY
        dex
        bmi .nu
        stx SCY
        stx SROW
        jsr SandAdd
.nu     lda #0
        sta SPH
        rts

; SandText: half the status line a call. "SLIDE 0123  " and "MOST  0456  ".
        SUBROUTINE
SandText
        lda #ST_ROW
        sta trow
        lda SDIRTY
        lsr
        bcc .most
        asl
        sta SDIRTY
        lda #0
        sta tcol
        STR SandSSlide, 6
        ldx #SSL
        bne .num
.most   lda #0
        sta SDIRTY
        lda #12
        sta tcol
        STR SandSMost, 6
        ldx #SMO
.num    lda 1,x                 ; four digits from the two bytes at X
        jsr .two
        sta SNUM
        sty SNUM+1
        lda 0,x
        jsr .two
        sta SNUM+2
        sty SNUM+3
        lda #SNUM
        sta tptr
        lda #0
        sta tptr+1
        lda #4
        sta tlen
        jsr DrawStr
        STR SandSGap, 2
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

SandSSlide .byte "SLIDE "
SandSMost  .byte "MOST  "
SandSGap   .byte "  "
SandSKnob  .byte "FIRE: GRAIN "
SandSKnob2 .byte " RESET: NEW "
