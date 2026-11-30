; Kept as the game goes between the title and the play room.
GMODE   ds 1                    ; 0 clock, 1 land
GRULE   ds 1                    ; 0 Conway, 1 Maze, 2 Cities
GNUM    ds 2                    ; the game asked for, decimal digits, low byte first. 0: any
GKEEP   ds 1                    ; 1: play the number in PNUM again
PNUM    ds 2                    ; the game being played
LFSR    ds 2                    ; the pieces' shift register
