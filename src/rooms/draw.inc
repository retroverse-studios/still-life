; The drawing slice: the well's rows, the next piece and the words, drawn
; while a spell has time. The play room calls it with Y = 0 for the well and
; 1 for the words.

DRAW_TICKS      = 38 + DUEL*2  ; a row of the well, measured with `make profile`, plus 4
FRESH_TICKS     = 43 + DUEL*2  ; the first drawing, with walls and floor: 39 measured, plus room to return
TXT_TICKS       = 36            ; a piece of the text, or the next piece

; the slice's entry, the first thing in it
        SUBROUTINE
DrawEntry
        cpy #0
        bne .t
        jmp PlayDraw
.t      jmp PlayText


; ---------------------------------------------------------------- the well
; Draw marked rows while there is time.
        SUBROUTINE
PlayDraw
.l      lda DIRTY
        ora DIRTY+1
        ora DIRTY+2
        bne .some
        lda FLAGS
        and #$FB
        sta FLAGS
        rts
.some   lda FLAGS
        and #G_FRESH
        beq .normal
        TIME_LEFT FRESH_TICKS
        bcc .out
        bcs .find
.normal TIME_LEFT DRAW_TICKS
        bcc .out
.find   ldx #0
.b      lda DIRTY,x
        bne .got
        inx
        bne .b
.got    ldy #0
.bit    lsr
        bcs .row
        iny
        bne .bit
.row    lda DIRTY,x
        eor DLoBit,y
        sta DIRTY,x
        sty CX
        txa
        asl
        asl
        asl
        ora CX
        jsr PlayRow
        jmp .l
.out    rts

; PlayRow: draw row A of the well. Each byte of the picture holds two cells,
; three dots and a gap each, with the walls in the outer halves of the ends.
RL      = r0                    ; the live cells, shifted out as drawn
RH      = r1
SL      = r2                    ; those that hold
SH      = pSL
QL      = pSH                   ; the piece's
QH      = pDL
RE      = pDH                   ; the byte being made: top and bottom rows
RM      = TXT                   ; and middle
RK      = TXT+1                 ; the byte column
RY      = TXT+2                 ; the well row
RO      = TXT+3                 ; the duel: the well's first byte column, 0 or 6
RLAST   = TXT+4                 ; and its last, 5 or 11

        SUBROUTINE
PlayRow
        sta RY
        IF DUEL
        lda WBANK               ; the duel: the left well is bytes 0 to 5, the right (bank 2) 6 to 11
        lsr
        lda #0
        bcs .ro
        lda #WW/2+1
.ro     sta RO
        clc
        adc #WW/2
        sta RLAST
        lda RY
        ENDIF
        asl
        asl
        eor #$FF
        sec
        adc #79-WELL_Y          ; the row's top dots are at 79 - (WELL_Y + 4 x row)
        sta PICY
        lda RY
        asl
        clc
        adc #PL_S
        tax
        jsr RdRow
        sta SL
        sty SH
        ldy RY
        lda LL,y
        sta RL
        lda LH,y
        sta RH
        lda #0
        sta QL
        sta QH
        ldx PIECE
        bmi .nopiece
        lda ROT
        clc
        adc DPieceFirst,x
        sta RE
        asl
        asl
        adc RE
        tax
        lda #5
        sta RK
.q      lda DPieceCells,x
        lsr
        lsr
        lsr
        lsr
        clc
        adc PY
        cmp RY
        bne .nq
        lda DPieceCells,x
        and #$0F
        clc
        adc PX
        tay
        lda DLoBit,y
        ora QL
        sta QL
        lda DHiBit,y
        ora QH
        sta QH
.nq     inx
        dec RK
        bne .q
.nopiece
        IF DUEL
        lda RO
        ELSE
        lda #0
        ENDIF
        sta RK
        lda RL                  ; an empty row is only its walls
        ora RH
        ora QL
        ora QH
        bne .cells
