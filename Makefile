PY ?= python3
SRC = $(wildcard src/*.asm src/*.inc) tools/tables.py tools/course.py course/holes.py
all: dist/Backswing_NTSC.bin dist/Backswing_PAL60.bin
dist/Backswing_NTSC.bin: $(SRC)
	PY=$(PY) tools/build.sh ntsc
dist/Backswing_PAL60.bin: $(SRC)
	PY=$(PY) tools/build.sh pal60
media: all
	$(PY) tools/capture.py
	$(PY) tools/manual.py
	$(PY) tools/labels.py
	$(PY) tools/trailer.py
test: all
	@for r in NTSC PAL60; do for t in ghosts lists switches sound difficulty stack; do echo "== $$t $$r"; $(PY) tests/$$t.py dist/Backswing_$$r.bin || exit 1; done; \
	$(PY) tests/round.py dist/Backswing_$$r.bin 1-18 1 1 && $(PY) tests/matches.py dist/Backswing_$$r.bin 64 1 2 || exit 1; done
clean:
	rm -rf build
.PHONY: all media test clean
