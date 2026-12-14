# Growing maze

**The idea, in one sentence:** change one number in Life's rule and it stops making gliders and starts making mazes, and then it stops altogether.

**The term:** the Maze rule, B3/S12345, one of the Life-like rules: B for the neighbour counts at which a cell is born, S for those at which it survives. Life is B3/S23.

**The "wait, what?" moment:** four cells. Thirty seconds later the screen is a maze of 828 cells, and it never changes again.

## The rule

- An empty cell with exactly three live neighbours is born. That is Life's rule.
- A live cell with one to five live neighbours stays. In Life it is two or three.
- Every other cell is empty.

The board's edges are joined.

## The screen

![The seed](../img/maze-seed.png) ![After 20 generations](../img/maze-20.png) ![After 45](../img/maze-45.png) ![Finished](../img/maze-done.png)

- **Rows 0 to 63:** 48 cells by 32. A cell is two dots by two.
- **Row 64:** `GENERATIONS 0093`.
- **Row 72:** `FIRE: SEED  RESET: NEXT`.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Move the cursor a cell a push; held, a cell every four frames |
| Fire | Plant a seed at the cursor: three cells in a row and one under the first |
| RESET | The next board |
| SELECT | Back to the menu |

Fire turns the seed's four cells over, so a seed on a finished maze cuts a hole and the maze mends itself round it. The seed goes in between generations.

Fire was first made to turn one cell over. That did not work: a cell on its own has no neighbours and is gone a generation later, before the next can be put beside it.

## Three boards

RESET goes round them.

| Board | What the rule book counted |
| --- | --- |
| The seed | 4 cells. 37 after 10 generations, 125 after 20, 333 after 40. It stops changing at generation 93, with 828 of 1,536 cells alive |
| Random | About one cell in four. A maze of about 840 cells by generation 13, with a few cells left blinking |
| Empty | For the player's own seeds |

The seed was found by trying: of small patterns of three and four cells, most stop early. This one fills the board.

## The model

`sims/maze_model.py`.

## What it must reproduce

`tests/test_maze.py`. At the end of every frame each row is checked on its own, as in Wire: the rows the cartridge has done must be the Python room's next generation and the rows it has not must be this one, in memory and on screen. 100 generations from the seed, and that it has stopped at 828 cells; fire on the finished maze; fire in both corners; a held stick; the random board for 20 generations; the empty board and two seeds planted on it, one across two bytes, with fire pressed again while the first was going in; RESET round to the seed; SELECT.

## How it works, and what it costs

It lives in Sparks' 2K slice and uses Sparks' variables, its counting of neighbours and its drawing. Only the rule, the boards and fire are its own. A row that did not change is not drawn.

| Unit | Longest, in timer ticks |
| --- | --- |
| A row's new cells | 29.3 |
| A row of the seed put in | 36.5 |
| A row of a random board | 43.1 |

While it grows, 2.6 generations a second: the seed takes about 35 seconds to finish. The slice has 292 bytes left.

## Not in the room

- The game, a maze that grows while a player walks it: `../../../ideas/ca-living-maze.md`.
- Other Life-like rules. The rule is three lines of logic; a knob for B and S would make this room a rule explorer.
- Sound.
