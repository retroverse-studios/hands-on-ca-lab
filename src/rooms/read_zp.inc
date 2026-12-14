; Read the cloth's variables, after the Loom's, which it uses too: LROW is
; the last row of the player's piece, LRULE their rule.
RROW    ds 12                   ; the last row of the hidden rule's piece
RHID    ds 1                    ; the hidden rule
RSEED0  ds 2                    ; the shift register as it was before the first row was made
RKIND   ds 1                    ; the first row: 0 random, 1 one dot
RY      ds 1                    ; rows of each piece woven so far, less one
RBAD    ds 1                    ; not 0 once a row of the two pieces has differed
RPH     ds 1                    ; the step of weaving: 0 none, 1-16 below, 17 pick a puzzle
RFLIPS  ds 1                    ; flips made, two decimal digits (BCD)
RSOLVED ds 1                    ; 1 when the pieces are the same cloth
RDRAWT  ds 1                    ; 1 while the top piece still has to be drawn
