# Hands-on CA Lab: the manual

Nine small worlds on an Atari 2600, each run by a rule short enough to say in one breath. Every cell on the screen is worked out by the console itself, while you watch.

## What a cellular automaton is

A grid of cells, and a rule. The rule says what each cell will be next, and it may look only at the cell and its neighbours. Then every cell follows the rule at once, and that is one generation. Do it again.

That is all there is. The surprise, which people have been finding since the 1940s, is what comes out: cloth with no pattern in it, an ant that builds a road, wires that carry signals, a forest that burns in patches or all at once. Nobody put those things in the rule. The short name is CA.

Hands-on means what it means in a museum: push the stick and see what happens.

## Why anyone cares

These are toys, and they are also some of the most argued-over objects in science. Five ideas run through the rooms.

**The whole does what no part was told to.** No cell in the Ant's field knows about a road. No tree knows about a forest fire. The word for this is emergence, and it is the reason to look at cellular automata at all: flocks, traffic jams, markets and anthills are all made of parts following local rules. Here the parts are simple enough to see all of it happen.

**Knowing the rule is not knowing what it will do.** Rule 30 fits in eight answers, and nobody can tell you what its millionth row looks like without weaving the 999,999 before it. There seems to be no shortcut. Stephen Wolfram's name for this is computational irreducibility: for some systems, the fastest way to find out is to run them.

**The interesting things live between order and chaos.** Try rules in the Loom and they fall into kinds, which Wolfram sorted into four classes in 1984: the cloth goes blank, or it settles into stripes, or it turns to noise, or, rarely, it does something in between, with shapes that move and meet. The Game of Life is of that last kind. Chris Langton called the place it sits the edge of chaos. Too much order and nothing happens; too much chaos and nothing lasts.

**A rule can be a model.** The Sandpile is not sand and the Forest fire is not a forest, but each catches something true: that a system can drive itself to the point where one small push sometimes does nothing and sometimes does everything. People have used rules like these to think about earthquakes, epidemics, fires, traffic and the patterns on sea shells. A model is not the thing. It is a way to ask "could it be this simple?"

**A rule can compute.** Wires that carry signals, and signals that block each other, are all a computer is made of. Wireworld has them. So does Life, and so, astonishingly, does Rule 110, one of the Loom's 256. Each of them can, with enough room and patience, work out anything a computer can. The Atari is running a rule that could, in principle, run the Atari.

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

*Its story.* John von Neumann's cellular automaton of the 1940s had 29 kinds of cell and needed 200,000 of them. In the early 1980s Stephen Wolfram, a physicist in his early twenties, went the other way: what is the simplest rule there could be? One row, two kinds of cell, each looking at itself and its two neighbours. That leaves 256 rules, few enough to try them all, and he did, and gave them the numbers they still have. Most are dull. Rule 30 was not, and for many years it was the source of random numbers in his program Mathematica. A sea snail, the textile cone, wears a pattern on its shell that looks much the same: its shell grows a row at a time, and each cell that lays down colour is switched by its neighbours. Rule 110 turned out to be stranger still. Matthew Cook proved in the 1990s that it can compute anything a computer can; the proof was not published until 2004.

### 2. Read the cloth

*The answers are lying in the cloth.*

A hidden rule wove the top piece. Your rule weaves the bottom piece from the same first row. Set the eight answers until the two match.

There is no need to guess. Find a case in the top piece, three cells in a row, and look at the cell under the middle one: that is the rule's answer for that case.

Left and right choose a case and fire turns its answer over. Up is a new puzzle from a random row. Down is a harder one, from a single dot. Reset starts the same puzzle again. When it is read, fire brings the next.

**Try this.** The hard puzzles. From one dot, some cases never turn up, so more than one rule weaves the same cloth: of 399 such puzzles the rule book tried, 239. Any rule that makes the cloth counts.

*Its story.* This room is science in small. A scientist sees what the world did and tries to work back to the rule, and the hard puzzles show the catch: if some cases never happened, the evidence cannot tell rules apart that differ only there. The same question is asked of real data, by people trying to find the rule behind a sea shell's pattern or the spread of a disease.

### 3. The Ant

*One ant, two rules.*

An ant stands on a field of dots. On a dark dot it turns right, on a lit dot left. Then it flips the dot and steps forward. Chris Langton described it in 1986.

The room speeds up as it goes. The stick moves a cursor and fire flips the dot under it, to put things in the ant's way. Reset starts the ant again.

**Try this.** Wait. For about ten thousand steps the ant makes a tangle with no order in it. Then, at step 9,895 on this field, it begins to build a straight diagonal road, 104 steps to each stretch, and does nothing else from then on. Everyone who has tried it from any start has seen the road come in the end, and nobody has proved that it must.

