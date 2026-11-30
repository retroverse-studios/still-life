; The engine: Life, the shapes that hold, and their names. It works a row at
; a time, in units, and the play room calls it with whatever time a spell has
; left. The planes are in cartridge RAM; the well itself is in zero page.
;
; STEP works out the next generation. SEED and FLOOD find the groups that are
; about to change: a group is live cells within two of each other, so a live
; cell next to a change marks its whole group. What is left HOLDs. After a
; landing, NEW to KEEP look for a shape that did not hold before and has a
; name.

; Each unit's scratch, in the kit's shared bytes. Nothing here outlasts a unit.
AL      = mw                    ; STEP: the rows above, at and below
AH      = mw+1
BL      = r0
BH      = r1
CL      = r2
CH      = t0
OL      = pSL                   ; the new row
OH      = pSH
S2      = pDL                   ; the sum of the column two back
S1      = pDH                   ; and one back
CP      = TXT                   ; was the cell one back alive?
CC      = TXT+1
SUM     = TXT+2
RULE    = TXT+3                 ; where this rule starts in RuleTab
TL      = mw                    ; the floods: a row being made
TH      = mw+1
D0      = r0
D1      = r1
D2      = r2
FR      = t0
FN      = pSL
FPL     = pSH                   ; the plane being flooded
SAVEY   = pDL

; the engine's entry, the first thing in the slice
        SUBROUTINE
EngRun  ldx JOB
        beq .out
        cpx #J_WAIT
        beq .out
        lda INTIM
        bmi .out
        cmp EngTicks,x
        bcc .out
        jsr EngUnit
        jmp EngRun
.out    rts

EngUnit lda EngHi,x
        pha
        lda EngLo,x
        pha
        rts

; Timer ticks of 64 cycles each unit needs: its longest time measured with
; `make profile`, plus 2.
;              idle clear step wait seed flood hold new find grow check match keep
EngTicks .byte 0,   9,    36,  0,   14,  16,   12,  8,  24,  16,  10,   40,   7,   20
EngLo   .byte 0, <(EClear-1), <(EStep-1), 0, <(ESeed-1), <(EFlood-1), <(EHold-1)
        .byte <(ENew-1), <(EFind-1), <(EGrow-1), <(ECheck-1), <(EMatch-1), <(EKeep-1), <(EWipe-1)
EngHi   .byte 0, >(EClear-1), >(EStep-1), 0, >(ESeed-1), >(EFlood-1), >(EHold-1)
        .byte >(ENew-1), >(EFind-1), >(EGrow-1), >(ECheck-1), >(EMatch-1), >(EKeep-1), >(EWipe-1)

; The next row. Carry set when there is none.
ENext   inc JROW
        lda JROW
        cmp #WH
        rts

; ---------------------------------------------------------------- a new game
        SUBROUTINE
EClear  lda JROW
        asl
        clc
        adc #PL_U
        tax
        lda #0
        tay
        jsr WrRow
        lda JROW
        asl
        clc
        adc #PL_S
        tax
        lda #0
        tay
        jsr WrRow
        lda JROW
        asl
        clc
        adc #PL_K
        tax
        lda #0
        tay
        jsr WrRow
        lda JROW
        asl
        clc
        adc #PL_C
        tax
        lda #0
        tay
        jsr WrRow
        jsr ENext
        bcc .x
        lda #J_STEP
        sta JOB
        lda #0
        sta JROW
.x      rts

; ---------------------------------------------------------------- Life
; One row of the next generation. Going along the row, a cell's neighbours
; are three column sums less itself.
        SUBROUTINE
EStep   ldy JROW
        lda #0
        sta AL
        sta AH
        sta CL
        sta CH
        sta OL
        sta OH
        cpy #0
        beq .na
        lda LL-1,y
        sta AL
        lda LH-1,y
        sta AH
.na     lda LL,y
        sta BL
        lda LH,y
        sta BH
        cpy #WH-1
        beq .nc
        lda LL+1,y
        sta CL
        lda LH+1,y
        sta CH
.nc     lda AL
        ora AH
        ora BL
        ora BH
        ora CL
        ora CH
        bne .live
        jmp .store              ; nothing near: nothing born (no rule is born from nothing)
.live   lda GRULE
        asl
        sta RULE
        asl
        asl
        asl
        clc
        adc RULE
        sta RULE                ; x 18
        lda #0
        sta S2
        sta S1
        sta CP
        ldx #WW+1               ; every column, and one beyond for the last
