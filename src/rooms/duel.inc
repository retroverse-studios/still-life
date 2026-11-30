; The duel's own work, in slice 9: attacks, the meter, the colour and the
; end. The duel's room (slice 6) calls it with SliceCall, Y saying which.
; It runs on the player whose game is in zero page (WBANK 1 the left, 2 the
; right). sims/duel_model.py is the rule book: Duel.tick, _deliver, colour.
;
; Each player's game has four bytes the one-player game does not: the rows
; 16 and 17 of LL and LH, which a well of 16 rows leaves free.
METER   = LL+16                 ; points towards the next attack
SENT    = LL+17                 ; attacks sent, counted round R_EVERY. Bit 7: the end is shown
WARN    = LH+16                 ; ticks the warning under the well has left. Bit 7: it is R NEXT!
WISH    = LH+17                 ; what this game wants of the colour: bit 7 flash, bit 6 danger, the level

; DSTATE1, the duel's: who has topped out, and what is on its way to whom
DS_OVER_L = $01                 ; = WBANK 1
DS_OVER_R = $02                 ; = WBANK 2
DS_GL_L = $04                   ; a glider for the left well
DS_GL_R = $08
DS_R_L  = $10                   ; the R-pentomino as the left player's next piece
DS_R_R  = $20
DS_START = $80                  ; the right well has not started

XA      = r0                    ; scratch
XB      = r1

        SUBROUTINE
DuelX   lda XLo,y
        sta XA
        lda XHi,y
        sta XB
        jmp (XA)
XLo     .byte <DuelTurn, <DuelMeter, <DuelColour, <DuelEnd, <DuelWishOnly, <DuelArrive
XHi     .byte >DuelTurn, >DuelMeter, >DuelColour, >DuelEnd, >DuelWishOnly, >DuelArrive

; ---------------------------------------------------------------- a turn
; The start of a frame of play, before the game moves: the warning runs down.
        SUBROUTINE
DuelTurn
        lda SWCHB               ; paused: nothing moves
        and #$08
        beq .x
        lda WARN
        beq .x
        and #$7F
        sec
        sbc #1
        bne .w
        sta WARN                ; its time is up: the meter again
        jmp MarkStatus
.w      dec WARN
.x      rts

; A player's turn begins (the frame that brings their game in): an attack
; waiting for this well lands if it can.
        SUBROUTINE
DuelArrive
        lda DSTATE1             ; not before both wells have started, nor after the end
        and #DS_START|DS_OVER_L|DS_OVER_R
        bne .x
        lda SWCHB               ; nor while paused
        and #$08
        beq .x
.pend   ldx WBANK
        lda DSTATE1
        and RMine-1,x
        beq .glider
        eor DSTATE1             ; the R-pentomino is the next piece
        sta DSTATE1
        lda #R_INDEX
        sta NEXT
        lda TDIRTY+1
        ora #>T_NEXT
        sta TDIRTY+1
        lda #$80|WARN_TICKS
        sta WARN
        jsr MarkStatus
        jsr Alarm
.glider ldx WBANK
        lda DSTATE1
        and GMine-1,x
        beq .x
        lda PIECE               ; a glider waits for a falling piece,
        bmi .x
        jsr XLevel              ; for Life's next move to be far enough off,
        tax
        lda XGenTab,x
        sec
        sbc GENT
        bcc .x
        cmp #GLIDER_SAFE
        bcc .x
        jmp Glider              ; and for the piece to be clear of it (Glider sees to that)
.x      rts
RMine   .byte DS_R_L, DS_R_R
GMine   .byte DS_GL_L, DS_GL_R

; A glider in rows 1 to 3, in the top corner away from the side with more
; live cells, heading down towards them.
        SUBROUTINE
Glider  lda #0
        sta XA                  ; live cells in columns 0 to 4
        sta XB                  ; and 5 to 9
        ldy #D_WH-1
.c      lda LL,y
        and #$1F
        tax
        lda Pop,x
        clc
        adc XA
        sta XA
        lda LL,y
        lsr
        lsr
        lsr
        lsr
        lsr
        tax
        lda Pop,x
        clc
        adc XB
        sta XB
        lda LH,y
        and #$03
        tax
        lda Pop,x
        clc
        adc XB
        sta XB
        dey
        bpl .c
        ldx PIECE               ; the piece's columns: PX to PX + XA
        lda ROT
        clc
        adc XRotFirst,x
        tax
        lda XRotMax,x
        clc
        adc PX
        tay                     ; its rightmost
        lda PY                  ; down the well: clear whichever way
        cmp #GLIDER_WAIT
        bcs .go
        lda XB
        cmp XA
        bcc .rside
        lda PX                  ; the glider at the left: the piece from column 4
        cmp #4
        bcs .go
        rts
.rside  cpy #D_WW-4             ; at the right: the piece to column 5
        bcc .go
        rts
.go     ldx WBANK               ; it lands
        lda DSTATE1
        eor GMine-1,x
        sta DSTATE1
        lda XB
        cmp XA
        bcc .left
        lda LL+1                ; from the top left, heading down and right: .#. ..# ###
        ora #$02
        sta LL+1
        lda LL+2
        ora #$04
        sta LL+2
        lda LL+3
        ora #$07
        sta LL+3
        jmp .placed