.blank  ldx RK
        lda WallRow,x
        tay
        jsr PutCells
        IF DUEL
        lda RK
        cmp RLAST
        beq .under
        inc RK
        bne .blank
        ELSE
        inc RK
        lda RK
        cmp #WW/2+1
        bne .blank
        beq .under
        ENDIF
.cells  lda #$20                ; the left wall
        sta RE
        sta RM
        bne .right
.byte   jsr PlayCell
        lda EdgeHi,y
        sta RE
        lda MidHi,y
        sta RM
        lda RK
        IF DUEL
        cmp RLAST
        ELSE
        cmp #WW/2
        ENDIF
        bne .right
        lda #$08                ; the right wall
        ora RE
        sta RE
        lda #$08
        ora RM
        sta RM
        bne .put
.right  jsr PlayCell
        lda EdgeLo,y
        ora RE
        sta RE
        lda MidLo,y
        ora RM
        sta RM
.put    ldx RK
        lda RE
        ldy RM
        jsr PutCells
        IF DUEL
        lda RK
        cmp RLAST
        beq .under
        inc RK
        bne .byte
        ELSE
        inc RK
        lda RK
        cmp #WW/2+1
        bne .byte
        ENDIF
.under  lda FLAGS               ; the first time: the row under the cells, and the floor
        and #G_FRESH
        beq .x
        lda PICY
        sec
        sbc #3
        tay
        lda RY
        beq .dots
        IF DUEL
        ldx RLAST
        ELSE
        ldx #WW/2
        ENDIF
.w      lda WallRow,x
        jsr PutByte
        IF DUEL
        cpx RO
        beq .wx
        ELSE
        ENDIF
        dex
        bpl .w
.wx
        lda RY
        cmp #WH-1
        bne .x
        dey                     ; the floor
        IF DUEL
        ldx RLAST
        ELSE
        ldx #WW/2
        ENDIF
.f      lda FloorRow,x
        jsr PutByte
        IF DUEL
        cpx RO
        beq .fx
        ELSE
        ENDIF
        dex
        bpl .f
.fx
.x      rts
.dots
        IF DUEL
        ldx RLAST
        ELSE
        ldx #WW/2
        ENDIF
.d      lda DotRow,x
        jsr PutByte
        IF DUEL
        cpx RO
        beq .dx
        ELSE
        ENDIF
        dex
        bpl .d
.dx
        rts

; Y = the next cell's kind: bit 2 the piece, bit 1 alive, bit 0 holding.
PlayCell
        lda #0
        lsr QH
        ror QL
        rol
        lsr RH
        ror RL
        rol
        lsr SH
        ror SL
        rol
        tay
        rts

; empty, empty, changing, holding, then the piece four times
EdgeLo  .byte $00,$00,$0E,$0E,$0A,$0A,$0A,$0A
MidLo   .byte $00,$00,$0A,$0E,$04,$04,$04,$04
EdgeHi  .byte $00,$00,$E0,$E0,$A0,$A0,$A0,$A0
MidHi   .byte $00,$00,$A0,$E0,$40,$40,$40,$40
        IF DUEL
; both wells, bytes 0 to 5 and 6 to 11, alike
WallRow .byte $20,$00,$00,$00,$00,$08, $20,$00,$00,$00,$00,$08
DotRow  .byte $2A,$AA,$AA,$AA,$AA,$A8, $2A,$AA,$AA,$AA,$AA,$A8
FloorRow .byte $3F,$FF,$FF,$FF,$FF,$F8, $3F,$FF,$FF,$FF,$FF,$F8
        ELSE
WallRow .byte $20,$00,$00,$00,$00,$00,$08
DotRow  .byte $2A,$AA,$AA,$AA,$AA,$AA,$A8
FloorRow .byte $3F,$FF,$FF,$FF,$FF,$FF,$F8
        ENDIF
; ---------------------------------------------------------------- the words
; Bits of TDIRTY, first byte then second.
T_SCORE  = $0002
T_PIECES = $0040
T_GENS   = $0100
T_STATUS = $0800
T_GAIN   = $1000
T_NEXT   = $2000
T_BAR    = $4000
T_COUNT  = 15

        SUBROUTINE
