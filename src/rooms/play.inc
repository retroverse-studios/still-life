; The game. One call a frame moves it on by one tick, as the model's frame()
; does; the rest of each spell draws the well, runs the engine and writes.

; scratch in the kit's shared bytes, for the tick
TX      = mw                    ; a place to try
TY      = mw+1
CI      = r0                    ; the cell in hand, in PieceCells
CN      = r1                    ; cells left
TR      = r2                    ; a rotation to try
CX      = t0
MN      = pSH                  ; PlayMarkPiece's own: it keeps TX and TR
NUDGE   = pDL

; ---------------------------------------------------------------- start
        SUBROUTINE
PlayInit
        IF DUEL
        lda #1                  ; the left well now; the right in the first spell of play,
        sta WBANK               ; as both will not fit in one
        jsr PlayStart
        lda #DS_START
        sta DSTATE1
        lda #DUEL_TURN-1        ; so the first turn is the left player's
        sta DSTATE0
        rts
        ELSE
        lda #RAM_WELL
        sta WBANK
        ENDIF
PlayStart
        ldx #TXT+5-LL
        lda #0
.z      sta LL,x
        dex
        cpx #$FF
        bne .z
        lda GKEEP               ; which game?
        bne .have
        lda GNUM
        ora GNUM+1
        beq .any
        lda GNUM
        sta PNUM
        lda GNUM+1
        sta PNUM+1
        jmp .have
.any    jsr PlayRandom
.have   lda #0
        sta GKEEP
        lda PNUM                ; the register starts from the number's digits
        sta LFSR
        lda PNUM+1
        sta LFSR+1
        ora LFSR
        bne .nz
        lda #1
        sta LFSR
.nz     lda #G_FRESH            ; a button already down does nothing until let go
        sta FLAGS
        jsr PlayButtons
        ora FLAGS
        sta FLAGS
        lda #J_CLEAR
        sta JOB
        lda #$FF
        sta DIRTY
        sta DIRTY+1
        sta TDIRTY
        lda #[1 << [WH-16]] - 1  ; rows 16 and 17, when the well has them
        sta DIRTY+2
        lda #$7F                ; every word, the next piece and the bar
        sta TDIRTY+1
        jsr PlayPick
        sta NEXT
        jmp PlaySpawn

; A game nobody chose: from the frame count and what the register was left at.
        SUBROUTINE
PlayRandom
        lda frame
        eor LFSR+1
        sta LFSR+1
        lda frame
        eor LFSR
        ora #1
        sta LFSR
        jsr PlayPick
        jsr PlayPick
        lda LFSR
        and #$0F
        jsr .digit
        sta PNUM
        lda LFSR
        lsr
        lsr
        lsr
        lsr
        jsr .digit
        asl
        asl
        asl
        asl
        ora PNUM
        sta PNUM
        lda LFSR+1
        and #$0F
        jsr .digit
        sta PNUM+1
        ora PNUM
        bne .x
        inc PNUM
.x      rts
.digit  cmp #10
        bcc .x
        sbc #10
        rts

; ---------------------------------------------------------------- each frame
; The first spell of a frame draws before the engine runs, the second after,
; so neither waits long.
        SUBROUTINE
PlayWork
        IF DUEL
; Turns: a frame to put one player's game in zero page, then two frames of
; play, then the same for the other. DSTATE0 counts the frames of a round:
; 0 the left comes in, 1 and 2 the left plays, 3 the right comes in, 4 and 5.
        cmp #0
        bne PlaySpell1
        bit DSTATE1             ; the right well not started yet?
        bpl .turn
        jsr DuelSave            ; the left to its bank
        lda #1                  ; and the right: the same game
        sta GKEEP
        lda #2
        sta WBANK
        jsr PlayStart
        lda #0
        sta DSTATE1
        rts
.turn   ldx DSTATE0
        inx
        cpx #DUEL_TURN
        bcc .ph
        ldx #0
