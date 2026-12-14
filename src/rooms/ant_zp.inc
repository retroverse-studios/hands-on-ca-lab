; The Ant's variables.
AX      ds 1                    ; the ant: column 0 to 95
AY      ds 1                    ; row 0 to 63
ADIR    ds 1                    ; 0 up, 1 right, 2 down, 3 left
ASTEPS  ds 3                    ; steps taken, six decimal digits (BCD), low byte first
AQ      ds 1                    ; steps still to take this frame. 255: as many as there is time for
ACX     ds 1                    ; the cursor
ACY     ds 1
AST     ds 1                    ; 0 the help page, 1 the room
AHELP   ds 1                    ; half lines of help drawn
AFR     ds 1                    ; steps left of a fresh start
ADIRTY  ds 1                    ; 1 when the count needs drawing
ANUM    ds 6                    ; the count as characters