.col    ldy #0
        lsr AH
        ror AL
        bcc .a
        iny
.a      lsr CH
        ror CL
        bcc .c
        iny
.c      lsr BH
        ror BL
        lda #0
        rol
        sta CC                  ; this cell
        tya
        clc
        adc CC
        sta SUM                 ; this column
        adc S2                  ; (no carry: small numbers)
        adc S1
        sec
        sbc CP                  ; the neighbours of the cell one back
        ldy CP
        beq .dead
        clc
        adc #9
.dead   clc
        adc RULE
        tay
        lda RuleTab,y
        lsr
        ror OH
        ror OL
        lda S1
        sta S2
        lda SUM
        sta S1
        lda CC
        sta CP
        dex
        bne .col
        ldx #16-WW              ; column 0 is this many bits up
.sh     lsr OH
        ror OL
        dex
        bne .sh
.store  lda JROW
        asl
        clc
        adc #PL_N
        tax
        lda OL
        ldy OH
        jsr WrRow
        jsr ENext
        bcc .x
        lda #0
        sta JROW
        lda #J_SEED
        sta JOB
        lda JFLG
        and #F_LAND
        beq .x
        lda #J_WAIT             ; the game says when Life moves
        sta JOB
.x      rts

; ---------------------------------------------------------------- what holds
; U = the live cells with a change next to them, a row.
        SUBROUTINE
ESeed   lda #0
        sta TL
        sta TH
        ldy JROW
        lda LL,y
        ora LH,y
        beq .store
        dey
        jsr EOrChanged
        iny
        jsr EOrChanged
        iny
        jsr EOrChanged
        jsr EDilate
        ldy JROW
        lda TL
        and LL,y
        sta TL
        lda TH
        and LH,y
        sta TH
.store  lda JROW
        asl
        clc
        adc #PL_U
        tax
        lda TL
        ldy TH
        jsr WrRow
        jsr ENext
        bcc .x
        lda #0
        sta JROW
        lda JFLG
        and #$FF-F_UP-F_CHANGED
        sta JFLG
        lda #J_FLOOD
        sta JOB
.x      rts

; TL, TH |= the cells of row Y that change. Y is kept; no row, no change.
        SUBROUTINE
EOrChanged
        cpy #WH
        bcs .x
        sty SAVEY
        tya
        asl
        tax                     ; PL_N is 0
        jsr RdRow
        ldx SAVEY
        eor LL,x
        ora TL
        sta TL
        tya
        eor LH,x
        ora TH
        sta TH
        ldy SAVEY
.x      rts

; TL, TH: every column next to a set bit joins it.
EDilate lda TL
        asl
        sta D0
        lda TH
        rol
        sta D1
        lda TH
        lsr
        sta D2
        lda TL
        ror
        ora D0
        ora TL
        sta TL
        lda D1
        ora D2
        ora TH
        and #WMASK
        sta TH
        rts

; Row JROW of the plane FPL becomes its live cells within two of the plane.
        SUBROUTINE
EFloodRow
        ldy JROW
        lda LL,y
        ora LH,y
        beq .x
        lda #0
        sta TL
        sta TH
        tya
        sec
        sbc #2
        sta FR
        lda #5
        sta FN
.n      lda FR
        cmp #WH
        bcs .skip
        asl
        clc
        adc FPL
        tax
        jsr RdRow
        ora TL
        sta TL
        tya
        ora TH
        sta TH
.skip   inc FR
        dec FN
        bne .n
        lda TL
        ora TH
        beq .x                  ; nothing near: it stays empty
        jsr EDilate
        jsr EDilate
        ldy JROW
        lda TL
        and LL,y
        sta TL
        lda TH
        and LH,y
        sta TH
        lda JROW
        asl
        clc
        adc FPL
        tax
        jsr RdRow
        cmp TL
        bne .new
        cpy TH
        beq .x
.new    lda JROW
        asl
        clc
        adc FPL
        tax
        lda TL
        ldy TH
        jsr WrRow
        lda JFLG
        ora #F_CHANGED
        sta JFLG
        lda JROW                ; (for a group being named: the rows it covers)
        cmp JLO
        bcs .nl
        sta JLO
.nl     cmp JHI
        bcc .x
        sta JHI
.x      rts

; U spreads, down the well and then up, until a pass changes nothing.
        SUBROUTINE