*Its story.* Chris Langton worked at Los Alamos, and in 1987 called the first meeting of a field he had named himself: artificial life, the study of life as it could be, not only as it is. The ant was one of his smallest creatures. Its road was a shock, because nothing in two rules suggests it. Mathematicians have since proved one thing about the ant: it can never stay inside a fenced area for ever. Whether it always builds the road, from every field, is still open.

### 4. The Sandpile

*One grain may do nothing, or bring down the table.*

Each cell holds grains of sand, shown as lit dots: none, one, two or three. Put a fourth on and the cell topples: one grain goes to each of its four neighbours, which may topple them too. Grains pushed off the table are lost. Per Bak, Chao Tang and Kurt Wiesenfeld published it in 1987.

The stick moves the cursor, fire drops a grain, and the top line counts the topples it caused and the most any one grain has caused. Reset brings the next pile: random, full, empty.

**Try this.** Reset once for the full pile, three grains everywhere, and drop one grain in the middle. It causes 5,984 topples, takes most of a minute, and leaves an X across the table. Then keep dropping grains on any pile: most do nothing, a few cause a slide, and now and then one crosses the whole table. The pile brings itself to that edge and stays there. The name for it is self-organised criticality, and it has been offered as a picture of earthquakes and avalanches.

*Its story.* Per Bak, Chao Tang and Kurt Wiesenfeld were physicists at Brookhaven, on Long Island, puzzling over why so many things in nature come in all sizes: many small earthquakes, few large, and no typical one. Their answer in 1987 was a pile of sand in a computer. Add grains slowly and the pile steepens until it is just unstable, and then stays there with nobody tuning it. Deepak Dhar showed in 1990 that the order in which cells topple makes no difference to where the pile ends up. Real sand turned out to behave less neatly than the model. A pile of long-grained rice, in an experiment published in 1996, did better; rounder rice did not. Bak's book about it all has a confident title: *How Nature Works*.

### 5. Sparks

*Nothing can sit still.*

A cell is dark, lit or faded. A lit cell fades. A faded cell goes dark. A dark cell lights if exactly two of its eight neighbours are lit. It is Brian Silverman's rule, known as Brian's Brain.

The stick moves the cursor and fire plants a spark, two lit cells side by side. Reset is a new random field.

**Try this.** Watch one shape. Because a cell must rest before it can light again, a thing cannot stay where it is: everything that lasts is moving. Plant a spark in a quiet corner and see it split into two that fly apart.

*Its story.* Brian Silverman is a Canadian programmer who spent much of his life making computing things for children, the Logo language among them. As a student he helped build a computer out of Tinkertoy sticks and string that plays noughts and crosses. His rule has a third state where Life has two, and the third state is rest: a cell that has just fired cannot fire again at once. Nerve cells behave the same way, which is where the rule gets its name.

### 6. Wire

*From counting to two, a one-way street.*

A cell is empty, wire, a spark's head or a spark's tail. A head becomes a tail, a tail becomes wire, and wire becomes a head if one or two of its neighbours are heads. Brian Silverman made it in 1987, and A. K. Dewdney's column in Scientific American made it known. People have since built whole computers in it.

Fire changes the cell under the cursor: empty to wire, wire to a spark, a spark to empty. Reset brings the next board: a clock, two diodes, and an empty one to draw on.

**Try this.** The second board. A loop sends a spark down two wires, each with the same small kink, one the mirror of the other. Sparks go through one and stop at the other. Nothing in the rule says anything about direction. Then, on the empty board, draw a wire and press fire on it: a spark you place has no tail, so it runs both ways.

*Its story.* Wireworld was one rule among many in a program Silverman wrote in 1987. A. K. Dewdney described it in Scientific American in January 1990, and readers began to build: clocks, gates that work out AND and OR, memory. Between 1990 and 1992 David Moore, Mark Owen and others designed a whole computer drawn in Wireworld cells, which works out the prime numbers and shows them on a display made of the same cells. It was written up in 2004. Nothing in it is anything but the four kinds of cell in this room.

### 7. Forest fire

*A patch, or everything.*

A cell is empty, a tree or burning. A burning cell becomes empty. A tree catches if the cell above, below, left or right of it is burning. New trees keep growing in empty cells. You are the lightning: fire sets the tree under the cursor alight. The rule with random lightning is Barbara Drossel and Franz Schwabl's, of 1992.

The top line counts the trees standing and the cells burnt since your last strike. Reset is a new forest.

