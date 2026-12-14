# Rule 30: what was measured

This was the brief for Rule 30 as a cartridge of its own, written 2026-12-13. On 2026-12-14 Michael chose to make a lab of cellular automata instead, and the loom became its first room. The counts below still hold, and the puzzle and the run are still rooms to come. The current brief is `../BRIEF.md`.

## The rule, for anyone new to it

Take a row of cells, each on or off. To make the next row, each cell looks at three cells above it: the one up and to the left, the one straight above, and the one up and to the right. Three cells can be in eight states, from all on to all off. A rule gives an answer, on or off, for each of the eight.

Eight answers are eight bits, and eight bits are a number from 0 to 255. Stephen Wolfram numbered the rules this way in 1983, and the numbers stuck. Rule 30 is 00011110: off for the three cases with the most cells on, on for the next four, off for none.

Rule 30 from a single dot makes a triangle that never repeats and looks random down its middle. Rule 90 makes a triangle of triangles. Rule 110 can compute anything a computer can, which Matthew Cook proved. Rule 184 is a model of cars on a road.

## Why it suits the 2600

Life on the 2600 is a fight. B3/S23 counts eight neighbours for each of 7,680 cells and manages one to twelve generations a second. Here a generation is one row of 96 cells, and the past stays on screen as picture. The television draws a picture one line at a time from the top, and this game makes its picture the same way.

How long the console takes to weave a row has not been measured. A row is 12 bytes, so one row a frame looks likely, and that would be 60 generations a second.

## What is proposed

| Choice | Reason |
| --- | --- |
| The lab kit's 96 by 80 picture, one colour, no ARM chip | The same rules as the other new games |
| 64 rows of cloth, and the kit's last 16 rows for a panel | The kit already splits its picture there for a room that brings its own top part |
| The panel shows the eight cases as small pictures, three cells over one, and the rule's number | It is how the rules are drawn in every book. The player changes a rule by looking at it, not by knowing binary |
| Left and right choose a case. Fire turns its answer over | One stick, one button |
| New rows come in at the bottom and the cloth scrolls up | Cloth comes off a loom this way, and a run needs to see what is coming |
| The ends of a row are joined, with walls as a setting | Joined ends have no special cases. Walls show the famous triangles without them wrapping round |

None of these has been chosen by Michael yet. The Python version is built this way so they can be tried.

## Three games on one loom

### 1. The loom

No goal. Set the rule, sow a dot or a random row, change an answer and watch the cloth change under the line where you changed it. This is the base of the cartridge, as the plain Life screen is the base of B3/S23.

### 2. Read the cloth

A hidden rule weaves a piece at the top. Set the eight answers until your piece, woven from the same first row, matches. Every answer can be read off the cloth: find the three cells, look under them. So it is a puzzle of looking, and it teaches how the rules work better than a page of the manual would.

`sims/experiments.py` counted how hard it is:

| First row | What the count found |
| --- | --- |
| A random row | All 256 rules weave different pieces within two rows. Every answer can be read. The easy game |
| One dot | The 256 rules weave only 143 different pieces in 30 rows. 118 rules have a piece to themselves, and one piece is shared by 16 rules. 138 rules never meet all eight cases, so some of their answers do not matter |

So from one dot the puzzle is harder, and a match of cloth must count as solved, not a match of rule number. The Python version does this.

**To think about:** a score. Fewest flips, or fastest time, or both. A two-player race, each with half the screen, would work with the same parts.

### 3. The run

The cloth scrolls up past a shuttle that sits near the top. The stick moves it one cell a row. Touch a live cell and the run ends. Every 64 rows the rule changes and three new dots are sown, so the player sees the next cloth coming up the screen.

The count here changed the design. For each rule, 200 stretches of 64 rows from three dots:

| Result | Rules |
| --- | --- |
| No way through, in some stretches or in all | 65 |
| Nothing to dodge: over 95% of the cloth is empty | 70 |
| Safe from every starting column | 31 |
| A way through, but not from every column | 90 |

- **Rule 30 cannot be flown.** No stretch had a way through. Rule 110 had a way in a quarter of the starting columns on average and in none at worst. Rule 90 is open nearly always, but its triangles end in a solid row, and when that row reaches right round the cloth nothing passes.
- **Most of the 90 are unfair.** 79 of them leave a way through from about one column in five, or fewer. Two more, 94 and 222, from half.
- **Nine rules are fair:** 54, 150, 158, 182, 188, 190, 214, 230 and 246. A way through from at least four columns in five on average. The Python run uses these.

Nine rules, none of them the famous ones, is thin for a game called Rule 30. Two ways to get the famous rules in, neither built:

- **Scissors.** Fire cuts the cell ahead of the shuttle, and the cloth below is woven again from the cut. The change spreads down the screen one cell wider each row. Under Rule 90 the change is itself a triangle of triangles. Under Rule 30 it scrambles everything below. A few cuts a stretch. This is the one I would try first: it shows what the rules are, and no other game has it. Its cost on the console is not known, since rows already woven must be woven again.
- **Shorter stretches and walls.** Change rule before the triangles join up. Cheap, but it hides the trouble instead of making a game of it.

## What the Python version is

```
make play          the loom; keys 1 to 4 choose a game
make test          the rule book's checks, and that every game draws
make experiments   the counts quoted above
```

- `sims/rule_model.py`: the rule book. One step of any rule, the loom, the puzzle and the run. A cartridge would be tested against it.
- `sims/experiments.py`: the counts.
- `sims/play.py`: a window. Keys are at the top of the file.
- `sims/test_model.py`: eight checks, among them the first rows of Rule 30 as printed since 1983.

## What is open

1. Is the loom alone enough to hold a player for five minutes? Play it and see.
2. Which of the puzzle and the run is the game, or is it both on a menu, as B3/S23 has?
3. Scissors for the run: yes or no.
4. The name. RULE 30 follows B3/S23. LOOM and WEFT are the others.
5. Colour. One colour for the cloth, changing with the rule, costs almost nothing, as it did in Still Life.
6. Sound. A row could be played as it is woven: the count of live cells as a pitch. Not tried.
7. Cartridge size. The loom might fit in 4K with a kernel of its own and no lab kit. With the kit it is a 3E cartridge like the others. Not weighed yet.

## Whose ideas these are

One-dimensional cellular automata of this kind were studied and numbered by Stephen Wolfram from 1983. Cellular automata begin with John von Neumann and Stanislaw Ulam in the 1940s. Rule 110's proof is Matthew Cook's. Rule 184 as traffic is in work by Kai Nagel and Michael Schreckenberg among others. The 96 by 80 picture is the lab kit's, which took it from B3/S23, which took the method from CommaVid's Video Life of 1981.
