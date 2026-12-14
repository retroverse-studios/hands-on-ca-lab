# Sparks

**The idea, in one sentence:** give a cell a third state, a rest after it has been lit, and nothing can sit still: everything that lives has to move.

**The term:** Brian's Brain, Brian Silverman's rule. A cell that must rest before it can light again is a model of an excitable medium, such as a nerve.

**The "wait, what?" moment:** fire plants two lit cells. A generation later they have split into two pairs going opposite ways, each with a faded tail, and they keep going round the screen until they hit something.

## The rule

A cell is dark, lit or faded.

- A dark cell lights if exactly two of its eight neighbours are lit.
- A lit cell fades.
- A faded cell goes dark.

## The screen

![The field as laid](../img/spark-start.png) ![After 12 generations](../img/spark-12.png) ![After 120](../img/spark-120.png)

- **Rows 0 to 63:** 48 cells by 32, edges joined. A cell is two dots by two. A lit cell is all four dots; a faded cell is its top two.
- **Row 64:** `GENERATIONS 0121`.
- **Row 72:** `FIRE PLANTS A SPARK`.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Move the cursor a cell a push; held, a cell every four frames |
| Fire | Plant a spark, two lit cells side by side, under the cursor |
| RESET | A new random field |
| SELECT | Back to the menu |

A spark goes in between generations, so it can take a third of a second to show.

## The model

`sims/spark_model.py`. The room opens on a random field with about one cell in four lit. From that field, after the first 50 generations, between 17 and 144 of the 1,536 cells were lit at any time over the next 250, and it never died out.

## What it must reproduce

`tests/test_spark.py`. Each time the cartridge finishes a generation the Python room steps one too. They must agree on every cell in the cartridge's memory, every dot, the cursor and the count. 106 comparisons: the field as laid, 40 generations from it, three planted sparks (in the bottom corner, in the middle of a byte, and across two bytes) and the generations after them, a held stick, RESET, and SELECT.

## How it works, and what it costs

This is the first room that works out every cell every generation. It does it eight cells at a time. For each row the cartridge keeps six bytes of lit cells and six of cells lit or faded, in the RAM bank the Sandpile also uses. For each row of cells it works out, a bit at a time across a whole byte, how many of each cell's three neighbours in that row are lit; a cell lights if the counts for the row above, its own row and the row below add to exactly two and it is dark. A row that is dark and was dark is not drawn.

| Unit | Longest, in timer ticks |
| --- | --- |
| Count the row below | 11.1 |
| A row's new cells, and into memory | 21.8 |
| A row's upper dots | 13.4 |
| Its lower dots | 17.1 |
| The first and last rows counted, once a generation | 30.1 |
| A planted spark, or the count drawn | 35.8 |
| A row of a new field | 41.9 |

A generation takes about 21 frames: 2.8 generations a second. It is drawn a row at a time from the top, so the picture changes as a sweep down the screen and not all at once.

## Not in the room

- More speed. Most of the time goes on drawing each row twice and on waiting for a whole unit's time to be free. A half-height field, or drawing a cell as one row of dots, would be about twice as fast.
- A game. Crossing the field without being touched: `../../../ideas/ca-brians-brain.md`.
- Sound.