EFlood  lda #PL_U
        sta FPL
        jsr EFloodRow
        lda JFLG
        and #F_UP
        bne .up
        jsr ENext
        bcc .x
        bcs .pass
.up     dec JROW
        bpl .x
.pass   lda JFLG
        and #F_CHANGED
        beq .done
        lda JFLG
        eor #F_UP
        and #$FF-F_CHANGED
        sta JFLG
        ldx #0
        and #F_UP
        beq .set
        ldx #WH-1
.set    stx JROW
        rts
.done   lda #J_HOLD
        sta JOB
        lda #0
        sta JROW
        sta JCNT
.x      rts

; S = live and not U. Rows that change are drawn again; the cells are counted.
        SUBROUTINE
EHold   lda JROW
        asl
        clc
        adc #PL_U
        tax
        jsr RdRow
        ldx JROW
        eor #$FF
        and LL,x
        sta TL
        tya
        eor #$FF
        and LH,x
        sta TH
        lda JROW
        asl
        clc
        adc #PL_S
        tax
        jsr RdRow
        cmp TL
        bne .new
        cpy TH
        beq .count
.new    lda JROW
        asl
        clc
        adc #PL_S
        tax
        lda TL
        ldy TH
        jsr WrRow
        ldy JROW
        tya
        lsr
        lsr
        lsr
        tax
        tya
        and #7
        tay
        lda EBit,y
        ora DIRTY,x
        sta DIRTY,x
.count  lda TL
        jsr ECount
        lda TH
        jsr ECount
        jsr ENext
        bcc .x
        lda #0
        sta JROW
        ldx #J_IDLE
        lda JFLG
        and #F_NAME
        beq .set
        ldx #J_NEW
.set    stx JOB
.x      rts

; JCNT += the bits set in A.
        SUBROUTINE
ECount
.l      lsr
        bcc .n
        inc JCNT
.n      cmp #0
        bne .l
        rts

EBit    .byte $01,$02,$04,$08,$10,$20,$40,$80

; ---------------------------------------------------------------- names
; R = what holds now and did not when the last piece settled.
        SUBROUTINE
ENew    lda JROW
        asl
        clc
        adc #PL_K
        tax
        jsr RdRow
        eor #$FF
        sta TL
        tya
        eor #$FF
        sta TH
        lda JROW
        asl
        clc
        adc #PL_S
        tax
        jsr RdRow
        and TL
        sta TL
        tya
        and TH
        sta TH
        lda JROW
        asl
        clc
        adc #PL_R
        tax
        lda TL
        ldy TH
        jsr WrRow
        jsr ENext
        bcc .x
        lda #0
        sta JROW
        lda #J_FIND
        sta JOB
.x      rts

; The first cell of R, top row first, then leftmost: start a group there.
; Six rows a unit. Rows above JROW are already empty.
        SUBROUTINE
EFind   lda #6
        sta FN
.s      lda JROW
        asl
        clc
        adc #PL_R
        tax
        jsr RdRow
        sta TL
        sty TH
        ora TH
        bne .found
        jsr ENext
        bcs .none
        dec FN
        bne .s
        rts
.none   lda #0
        sta JROW
        lda #J_KEEP
        sta JOB
        rts
.found  lda TL
        beq .high
        eor #$FF                ; the lowest bit alone: x and -x
        clc
        adc #1
        and TL
        sta TL
        lda #0
        sta TH
        beq .seed
.high   lda TH
        eor #$FF
        clc
        adc #1
        and TH
        sta TH
.seed   lda JROW                ; C is empty: EWipe saw to that
        asl
        clc
        adc #PL_C
        tax
        lda TL
        ldy TH
        jsr WrRow
        lda JROW
        sta JLO
        sta JHI
        sec
        sbc #2
        bcs .top
        lda #0
.top    sta JROW
        lda JFLG
        and #$FF-F_UP-F_CHANGED-F_KNOWN
        sta JFLG
        lda #J_GROW
        sta JOB
        rts

; C grows into its whole group: the flood, over the rows near it only.
        SUBROUTINE
EGrow   lda #PL_C
        sta FPL
        jsr EFloodRow
        lda JFLG
        and #F_UP
        bne .up
        inc JROW
        jsr .bottom
        cmp JROW
        bcs .x
        bcc .pass
.up     lda JROW
        beq .pass
        dec JROW
        jsr .top
        cmp JROW
        beq .x
        bcc .x