.left   lda LH+1                ; from the top right, heading down and left: .#. #.. ###
        ora #$01
        sta LH+1
        lda LL+2
        ora #$80
        sta LL+2
        lda LL+3
        ora #$80
        sta LL+3
        lda LH+3
        ora #$03
        sta LH+3
.placed lda DIRTY               ; rows 1 to 3 drawn again
        ora #$0E
        sta DIRTY
        lda JOB                 ; Life works out its next move again, with the glider in
        cmp #J_CLEAR
        beq .w
        lda #J_STEP
        sta JOB
        lda #0
        sta JROW
        sta JFLG
.w      lda #WARN_TICKS
        sta WARN
        jsr MarkStatus
        jmp Alarm
Pop     .byte 0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4,1,2,2,3,2,3,3,4,2,3,3,4,3,4,4,5

; ---------------------------------------------------------------- the meter
; A piece has settled and scored GAIN: the meter fills, and each time it is
; full an attack is on its way to the rival, every R_EVERY-th the R.
        SUBROUTINE
DuelMeter
        lda METER
        clc
        adc GAIN
        sta METER
.l      lda METER
        cmp #GLIDER_POINTS
        bcc .done
        sbc #GLIDER_POINTS
        sta METER
        inc SENT
        lda SENT
        cmp #R_EVERY
        bcc .glider
        lda #0
        sta SENT
        ldx WBANK
        lda RTheirs-1,x
        bne .set
.glider ldx WBANK
        lda GTheirs-1,x
.set    ora DSTATE1
        sta DSTATE1
        jmp .l
.done   jmp MarkStatus
RTheirs .byte DS_R_R, DS_R_L
GTheirs .byte DS_GL_R, DS_GL_L

; ---------------------------------------------------------------- the colour
; One colour for the whole screen: white while either well flashes for a new
; level, red while either has a live cell in the top rows, else the colour of
; the higher level. Each game keeps its wish in WISH; the other's is read
; from its bank, as it was when its turn ended.
        SUBROUTINE
DuelColour
        lda #0
        sta AUDV1
        jsr DuelWish
        sta XA
        lda WBANK
        eor #3                  ; the other player's bank
        jsr DuelPeek
        sta XB
        ora XA
        bmi .white
        and #$40
        bne .red
        lda XA
        and #$0F
        sta XA
        lda XB
        and #$0F
        cmp XA
        bcs .m
        lda XA
.m      tax
        lda XLevelCol,x
        bne .set
.white  lda #FLASH_COL
        bne .set
.red    lda #DANGER_COL
.set    sta COLUP0
        sta COLUP1
        rts

DuelWishOnly
        jmp DuelWish

; A = this game's wish, kept in WISH.
        SUBROUTINE
DuelWish
        jsr XLevel
        sta XB
        ldx #DANGER_ROWS-1
.row    lda LL,x
        ora LH,x
        bne .danger
        dex
        bpl .row
        bmi .flash
.danger lda XB
        ora #$40
        sta XB
.flash  lda SETTLE              ; settling, in a white quarter,
        and #4
        beq .done
        lda PIECES              ; after a landing that made 10, 20 ... 110 pieces?
        and #$0F
        bne .done
        lda PIECES+1
        beq .tens
        cmp #1
        bne .done
        lda PIECES
        cmp #$11
        bcs .done
        bcc .yes
.tens   lda PIECES
        beq .done
.yes    lda XB
        ora #$80
        sta XB
.done   lda XB
        sta WISH
        rts

; The level, 0 to 11, from the pieces landed (PlayLevel's).
        SUBROUTINE
XLevel  lda PIECES+1
        beq .low
        cmp #1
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

; ---------------------------------------------------------------- the end
; Someone has topped out. Grey, the words under both wells (WINNER, TOPPED),
; then after a moment either player's fire starts a new duel.
        SUBROUTINE
DuelEnd lda #OVER_COL
        sta COLUP0
        sta COLUP1
        lda #0
        sta AUDV1
        lda SFXT                ; the last sound runs out
        beq .q
        dec SFXT
        bne .q
        lda #0
        sta AUDV0
.q      bit SENT                ; the end shown under this well yet?
        bmi .wait
        lda SENT
        ora #$80
        sta SENT
        lda #OVER_GUARD
        sta SETTLE
        jmp MarkStatus
.wait   lda SETTLE
        beq .fire
        dec SETTLE
        rts
.fire   bit btn                 ; this player's fire button
        bpl .x
        lda #ROOM_DUEL
        sta nextroom
.x      rts

; ---------------------------------------------------------------- small things
MarkStatus
        lda TDIRTY+1
        ora #>T_STATUS
        sta TDIRTY+1
        rts

; An attack has landed: a burst of noise.
Alarm   lda #8
        sta AUDC0
        lda #6
        sta AUDF0
        lda #8
        sta AUDV0
        lda #20
        sta SFXT
        rts

        include "duel_tables.inc"