.ph     stx DSTATE0
        txa
        beq .left
        cmp #DUEL_TURN/2
        beq .right
        jsr DuelInput           ; a frame of play
        ldx #SL_DUELX
        lda DSTATE1
        and #DS_OVER_L|DS_OVER_R
        beq .on
        ldy #3                  ; the duel is over: nothing moves
        jsr SliceCall
        jmp PlayDrawWork
.on     jsr PlayColour          ; the colour as things stand, then
        ldx #SL_DUELX           ; the warning runs down
        ldy #0
        jsr SliceCall
        jmp PlayMoves
.left   lda #1
        bne .swap
.right  lda #2
.swap   pha                     ; the player who played goes back to their bank,
        ldx #SL_DUELX           ; with their wish for the colour as it is now
        ldy #4
        jsr SliceCall
        jsr DuelSave
        pla
        jsr DuelLoad            ; and the next comes out of theirs. No play this frame
        jmp PlayDrawWork
        ENDIF
        cmp #0
        bne PlaySpell1
PlaySpell0
        jsr PlayColour
PlayMoves
        jsr PlayFrame
PlayDrawWork
        ldx #SL_DRAW
        ldy #0
        jsr SliceCall
        ldx #SL_ENGINE
        jsr SliceCall
        jmp .text
PlaySpell1
        IF DUEL
        lda DSTATE0             ; a frame that brought a player in: attacks for them land
        beq .arrive
        cmp #DUEL_TURN/2
        bne .play
.arrive ldx #SL_DUELX
        ldy #5
        jsr SliceCall
.play
        ENDIF
        lda FLAGS               ; the second half of this frame's tick
        and #G_TICK
        beq .engine
        eor FLAGS
        sta FLAGS
        jsr PlayTock
.engine ldx #SL_ENGINE
        jsr SliceCall
        ldx #SL_DRAW
        ldy #0
        jsr SliceCall
.text   ldx #SL_DRAW
        ldy #1
        jmp SliceCall

        IF DUEL
; The right player's frame: their stick and fire button in place of the left's.
        SUBROUTINE
DuelInput
        lda WBANK               ; the right well is bank 2
        lsr
        bcs .x
        lda SWCHA               ; the right stick: the low four bits, 0 = pushed
        eor #$FF
        asl
        asl
        asl
        asl
        sta joy
        lda btn
        and #$7F
        bit INPT5               ; the right fire button: bit 7 0 = pressed
        bmi .nf
        ora #$80
.nf     sta btn
.x      rts
        ENDIF

; The picture's colour, set before the picture is drawn: grey when the game
; is over; white every other 4 frames of the settle after a landing that
; raised the level; red with a live cell in the top DANGER_ROWS rows; else
; the level's. Game.colour() in the model is the rule.
; The level's tune is here too, on the second sound channel: a rising run of
; notes through the settle after a landing that raised the level.
        SUBROUTINE
PlayColour
        IF DUEL
        ldx #SL_DUELX           ; one colour for both wells: the duel's own
        ldy #2
        jmp SliceCall
        ELSE
        lda #0
        sta AUDV1
        ldx #OVER_COL
        lda FLAGS
        and #G_OVER
        bne .set
        lda SETTLE              ; settling
        beq .calm
        lda PIECES              ; after a landing that made 10, 20 ... 110 pieces?
        and #$0F
        bne .calm
        lda PIECES+1
        beq .tens
        cmp #1
        bne .calm
        lda PIECES
        cmp #$11
        bcs .calm
        bcc .flash
.tens   lda PIECES
        beq .calm
.flash  lda FLAGS               ; the tune, unless paused
        and #G_PAUSED
        bne .white
        lda SETTLE
        lsr
        lsr
        tay
        lda LevelTune,y
        sta AUDF1
        lda #4
        sta AUDC1
        lda #6
        sta AUDV1
.white  lda SETTLE              ; white in every other four frames
        and #4
        beq .calm
        ldx #FLASH_COL
        bne .set
