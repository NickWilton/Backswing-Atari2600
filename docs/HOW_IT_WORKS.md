# How Backswing works

## Memory

16K of ROM in eight 2K banks, and the 2K of RAM that an E7 cartridge carries.

| Bank | Contents |
|---|---|
| 0 | Power-up, title, tune and sound effects, font and text |
| 1 | The view compiler |
| 2 | The golfer: 16 poses, clubs, swing sequence |
| 3 | Ball flight, bounce, roll, cup; log and exponent tables |
| 4 | Holes, geometry, drawing the surfaces |
| 5 | Text and meter display |
| 6 | Rules: turns, penalties, scoring, the swing meter |
| fixed | Scheduler, bank calls, the picture kernel |

The holes take 765 bytes. The build assembles once without them to see how much room each bank has left, then tucks each hole into a gap.

Of the RAM, 1K holds the compiled picture. The rest holds the golfer's current pose, the text bitmap, the score card and work space.

## The view

A hole is a list of circles: fairway, green, sand and water. After each shot the game

1. turns and scales the circles so that the pin is straight ahead,
2. works out, for each row of the screen, the distance at which the ground is seen and where each circle crosses it, using logarithm tables instead of multiplication, and
3. writes playfield bytes, colours and sprite motion for that row into RAM.

Circles that lie wholly outside the view are dropped first. This takes about two seconds. The work is cut into slices that fit in the blanking intervals, so the course stays on screen throughout.

## The picture

Each scanline of the scene takes exactly 76 cycles, with no WSYNC.

* The playfield is rewritten in mid-line, which gives 32 independent cells of four pixels.
* A missile and the ball graphic move on every line and round those steps off to single pixels.
* The background colour also changes in mid-line, always under playfield, so the ground can differ on the two sides of a fairway.
* One sprite draws the bunkers, the flag and the cup further up. Lower down it becomes half of the golfer.
* The other missile is the golf ball, its shadow and the aiming mark.

Nothing is multiplexed by flicker. Only the aiming mark blinks, on purpose.

## The ball

Position is 24 bits per axis and is updated once a frame: gravity, wind, bounce, roll, slope. Its height and distance go through the same projection as the ground.

## Known quirks

* About one frame in 4000 is a few lines long or short, when the game moves from one job to the next. None of them falls within a swing.
* The ball takes on the golfer's colours while it passes through the lower part of the scene, because they share a sprite colour.
* Where more shapes meet on one row than the hardware can draw, an edge can show a small notch.
