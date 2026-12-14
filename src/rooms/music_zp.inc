; The Music box's variables. MTROW is where the fixed slice expects a row
; of the picture: CAROW in the main file. CaBar uses its first two bytes.
MTROW   ds 12                   ; CAROW: a row of the picture
MCELL   ds 16                   ; the cells: two bytes a row, the first cell in the highest bit
MNEXT   ds 16                   ; the next generation, as far as it is worked out
; For a cell, how many of the three cells in a row are alive: 0 to 3, as
; two bits. For the row above, the cell's own row and the row below: the
; two bytes of low bits, then the two of high bits.
MSUM    ds 12
MT0     ds 1                    ; scratch
MT1     ds 1
MT2     ds 1
MT3     ds 1
MT4     ds 1
MCOL    ds 1                    ; the bar's column, 0 to 15; $FF before it starts
MTICK   ds 1                    ; frames until the bar moves
MBDRAWN ds 1                    ; the column whose bar is on screen; $FF for none
MLROW   ds 1                    ; rows of MNEXT worked out: 8 when it is ready
MDIRTY  ds 1                    ; the rows of cells to draw again: bit 7 is row 0
MHALF   ds 1                    ; 1 when the top half of the first of them is drawn
MROW    ds 1                    ; the row being drawn
MGEN    ds 2                    ; generations, low byte first
MCX     ds 1                    ; the cursor's cell
MCY     ds 1
MST     ds 1                    ; 0 the help page, 1 the room
MHELP   ds 1                    ; half lines of help drawn
MKIND   ds 1                    ; the board: see MusicNames
MTXT    ds 1                    ; half lines of text still to draw
MVOL0   ds 1                    ; each voice's volume
MVOL1   ds 1
