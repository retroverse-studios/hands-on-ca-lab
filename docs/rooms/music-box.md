# Music box

**The idea, in one sentence:** a Life pattern is a score: read it a column at a time and a pattern that repeats is a tune that repeats, and a pattern that moves is a tune that shifts.

**The term:** Conway's Game of Life, John Conway's, 1970: B3/S23.

**The "wait, what?" moment:** the glider. Three notes at the start of the bar, and each time round they come a little later and a little lower, until they go off the bottom and come back at the top.

## The rule

A cell with three live neighbours is alive in the next generation. A live cell with two stays alive. Every other cell is empty. The board's edges are joined.

A bar crosses the board, a column every 8 frames: 7.5 columns a second, a little over two seconds a bar. Each cell it meets plays a note. After the last column Life moves on one generation and the bar starts again.

## The screen

![The glider](../img/music-glider.png) ![Three blinkers](../img/music-blinkers.png)

- **Rows 0 to 63:** 16 cells by 8. A cell is 5 dots by 7 in a space of 6 by 8. The bar is the line of dots to the right of its column.
- **Row 64:** the board's name.
- **Row 72:** `FIRE: CELL  RESET: NEXT`.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Move the cursor a cell a push; held, a cell every four frames |
| Fire | Turn the cell under the cursor on or off |
| RESET | The next board |
| SELECT | Back to the menu |

## The notes

The 2600 has two voices, and few of its pitches are in tune with each other. The room uses eight that are, one a row, the top row the highest:

| Row | Note | Tone (AUDC) | Pitch (AUDF) |
| --- | --- | --- | --- |
| 0 | G5 | 4 | 19 |
| 1 | E5 | 4 | 23 |
| 2 | D5 | 4 | 26 |
| 3 | C5 | 4 | 29 |
| 4 | A4 | 12 | 11 |
| 5 | E4 | 12 | 15 |
| 6 | D4 | 12 | 17 |
| 7 | C4 | 12 | 19 |

The lower octave has no G: the console has none there that is in tune. D5 is 16 hundredths of a semitone flat. The values come from a table Michael keeps of notes checked against Eckhard Stolberg's list of the sound chip's frequencies.

With two voices, a column with one cell plays one note, and a column with more plays its lowest and its highest. A note starts at volume 10 and drops by one a frame.

## Four boards

RESET goes round them.

| Board | What the rule book found |
| --- | --- |
| A glider | Five cells always. Back where it began after 64 generations. Its first bar is D5, D5 with G5, D5 with E5 |
| Three blinkers | The same every second generation, so its tune is two bars long |
| Five cells | The R-pentomino. On this small board it settles after 22 generations into five cells that never change: a drone |
| An empty box | For the player's own cells |

## The model

`sims/music_model.py`. The boards and the notes are there, and the cartridge's tables are made from them.

## What it must reproduce

`tests/test_music.py`. Every frame the cartridge's cells, bar and generation must be the Python room's, and the six sound registers must hold what the rule book says the bar has just played, fading by one a frame. Whenever the cartridge has caught up with its drawing, every dot must match as well. 6,000 frames: ten bars of the glider, cells put in two opposite corners, a held stick, fire on the last frame of a bar, four bars of the blinkers, 24 bars of the five cells, the empty box and a blinker drawn on it, RESET round to the glider, and SELECT, after which the menu must be silent. 79 single notes, 119 pairs and 550 silent columns.

The test cannot hear. It shows what was sent to the sound chip. Whether it is pleasant is for a person to say.

## How it works, and what it costs

The board is 16 bytes of the console's own memory. The next generation is worked out a row at a time, eight cells at once, as soon as the bar starts, so it is ready when the bar ends. The sound is set once a frame before any other work, so drawing can never make it late.

| Unit | Longest, in timer ticks |
| --- | --- |
| The controls and the music, every frame | 14.6 |
| A row of the next generation | 12.9 |
| The bar moved: one call to take it off, one to put it on | 25.3 |
| Half a row of cells drawn | 33.5 |

If a cell is changed on the last frame of a bar, the bar waits two frames for the new generation.

## Not in the room

- A choice of speed or of scale.
- The other way to play it, where Life runs freely and cells born on the edge sound: `../../../ideas/ca-life-sequencer.md`.
- A bigger board. Eight rows is one note a row; more rows need more notes than the console has in tune.
