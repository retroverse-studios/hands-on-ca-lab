; Wire's variables. The first four blocks are where the fixed slice expects
; them: CAROW, BBNEW, BBC and WWW in the main file.
WTROW   ds 12                   ; CAROW: a row of the picture; or a row read back, heads then tails
WNEW    ds 6                    ; BBNEW: the row's new heads
WC      ds 6                    ; BBC: its new tails, the old heads
WWIRE   ds 6                    ; WWW: its wire
; For each cell, how many of the three cells in the row above, in its own
; row and in the row below are heads: 0 to 3, as two bits, a byte of low
; bits and a byte of high bits for every eight cells.
WP0     ds 6                    ; the row above
WP1     ds 6
WS0     ds 6                    ; its own row
WS1     ds 6
WN0     ds 6                    ; the row below
WN1     ds 6
WZP     ds 1                    ; not 0 if the row above has a head; its own row; the row below
WZS     ds 1
WZN     ds 1
WT0     ds 1                    ; scratch; WT0 and WT1 are also a pointer
WT1     ds 1
WT2     ds 1
WT3     ds 1
WANY    ds 1                    ; not 0 if the row has, or had, a head or a tail
WROW    ds 1                    ; the row being worked out, or laid
WPH     ds 1                    ; the step: see WireLo
WGEN    ds 2                    ; generations, low byte first
WCX     ds 1                    ; the cursor's cell
WCY     ds 1
WPEND   ds 1                    ; 1: fire was pressed; the cell under the cursor changes before the next generation
WST     ds 1                    ; 0 the help page, 1 the room
WHELP   ds 1                    ; half lines of help drawn
WKIND   ds 1                    ; the board: 0 the clock, 1 the diodes, 2 empty
WLP     ds 1                    ; laying a board: where its next spark is in WireSparks
