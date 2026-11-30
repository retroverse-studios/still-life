; Still Life: a falling block game where the landed pieces obey a rule of
; Conway's Life. A 3E cartridge built on the lab kit (kit/KIT.md).
; sims/still_life_model.py is the rule book: tests/test_game.py holds this
; cartridge to it frame for frame.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_TITLE        = 0             ; the title and the settings, room 0
SL_SQUARES      = 1             ; the multiply's tables: the kit needs this slice
SL_DATA         = 2             ; help pages: the kit reads them from this slice
SL_PLAY         = 3             ; the game, room 1
SL_ENGINE       = 4             ; Life, the shapes that hold, and their names
SL_DRAW         = 5             ; the well, the next piece and the words
SL_MENU         = SL_TITLE      ; the kit's name for room 0's slice
SL_DPLAY        = 6             ; the duel: the game, room 2 (made by tools/make_duel.py)
SL_DENGINE      = 7             ; its Life
SL_DDRAW        = 8             ; its drawing
SL_DUELX        = 9             ; the duel's own: attacks, the meter, the colour, the end

        include "kit_defs.inc"

ROOM_PLAY       = 1
ROOM_DUEL       = 2

; The duel's wells, and where each player's game waits while the other plays:
; in its own RAM bank (1 the left well, 2 the right), after the planes.
D_WH            = 16
D_WW            = 10
D_WMASK         = $03
D_WELL_Y        = 2
CTX_AT          = $300          ; a player's game in its bank: LFSR to SFXT
DUEL_TURN       = 6             ; frames in a round of turns: in, play, play, for each player

; The well's planes, in RAM bank 1: 18 rows of two bytes each. Columns 0 to 7
; are bits 0 to 7 of the first byte, columns 8 to 11 bits 0 to 3 of the second.
RAM_WELL        = 1
PL_N            = 0             ; the next generation
PL_U            = 36            ; work: cells in groups that are changing
PL_S            = 72            ; cells that hold
PL_K            = 108           ; cells that held when the last piece settled
PL_C            = 144           ; work: one group, while it is being named
PL_R            = 180           ; work: holding cells not yet looked at

; The engine's jobs.
J_IDLE          = 0
J_CLEAR         = 1             ; a new game: empty the planes
J_STEP          = 2             ; N = the next generation
J_WAIT          = 3             ; land mode: N is ready, the game says when
J_SEED          = 4             ; U = live cells next to something that changes
J_FLOOD         = 5             ; U spreads through its groups
J_HOLD          = 6             ; S = live and not U
J_NEW           = 7             ; R = S and not K
J_FIND          = 8             ; the next group in R
J_GROW          = 9             ; C = the whole of that group
J_CHECK         = 10            ; is it new? how big is it?
J_MATCH         = 11            ; is it a shape with a name?
J_KEEP          = 12            ; K = S
J_WIPE          = 13            ; C is emptied again after a group

; bits of JFLG
F_NAME          = $01           ; a piece landed: name what is new
F_LAND          = $02           ; stop at J_WAIT: Life has yet to move
F_UP            = $04           ; this pass of a flood runs upwards
F_CHANGED       = $08           ; this pass changed something
F_KNOWN         = $10           ; the group held before: not new

; bits of FLAGS
G_ROTATE        = $80           ; fire was down last tick
G_DROP          = $40           ; the drop was pushed last tick
G_OVER          = $01
G_PAUSED        = $02
G_FRESH         = $04           ; the first drawing: walls and floor too
G_TICK          = $08           ; this frame moves the game: the second half is owed

WH              = 18            ; rows in the well
WW              = 12            ; columns in the well
WMASK           = $0F           ; the columns' bits in the second byte of a row
WELL_Y          = 4             ; the well's top dot in the picture
DUEL            = 0             ; this code is the one-player game (tools/make_duel.py makes the duel's copy)

; Four bytes the kit keeps for its multiply's table pointers, which Still
; Life never uses: the high bytes, set once at power on and never read again.
WBANK           = pSL+1         ; the RAM bank of the well in play: 1, or 2 for the duel's right well
GPLAY           = pSH+1         ; players: 0 one, 1 two. Kept from room to room
DSTATE0         = pDL+1         ; the duel: what each well wants of the colour
DSTATE1         = pDH+1
NOPIECE         = $FF
OVER_GUARD      = 60            ; frames after the end before fire plays again

; Variables. Both rooms start with the same block, so the settings and the
; random register stay put as the game goes from one room to the other.
        org ROOMZP
        include "rooms/shared_zp.inc"
        include "rooms/title_zp.inc"
TITLEZP_END
        org ROOMZP
        include "rooms/shared_zp.inc"
        include "rooms/play_zp.inc"
PLAYZP_END
        IF TITLEZP_END > $F4 || PLAYZP_END > $F4
            ECHO "a room's variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = PLAYZP_END            ; for the tests' stack check

        seg code

        org SL_TITLE * $800
        rorg $F000
        include "rooms/title.inc"
        ECHO "slice 0, title:", [$F800 - *]d, "bytes free"

        org SL_SQUARES * $800
        rorg $F000
        include "squares.inc"   ; 2K exactly

        org SL_DATA * $800
        rorg $F000
        include "help.inc"

        org SL_PLAY * $800
        rorg $F000
        include "rooms/play.inc"
        ECHO "slice 3, play:", [$F800 - *]d, "bytes free"

        org SL_ENGINE * $800
        rorg $F000
        include "rooms/engine.inc"
        ECHO "slice 4, engine:", [$F800 - *]d, "bytes free"

        org SL_DRAW * $800
        rorg $F000
        include "rooms/draw.inc"
        ECHO "slice 5, drawing:", [$F800 - *]d, "bytes free"

; The duel: the same three slices again, for two wells of 10 by 16.
        org SL_DPLAY * $800
        rorg $F000
        include "duel_play.inc"
        ECHO "slice 6, duel game:", [$F800 - *]d, "bytes free"

        org SL_DENGINE * $800
        rorg $F000
        include "duel_engine.inc"
        ECHO "slice 7, duel engine:", [$F800 - *]d, "bytes free"

        org SL_DDRAW * $800
        rorg $F000
        include "duel_draw.inc"
        ECHO "slice 8, duel drawing:", [$F800 - *]d, "bytes free"

        org SL_DUELX * $800
        rorg $F000
        include "rooms/duel.inc"
        ECHO "slice 9, the duel's own:", [$F800 - *]d, "bytes free"

; The empty slices, up to the fixed one.
        org 10 * $800
        rorg $F000
        ds (SLICES - 11) * $800, $FF

        include "kit_fixed.inc"
