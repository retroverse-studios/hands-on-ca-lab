# Hands-on CA Lab: the manual

Nine small worlds on an Atari 2600, each run by a rule short enough to say in one breath. Every cell on the screen is worked out by the console itself, while you watch.

## What a cellular automaton is

A grid of cells, and a rule. The rule says what each cell will be next, and it may look only at the cell and its neighbours. Then every cell follows the rule at once, and that is one generation. Do it again.

That is all there is. The surprise, which people have been finding since the 1940s, is what comes out: cloth with no pattern in it, an ant that builds a road, wires that carry signals, a forest that burns in patches or all at once. Nobody put those things in the rule. The short name is CA.

Hands-on means what it means in a museum: push the stick and see what happens.

There is no processor in the cartridge. The console's own 6507, running at 1.19 MHz with 128 bytes of memory of its own, does every sum. The cartridge is 32K with 1K of extra memory, in the format called 3E, which homebrew programmers built from Tigervision's cartridges of the early 1980s.

## Getting started

**What you need.** Any one of:

- An Atari 2600 or 7800 with a flash cartridge that runs the 3E format, such as an UnoCart, a PlusCart or a Harmony. Copy `hands-on-ca-lab.bin` to it and choose it.
- Stella, the emulator, with the cartridge type set to 3E.
- A web browser: [hands-on-ca.retroverse.studio](https://hands-on-ca.retroverse.studio/).

A joystick in the left port is all it needs.

**The menu.** The cartridge opens on a list of its rooms.

| | On the menu | In a room |
|---|---|---|
| Joystick | Up, down: choose a room | Move the room's cursor |
| Fire | Go into the room | What the room's bottom line says |
| Select | | Back to the menu |
| Reset | | The room's next board, or the room from the start |

**In every room.** A room opens on a help page that gives its rule. Fire starts it. The bottom line of the screen says what fire and Reset do there. Select always comes back to the menu.

**Sound.** Only the Music box makes any.

## The rooms

### 1. The Loom

*Three cells above decide the cell below.*

A row of cells, and under it the next row, and the next: cloth, woven a row at a time. Each new cell looks at the three cells above it. Three cells can be lit or dark in eight ways, and the rule gives an answer for each. Eight answers, each yes or no, make 256 rules, and their numbers are Stephen Wolfram's, from 1983.

The eight cases are drawn under the cloth with their answers. Left and right choose a case; fire turns its answer over and the cloth is woven again. Up sows one dot; down sows a random row. Reset is Rule 30.

**Try this.** Rule 30 from one dot. The left edge is regular; the right side has no pattern anyone has found, and it has been used as a source of random numbers. Then flip answers until you reach Rule 90, which weaves triangles inside triangles, for ever.

### 2. Read the cloth

*The answers are lying in the cloth.*

A hidden rule wove the top piece. Your rule weaves the bottom piece from the same first row. Set the eight answers until the two match.

There is no need to guess. Find a case in the top piece, three cells in a row, and look at the cell under the middle one: that is the rule's answer for that case.

Left and right choose a case and fire turns its answer over. Up is a new puzzle from a random row. Down is a harder one, from a single dot. Reset starts the same puzzle again. When it is read, fire brings the next.

**Try this.** The hard puzzles. From one dot, some cases never turn up, so more than one rule weaves the same cloth: of 399 such puzzles the rule book tried, 239. Any rule that makes the cloth counts.

### 3. The Ant

*One ant, two rules.*

An ant stands on a field of dots. On a dark dot it turns right, on a lit dot left. Then it flips the dot and steps forward. Chris Langton described it in 1986.

The room speeds up as it goes. The stick moves a cursor and fire flips the dot under it, to put things in the ant's way. Reset starts the ant again.

**Try this.** Wait. For about ten thousand steps the ant makes a tangle with no order in it. Then, at step 9,895 on this field, it begins to build a straight diagonal road, 104 steps to each stretch, and does nothing else from then on. Everyone who has tried it from any start has seen the road come in the end, and nobody has proved that it must.

### 4. The Sandpile

*One grain may do nothing, or bring down the table.*

Each cell holds grains of sand, shown as lit dots: none, one, two or three. Put a fourth on and the cell topples: one grain goes to each of its four neighbours, which may topple them too. Grains pushed off the table are lost. Per Bak, Chao Tang and Kurt Wiesenfeld published it in 1987.

The stick moves the cursor, fire drops a grain, and the top line counts the topples it caused and the most any one grain has caused. Reset brings the next pile: random, full, empty.

**Try this.** Reset once for the full pile, three grains everywhere, and drop one grain in the middle. It causes 5,984 topples, takes most of a minute, and leaves an X across the table. Then keep dropping grains on any pile: most do nothing, a few cause a slide, and now and then one crosses the whole table. The pile brings itself to that edge and stays there. The name for it is self-organised criticality, and it has been offered as a picture of earthquakes and avalanches.

### 5. Sparks

*Nothing can sit still.*

A cell is dark, lit or faded. A lit cell fades. A faded cell goes dark. A dark cell lights if exactly two of its eight neighbours are lit. It is Brian Silverman's rule, known as Brian's Brain.

The stick moves the cursor and fire plants a spark, two lit cells side by side. Reset is a new random field.

**Try this.** Watch one shape. Because a cell must rest before it can light again, a thing cannot stay where it is: everything that lasts is moving. Plant a spark in a quiet corner and see it split into two that fly apart.

### 6. Wire

*From counting to two, a one-way street.*

A cell is empty, wire, a spark's head or a spark's tail. A head becomes a tail, a tail becomes wire, and wire becomes a head if one or two of its neighbours are heads. Brian Silverman made it in 1987, and A. K. Dewdney's column in Scientific American made it known. People have since built whole computers in it.

Fire changes the cell under the cursor: empty to wire, wire to a spark, a spark to empty. Reset brings the next board: a clock, two diodes, and an empty one to draw on.

**Try this.** The second board. A loop sends a spark down two wires, each with the same small kink, one the mirror of the other. Sparks go through one and stop at the other. Nothing in the rule says anything about direction. Then, on the empty board, draw a wire and press fire on it: a spark you place has no tail, so it runs both ways.

### 7. Forest fire

*A patch, or everything.*

A cell is empty, a tree or burning. A burning cell becomes empty. A tree catches if the cell above, below, left or right of it is burning. New trees keep growing in empty cells. You are the lightning: fire sets the tree under the cursor alight. The rule with random lightning is Barbara Drossel and Franz Schwabl's, of 1992.

The top line counts the trees standing and the cells burnt since your last strike. Reset is a new forest.

**Try this.** Strike straight away. A few dozen trees burn. Now wait about ten seconds and strike again, and the fire crosses the whole screen. In the rule book a strike burnt 82 trees with 850 standing, and 821 with 900. Somewhere between, with a little under six cells in ten full, the trees join into one piece that reaches everywhere. That sudden change is called a percolation threshold, and the same sum is used for the spread of a disease.

### 8. Music box

*Life is the score.*

John Conway's Game of Life, of 1970: a cell with three live neighbours is alive next, a live cell with two stays, and every other cell is empty. Here it runs on a small board, 16 cells by 8, with its edges joined.

A bar sweeps across the board and plays each cell it meets. The higher the row, the higher the note. The console has two voices, so a column plays its lowest and its highest cell. After the last column Life moves on one generation, and the bar starts again.

Fire turns the cell under the cursor on or off. Reset brings the next board: a glider, three blinkers, five cells, and an empty box.

**Try this.** The glider: three notes that come a little later and a little lower every bar. The three blinkers: a tune exactly two bars long, because a blinker is the same every second generation. The five cells: twenty-two bars of change, and then a single phrase for ever.

The console has few notes that are in tune with each other. These eight are C, D, E and A, then C, D, E and G an octave up.

### 9. Growing maze

*Four cells, then a maze.*

Life with one number changed. A cell is still born with exactly three live neighbours. But a live cell now survives with anything from one to five, where in Life it needs two or three. Written the way these rules are written, Life is B3/S23 and this is B3/S12345. It is known as the Maze rule.

Fire plants a seed of four cells at the cursor. Reset brings the next board: the seed, a random one, an empty one.

**Try this.** Watch the seed. Four cells grow for 93 generations into a maze of 828, and then nothing changes again. Plant a seed in the finished maze: it cuts a hole, and the maze mends itself round it.

## A walk through the history

| Year | What happened | Room |
|---|---|---|
| The 1940s | John von Neumann and Stanislaw Ulam, at Los Alamos, think up grids of cells that follow a rule | All of them |
| 1970 | Martin Gardner's column in Scientific American tells the world about John Conway's Game of Life | Music box |
| 1983 | Stephen Wolfram numbers the 256 simplest rules | The Loom, Read the cloth |
| 1986 | Chris Langton describes his ant | The Ant |
| 1987 | Per Bak, Chao Tang and Kurt Wiesenfeld publish the sandpile | The Sandpile |
| 1987 | Brian Silverman makes Wireworld | Wire |
| 1992 | Barbara Drossel and Franz Schwabl publish their forest-fire model | Forest fire |
| 2004 | Matthew Cook's proof is published that Rule 110, one of the Loom's 256, can compute anything a computer can | The Loom |

These dates were written down from general knowledge, not checked against the papers. If one is wrong, please say so.

## For teachers

- Each room stands alone and takes a minute or two. The help page gives the rule; let the class predict before pressing fire.
- Good first questions. The Loom: which single answer must change to turn Rule 30 into Rule 90? The Sandpile: can you find a cell where one grain does nothing? Forest fire: how long must you wait before a strike takes everything?
- The Ant and the Growing maze need patience: about a minute each before the surprise.
- Every room's rule is written out in Python in the `sims` folder of the repository, in a few lines, for a class that wants to change it.

## About this cartridge

Hands-on CA Lab is a RetroVerse Studios project by Michael Borck, who has watched the Atari 2600 scene for a long time and makes things with AI. He is not one of its experts. The experts are the people who worked out how to program this console and who share what they know.

The cartridge's code, the programs that check it, this manual, the web page and the paintings on the box were made with generative AI models, under his direction. He checks the work by playing it: in Stella, in the browser, and from a cartridge on a real console. He does not review the code line by line; automated checks do that job, comparing every room with the same rule written in Python. The full account is in the repository: [AI-USE.md](https://github.com/retroverse-studios/hands-on-ca-lab/blob/main/AI-USE.md).

The rules belong to the people named in this manual. The cartridge depends on the work of the homebrew scene: the 3E format, the assembler dasm, the emulator Stella, and the people who wrote down how the console's sound and picture work.

Mistakes may remain. If you find one, please open an issue or send a pull request: [https://github.com/retroverse-studios/hands-on-ca-lab/issues](https://github.com/retroverse-studios/hands-on-ca-lab/issues).

More from RetroVerse Studios: [2600.retroverse.studio](https://2600.retroverse.studio/), [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).

Source code and ROM: MIT licence. This manual and the paintings: CC BY-NC-SA 4.0. Atari is a trademark of its owner, which has no connection with this project.
