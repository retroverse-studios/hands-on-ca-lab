# Wire

**The idea, in one sentence:** four states and one rule about counting to two are enough to make wires, sparks that run along them, and parts that let a spark through one way only.

**The term:** Wireworld, Brian Silverman's rule, from 1987. People have built whole computers in it.

**The "wait, what?" moment:** the second board. Two wires with the same small kink in them, one the mirror of the other. Sparks go through one and stop dead at the other, and nothing in the rule mentions direction.

## The rule

A cell is empty, wire, a spark's head or a spark's tail.

- A head becomes a tail.
- A tail becomes wire.
- Wire becomes a head if one or two of its eight neighbours are heads.
- Empty stays empty.

## The screen

![The clock](../img/wire-clock.png) ![Two diodes](../img/wire-diodes.png)

- **Rows 0 to 63:** 48 cells by 32. A cell is two dots by two. Wire is its top left dot, so a wire is a dotted line. A tail is its top two dots. A head is all four.
- **Row 64:** the board's name.
- **Row 72:** `FIRE: WIRE, SPARK, NONE`.

The edges are walls. Nothing comes round from the far side.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Move the cursor a cell a push; held, a cell every four frames |
| Fire | Change the cell under the cursor: empty to wire, wire to a spark, a spark to empty |
| RESET | The next board |
| SELECT | Back to the menu |

Fire is taken between generations, so it can take a fifth of a second to show.

A spark put on a wire by fire has no tail, so it runs both ways. On a loop the two meet on the far side and are gone. To cut a wire, press fire on it twice: once to make a spark, and again a generation later to take its tail away.

## Three boards

RESET goes round them.

| Board | What it is | What the rule book counted |
| --- | --- | --- |
| A clock and a long wire | A loop with one spark going round it. Each lap a copy goes off down a wire that winds over the board to a dead end | A spark down the wire every 28 generations; the first reaches the end at generation 146 |
| Two diodes | A clock whose sparks go two ways, each through a diode. The diodes face opposite ways | In 600 generations 24 sparks reached the end of the top wire, and none the end of the bottom one |
| An empty board | For the player's own wires | |

## The model

`sims/wire_model.py`. The boards are drawn there, and the cartridge's tables are made from them.

## What it must reproduce

`tests/test_wire.py`. The cartridge works a generation out a row at a time, in place. So at the end of every frame each row is checked on its own: the rows the cartridge has done must be the Python room's next generation and the rows it has not must be this one, in memory and on screen. 6,885 frames, 219,018 rows: 150 generations of the clock; a wire cut and mended; a wire and a spark in two opposite corners; a held stick; 260 generations of the diodes, with the sparks at each wire's end counted in the cartridge's own memory; the empty board, a loop drawn on it by hand and a spark put in; RESET round to the clock again; SELECT.

## How it works, and what it costs

It counts heads the way Sparks counts lit cells, eight cells at a time, and keeps three rows of bits for each row of cells: heads, tails and wire. Most rows of a board have no spark near them. For those the room only reads the row and moves on, and it does not draw a row that no spark is in or has just left.

| Unit | Longest, in timer ticks |
| --- | --- |
| Read the row below: has it a head? | 5.8 |
| Count its heads, if it has | 8.2 |
| Read the row: can anything in it change? | 9.3 |
| Its new cells, if it can | 24.5 |
| Its upper dots | 17.5 |
| Its lower dots | 17.3 |
| Fire's change, or the start of a generation | 40.8 |

An empty board runs at 10.5 generations a second, the clock at 5.6 and the diodes at 5.1. The speed drops as sparks are added.

## Not in the room

- A way to stop the board while building. Wires can be drawn while it runs, since wire with no spark does nothing.
- More boards: an OR gate, an XOR gate, a memory cell. The slice has 370 bytes left, and a board's wire takes 192.
- The puzzle game, where a broken machine must be mended with a few cells: `../../../ideas/ca-wireworld.md`.
- Sound.
