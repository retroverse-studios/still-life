LL      ds WH                   ; the well: columns 0 to 7 of each row
LH      ds WH                   ; and columns 8 to 11
PIECE   ds 1                    ; the falling piece, 0 to 8, or NOPIECE
ROT     ds 1
PX      ds 1
PY      ds 1
NEXT    ds 1
SCORE   ds 3                    ; decimal, low byte first
PIECES  ds 2                    ; pieces landed, decimal
GENS    ds 2                    ; generations, decimal
GAIN    ds 1                    ; what the last landing scored
FALLT   ds 1                    ; frames since the piece fell
GENT    ds 1                    ; frames since Life moved, clock mode
REPL    ds 1                    ; frames left has been held
REPR    ds 1
FLAGS   ds 1                    ; G_ bits
SETTLE  ds 1                    ; frames until the next piece. At the end: frames until fire counts
PNAME   ds 1                    ; the name shown, 0 none
JOB     ds 1                    ; the engine's job, J_
JROW    ds 1                    ; the row it has got to
JFLG    ds 1                    ; F_ bits
JCNT    ds 1                    ; cells that hold
JNAME   ds 1                    ; the new shape found, 0 none
JLO     ds 1                    ; the top row of the group being named
JHI     ds 1                    ; and the bottom
JCOL    ds 2                    ; the columns it covers
DIRTY   ds 3                    ; bit n: row n of the well needs drawing
TDIRTY  ds 2                    ; bit n: piece n of the text needs drawing
SFXT    ds 1                    ; frames the sound has left
TXT     ds 6                    ; characters on their way to the screen; the engine's scratch too
PICY    = TXT+5                 ; PutCells' picture row
