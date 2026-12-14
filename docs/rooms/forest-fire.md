# Forest fire

**The idea, in one sentence:** how far a fire goes depends on how full the forest is, and not gradually: below a certain fullness a strike burns a patch, above it the same strike burns nearly everything.

**The term:** percolation, and its threshold. The rule with random growth and random lightning is Barbara Drossel and Franz Schwabl's forest-fire model, 1992. Here the player is the lightning.

**The "wait, what?" moment:** strike as soon as the room opens and a few dozen trees burn. Wait ten seconds, strike again, and the fire crosses the whole screen. The forest has only gained about one tree for every six it had.

## The rule

A cell is empty, a tree or on fire.

- A burning cell becomes empty.
- A tree catches if the cell above, below, left or right of it is burning.
- Before every generation four cells are picked at random, and each one that is empty grows a tree.
- Fire sets the tree under the cursor alight.

## The screen

![As it opens](../img/forest-start.png) ![Full](../img/forest-full.png) ![Burning](../img/forest-burning.png) ![After](../img/forest-after.png)

- **Rows 0 to 63:** 48 cells by 32, the edges walls. A cell is two dots by two. A tree is its top left dot. A burning cell is all four.
- **Row 64:** `TREES 0895  BURNT 0080`: trees standing, of 1,536 cells, and cells burnt since the last strike.
- **Row 72:** `FIRE: STRIKE RESET: NEW`.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Move the cursor a cell a push; held, a cell every four frames |
| Fire | Lightning on the cell under the cursor. Nothing happens if it is not a tree |
| RESET | A new forest |
| SELECT | Back to the menu |

## What the rule book counted

`sims/forest_model.py`. The forest opens with a tree in about every other cell: 772 of 1,536 in the rule book's own forest. A strike on the tree nearest the middle burnt:

| Trees standing | Burnt |
| --- | --- |
| 772 | 72 |
| 850 | 82 |
| 900 | 821 |
| 950 | 867 |
| 1,000 | 1,003 |
| 1,050 | 1,073 |

The jump is between 850 and 900, at about 57 cells in 100 full. On an endless forest the threshold for this kind of spreading is 59 in 100. The burnt can pass the trees standing because trees go on growing while the fire burns.

## What it must reproduce

`tests/test_forest.py`. At the end of every frame each row is checked on its own, as in Wire: the rows the cartridge has done must be the Python room's next generation and the rows it has not must be this one, in memory and on screen. Between generations the two counts and the random number register must match as well. The Python room is given lightning and growth when the cartridge's own variables say it has done them, so both use the same random numbers in the same order. 1,981 frames: the forest as laid, 30 generations of growth, lightning on an empty cell, an early strike (3 burnt), strikes in both corners, a held stick, growth to about 1,000 trees, a late strike (1,040 burnt, in 70 generations), the status line after each, RESET, and SELECT.

## How it works, and what it costs

Two rows of bits for each row of cells, burning and trees, eight cells at a time. A row with no fire in it, above it or below it costs one cheap step. Growth changes one cell and plots one dot.

| Unit | Longest, in timer ticks |
| --- | --- |
| Read the row below; is there fire near this row? | 8.2 |
| Its new cells, if there is | 20.9 |
| Its upper dots | 16.7 |
| Its lower dots | 15.5 |
| A cell picked for growth | 11.4 |
| A count drawn | 10.6 |
| A row of a new forest | 28.5 |

About 16 generations a second, burning or not. The fire moves a cell a generation, so it crosses the forest in about four seconds. Growth is 64 cells picked a second.

## Not in the room

- Random lightning, which is what makes the Drossel and Schwabl forest settle near the threshold by itself.
- Wind, firebreaks, water: the standalone game. `../../../ideas/ca-firebreak.md`.
- Sound.
