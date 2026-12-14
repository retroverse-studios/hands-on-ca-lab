# Hands-on CA Lab. `make` builds the cartridge; `make test` runs every check
# that needs no person; `make run` plays it in Stella; `make play` opens the
# Python loom. The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := hands-on-ca-lab
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc src/rooms/*.inc $(KIT)/src/*.inc)
TABLES   := $(GEN)/font.inc $(GEN)/help.inc
SLICES   := 16

all: $(ROM)

$(GEN)/font.inc: $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_font.py $@

# Help pages and each room's tables, from the rooms' models.
$(GEN)/help.inc: tools/make_tables.py $(wildcard sims/*_model.py)
	@mkdir -p $(GEN)
	$(PY) tools/make_tables.py $(GEN)

# The ROM must be exactly SLICES x 2K.
$(ROM): $(SRC) $(TABLES)
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); want=$$(( $(SLICES) * 2048 )); if [ $$size -ne $$want ]; then echo "FAIL: ROM is $$size bytes, not $$want"; exit 1; fi

# Every check. The first is that kit/ is as it was copied.
test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	cd sims && $(PY) test_model.py
	$(PY) sims/loom_model.py
	$(PY) tests/test_loom.py
	$(PY) sims/read_model.py
	$(PY) tests/test_read.py
	$(PY) sims/ant_model.py
	$(PY) tests/test_ant.py
	$(PY) sims/sand_model.py
	$(PY) tests/test_sand.py
	$(PY) sims/spark_model.py
	$(PY) tests/test_spark.py
	$(PY) sims/wire_model.py
	$(PY) tests/test_wire.py
	$(PY) sims/forest_model.py
	$(PY) tests/test_forest.py
	$(PY) sims/music_model.py
	$(PY) tests/test_music.py
	$(PY) sims/maze_model.py
	$(PY) tests/test_maze.py

# Frame by frame in the 6507 model, with the longest time of each watched routine:
#   make profile ARGS="--frames 600 fire@60 fire@120"
WATCH := LoomInput@2,LoomFreshStep@2,LoomStart@2,LoomWeave@2,LoomPut@2,LoomGap@2,LoomText@2,ReadControls@2,ReadGen@2,ReadPutTop@2,ReadPutBot@2,ReadPrepT@2,ReadPrepM@2,ReadKeepT@2,ReadKeepM@2,ReadEnd@2,ReadPick@2,ReadText@2,AntInput@3,AntFreshStep@3,AntStep@3,AntText@3,SandInput@4,SandFreshStep@4,SandAdd@4,SandTopple@4,SandSpill@4,SandText@4,SparkInput@5,SparkBegin@5,SparkEdge@5,SparkCount@5,SparkRule@5,SparkTop@5,SparkBot@5,SparkLay@5,SparkLBot@5,BbRow,BbPut,WireInput@6,WireBegin@6,WireCount@6,WireSumStep@6,WireRule@6,WireFull@6,WireTop@6,WireBot@6,WireLay@6,WireLBot@6,WwRow,WwPut,MazeInput@5,MazeBegin@5,MazeRule@5,MazeLay@5,MusicInput@8,MusicTick@8,MusicLife@8,MusicText@8,MusicBar@8,MusicRow@8,CaBar,ForestInput@7,ForestBegin@7,ForestGrow@7,ForestNum1@7,ForestNum2@7,ForestStart@7,ForestCount@7,ForestFull@7,ForestTop@7,ForestBot@7,ForestLay@7,ForestLBot@7,CaMask,SpRd,SpWr,SpFind,SpFillRow,FlipDot,CaPutRow,CaBlankRow,DrawStr,HelpStep
profile: $(ROM)
	$(PY) $(KIT)/tools/run_rom.py $(ROM) build/$(NAME).sym --watch $(WATCH) $(ARGS)

run: $(ROM)
	@echo "Keys in Stella: arrows the stick, Space fire, F2 Reset, F1 Select (back to the menu)."
	@echo "On a Mac laptop add Fn to the F keys."
	stella -bs 3E $(ROM)

# The Python loom, in a window, with its puzzle and its run.
play:
	cd sims && $(PY) play.py $(ARGS)

experiments:
	cd sims && $(PY) experiments.py

# Copy the ROM to downloads/ for the browser player in play/ and on the landing page.
release: $(ROM)
	@mkdir -p downloads
	cp $(ROM) downloads/hands-on-ca-lab.bin

# The box, the labels and the manual to print/, with headless Chrome.
print:
	$(PY) tools/print_art.py

.PHONY: print release all test profile run play experiments
