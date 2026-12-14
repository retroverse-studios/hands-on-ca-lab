; Sparks' variables. The first three blocks are where the fixed slice
; expects them: CAROW, BBNEW and BBC in the main file.
BTROW   ds 12                   ; CAROW: a row of the picture; or a row of cells read back, lit then lit-or-faded
BNEW    ds 6                    ; BBNEW: the row's new lit cells
BC      ds 6                    ; BBC: its old lit cells, which fade
; For each cell, how many of the three cells in the row above, in its own
; row and in the row below are lit: 0 to 3, as two bits, a byte of low
; bits and a byte of high bits for every eight cells.
BP0     ds 6                    ; the row above
BP1     ds 6
BS0     ds 6                    ; its own row
BS1     ds 6
BN0     ds 6                    ; the row below
BN1     ds 6
BFIRST  ds 6                    ; row 0's lit cells as they were, for row 31
BT0     ds 1                    ; scratch
BT1     ds 1
BT2     ds 1
BANY    ds 1                    ; not 0 if the row has, or had, a cell that is not dark
BROW    ds 1                    ; the row being worked out, or laid, or drawn
BPH     ds 1                    ; the step: see SparkLo
BGEN    ds 2                    ; generations, four decimal digits (BCD), low byte first
BCX     ds 1                    ; the cursor's cell
BCY     ds 1
BPLANT  ds 1                    ; 1: a spark goes in under the cursor before the next generation
BST     ds 1                    ; 0 the help page, 1 the room
BHELP   ds 1                    ; half lines of help drawn
BDIRTY  ds 1                    ; 1 when the count needs drawing
BSEED   ds 2                    ; the shift register random fields come from
BKIND   ds 1                    ; the Growing maze, which shares these: its board
BPX     ds 1                    ; and where the seed that fire asked for goes
BPY     ds 1