.calm   ldx #DANGER_ROWS-1
.row    lda LL,x
        ora LH,x
        bne .danger
        dex
        bpl .row
        jsr PlayLevel
        tax
        lda LevelCol,x
        tax
        bne .set
.danger ldx #DANGER_COL
.set    stx COLUP0
        stx COLUP1
        rts
        ENDIF

        SUBROUTINE
PlayFrame
        lda SFXT                ; the sound runs out
        beq .quiet
        dec SFXT
        bne .quiet
        lda #0
        sta AUDV0
.quiet  lda btnNew
        and #$01                ; RESET: the same game again
        beq .noreset
        lda #1
        sta GKEEP
        lda #ROOM_PLAY
        sta nextroom
        rts
.noreset
        lda FLAGS
        and #G_OVER
        beq .live
        lda SETTLE              ; the end: after a moment, fire plays again
        beq .again
        dec SETTLE
        rts
.again  lda btnNew
        bpl .x
        lda #ROOM_PLAY
        sta nextroom
.x      rts
.live   lda SWCHB               ; the B/W switch pauses
        and #$08
        beq .pause
        lda FLAGS
        and #G_PAUSED
        beq PlayTick
        lda FLAGS
        eor #G_PAUSED
        sta FLAGS
        jsr PlayStatus
        jmp PlayTick
.pause  lda FLAGS
        and #G_PAUSED
        bne .x
        lda FLAGS
        ora #G_PAUSED
        sta FLAGS
        jmp PlayStatus

; PlayTick and PlayTock: one frame of the game, in two halves so that the
; worst frame fits. The first, in the first spell, moves and turns the piece.
; The second, in the next, does the rest.
        SUBROUTINE
PlayTick
        lda FLAGS
        ora #G_TICK
        sta FLAGS
        lda SETTLE
        beq .play
        rts
.play   lda joy                 ; left and right: at once, then every few frames
        and #$40
        beq .nl
        lda REPL
        beq .goL
        cmp #REPEAT_DELAY
        bne .cntL
.goL    ldx #$FF
        jsr PlayMove
.cntL   inc REPL
        lda REPL
        cmp #REPEAT_DELAY+REPEAT_EVERY
        bcc .right
        lda #REPEAT_DELAY
        sta REPL
        bne .right
.nl     sta REPL
.right  lda joy
        and #$80
        beq .nr
        lda REPR
        beq .goR
        cmp #REPEAT_DELAY
        bne .cntR
.goR    ldx #1
        jsr PlayMove
.cntR   inc REPR
        lda REPR
        cmp #REPEAT_DELAY+REPEAT_EVERY
        bcc .turn
        lda #REPEAT_DELAY
        sta REPR
        bne .turn
.nr     sta REPR
.turn   bit btn
        bpl .noturn
        bit FLAGS
        bmi .noturn
        jsr PlayRotate
.noturn lda FLAGS
        and #$7F
        bit btn
        bpl .sf
        ora #G_ROTATE
.sf     sta FLAGS
        rts

        SUBROUTINE
PlayTock
        lda SETTLE
        beq .play
        lda #0                  ; a piece is settling: the stick waits
        sta REPL
        sta REPR
        lda FLAGS
        and #$3F                ; forget both buttons
        sta FLAGS
        jsr PlayButtons
        ora FLAGS
        sta FLAGS
        dec SETTLE
        lda GMODE
        beq .noland
        lda SETTLE
        cmp #LAND_AT
        bne .noland
        lda JOB                 ; Life moves, once the engine has worked it out
        cmp #J_WAIT
        beq .land
        inc SETTLE              ; (it has not: the tests say this never happens)
        rts
.land   jsr PlayApply
        lda #J_STEP
        sta JOB
        lda #0
        sta JROW
        lda #F_NAME
        sta JFLG
        rts
.noland lda SETTLE
        beq .ended
        rts
.ended  lda JOB
        beq .fin
        inc SETTLE
        rts
.fin    jmp PlaySettled