**Try this.** Strike straight away. A few dozen trees burn. Now wait about ten seconds and strike again, and the fire crosses the whole screen. In the rule book a strike burnt 82 trees with 850 standing, and 821 with 900. Somewhere between, with a little under six cells in ten full, the trees join into one piece that reaches everywhere. That sudden change is called a percolation threshold, and the same sum is used for the spread of a disease.

*Its story.* Percolation began in 1957 with a practical question from Simon Broadbent, who was working on gas masks: when does gas get through a filter full of tiny random holes? He and John Hammersley found that the answer is sudden. Below a certain share of open holes nothing gets through; above it, almost everything can. On a square grid like this one, where fire passes up, down, left and right, the share is about 59 in 100. Per Bak, Kan Chen and Chao Tang made the first forest-fire rule in 1990, and Barbara Drossel and Franz Schwabl added lightning in 1992, so that the forest keeps growing back to the edge and burning down again, like the sandpile.

### 8. Music box

*Life is the score.*

John Conway's Game of Life, of 1970: a cell with three live neighbours is alive next, a live cell with two stays, and every other cell is empty. Here it runs on a small board, 16 cells by 8, with its edges joined.

A bar sweeps across the board and plays each cell it meets. The higher the row, the higher the note. The console has two voices, so a column plays its lowest and its highest cell. After the last column Life moves on one generation, and the bar starts again.

Fire turns the cell under the cursor on or off. Reset brings the next board: a glider, three blinkers, five cells, and an empty box.

**Try this.** The glider: three notes that come a little later and a little lower every bar. The three blinkers: a tune exactly two bars long, because a blinker is the same every second generation. The five cells: twenty-two bars of change, and then a single phrase for ever.

*Its story.* John Conway, a mathematician at Cambridge, wanted a rule as simple as he could make it whose future could not be foreseen. He and his students tried rule after rule on a Go board in the common room. Martin Gardner printed the one they chose in Scientific American in October 1970, and it is said that for a while a good share of the world's spare computer time went on Life. Conway guessed that no pattern could grow for ever, and offered fifty dollars to anyone who could prove him right or wrong by the end of the year. Bill Gosper's group at MIT proved him wrong in November, with a gun that fires gliders. The glider itself was first spotted by Richard Guy. With guns and gliders, Life can be made to compute anything.

The console has few notes that are in tune with each other. These eight are C, D, E and A, then C, D, E and G an octave up.

### 9. Growing maze

*Four cells, then a maze.*

Life with one number changed. A cell is still born with exactly three live neighbours. But a live cell now survives with anything from one to five, where in Life it needs two or three. Written the way these rules are written, Life is B3/S23 and this is B3/S12345. It is known as the Maze rule.

Fire plants a seed of four cells at the cursor. Reset brings the next board: the seed, a random one, an empty one.

**Try this.** Watch the seed. Four cells grow for 93 generations into a maze of 828, and then nothing changes again. Plant a seed in the finished maze: it cuts a hole, and the maze mends itself round it.

*Its story.* Once Life was known, people asked what the neighbouring rules do. A rule of Life's kind is a choice of which of the counts 0 to 8 give birth and which give survival: 262,144 rules in all. Nobody discovered the Maze rule in a paper. It was found and named by hobbyists working through the list with programs of their own, and it is in the list of rules that comes with Mirek Wójtowicz's program MCell, beside rules called Coral, Seeds, and Day and Night.

## The same ideas in other cartridges

