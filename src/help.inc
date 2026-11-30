; Help pages, in the data slice. The kit's HelpStep draws them. A page is
; seven picture rows (where each line goes), then seven lines of 24 characters.
HelpLo  .byte <HelpTitle
HelpHi  .byte >HelpTitle

HelpTitle
        .byte 2, 12, 18, 24, 57, 63, 73
        .byte "       STILL LIFE       "
        .byte "PIECES LAND. THEN LIFE  "
        .byte "TAKES THEM. SHAPES THAT "
        .byte "HOLD STILL SCORE.       "
        .byte "STICK MOVES. FIRE TURNS."
        .byte "UP DROPS. DOWN HURRIES. "
        .byte "     FIRE TO PLAY       "
