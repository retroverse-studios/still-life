; The title and the settings: LIFE, RULE and GAME. Up and down choose a
; line, left and right change it, fire or RESET starts.

TT_PAGE = 0
T_LINE_TICKS = 38

        SUBROUTINE
TitleInit
        lda #0
        sta THALF
        sta TREP
        sta GKEEP
        lda TCUR                ; (whatever the variables held: keep it in range)
        cmp #4
        bcc .ok
        lda #0
        sta TCUR
.ok     lda GPLAY               ; (at power on this byte holds the kit's table page)
        cmp #2
        bcc .p
        lda #0
        sta GPLAY
.p      lda #$0F
        sta TLINES
        rts

        SUBROUTINE
TitleWork
        cmp #0
        bne .draw
        lda #TITLE_COL          ; the first level's colour (a game over leaves grey)
        sta COLUP0
        sta COLUP1
        jsr TitleInput
.draw   lda THALF               ; the page first, a half line a unit
        cmp #14
        bcs .lines
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda THALF
        ldx #TT_PAGE
        jsr HelpStep
        inc THALF
        jmp .draw
.lines  lda TLINES
        beq .out
        TIME_LEFT T_LINE_TICKS
        bcc .out
        ldx #0
        lda TLINES
.f      lsr
        bcs .got
        inx
        bne .f
.got    lda TBit,x
        eor TLINES
        sta TLINES
        jsr TitleLine
        jmp .draw
.out    rts

        SUBROUTINE
TitleInput
        lda btnNew
        and #$81                ; fire or RESET
        beq .stay
        lda #ROOM_PLAY
        ldx GPLAY
        beq .one
        lda #ROOM_DUEL
.one    sta nextroom
        rts
.stay   lda joyNew
        and #$10                ; up
        beq .nu
        jsr TitleMark
        dec TCUR
        bpl .mu
        lda #3
        sta TCUR
.mu     jsr TitleMark
.nu     lda joyNew
        and #$20                ; down
        beq .nd
        jsr TitleMark
        inc TCUR
        lda TCUR
        cmp #4
        bcc .md
        lda #0
        sta TCUR
.md     jsr TitleMark
.nd     lda joy
        and #$C0                ; left or right: at once, then after a wait, then faster
        bne .held
        sta TREP
        rts
.held   lda TREP
        beq .go
        inc TREP
        lda TREP
        cmp #24
        bcc .no
        lda #20                 ; every fourth frame while held
        sta TREP
        lda TCUR
        cmp #2                  ; only the game number repeats
        bne .no
        beq .change
.go     inc TREP
.change jsr TitleMark
        bit joy
        bmi .right
        ldx TCUR
        beq .mode
        dex
        beq .ruleL
        dex
        bne .players
        sed                     ; the game number, down
        sec
        lda GNUM
        sbc #1
        sta GNUM
        lda GNUM+1
        sbc #0
        sta GNUM+1
        cld
        cmp #$99                ; below 0: round to 999
        bne .no
        lda #$09
        sta GNUM+1
.no     rts
.right  ldx TCUR
        beq .mode
        dex
        beq .ruleR
        dex
        bne .players
        sed                     ; the game number, up
        clc
        lda GNUM
        adc #1
        sta GNUM
        lda GNUM+1
        adc #0
        sta GNUM+1
        cld
        cmp #$10                ; past 999: round to 0, any game
        bne .no
        lda #0
        sta GNUM+1
        rts
.mode   lda GPLAY               ; two players: always the clock
        bne .no
        lda GMODE
        eor #1
        sta GMODE
        rts
.players lda GPLAY
        eor #1
        sta GPLAY
        beq .no
        lda #0                  ; the duel runs on the clock
        sta GMODE
        lda TLINES
        ora #1
        sta TLINES
        rts
.ruleL  dec GRULE
        bpl .no
        lda #2
        sta GRULE
        rts
.ruleR  inc GRULE
        lda GRULE
        cmp #3
        bcc .no
        lda #0
        sta GRULE
        rts

TitleMark
        ldx TCUR
        lda TBit,x
        ora TLINES
        sta TLINES
        rts

; TitleLine: draw setting line X: the cursor, the name, the value.
        SUBROUTINE
TitleLine
        stx TNUM+5              ; (the value uses at most the first five bytes... kept here)
        lda TRow,x
        sta trow
        lda #4
        sta tcol
        cpx TCUR
        bne .plain
        lda #<TCursor
        sta tptr
        lda #>TCursor
        bne .cur
.plain  lda #<TBlank
        sta tptr
        lda #>TBlank
.cur    sta tptr+1
        lda #2
        sta tlen
        jsr DrawStr
        ldx TNUM+5
        lda TLabelLo,x
        sta tptr
        lda #>TLabels
        sta tptr+1
        lda #8
        sta tlen
        jsr DrawStr
        ldx TNUM+5
        beq .mode
        dex
        beq .rule
        dex
        bne .players
        lda GNUM                ; the game number, or ANY
        ora GNUM+1
        bne .num
        lda #<TAny
        sta tptr
        lda #>TAny
        bne .str
.num    lda GNUM+1
        lsr
        lsr
        lsr
        lsr
        ora #"0"
        sta TNUM
        lda GNUM+1
        and #$0F
        ora #"0"
        sta TNUM+1
        lda GNUM
        lsr
        lsr
        lsr
        lsr
        ora #"0"
        sta TNUM+2
        lda GNUM
        and #$0F
        ora #"0"
        sta TNUM+3
        lda #TNUM
        sta tptr
        lda #0
        sta tptr+1
        lda #4
        bne .len
.mode   ldx GMODE
        lda TModeLo,x
        sta tptr
        lda #>TModes
        bne .str
.players ldx GPLAY
        lda TPlayLo,x
        sta tptr
        lda #>TPlayers
        bne .str
.rule   ldx GRULE
        lda TRuleLo,x
        sta tptr
        lda #>TRuleStrs
.str    sta tptr+1
        lda #6
.len    sta tlen
        jmp DrawStr

        ALIGN 256               ; the strings below stay inside one page
TBit    .byte 1, 2, 4, 8
TRow    .byte 32, 38, 44, 50
TCursor .byte "> "
TBlank  .byte "  "
TAny    .byte "ANY   "
        include "title_tables.inc"
TLabels .byte "LIFE    "
        .byte "RULE    "
        .byte "GAME    "
        .byte "PLAYERS "
TLabelLo .byte <TLabels, <(TLabels+8), <(TLabels+16), <(TLabels+24)
TPlayers .byte "1     "
        .byte "2     "
TPlayLo .byte <TPlayers, <(TPlayers+6)
TModes  .byte "CLOCK "
        .byte "LAND  "
TModeLo .byte <TModes, <(TModes+6)
        IF >TLabels != >(TLabels+31)
            ECHO "the title's labels cross a page"
            ERR
        ENDIF
        IF >TPlayers != >(TPlayers+11)
            ECHO "the title's player counts cross a page"
            ERR
        ENDIF
        IF >TRuleStrs != >(TRuleStrs+17)
            ECHO "the title's rule names cross a page"
            ERR
        ENDIF
        IF >TModes != >(TModes+11)
            ECHO "the title's modes cross a page"
            ERR
        ENDIF