PlayText
.l      lda TDIRTY
        ora TDIRTY+1
        beq .out
        TIME_LEFT TXT_TICKS
        bcc .out
        ldx #0
        lda TDIRTY
        bne .f
        ldx #8
        lda TDIRTY+1
.f      lsr
        bcs .got
        inx
        bne .f
.got    txa
        and #7
        tay
        lda DLoBit,y
        cpx #8
        bcs .hi
        eor TDIRTY
        sta TDIRTY
        jmp .draw
.hi     eor TDIRTY+1
        sta TDIRTY+1
.draw
        IF DUEL
        lda DItems,x            ; the duel shows only some of the words
        beq .l
        ENDIF
        cpx #13
        beq .next
        bcs .bar
        jsr PlayItem
        jmp .l
.next   jsr PlayNext
        jmp .l
.bar    jsr PlayBar
        jmp .l
.out    rts

; PlayItem: draw piece X of the text, 0 to 12.
        SUBROUTINE
PlayItem
        lda ItemRow,x
        sta trow
        lda ItemCol,x
        IF DUEL
        pha                     ; the right player's words (bank 2): twelve characters over
        lda WBANK
        lsr
        pla
        bcs .col
        adc #12
.col
        ENDIF
        sta tcol
        lda ItemLen,x
        sta tlen
        lda ItemKindHi,x        ; a fixed word, or something made?
        beq .word
        pha
        lda ItemKindLo,x
        pha
        rts
.word   lda ItemLo,x
        sta tptr
        lda #>Words
        jmp .str
.score  lda SCORE+2
        ldx #0
        jsr PlayTwo
        lda SCORE+1
        ldx #2
        jsr PlayTwo
        lda SCORE
        ldx #4
        jsr PlayTwo
        jmp .num
.game   lda PNUM+1
        ldx #0
        jsr PlayTwo
        lda PNUM
        jmp .low
.pieces lda PIECES+1
        ldx #0
        jsr PlayTwo
        lda PIECES
        jmp .low
.gens   lda GENS+1
        ldx #0
        jsr PlayTwo
        lda GENS
.low    ldx #2
        jsr PlayTwo
.num    lda #TXT
        sta tptr
        lda #0
        jmp .str
.rule   ldx GRULE
        lda RuleLo,x
        sta tptr
        lda #>RuleStrs
        jmp .str
.mode   ldx GMODE
        lda ModeLo,x
        sta tptr
        lda #>Words
        jmp .str
.status
        IF DUEL
        jmp DuelStatus
        ENDIF
        lda FLAGS
        and #G_OVER
        beq .live
        lda #<OverStr
        sta tptr
        lda #>OverStr
        bne .str
.live   lda FLAGS
        and #G_PAUSED
        beq .name
        lda #<PauseStr
        sta tptr
        lda #>PauseStr
        bne .str
.name   ldx PNAME
        lda NameLo,x
        sta tptr
        lda NameHi,x
        bne .str
.gain   lda FLAGS
        and #G_OVER
        beq .g
        lda #<AgainStr
        sta tptr
        lda #>AgainStr
        bne .str
.g      lda #6                  ; "+012", or nothing
        sta tlen
        lda GAIN
        bne .some
        ldx #5
        lda #" "
.b      sta TXT,x
        dex
        bpl .b
        bmi .num
.some   jsr Decimal
        lda TY
        ldx #0
        jsr PlayTwo
        lda #"+"
        sta TXT
        lda TX
        ldx #2
        jsr PlayTwo
        lda #" "
        sta TXT+4
        sta TXT+5
        jmp .num
.str    sta tptr+1
        jmp DrawStr

ItemKindLo .byte 0, <(.score-1), 0, 0, <(.game-1), 0, <(.pieces-1), 0, <(.gens-1)
        .byte <(.rule-1), <(.mode-1), <(.status-1), <(.gain-1)
