# Still Life. `make` builds the cartridge, `make test` checks it against the
# Python rules, `make run` plays it in Stella, `make play` the Python version.
# The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := still-life
VERSION  := 1.1-rc1
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := PYTHONDONTWRITEBYTECODE=1 python3
SRC      := $(wildcard src/*.asm src/*.inc src/rooms/*.inc $(KIT)/src/*.inc)
KITGEN   := $(GEN)/font.inc $(GEN)/dither.inc $(GEN)/squares.inc
OURGEN   := $(GEN)/play_tables.inc $(GEN)/engine_tables.inc $(GEN)/title_tables.inc $(GEN)/draw_tables.inc $(GEN)/duel_play_tables.inc $(GEN)/duel_tables.inc
DUELGEN  := $(GEN)/duel_play.inc $(GEN)/duel_engine.inc $(GEN)/duel_draw.inc

all: $(ROM)

$(GEN)/font.inc: $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_font.py $@
$(GEN)/dither.inc: $(KIT)/tools/make_dither.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_dither.py $@
$(GEN)/squares.inc: $(KIT)/tools/make_squares.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_squares.py $@
$(OURGEN) &: tools/make_tables.py sims/still_life_model.py sims/duel_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_tables.py $(GEN)

# The duel's copy of the room code: the same source, for two wells of 10 by 16.
$(DUELGEN): tools/make_duel.py src/rooms/play.inc src/rooms/engine.inc src/rooms/draw.inc $(OURGEN)
	$(PY) tools/make_duel.py $(GEN)

# The ROM must be exactly 32K: 16 slices of 2K.
$(ROM): $(SRC) $(KITGEN) $(OURGEN) $(DUELGEN)
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 32768 ]; then echo "FAIL: ROM is $$size bytes, not 32768"; rm $@; exit 1; fi

test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	cd sims && $(PY) test_model.py
	cd sims && $(PY) test_duel.py
	$(PY) tests/test_game.py 1200
	$(PY) tests/test_duel_cart.py 3000

# The landing page's screenshots, played from the cartridge: docs/img/*.png
shots: $(ROM)
	$(PY) tools/shots.py

# The ROM the web player and the page use: downloads/still-life-vVERSION.bin
release: $(ROM)
	@mkdir -p downloads
	cp $(ROM) downloads/$(NAME)-v$(VERSION).bin

# Frame by frame in the 6507 model, with the longest time of each routine:
#   make profile ARGS="--frames 900 fire@20 up@120"
WATCH := TitleInput@0,TitleLine@0,PlayFrame@3,PlayRow@3,PlayItem@3,PlayNext@3,PlayApply@3,PlayLock@3,PlaySettled@3,EClear@4,EStep@4,ESeed@4,EFlood@4,EHold@4,ENew@4,EFind@4,EGrow@4,ECheck@4,EMatch@4,EKeep@4,HelpStep,DrawStr
profile: $(ROM)
	$(PY) $(KIT)/tools/run_rom.py $(ROM) build/$(NAME).sym --watch $(WATCH) $(ARGS)

run: $(ROM)
	@echo "Keys in Stella: F2 Reset (same game again), F1 Select (title), arrows the stick,"
	@echo "Space fire (turn), Up drop, Down hurry, F4 pause, F3 carry on. On a Mac laptop add Fn to the F keys."
	stella -bs 3E -tv.phosphor always $(ROM)

play:
	cd sims && python3 play.py

# The two-player duel, Python only so far: make duel ARGS="--cpu"
duel:
	cd sims && python3 duel_play.py $(ARGS)

.PHONY: all test shots release profile run play duel