.play   jsr PlayButtons
        and #G_DROP
        beq .nodrop
        bit FLAGS               ; bit 6 is G_DROP
        bvs .held
        lda FLAGS
        ora #G_DROP
        sta FLAGS
        jsr PlayDrop
        jmp PlayLock
.nodrop lda FLAGS
        and #$BF
        sta FLAGS
.held   lda GMODE
        bne .fall
        inc GENT                ; clock mode: is Life due?
        jsr PlayLevel
        tax
        lda GENT
        cmp GenTab,x
        bcc .fall
        lda JOB
        cmp #J_CLEAR
        beq .late
        cmp #J_STEP
        bne .due
.late   dec GENT                ; (the next generation is not ready: the tests say never)
        jmp .fall
.due    lda #0
        sta GENT
        jsr PlayGeneration
        lda FLAGS
        and #G_OVER
        ora SETTLE
        beq .fall
        rts
.fall   inc FALLT
        lda joy
        and #$20
        beq .slow
        lda #SOFT_FRAMES
        bne .wait
.slow   jsr PlayLevel
        tax
        lda FallTab,x
.wait   sta CX
        lda FALLT
        cmp CX
        bcc .x
        lda #0
        sta FALLT
        lda PX
        sta TX
        ldy PY
        iny
        sty TY
        lda ROT
        jsr PlayFits
        bcc .stop
        jsr PlayMarkPiece
        inc PY
        jmp PlayMarkPiece
.stop   jmp PlayLock
.x      rts

; A = the G_ bits for what is held: fire, and up with neither left nor right.
        SUBROUTINE
PlayButtons
        lda joy
        and #$D0                ; right, left, up
        cmp #$10
        bne .no
        lda #G_DROP
        bne .f
.no     lda #0
.f      bit btn
        bpl .x
        ora #G_ROTATE
.x      rts

; The level: a level is ten pieces, and the last is 11.
        SUBROUTINE
PlayLevel
        lda PIECES+1
        beq .low
        cmp #1                  ; 200 and over: the top level
        bne .top
        lda PIECES
        and #$F0
        beq .ten
.top    lda #LEVELS-1
        rts
.ten    lda #10
        rts
.low    lda PIECES
        lsr
        lsr
        lsr
        lsr
        rts

; ---------------------------------------------------------------- pieces
; The next piece: eight steps of the register, then five of its bits.
        SUBROUTINE
PlayPick
        ldx #8
.s      lsr LFSR+1
        ror LFSR
        bcc .n
        lda LFSR+1
        eor #$B4
        sta LFSR+1
.n      dex
        bne .s
        lda LFSR
        and #31
        tax
        lda PieceTab,x
        rts

; CI = where rotation A of the piece starts in PieceCol and PieceRow. CN = its cells.
        SUBROUTINE
PlayCells
        ldx PIECE
        clc
        adc PieceFirst,x
        sta CI
        asl
        asl
        adc CI
        sta CI
        lda PieceLen,x
        sta CN
        rts

; Does rotation A fit at TX, TY? Carry set: yes.
        SUBROUTINE
PlayFits
        jsr PlayCells
        ldx CI
.c      lda PieceCol,x
        clc
        adc TX
        cmp #WW
        bcs .no
        tay
        lda PieceRow,x
        clc
        adc TY
        cmp #WH
        bcs .no
        stx CI
        tax
        lda LoBit,y
        and LL,x
        bne .no
        lda HiBit,y
        and LH,x
        bne .no
        ldx CI
        inx
        dec CN
        bne .c
        sec
        rts
.no     clc
        rts

; Move the piece X columns, if it fits.
        SUBROUTINE
PlayMove
        txa
        clc
        adc PX
        sta TX
        lda PY
        sta TY
        lda ROT
        jsr PlayFits
        bcc .x
        jsr PlayMarkPiece
        lda TX
        sta PX
        jmp PlayMarkPiece
.x      rts

; Turn the piece, stepping sideways if a wall is in the way.
        SUBROUTINE
PlayRotate
        ldx PIECE
        ldy ROT
        iny
        tya
        cmp PieceCount,x
        bcc .r
        lda #0
