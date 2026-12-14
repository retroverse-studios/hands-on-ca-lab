; The Loom's variables.
LNEW    ds 12                   ; the row being woven: CAROW, what CaPutRow writes
LROW    ds 12                   ; the row last woven. Bit 7 of the first byte is cell 0
LTMP    ds 12                   ; that row turned one cell left, eaten a bit at a time
LANS    ds 8                    ; the rule's eight answers, 0 or 1, by case
LRULE   ds 1                    ; the rule
LWIN    ds 1                    ; the three cells above the cell being woven, as 0 to 7
LB      ds 1                    ; the byte of the row the weaving has reached
LT      ds 1                    ; scratch
LY      ds 1                    ; the picture row the next woven row goes on, 0 to 63
LGEN    ds 1                    ; rows woven, for the tests
LPH     ds 1                    ; 0 between rows; 2-5 weaving, three bytes each; 6 put the row; 7 the dark row ahead
LWAIT   ds 1                    ; frames until the next row
LSOW    ds 1                    ; the next row is a seed: 1 one dot, 2 random. 0: woven
LICON   ds 1                    ; the icon the cursor is under, 0 to 7 from the left
LST     ds 1                    ; 0 the help page, 1 the room
LHELP   ds 1                    ; half lines of help drawn
LFRESH  ds 1                    ; steps left of a fresh start
LDIRTY  ds 1                    ; text to draw: bit 0 the rule's number, bit 1 its name
LSEED   ds 2                    ; the shift register random rows come from
LNUM    ds 4                    ; the rule's number as characters
