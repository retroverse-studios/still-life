; Still Life's own routines for the fixed slice: the well's RAM and the
; picture take the room's place in the window, so only code here reaches them.

; RdRow: X = a plane + twice a row. Returns the row: A the first byte, Y the second.
        SUBROUTINE
RdRow   lda WBANK
        sta $3E
        ldy $F001,x
        lda $F000,x
        sta mb
        lda curslice
        sta $3F
        lda mb
        rts

; WrRow: X = a plane + twice a row. A the first byte, Y the second.
        SUBROUTINE
WrRow   sta mb
        lda WBANK
        sta $3E
        lda mb
        sta $F400,x             ; every plane is in the first page: no crossing
        tya
        sta $F401,x
        lda curslice
        sta $3F
        rts

; PutCells: byte column X of three picture rows: A the top and bottom, Y the
; middle. PICY is the top row's place in the column, 79 - row.
        SUBROUTINE
PutCells
        sta t0
        sty mb
        lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        lda #RAM_PIC
        sta $3E
        ldy PICY
        lda t0
        sta (wp),y              ; wp + y never crosses a page
        dey
        lda mb
        sta (wp),y
        dey
        lda t0
        sta (wp),y
        lda curslice
        sta $3F
        rts

; PutByte: A to byte column X at place Y (79 - row). X and Y are kept.
        SUBROUTINE
PutByte sta t0
        lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        lda #RAM_PIC
        sta $3E
        lda t0
        sta (wp),y
        lda curslice
        sta $3F
        rts

; ApplyN: the next generation, plane N, becomes the well. Rows that change
; are marked for drawing. One pass with the well's RAM in the window.
; D_ApplyN is the duel's, for its 16 rows.
        MAC APPLYN
        lda WBANK
        sta $3E
        ldx #{1}-1
.r      txa
        asl
        tay
        lda $F000,y
        cmp LL,x
        bne .ch
        lda $F001,y
        cmp LH,x
        beq .same
.ch     lda $F000,y
        sta LL,x
        lda $F001,y
        sta LH,x
        stx t0
        txa
        and #7
        eor #7
        tay
        lda BitMask,y           ; $80 >> (7 - n): bit n
        sta mb
        txa
        lsr
        lsr
        lsr
        tax
        lda mb
        ora DIRTY,x
        sta DIRTY,x
        ldx t0
.same   dex
        bpl .r
        lda curslice
        sta $3F
        rts
        ENDM
        SUBROUTINE
ApplyN  APPLYN WH
        SUBROUTINE
D_ApplyN APPLYN D_WH

; The duel: a player's game, LFSR to SFXT, between zero page and its RAM bank.
; DuelLoad: A = the player's bank, 1 the left, 2 the right.
CTX_LEN = SFXT+1-LFSR
        SUBROUTINE
DuelLoad
        sta WBANK
        sta $3E
        ldx #CTX_LEN-1
.l      lda $F000+CTX_AT,x
        sta LFSR,x
        dex
        bpl .l
        lda curslice
        sta $3F
        rts

; DuelPeek: A = a player's bank. Returns that game's WISH, as it was saved.
        SUBROUTINE
DuelPeek
        sta $3E
        ldy $F000+CTX_AT+WISH-LFSR
        lda curslice
        sta $3F
        tya
        rts

        SUBROUTINE
DuelSave
        lda WBANK
        sta $3E
        ldx #CTX_LEN-1
.l      lda LFSR,x
        sta $F400+CTX_AT,x
        dex
        bpl .l
        lda curslice
        sta $3F
        rts

; SliceCall: from the play room, run the routine at the start of slice X,
; then put the play room's slice back. Y is passed on.
        SUBROUTINE
SliceCall
        stx curslice
        stx $3F
        jsr $F000
        ldx room                ; back to the room's own slice
        lda RoomSlice,x
        sta curslice
        sta $3F
        rts

; TY:TX = GAIN in decimal digits.
        SUBROUTINE
Decimal lda #0
        sta mw
        sta mw+1
        lda GAIN
        sta t0
        ldx #8
        sed
.b      asl t0
        lda mw
        adc mw
        sta mw
        lda mw+1
        adc mw+1
        sta mw+1
        dex
        bne .b
        cld
        rts