.r      sta TR
        lda #3
        sta NUDGE               ; which step sideways
.t      ldx NUDGE
        lda PX
        clc
        adc Nudge,x
        sta TX
        lda PY
        sta TY
        lda TR
        jsr PlayFits
        bcs .yes
        dec NUDGE
        bpl .t
        rts
.yes    jsr PlayMarkPiece
        lda TR
        sta ROT
        lda TX
        sta PX
        jsr PlayMarkPiece
        ldx #SFX_TURN
        jmp PlaySound
Nudge   .byte $FE, 1, $FF, 0    ; tried from the end: 0, -1, +1, -2

; Drop the piece as far as it goes: the shortest fall under any of its cells.
        SUBROUTINE
PlayDrop
        lda #WH
        sta TR                  ; the shortest so far
        lda ROT
        jsr PlayCells
.c      ldx CI
        lda PieceRow,x
        clc
        adc PY
        tay                     ; the cell's row
        lda PieceCol,x
        clc
        adc PX
        tax                     ; and column
        cpx #8
        bcs .high
        lda LoBit,x
        sta CX
        ldx #0                  ; rows it can fall
.l      iny
        cpy #WH
        bcs .end
        lda LL,y
        and CX
        bne .end
        inx
        bne .l
.high   lda HiBit,x
        sta CX
        ldx #0
.h      iny
        cpy #WH
        bcs .end
        lda LH,y
        and CX
        bne .end
        inx
        bne .h
.end    cpx TR
        bcs .n
        stx TR
.n      inc CI
        dec CN
        bne .c
        jsr PlayMarkPiece
        lda PY
        clc
        adc TR
        sta PY
        jmp PlayMarkPiece

; The piece joins the well, and settles.
        SUBROUTINE
PlayLock
        jsr PlayMarkPiece
        lda ROT
        jsr PlayCells
.c      ldx CI
        lda PieceRow,x
        clc
        adc PY
        tay
        lda PieceCol,x
        clc
        adc PX
        tax
        lda LoBit,x
        ora LL,y
        sta LL,y
        lda HiBit,x
        ora LH,y
        sta LH,y
        inc CI
        dec CN
        bne .c
        lda #NOPIECE
        sta PIECE
        sed
        clc
        lda PIECES
        adc #1
        sta PIECES
        lda PIECES+1
        adc #0
        and #$0F                ; round at 999
        sta PIECES+1
        cld
        ldx GMODE
        lda SettleTab,x
        sta SETTLE
        lda #F_NAME
        cpx #0
        beq .f
        lda #F_NAME|F_LAND
.f      sta JFLG
        lda #0
        sta JNAME
        lda JOB                 ; a new game's planes are still being emptied: let that end
        cmp #J_CLEAR
        beq .t
        lda #J_STEP
        sta JOB
        lda #0
        sta JROW
.t      lda TDIRTY
        ora #T_PIECES
        sta TDIRTY
        lda TDIRTY+1
        ora #>T_BAR
        sta TDIRTY+1
        ldx #SFX_LAND
        jmp PlaySound
SettleTab .byte SETTLE_CLOCK, SETTLE_LAND

; The piece has settled: score what holds, name what is new, and go on.
        SUBROUTINE
PlaySettled
        lda JCNT
        sta GAIN
        lda JNAME
        beq .noname
        sta PNAME
        ldx #SFX_NAME
        jsr PlaySound
.noname jsr Decimal             ; TY:TX = the gain in decimal
        sed
        clc
        lda SCORE
        adc TX
        sta SCORE
        lda SCORE+1
        adc TY
        sta SCORE+1
        lda SCORE+2
        adc #0
        sta SCORE+2
        bcc .s
        lda #$99                ; it stops at 999999
        sta SCORE
        sta SCORE+1
        sta SCORE+2
