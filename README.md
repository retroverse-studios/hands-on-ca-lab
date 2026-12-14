# Hands-on CA Lab

Cellular automata for the Atari 2600, a room each: small rules that every cell follows at once, to play with. A sibling of Hands-on AI Lab, built on the same lab kit. No processor in the cartridge.

**Status, 2026-12-14:** nine rooms, on a plain menu. Play it in a browser at <https://hands-on-ca.retroverse.studio/>. [`MANUAL.md`](MANUAL.md) is the manual; [`BRIEF.md`](BRIEF.md) has the plan.

![The Loom, Rule 30](docs/img/loom-rule-30.png) ![The Loom, Rule 90](docs/img/loom-rule-90.png) ![The Ant](docs/img/ant-road.png) ![The Sandpile](docs/img/sand-full-after.png) ![Sparks](docs/img/spark-12.png) ![Wire](docs/img/wire-diodes.png) ![Forest fire](docs/img/forest-burning.png) ![Music box](docs/img/music-blinkers.png)

| Room | What it is |
| --- | --- |
| The Loom | Each row is woven from the row above by a rule of eight answers. Turn an answer over and the cloth changes. [Spec](docs/rooms/the-loom.md) |
| Read the cloth | A hidden rule wove the top piece. Set the eight answers until your piece matches. [Spec](docs/rooms/read-the-cloth.md) |
| The Ant | Langton's ant: it turns, flips a dot and steps, and after ten thousand steps builds a road. [Spec](docs/rooms/the-ant.md) |
| The Sandpile | A cell with four grains spills one to each neighbour. One grain may do nothing, or bring down the table. [Spec](docs/rooms/the-sandpile.md) |
| Sparks | Brian's Brain: a lit cell must rest before it can light again, so nothing sits still. [Spec](docs/rooms/sparks.md) |
| Wire | Wireworld: wires, sparks that run along them, and diodes. Three boards, one empty to draw on. [Spec](docs/rooms/wire.md) |
| Forest fire | Trees grow, and fire is the player's lightning. A strike burns a patch, until the forest is just full enough to burn whole. [Spec](docs/rooms/forest-fire.md) |
| Music box | Conway's Life as a score: a bar sweeps the board and plays the cells it meets. The one room with sound. [Spec](docs/rooms/music-box.md) |
| Growing maze | Life with one number changed: four cells grow into a maze, and then stop. [Spec](docs/rooms/growing-maze.md) |

## Build and play

Needs dasm, Python 3 with Pillow, and Stella to play.

```
make            build/hands-on-ca-lab.bin, 32K, cartridge type 3E
make run        play it in Stella
make test       every check
make profile    the longest time each routine takes
make play       the Python loom, in a window, with a puzzle and a run not yet on the cartridge
```

In Stella: the arrow keys are the stick, Space is fire, F2 is RESET and F1 is SELECT, which goes back to the menu. On a Mac laptop hold Fn with the F keys.

| Room | Stick | Fire | RESET |
| --- | --- | --- | --- |
| The Loom | Left and right choose a case. Up sows a dot, down a random row | Turns the case's answer over | Rule 30 from one dot |
| Read the cloth | Left and right choose a case. Up is a new puzzle, down a hard one | Turns the case's answer over; once read, the next puzzle | The same puzzle again |
| The Ant | Moves the cursor | Turns over the dot under it | Starts the ant again |
| The Sandpile | Moves the cursor | Drops a grain; held, keeps dropping | The next kind of pile: random, full, empty |
| Sparks | Moves the cursor | Plants a spark: two lit cells | A new random field |
| Wire | Moves the cursor | Changes the cell: empty, wire, spark, empty | The next board: clock, diodes, empty |
| Forest fire | Moves the cursor | Lightning on the tree under it | A new forest |
| Music box | Moves the cursor | Turns the cell on or off | The next board: glider, blinkers, five cells, empty |
| Growing maze | Moves the cursor | Plants a seed of four cells | The next board: seed, random, empty |

## Layout

| Path | What |
| --- | --- |
| `src/` | The cartridge: `main.asm`, and a room in each file of `rooms/` |
| `sims/` | Each room's rule in Python, which the cartridge is tested against, and the Python loom |
| `tests/` | A test for each room, run in the kit's model of the console |
| `tools/` | Tables and help pages from the models; screenshots |
| `kit/` | A copy of [atari-lab-kit](https://github.com/retroverse-studios/atari-lab-kit) |
| `index.html`, `play/`, `downloads/`, `assets/` | The landing page, the browser player and the ROM it loads (`make release`) |
| `art/` | The paintings, and how they were made |
| `print/` | The box, the labels and the manual as PDFs (`make print`) |
| `docs/` | A spec for each room, the decisions, and what was measured for Rule 30 |

## Who made this, and how

Hands-on CA Lab is made by Michael Borck with the help of generative AI models, which wrote the code and drafted the documents here. Michael chose the idea and directs the work. He is a long-time watcher of the Atari 2600 scene, not an expert in it. [`AI-USE.md`](AI-USE.md) has the full account.

More 2600 work is at <https://2600.retroverse.studio/> and <https://worlds.retroverse.studio/>. The way of working is described in the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