ItemKindHi .byte 0, >(.score-1), 0, 0, >(.game-1), 0, >(.pieces-1), 0, >(.gens-1)
        .byte >(.rule-1), >(.mode-1), >(.status-1), >(.gain-1)

; A = two decimal digits, written to TXT at X.
PlayTwo
        pha
        lsr
        lsr
        lsr
        lsr
        ora #"0"
        sta TXT,x
        pla
        and #$0F
        ora #"0"
        sta TXT+1,x
        rts

; The bar under the next piece: ten cells at row BAR_ROW, solid for each
; piece landed in this level, a dot for each still to come. Two cells a byte.
BAR_ROW = 28
        SUBROUTINE
PlayBar
        lda #79-BAR_ROW
        sta PICY
        lda #0
        sta RY                  ; the first cell in this byte: 0, 2 ... 8
.byte   lda PIECES              ; pieces landed in this level, less RY
        and #$0F
        sec
        sbc RY
        bpl .some
        lda #0
.some   cmp #3
        bcc .ok
        lda #2
.ok     tax                     ; 0, 1 or 2 of this byte's cells solid
        lda BarTB,x
        ldy BarMid,x
        pha
        lda RY
        lsr
        clc
        adc #7                  ; byte columns 7 to 11
        tax
        pla
        jsr PutCells
        lda RY
        clc
        adc #2
        sta RY
        cmp #10
        bcc .byte
        rts
BarTB   .byte $00, $E0, $EE
BarMid  .byte $44, $E4, $EE

        IF DUEL
; The duel's line under the well: the end, paused, an attack's warning, or
; the meter. PlayItem has set the place.
        SUBROUTINE
DuelStatus
        lda DSTATE1
        and #DS_OVER_L|DS_OVER_R
        beq .dplay
        and WBANK               ; this player's bit: they topped out
        beq .won
        lda #<TopStr
        sta tptr
        lda #>TopStr
        bne .str
.won    lda #<WinStr
        sta tptr
        lda #>WinStr
        bne .str
.dplay  lda FLAGS
        and #G_PAUSED
        bne .dpause
        lda WARN
        beq .dmeter
        bmi .dr
        lda #<GlidStr
        sta tptr
        lda #>GlidStr
        bne .str
.dr     lda #<RStr
        sta tptr
        lda #>RStr
        bne .str
.dpause lda #<PauseStr
        sta tptr
        lda #>PauseStr
        bne .str
.dmeter jmp PlayMeter
.str    sta tptr+1
        jmp DrawStr

; The duel's meter: ten cells under the well, solid for each four points
; towards the next attack (METER / 4), on row 74. The rows under it that the
; words use are cleared.
        SUBROUTINE
PlayMeter
        lda #79-74
        sta PICY
        lda tcol                ; 0 or 12 characters: byte column 0 or 6
        lsr
        sta RK
        lda #0
        sta RY                  ; the first cell in this byte: 0, 2 ... 8
.byte   lda METER
        lsr
        lsr
        sec
        sbc RY
        bpl .some
        lda #0
.some   cmp #3
        bcc .ok
        lda #2
.ok     tax
        lda BarTB,x
        ldy BarMid,x
        ldx RK
        jsr PutCells
        ldy #79-77
        lda #0
        jsr PutByte
        dey
        lda #0
        jsr PutByte
        inc RK
        lda RY
        clc
        adc #2
        sta RY
        cmp #10
        bcc .byte
        rts
WinStr  .byte "WINNER    "
TopStr  .byte "TOPPED    "
GlidStr .byte "GLIDER!   "
RStr    .byte "R NEXT!   "
        ENDIF

; The next piece, three rows by four cells, right of the word NEXT. No
; piece is taller than three cells its first way round, and the bar is below.
        SUBROUTINE
PlayNext
        IF DUEL
; The duel's next piece: half size, two dots a cell, under the well at byte 4
; or 10, picture rows 68 to 73.
        lda #2
        sta RY
.drow   lda #0
        sta QL
        ldx NEXT
        lda DPieceFirst,x
        sta RE
        asl
        asl
        adc RE
        tax
        lda #5
        sta RK
