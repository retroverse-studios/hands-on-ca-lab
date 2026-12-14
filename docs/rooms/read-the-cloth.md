# Read the cloth

**The idea, in one sentence:** a rule can be read off what it wove, because every answer is lying in the cloth: find three cells, look under them.

**The term:** the same elementary cellular automata as The Loom. Working a rule out from its output is an inverse problem.

**The "wait, what?" moment:** the player stops guessing. They spot one case in the top piece, look at the cell beneath it, set that answer, and the bottom piece jumps closer. Eight looks and it is done.

## The screen

![A puzzle](../img/read-puzzle.png) ![Read](../img/read-solved.png)

- **Rows 0 to 29:** the piece a hidden rule wove.
- **Rows 34 to 63:** the piece the player's rule weaves from the same first row.
- **Rows 64 to 71:** The Loom's panel and cursor. Every answer starts off.
- **Row 72:** `FLIPS 07    COPY THE TOP`, and once it is read, `RULE 044    IN 03 FLIPS`.

## The controls

| Control | What it does |
| --- | --- |
| Left, right | Choose a case |
| Fire | Turn that case's answer over. The bottom piece is woven again |
| Fire, once it is read | The next puzzle of the same kind |
| Up | A new puzzle from a random first row |
| Down | A new, harder puzzle from one dot |
| RESET | This puzzle again, every answer off |
| SELECT | Back to the menu |

## Two kinds of puzzle

- **From a random row.** Every case turns up in the first row, so every answer can be read at once. One rule only weaves the piece.
- **From one dot.** Cases turn up slowly or never. Of 399 such puzzles the rule book tried, 239 could be read as more than one rule. Any rule that weaves the same piece counts: the room compares cloth, not rule numbers.

A puzzle whose top piece is what every answer off would weave is passed over for the next, so no puzzle starts solved.

## The model

`sims/read_model.py`. A piece is 30 rows. The hidden rule is the next byte of the shift register The Loom uses.

## What it must reproduce

`tests/test_read.py`. Whenever the cartridge has finished weaving, every dot of both pieces and the panel, the hidden rule, the player's rule, whether it is read, and the text line must match the Python room. It solves a puzzle as a player would, checking after every flip; flips four times without waiting; uses RESET; plays hard puzzles until one has been read as a different rule from the hidden one and one has been passed over; and goes back to an easy one.

## How it works, and what it costs

The room lives in The Loom's 2K slice and uses its weaving. The room cannot read the picture back, so it cannot compare its piece with the one on screen. Each time the player flips an answer it weaves both pieces again, a row of each in turn, holds each new row of its own against the hidden rule's, and draws only its own.

A weaving of both pieces took 81 frames at the longest in the test, 1.4 seconds, and that included a puzzle passed over. The slice has 71 bytes left.

## Not in the room

- A clock or a best score.
- Two players racing, each with half the screen: `../rule-30-findings.md`.