.s      cld
        IF DUEL
        ldx #SL_DUELX           ; the meter fills
        ldy #1
        jsr SliceCall
        ENDIF
        lda TDIRTY
        ora #T_SCORE
        sta TDIRTY
        lda TDIRTY+1
        ora #>(T_STATUS|T_GAIN)
        sta TDIRTY+1
        lda LL
        ora LH
        bne PlayOver
; PlaySpawn: the next piece appears.
PlaySpawn
        lda NEXT
        sta PIECE
        jsr PlayPick
        sta NEXT
        lda #0
        sta ROT
        sta PY
        sta FALLT
        sta TY
        ldx PIECE
        lda #WW
        sec
        sbc PieceWidth,x
        lsr
        sta PX
        sta TX
        lda TDIRTY+1
        ora #>T_NEXT
        sta TDIRTY+1
        lda #0
        jsr PlayFits
        bcc .full
        jmp PlayMarkPiece
.full   lda #NOPIECE
        sta PIECE
PlayOver
        IF DUEL
        lda WBANK               ; this player has topped out: the duel is over
        ora DSTATE1
        sta DSTATE1
        ENDIF
        lda FLAGS
        ora #G_OVER
        sta FLAGS
        lda #OVER_GUARD
        sta SETTLE
        ldx #SFX_OVER
        jsr PlaySound
PlayStatus
        lda TDIRTY+1
        ora #>(T_STATUS|T_GAIN)
        sta TDIRTY+1
        rts

; ---------------------------------------------------------------- Life moves
; N becomes the well, and the rows that change are marked.
        SUBROUTINE
PlayApply
        jsr ApplyN
        sed
        clc
        lda GENS
        adc #1
        sta GENS
        lda GENS+1
        adc #0
        sta GENS+1
        cld
        lda TDIRTY+1
        ora #>T_GENS
        sta TDIRTY+1
        rts

; Clock mode: a generation, with a piece in the air.
        SUBROUTINE
PlayGeneration
        jsr PlayApply
        ldx #SFX_GEN
        jsr PlaySound
        lda LL
        ora LH
        beq .alive
        jmp PlayOver
.alive  lda PX
        sta TX
        lda PY
        sta TY
        lda ROT
        jsr PlayFits            ; born where the piece is? it lands there
        bcs .clear
        jmp PlayLock
.clear  lda #J_STEP
        sta JOB
        lda #0
        sta JROW
        sta JFLG
        rts

; Mark row Y of the well for drawing. Y is kept.
        SUBROUTINE
PlayMark
        tya
        and #7
        tax
        lda LoBit,x
        pha
        tya
        lsr
        lsr
        lsr
        tax
        pla
        ora DIRTY,x
        sta DIRTY,x
        rts

; Mark the rows the piece is on.
        SUBROUTINE
PlayMarkPiece
        ldx PIECE
        bmi .x
        lda ROT
        clc
        adc PieceFirst,x
        tax
        lda PieceTall,x
        sta MN
        ldy PY
.c      jsr PlayMark
        iny
        dec MN
        bne .c
.x      rts

; ---------------------------------------------------------------- sound
SFX_TURN = 0
SFX_LAND = 1
SFX_GEN  = 2
SFX_NAME = 3
SFX_OVER = 4
        SUBROUTINE
PlaySound
        lda SfxC,x
        sta AUDC0
        lda SfxF,x
        sta AUDF0
        lda SfxV,x
        sta AUDV0
        lda SfxT,x
        sta SFXT
        rts
SfxC    .byte 4, 6, 12, 4, 6
SfxF    .byte 12, 9, 24, 7, 28
SfxV    .byte 4, 8, 2, 8, 8
SfxT    .byte 2, 6, 2, 16, 45
; The level's tune by SETTLE / 4, which counts down: pure tones, rising.
LevelTune .byte 7, 7, 11, 11, 15, 18, 23, 23, 23, 23, 23, 23

LoBit   .byte $01,$02,$04,$08,$10,$20,$40,$80,$00,$00,$00,$00
HiBit   .byte $00,$00,$00,$00,$00,$00,$00,$00,$01,$02,$04,$08
        include "play_tables.inc"
