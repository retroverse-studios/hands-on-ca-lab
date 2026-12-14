# The Sandpile

**The idea, in one sentence:** a pile where a cell with four grains spills one to each neighbour sorts itself to the edge of collapse, so that one more grain may do nothing or may bring down the whole table.

**The term:** the abelian sandpile of Per Bak, Chao Tang and Kurt Wiesenfeld, 1987, and self-organised criticality. "Abelian" because the order of toppling does not change the result, which Deepak Dhar showed.

**The "wait, what?" moment:** RESET for a full pile, three grains in every cell, and drop one grain in the middle. 5,984 topples later the table has a neat X drawn across it.

## The screen

![A random pile](../img/sand-pile.png) ![A full pile, one grain, sliding](../img/sand-full-sliding.png) ![And after](../img/sand-full-after.png)

- **The pile:** 32 cells by 32, in the middle of the picture. A cell is two dots by two, and its lit dots are its grains: none, one, two or three. A cell about to topple shows four.
- **Row 64:** `SLIDE 0063  MOST  0201`: topples since the last grain, and the most from any one grain.
- **Row 72:** `FIRE: GRAIN  RESET: NEW`.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Move the cursor a cell a push |
| Fire | Drop a grain, once the pile is still. Held, it goes on dropping |
| RESET | A new pile, of the next kind |
| SELECT | Back to the menu |

## Three piles

RESET goes round them.

| Pile | What it is | What the rule book counted |
| --- | --- | --- |
| Random | 1 to 3 grains a cell, 2 on average: a little short of sliding. The room opens on it | Slides of tens and hundreds within the first ten grains |
| Full | 3 everywhere | The first grain: 5,984 topples |
| Empty | Nothing | No slide over 108 in the first 2,000 grains |

Once a pile has had a thousand grains it does not matter how it began: about 57 grains in 100 cause no slide, about 14 cause one of 50 topples or more, and the biggest seen were between 1,500 and 1,900.

## The model

`sims/sand_model.py`. Grains pushed off the table are lost.

## What it must reproduce

`tests/test_sand.py`. Because the order of toppling does not matter, the test compares whenever the cartridge's pile is at rest: all 1,024 cells in the cartridge's memory, every dot, the slide and the most, against the Python room given the same grains. 70 piles at rest: a random pile, grains in the middle, in both corners and in 40 places all over, fire held down, a full pile and its one grain, an empty table, and a random pile again.

## How it works, and what it costs

The grains are a byte a cell in the cartridge's second bank of RAM, because a cell in the middle of a slide can hold more than four. The lab's own routines in the fixed slice read and write them. For each row the room counts the cells that must topple, so it only searches rows that have one.

| Unit | Longest, in timer ticks |
| --- | --- |
| Find a cell and take four grains from it | 16.8 |
| A grain to each of its four neighbours | 27.5 |
| A step of laying a new pile | 30.3 |

Two cells topple a frame, about 115 a second. A slide of 60 takes half a second and can be followed by eye. The full pile's 5,984 take 51 seconds, which is long.

## Not in the room

- Sound. A note a topple is the obvious one.
- Two players, each tipping sand over a line into the other's half: `../../../ideas/ca-sandpile.md`.
- A faster slide. Toppling a whole cell in one routine in the fixed slice would save most of the calls.
