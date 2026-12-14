# The Loom

**The idea, in one sentence:** three cells above decide the cell below, so eight answers make a rule, and 256 rules make everything from nothing to chaos.

**The term:** elementary cellular automata, numbered by Stephen Wolfram in 1983. The room opens on Rule 30.

**The "wait, what?" moment:** Rule 30 is weaving its tangle. The player moves to one case and presses fire. From the next row down the cloth is something else entirely: stripes, or triangles, or nothing. One answer out of eight was changed.

## The screen

![Rule 30](../img/loom-rule-30.png) ![Rule 90](../img/loom-rule-90.png)

- **Rows 0 to 63: the cloth.** 96 cells wide. Each new row is written under the last. At the bottom the weaving goes round to the top and writes over the old cloth. One dark row is kept ahead of it, so the eye can find where the weaving is.
- **Rows 64 to 70: the panel.** Eight icons, each three cells over one: a case and its answer. The cases run 111 on the left to 000 on the right, as the books draw them. A cell is a ring of dots, with its middle lit if the cell is on.
- **Row 71:** the cursor, under the chosen icon's answer.
- **Rows 72 to 76:** `RULE 030` and, for eleven rules, a name: BLANK, CHAOS, INVERT, PASCAL, TRIANGLES, A COMPUTER, SLIDE LEFT, TRAFFIC, COPY, SLIDE RIGHT, SOLID.

The cloth does not scroll. The kit keeps its picture in cartridge RAM that a room cannot reach in bulk, and moving 64 rows every generation would cost more than a frame. A sweep costs two rows a generation.

## The controls

| Control | What it does |
| --- | --- |
| Left, right | Choose a case. Past either end goes round |
| Fire | Turn that case's answer over |
| Up | Sow one dot as the next row |
| Down | Sow a random row |
| RESET | Rule 30 from one dot on clear cloth |
| SELECT | Back to the menu |

Fire does not pause, which breaks the labs' habit. The room's point is to change the rule while it runs.

A flip or a seed takes effect at the start of the next row, never in the middle of one.

## The model

`sims/loom_model.py`, on `sims/rule_model.py`. The ends of a row are joined. A row is woven every 4 frames, 15 a second. Random rows come from a 16-bit shift register that the frame count stirs when down is pushed.

## What it must reproduce

`tests/test_loom.py` drives the room by joystick in the kit's model of the console. Each time the cartridge finishes a row the Python room weaves one, and every dot of cloth and panel, the row in memory, the rule and the place of the weaving must match. It covers Rule 30 from one dot right round the screen, Rule 90, Rule 110 from a random row, 17 more rules, the controls, the text line, RESET and SELECT: about 600 rows.

## How it weaves, and what it costs

The row above is copied turned one cell left. For each cell, one bit is shifted out of the copy into a window of three bits, the window picks one of the eight answers, and the answer is shifted into the new row. A row is 96 cells in four units of 24.

| Unit | Longest, in timer ticks of 64 cycles |
| --- | --- |
| Start a row (a random seed is the long case) | 40.4 |
| Weave 24 cells | 10.6 |
| Put the row on the picture | 9.4 |
| The dark row ahead | 6.7 |
| A piece of the text line | 28.0 |

A woven row is about 70 ticks all told, and a frame has about 106 with the picture off, so a row a frame would fit. The room weaves one in four because 60 rows a second is too fast to watch.

## Not in the room

- Walls at the ends of a row. The Python loom has them (key E).
- A choice of speed.
- Read the cloth and the run, which are rooms to come: `../rule-30-findings.md`.
