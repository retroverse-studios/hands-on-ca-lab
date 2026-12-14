; The Sandpile's variables.
SROWBUF ds 12                   ; CAROW: a row of the picture. Bytes 2 to 9 also hold a row of cells, two bits each
SBOT    ds 8                    ; the lower row of dots of that row of cells
SFULL   ds 32                   ; for each row, how many of its cells hold four grains or more
SUN     ds 2                    ; how many cells do, in all
SROW    ds 1                    ; the row the search for one starts at
STX     ds 1                    ; the cell that is toppling
STY     ds 1
SCX     ds 1                    ; the cell being given a grain, or drawn
SCY     ds 1
SPH     ds 1                    ; 0 find a cell and topple it; 1 its four neighbours
SBUSY   ds 1                    ; 1 from a grain dropped until the pile is still
SX      ds 1                    ; the cursor's cell
SY      ds 1
SSL     ds 2                    ; topples since the last grain, four decimal digits (BCD), low byte first
SMO     ds 2                    ; the most so far
SKIND   ds 1                    ; the pile: 0 random, 1 full, 2 empty
SST     ds 1                    ; 0 the help page, 1 the room
SHELP   ds 1                    ; half lines of help drawn
SFR     ds 1                    ; a fresh start: 1 clearing, 2 filling, 3 the knob line. 0: done
SCNT    ds 1                    ; what is left of that step
SFROW   ds 1                    ; filling: the row
SFSUB   ds 1                    ; and the part of it: 0 the cells, 1 into memory, 2 onto the picture
SDIRTY  ds 1                    ; text to draw: bit 0 the slide, bit 1 the most
SSEED   ds 2                    ; the shift register random piles come from
SNUM    ds 4                    ; a count as characters
ST0     ds 1                    ; scratch
ST1     ds 1
ST2     ds 1
ST3     ds 1
