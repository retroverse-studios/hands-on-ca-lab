# Hands-on CA Lab, a brief

Cellular automata for the Atari 2600, a room each. A cellular automaton is a grid of cells and a small rule that every cell follows at once. Each room is one such rule to play with. A sibling of Hands-on AI Lab, Hands-on Security Lab and Hands-on Algorithms Lab, on the same lab kit.

**Status, 2026-12-14:** a 32K cartridge with nine rooms on a plain menu: The Loom, Read the cloth, The Ant, The Sandpile, Sparks, Wire, Forest fire, the Music box and the Growing maze. Every room on the list is built. All pass their checks in the kit's model of the console. Michael has played The Loom and The Ant in Stella; the other seven are newer than that. `make run` plays it.

It began on 2026-12-13 as Rule 30, a cartridge of its own, from a list of nine cellular automaton ideas (`../ideas/cellular-automata.md`). After trying the Python version Michael said the ideas felt like rooms of a lab, not separate games, and on 2026-12-14 chose the lab. What was measured for Rule 30 is kept in `docs/rule-30-findings.md`.

## What is settled

| Choice | Reason |
| --- | --- |
| A lab on the lab kit: 96 by 80 dots, one colour, no ARM chip | Michael's choice, 2026-12-14. The same rules as the other labs |
| Rooms are built one at a time | Michael's choice, 2026-12-14 |
| Firebreak is the idea most likely to be a cartridge of its own | Michael's view, 2026-12-14. The lab gets a forest fire room to watch; the game is separate, `../ideas/ca-firebreak.md` |
| A room that turns out to be a game may leave for its own cartridge | Life did this from Hands-on AI Lab to B3/S23, and ELIZA to Please Go On |

## The rooms

| | Room | The idea | State |
| --- | --- | --- | --- |
| 1 | The Loom | Three cells above decide the cell below: eight answers make a rule | Built. `docs/rooms/the-loom.md` |
| 2 | The Ant | One ant and one rule make a tangle, then a road | Built. `docs/rooms/the-ant.md` |
| 3 | Read the cloth | A rule can be read off what it wove | Built. `docs/rooms/read-the-cloth.md` |
| 4 | The Sandpile | A pile that keeps itself on the edge of an avalanche | Built. `docs/rooms/the-sandpile.md` |
| 5 | Sparks | Brian's Brain: a rule where nothing can sit still | Built. `docs/rooms/sparks.md` |
| 6 | Wire | Wireworld: a rule that makes wires and gates | Built. `docs/rooms/wire.md` |
| 7 | Forest fire | A forest burns in patches until it is just full enough to burn whole | Built. `docs/rooms/forest-fire.md` |
| 8 | Growing maze | The Maze rule grows corridors from a seed | Built. `docs/rooms/growing-maze.md` |
| 9 | Music box | Life played as notes | Built, with the lab's first sound. `docs/rooms/music-box.md` |

The order from 3 on is mine and nobody has agreed to it. It goes from cheap to dear: the first four touch few cells at a time, and rooms 5, 8 and 9 need a whole field worked out every generation, which is the hard problem B3/S23 solved in its own way.

Conway's Life itself is not on the list. B3/S23 is that cartridge, and Hands-on AI Lab has a Life room. Whether this lab should have one too is open.

## What is open

1. **The map.** The kit's rule is that a lab opens on a map of islands, each a theme with four to seven rooms. Two rooms do not make a map, so the cartridge opens on the kit's menu for now. The islands are Michael's to decide. One way to cut it: one-dimensional rules (the Loom, Read the cloth), walkers (the Ant), piles and fires (Sandpile, Forest fire), and Life's cousins (Sparks, Wire, Growing maze, Music box).
2. **The name.** The folder is `hands-on-ca-lab` and the menu says HANDS-ON CA LAB. "CA" means nothing to most people. HANDS-ON AUTOMATA LAB fits the menu's 24 characters; "cellular automata" in full does not fit beside "hands-on".
3. **Scanlines or flicker.** The picture is drawn with scanlines, which do not flicker. The other labs let the player choose, at a place on their map. That waits for the map.
4. **The Loom's cloth touches its panel.** Row 63 of the cloth sits directly on the panel's top row. A dark row between them would cost one row of cloth.
5. **Sound.** Michael said yes to sound on 2026-12-14. The Music box has it. The other rooms are still silent; a note a topple in the Sandpile is the obvious next.
6. **A Life room**, as above.
7. **The Sandpile is slow on its biggest slides.** A full pile's first grain takes 51 seconds. It could be made quicker.
8. **The Loom's slice is nearly full**, 71 bytes left, now that Read the cloth shares it.
9. **Sparks runs at 2.8 generations a second**, drawn as a sweep down the screen. A field half as tall would be about twice as fast.

## Next

Michael plays the six rooms he has not seen, and listens to the Music box: the checks show what goes to the sound chip, not how it sounds. No room is left on the list. Firebreak, the standalone game Michael picked, can start from the Forest fire room's code.