Four of these rules are also rooms in [Hands-on AI Lab](https://hands-on-ai.retroverse.studio/), on its first island, Simple rules surprise. There they are the first step of an argument about machines that learn. Here they are the subject.

| Here | In Hands-on AI Lab | What differs |
|---|---|---|
| The Loom | One-line worlds | Much the same room |
| The Ant | Langton's ant | Much the same room |
| Wire | Wires and brains | Here there are boards to draw on |
| Music box | Life | The same rule; here it is played as music on a small board |

Three more of the AI lab's rooms are not cellular automata, but belong with these.

| In Hands-on AI Lab | Why it belongs |
|---|---|
| Flock | Birds, not cells: each steers by its neighbours, and a flock appears. Emergence without a grid |
| Chaos game | Dice draw the triangle of triangles that Rule 90 weaves in the Loom. Two quite different rules, one shape |
| Mandelbrot | One line of arithmetic, repeated, and endless detail. A simple rule again, though nothing in it is a cell |

For more Life on the 2600: [B3/S23](https://retroverse-studios.github.io/b3s23/) is the plain game with a two-player contest, and the others are at [2600.retroverse.studio](https://2600.retroverse.studio/).

## A walk through the history

| Year | What happened | Room |
|---|---|---|
| The 1940s | John von Neumann and Stanislaw Ulam, at Los Alamos, think up grids of cells that follow a rule. Von Neumann wants a machine that can build a copy of itself | All of them |
| 1957 | Simon Broadbent and John Hammersley describe percolation | Forest fire |
| 1969 | Konrad Zuse, who built some of the first computers, suggests that the universe itself might be a cellular automaton | All of them |
| 1970 | Martin Gardner's column in Scientific American tells the world about John Conway's Game of Life | Music box |
| 1970 | Bill Gosper's group at MIT finds the glider gun | Music box |
| 1983 | Stephen Wolfram numbers the 256 simplest rules | The Loom, Read the cloth |
| 1984 | Wolfram sorts what rules do into four classes | The Loom |
| 1986 | Chris Langton describes his ant | The Ant |
| 1987 | Per Bak, Chao Tang and Kurt Wiesenfeld publish the sandpile | The Sandpile |
| 1987 | Brian Silverman makes Wireworld | Wire |
| 1990 | A. K. Dewdney's column in Scientific American describes Wireworld | Wire |
| 1990 to 1992 | David Moore, Mark Owen and others design a computer in Wireworld cells that works out the primes | Wire |
| 1990 | Per Bak, Kan Chen and Chao Tang make the first forest-fire rule | Forest fire |
| 1992 | Barbara Drossel and Franz Schwabl publish their forest-fire model, with lightning | Forest fire |
| 2004 | Matthew Cook's proof is published that Rule 110, one of the Loom's 256, can compute anything a computer can | The Loom |

The dates and stories in this manual were checked on the web on 2026-12-14, and `docs/sources.md` in the repository lists where each was found. If one is wrong, please say so.

## Where to go next

- **Golly** is a free program for Life and thousands of other rules, on boards as big as you like. Every rule in this cartridge can be run in it.
- **LifeWiki**, at conwaylife.com, is the hobbyists' encyclopedia of Life: every pattern anyone has found, and who found it.
- ***The Recursive Universe***, by William Poundstone, from the mid-1980s, is the friendliest book about Life and why it matters.
- **Martin Gardner's columns** on Life, from Scientific American in 1970 and 1971, are collected in his book *Wheels, Life and Other Mathematical Amusements*.
- ***How Nature Works***, by Per Bak (1996), is the sandpile's own book.
- ***A New Kind of Science***, by Stephen Wolfram (2002), is free to read online. It is 1,200 pages on rules like the Loom's, and people still argue about its claims.
- The Python rule books in this cartridge's `sims` folder are a few lines each. Changing one is the quickest way to make a rule nobody has tried.

## For teachers

- Each room stands alone and takes a minute or two. The help page gives the rule; let the class predict before pressing fire.
- Good first questions. The Loom: which single answer must change to turn Rule 30 into Rule 90? The Sandpile: can you find a cell where one grain does nothing? Forest fire: how long must you wait before a strike takes everything?
- The Ant and the Growing maze need patience: about a minute each before the surprise.
- The five ideas under "Why anyone cares" each have a room that shows them best: emergence, The Ant; rule against outcome, The Loom's Rule 30; order and chaos, flipping answers in The Loom; a rule as a model, Forest fire; a rule that computes, Wire.
- A question for after: which of these surprises could you have predicted from the rule? That is the whole subject.
- Every room's rule is written out in Python in the `sims` folder of the repository, in a few lines, for a class that wants to change it.

## About this cartridge

Hands-on CA Lab is a RetroVerse Studios project by Michael Borck, who has watched the Atari 2600 scene for a long time and makes things with AI. He is not one of its experts. The experts are the people who worked out how to program this console and who share what they know.

The cartridge's code, the programs that check it, this manual, the web page and the paintings on the box were made with generative AI models, under his direction. He checks the work by playing it: in Stella, in the browser, and from a cartridge on a real console. He does not review the code line by line; automated checks do that job, comparing every room with the same rule written in Python. The full account is in the repository: [AI-USE.md](https://github.com/retroverse-studios/hands-on-ca-lab/blob/main/AI-USE.md).

The rules belong to the people named in this manual. The cartridge depends on the work of the homebrew scene: the 3E format, the assembler dasm, the emulator Stella, and the people who wrote down how the console's sound and picture work.

Mistakes may remain. If you find one, please open an issue or send a pull request: [https://github.com/retroverse-studios/hands-on-ca-lab/issues](https://github.com/retroverse-studios/hands-on-ca-lab/issues).

More from RetroVerse Studios: [2600.retroverse.studio](https://2600.retroverse.studio/), [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).

Source code and ROM: MIT licence. This manual and the paintings: CC BY-NC-SA 4.0. Atari is a trademark of its owner, which has no connection with this project.
