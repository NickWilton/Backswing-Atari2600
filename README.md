# Backswing

Eighteen holes of golf in perspective for the Atari 2600, for one or two players. 16K ROM, E7 bank-switching.

| File | What it is |
|---|---|
| `dist/Backswing_NTSC.bin` | ROM for NTSC consoles |
| `dist/Backswing_PAL60.bin` | ROM for PAL consoles (60 Hz, PAL colours) |
| `dist/Backswing_Manual.pdf` | 16-page manual, 5.5 x 8.5 in |
| `dist/Backswing_Labels.pdf` | Cartridge labels at true size, with bleed and crop marks |
| `dist/labels/*.png` | The same labels at 600 dpi |
| `dist/Backswing_Trailer.mp4` | Trailer, 1920 x 1080, 60 fps |

## Playing

Load a `.bin` in an emulator or on a flash cartridge. Stella detects the E7 scheme by itself; if yours asks, choose **E7**. Keep `_PAL60` in that file's name: Stella uses it to pick the colours.

On the title screen, left/right sets the number of players, up/down picks 18 holes or a nine, and fire starts. Then:

1. Left/right aims, up/down changes the club.
2. Hold fire to draw the club back. Let go at the power you want.
3. Press fire again when the marker reaches the gold block at the left end of the meter.

With the difficulty switch at B, step 3 is optional. The manual has the rest.

## Building

You need [dasm](https://dasm-assembler.github.io/) 2.20 and Python 3 with the packages in `requirements.txt`.

    make              # both ROMs
    make media        # manual, labels and trailer (also needs ffmpeg and the test emulator)
    make test         # plays the game on both ROMs (needs the test emulator)

The test emulator is a headless build of Stella 7.0. `tools/emu/build_core.sh` downloads and builds it in `.emu/`; it is GPL software and not part of this repository.

## Where things are

| Folder | Contents |
|---|---|
| `src/` | The 6502 source. `main.asm` includes one file per bank |
| `course/holes.py` | The course: every hole as circles, in yards |
| `tools/` | Table, font, sound and golfer generators; artwork, manual and trailer scripts |
| `tests/` | A robot golfer and the checks built on it |
| `docs/HOW_IT_WORKS.md` | How the picture is made |

## Licence

MIT, copyright 2027 Nick Wilton. Directed and programmed by Claude. Tarnwick Links and its holes are fictitious.
Atari and Atari 2600 are trademarks of their owner. This is an independent homebrew game.
