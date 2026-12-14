; Forest fire's variables. The first three blocks are where the fixed slice
; expects them: CAROW, BBNEW and BBC in the main file. WwPut also writes
; the six bytes at WWW, which are FP here, to a page nothing reads.
FTROW   ds 12                   ; CAROW: a row of the picture; or a row read back, the burning then the trees
FNEW    ds 6                    ; BBNEW: the row's cells that catch
FC      ds 6                    ; BBC: its trees that are left
FP      ds 6                    ; the burning cells of the row above, as they were
FS      ds 6                    ; of its own row
FN      ds 6                    ; of the row below
FZP     ds 1                    ; not 0 if the row above has fire; its own row; the row below
FZS     ds 1
FZN     ds 1
FT0     ds 1                    ; scratch
FT1     ds 1
FT2     ds 1
FANY    ds 1                    ; not 0 if the row has, or had, fire
FROW    ds 1                    ; the row being worked out, or laid
FPH     ds 1                    ; the step: see ForestLo
FGEN    ds 2                    ; generations, low byte first
FCX     ds 1                    ; the cursor's cell
FCY     ds 1
FPEND   ds 1                    ; 1: fire was pressed; lightning before the next generation
FST     ds 1                    ; 0 the help page, 1 the room
FHELP   ds 1                    ; half lines of help drawn
FSEED   ds 2                    ; the shift register
FTREES  ds 2                    ; trees, four decimal digits (BCD), low byte first
FBURNT  ds 2                    ; cells burnt since the last strike, the same
FK      ds 1                    ; cells picked for growth so far this generation
FDIRTY  ds 1                    ; 1 when the counts need drawing
