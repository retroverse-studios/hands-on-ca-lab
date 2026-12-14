; The Ant: Langton's ant. On a dark dot it turns right, on a lit dot left;
; it turns the dot over and steps forward. It starts slowly, so the rule can
; be seen, and then runs as fast as the console can. The rule book is
; sims/ant_model.py; docs/rooms/the-ant.md is the spec.

A_FRESH         = 14            ; steps in a fresh start: 12 columns, 2 halves of the knob line

; Called once when the room is entered. The picture is already clear.
        SUBROUTINE
AntInit
        lda #0
        sta AST
        sta AHELP
        sta AFR
        sta AQ
        sta ADIRTY
        rts

; Called twice a frame. A = 0 the first time, when the controls are fresh.
        SUBROUTINE
AntWork
        ldx AST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta AST
        jmp AntFresh
.help   lda AHELP               ; a help page is 14 half lines
        cmp #14
        bcs .hout
        TIME_LEFT TEXT_TICKS
        bcc .hout
        lda AHELP
        ldx #HELP_ANT
        jsr HelpStep
        inc AHELP
        jmp .help
.hout   rts
.room   cmp #0
        bne .units
        jsr AntInput
.units  lda AFR                 ; a fresh start comes before anything
        beq .text
        TIME_LEFT TEXT_TICKS    ; its longest step is half a line of text
        bcc .out
        jsr AntFreshStep
        jmp .units
.text   lda ADIRTY              ; the count, now and then
        beq .steps
        TIME_LEFT TEXT_TICKS
        bcc .out
        jsr AntText
.steps  lda AQ
        beq .out
        TIME_LEFT 7             ; a step is under 5 ticks
        bcc .out
        jsr AntStep
        lda AQ
        cmp #255
        beq .steps
        dec AQ
        jmp .steps
.out    rts

; AntFresh: a dark field, the ant in the middle facing up, no steps taken.
        SUBROUTINE
AntFresh
        lda #48
        sta AX
        sta ACX
        lda #32
        sta AY
        lda #20
        sta ACY
        lda #0
        sta ADIR
        sta ASTEPS
        sta ASTEPS+1
        sta ASTEPS+2
        sta AQ
        sta ADIRTY
        lda #A_FRESH
        sta AFR
        lda #$FF                ; no cursor until the field is clear
        sta cur
        rts

; AntFreshStep: 13-2 clear a column; 1 and 0 the two halves of the knob
; line. After the last, the cursor and the count.
        SUBROUTINE
AntFreshStep
        dec AFR
        ldx AFR
        cpx #2
        bcc .knob
        dex
        dex
        jmp ClearCol
.knob   lda #KN_ROW
        sta trow
        txa
        bne .first
        lda #12                 ; the second half
        sta tcol
        STR AntSKnob2, 12
        lda #1
        sta ADIRTY
        jmp AntCursor
.first  lda #0
        sta tcol
        STR AntSKnob, 12
        rts

        SUBROUTINE
AntCursor
        lda ACX
        ldy ACY
        jmp SetCursor

; The controls, once a frame: the stick moves the cursor, fire turns over
; the dot under it, RESET starts again. Then how many steps the ant takes
; this frame: few at first, so that the rule can be seen.
        SUBROUTINE
AntInput
        lda btnNew
        and #$01                ; RESET
        beq .nr
        jmp AntFresh
.nr     lda AFR
        beq .go
        rts                     ; nothing else until the field is clear
.go     lda btnNew
        bpl .nf
        ldx ACX                 ; fire: the dot under the cursor
        ldy ACY
        jsr FlipDot
.nf     lda joy
        beq .pace
        bpl .nrt                ; bit 7: right
        lda ACX
        cmp #94
        bcs .nrt
        inc ACX
.nrt    bit joy
        bvc .nl                 ; bit 6: left
        lda ACX
        beq .nl
        dec ACX
.nl     lda joy
        and #$20                ; down
        beq .nd
        lda ACY
        cmp #63
        bcs .nd
        inc ACY
.nd     lda joy
        and #$10                ; up
        beq .nu
        lda ACY
        beq .nu
        dec ACY
.nu     jsr AntCursor
.pace   lda frame
        and #15
        bne .nt
        lda #1                  ; the count is drawn every 16 frames
        sta ADIRTY
.nt     ldx #255                ; 500 steps or more: full speed
        lda ASTEPS+2
        bne .set
        lda ASTEPS+1
        cmp #$05
        bcs .set
        ldx #4                  ; 100 to 499: four a frame
        cmp #$01
        bcs .set
        ldx #0
        lda ASTEPS
        cmp #$20
        bcs .mid
        lda frame               ; under 20: one every 16 frames
        and #15
        bne .set
        inx
        bne .set
.mid    lda frame               ; 20 to 99: one every other frame
        lsr
        bcs .set
        inx
.set    stx AQ
        rts

; AntStep: one step. About 4 ticks.
        SUBROUTINE
AntStep ldx AX
        ldy AY
        jsr FlipDot             ; Z set if the dot was dark
        beq .right
        dec ADIR                ; lit: left
        dec ADIR
.right  inc ADIR                ; dark: right
        lda ADIR
        and #3
        sta ADIR
        beq .up
        cmp #2
        beq .down
        bcs .left
        inc AX                  ; right
        lda AX
        cmp #96
        bcc .count
        lda #0
        sta AX
        beq .count
.left   dec AX
        bpl .count
        lda #95
        sta AX
        bne .count
.up     dec AY
        bpl .count
        lda #63
        sta AY
        bne .count
.down   inc AY
        lda AY
        and #63
        sta AY
.count  sed
        clc
        lda ASTEPS
        adc #1
        sta ASTEPS
        lda ASTEPS+1
        adc #0
        sta ASTEPS+1
        lda ASTEPS+2
        adc #0
        sta ASTEPS+2
        cld
        rts

; AntText: "STEPS 012345" on the status line.
        SUBROUTINE
AntText lda #0
        sta ADIRTY
        sta tcol
        lda #ST_ROW
        sta trow
        STR AntSSteps, 6
        ldx #2                  ; the high byte first
        ldy #0
.d      lda ASTEPS,x
        lsr
        lsr
        lsr
        lsr
        ora #"0"
        sta ANUM,y
        iny
        lda ASTEPS,x
        and #$0F
        ora #"0"
        sta ANUM,y
        iny
        dex
        bpl .d
        lda #ANUM
        sta tptr
        lda #0
        sta tptr+1
        lda #6
        sta tlen
        jmp DrawStr

AntSSteps .byte "STEPS "
AntSKnob  .byte "STICK AND FI"
AntSKnob2 .byte "RE FLIP DOTS"