.dc     lda DPieceCells,x
        lsr
        lsr
        lsr
        lsr
        cmp RY
        bne .dn
        lda DPieceCells,x
        and #$0F
        tay
        lda SmallBit,y
        ora QL
        sta QL
.dn     inx
        dec RK
        bne .dc
        lda RY                  ; rows 68 + 2 x RY and the one under: Y = 79 - row
        asl
        eor #$FF
        sec
        adc #79-68
        tay
        lda WBANK               ; the left player's at byte 4, the right's (bank 2) at 10
        lsr
        ldx #4
        bcs .left
        ldx #10
.left   lda QL
        jsr PutByte
        dey
        lda QL
        jsr PutByte
        dec RY
        bpl .drow
        rts
SmallBit .byte $C0, $30, $0C, $03
        ENDIF
        lda #2
        sta RY
.row    lda RY
        asl
        asl
        eor #$FF
        sec
        adc #63                 ; 79 - (16 + 4 x row)
        sta PICY
        lda #0
        sta QL
        ldx NEXT
        lda DPieceFirst,x
        sta RE
        asl
        asl
        adc RE
        tax
        lda #5
        sta RK
.c      lda DPieceCells,x
        lsr
        lsr
        lsr
        lsr
        cmp RY
        bne .n
        lda DPieceCells,x
        and #$0F
        tay
        lda DLoBit,y
        ora QL
        sta QL
.n      inx
        dec RK
        bne .c
        lda #0                  ; byte 9: a gap and cell 0
        lsr QL
        bcc .a
        lda #$0E
.a      ldx #9
        tay
        jsr PutCells
        lda #0                  ; byte 10: cells 1 and 2
        lsr QL
        bcc .b
        lda #$E0
.b      lsr QL
        bcc .d
        ora #$0E
.d      ldx #10
        tay
        jsr PutCells
        lda #0                  ; byte 11: cell 3
        lsr QL
        bcc .e
        lda #$E0
.e      ldx #11
        tay
        jsr PutCells
        dec RY
        bpl .row
        rts

        IF DUEL
ItemRow .byte 2, 68, 16, 34, 34, 40, 40, 46, 46, 54, 60, 74, 74
ItemCol .byte 14, 0, 14, 14, 20, 14, 20, 14, 20, 14, 14, 0, 14
; which words the duel draws: the score, the status line, the next piece
DItems  .byte 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0
        ELSE
ItemRow .byte 2, 8, 16, 34, 34, 40, 40, 46, 46, 54, 60, 68, 74
ItemCol .byte 14,14,14, 14, 20, 14, 20, 14, 20, 14, 14, 14, 14
        ENDIF
ItemLen .byte 6, 6, 4,  6,  4,  6,  4,  6,  4,  6,  6,  10, 10
ItemLo  .byte <WScore, 0, <WNext, <WGame, 0, <WPiece, 0, <WGen
Words
WScore  .byte "SCORE "
WNext   .byte "NEXT"
WGame   .byte "GAME  "
WPiece  .byte "PIECE "
WGen    .byte "GEN   "
WClock  .byte "CLOCK "
WLand   .byte "LAND  "
ModeLo  .byte <WClock, <WLand
OverStr  .byte "GAME OVER "
PauseStr .byte "PAUSED    "
AgainStr .byte "FIRE:AGAIN"
RuleLo  .byte <RuleStrs, <(RuleStrs+6), <(RuleStrs+12)
        include "draw_tables.inc"
DLoBit  .byte $01,$02,$04,$08,$10,$20,$40,$80,$00,$00,$00,$00
DHiBit  .byte $00,$00,$00,$00,$00,$00,$00,$00,$01,$02,$04,$08
        IF >Words != >(WLand+5)
            ECHO "the words cross a page"
            ERR
        ENDIF
        IF >RuleStrs != >(RuleStrs+17)
            ECHO "the rules' names cross a page"
            ERR
        ENDIF