.pass   lda JFLG
        and #F_CHANGED
        beq .done
        lda JFLG
        eor #F_UP
        and #$FF-F_CHANGED
        sta JFLG
        and #F_UP
        beq .down
        jsr .bottom
        sta JROW
        rts
.down   jsr .top
        sta JROW
        rts
.done   lda JLO
        sta JROW
        lda #0
        sta JCOL
        sta JCOL+1
        lda #J_CHECK
        sta JOB
.x      rts
.bottom lda JHI                 ; two rows below the group, or the last
        clc
        adc #2
        cmp #WH-1
        bcc .b
        lda #WH-1
.b      rts
.top    lda JLO                 ; two rows above it, or the first
        sec
        sbc #2
        bcs .t
        lda #0
.t      rts

; A row of the group: its columns; did any of it hold before; take it from R.
        SUBROUTINE
ECheck  lda JROW
        asl
        clc
        adc #PL_C
        tax
        jsr RdRow
        sta TL
        sty TH
        ora JCOL
        sta JCOL
        tya
        ora JCOL+1
        sta JCOL+1
        lda JROW
        asl
        clc
        adc #PL_K
        tax
        jsr RdRow
        and TL
        sta D0
        tya
        and TH
        ora D0
        beq .new
        lda JFLG
        ora #F_KNOWN
        sta JFLG
.new    lda JROW
        asl
        clc
        adc #PL_R
        tax
        jsr RdRow
        sta D0
        sty D1
        lda TH
        eor #$FF
        and D1
        tay
        lda JROW
        asl
        clc
        adc #PL_R
        tax
        lda TL
        eor #$FF
        and D0
        jsr WrRow
        lda JHI
        cmp JROW
        beq .last
        inc JROW
        rts
.last   lda #J_MATCH
        sta JOB
        rts

; Is the group new, small enough, and one of the shapes? The key is its five
; rows, moved to the left edge.
        SUBROUTINE
EMatch  lda JFLG
        and #F_KNOWN
        bne .far
        lda JHI
        sec
        sbc JLO
        cmp #5
        bcs .far
        lda #0
        sta FN                  ; columns to move left
.l      lda JCOL
        and #1
        bne .left
        lsr JCOL+1
        ror JCOL
        inc FN
        bne .l
.left   lda JCOL+1
        bne .far
        lda JCOL
        cmp #32
        bcc .small
.far    jmp .next
.small  lda #4
        sta FR
.k      lda JLO
        clc
        adc FR
        cmp JHI
        beq .in
        bcs .zero
.in     asl
        clc
        adc #PL_C
        tax
        jsr RdRow
        sta TL
        sty TH
        ldy FN
        beq .st
.sh     lsr TH
        ror TL
        dey
        bne .sh
.st     lda TL
        jmp .put
.zero   lda #0
.put    ldx FR
        sta TXT,x
        dec FR
        bpl .k
        ldx #SHAPE_COUNT-1
.e      lda Shape0,x
        cmp TXT
        bne .ne
        lda Shape1,x
        cmp TXT+1
        bne .ne
        lda Shape2,x
        cmp TXT+2
        bne .ne
        lda Shape3,x
        cmp TXT+3
        bne .ne
        lda Shape4,x
        cmp TXT+4
        bne .ne
        lda Shape5,x
        sta JNAME               ; the first is the one: EWipe goes on to KEEP
.next   lda #J_WIPE
        sta JOB
        lda JLO
        sta JROW
        rts
.ne     dex
        bpl .e
        bmi .next

; C is emptied over the group's rows. Then the next group, or K if a name was found.
        SUBROUTINE
EWipe
.w      lda JROW
        asl
        clc
        adc #PL_C
        tax
        lda #0
        tay
        jsr WrRow
        lda JROW
        cmp JHI
        inc JROW
        bcc .w
        lda JLO                 ; rows above the group are empty in R
        sta JROW
        lda #J_FIND
        ldx JNAME
        beq .set
        lda #0
        sta JROW
        lda #J_KEEP
.set    sta JOB
        rts

; K = S, for next time.
        SUBROUTINE
EKeep   lda JROW
        asl
        clc
        adc #PL_S
        tax
        jsr RdRow
        sta TL
        lda JROW
        asl
        clc
        adc #PL_K
        tax
        lda TL
        jsr WrRow
        jsr ENext
        bcc .x
        lda #J_IDLE
        sta JOB
.x      rts

        include "engine_tables.inc"
