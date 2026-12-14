# Decisions

What is settled, who settled it and when. Newest last.

1. **A lab, not a cartridge for each idea.** Michael, 2026-12-14, after trying the Python loom. The folder `rule-30` became `hands-on-ca-lab`.
2. **Rooms are built one at a time.** Michael, 2026-12-14.
3. **Firebreak is the best candidate for a game of its own.** Michael, 2026-12-14. Not started.
4. **The Loom sweeps; it does not scroll.** Mine, 2026-12-14, from the kit: a room cannot move the picture's memory in bulk. Open to change if the kit grows a way to scroll.
5. **Fire flips an answer in the Loom; it does not pause.** Mine, 2026-12-14. It breaks the labs' habit. Michael has not seen it yet.
6. **The Ant sets its own pace**, slow and then fast, with no control for it. Mine, 2026-12-14. Michael has not seen it yet.
7. **The menu, not a map, until there are more rooms.** Mine, 2026-12-14. The map's islands are Michael's to decide.
8. **Scanlines, not flicker**, until the map gives the player the choice. Mine, 2026-12-14.
9. **One routine of the cartridge's own in the fixed slice**: `CaPutRow` and `CaBlankRow`, which write a whole row of the picture. The kit has the same thing only for its map. If a third cartridge wants it, it belongs in the kit.
10. **The kit was copied in with changes not yet committed in the kit's own folder** (`kit/VERSION` says 1c54ca1+changes). Copy it in again once the kit is committed.
11. **Michael played The Loom and The Ant in Stella**, 2026-12-14. "Not bad"; the Ant works well. He noticed the Python loom grows from the bottom and the cartridge's from the top, and said it is not a big issue. Left as it is.
12. **Read the cloth lives in The Loom's slice** and uses its weaving. Mine, 2026-12-14. The slice has 71 bytes left.
13. **The Sandpile keeps its grains in a RAM bank of its own**, bank 1, a byte a cell, through routines of the lab's in the fixed slice (`SpRd`, `SpWr`, `SpFind`, `SpFillRow`), and draws through `CaMask`. Mine, 2026-12-14. The kit has no room data in cartridge RAM yet; if it grows some, these move there.
14. **The Sandpile opens on a random pile of 1 to 3 grains a cell**, and RESET goes round random, full and empty. Mine, 2026-12-14, from the rule book's count: that pile slides within the first few grains.
15. **Sparks is 48 cells by 32, a cell two dots by two**, lit as four dots and faded as the top two. Mine, 2026-12-14. One colour has no grey, so the two states need two shapes, and that needs more than one dot a cell.
16. **Sparks keeps its cells as rows of bits** in RAM bank 1, the Sandpile's, and works a rule out eight cells at a time. Mine, 2026-12-14. Only one room runs at a time, so they can share the bank. It reaches 2.8 generations a second.
17. **A planted spark goes in between generations.** Mine, 2026-12-14. Putting it in halfway through one would give a field that no rule made.
18. **Wire's edges are walls**, where Sparks' are joined. Mine, 2026-12-14. A circuit should not leak round the screen.
19. **Wire has three boards, and RESET goes round them**: a clock, two diodes, empty. Mine, 2026-12-14. Both built-in boards are checked in the rule book: which diode passes sparks was measured, not remembered.
20. **Fire in Wire turns a cell from empty to wire to spark to empty.** Mine, 2026-12-14. There is no way to place a tail, so a spark placed by hand runs both ways. The room does not stop while the player builds.
21. **Wire shows its board's name, not a count of generations.** Mine, 2026-12-14. Drawing a count each generation would cost about a third of the room's speed.
22. **In Forest fire the player is the lightning**, and there is no random lightning. Mine, 2026-12-14. It makes the room an experiment the player runs: strike early, strike late.
23. **Growth is four cells picked at random each generation**, not a chance for every empty cell. Mine, 2026-12-14. A random number for each of 1,536 cells is too dear; four picks give the same slow filling.
24. **Fire spreads to the four cells beside a tree, not the eight round it.** Mine, 2026-12-14. It is the usual form of the rule, and its threshold, 59 cells in 100, is one the forest reaches a few seconds after it opens half full.
25. **Sound: yes.** Michael, 2026-12-14, starting with the Music box. The kit leaves the sound registers to the room and silences them when a room starts, so nothing in the kit changed.
26. **The Music box is Life on 16 cells by 8, edges joined, a note a row.** Mine, 2026-12-14. Eight rows because the console has about that many notes in tune with each other; joined edges so that a glider plays for ever.
27. **Two voices: the lowest and the highest cell in the column.** Mine, 2026-12-14, the idea brief's own answer.
28. **The music is set once a frame, before any drawing.** Mine, 2026-12-14. The bar on screen may trail the sound by a frame or two; the sound is never late.
29. **The Growing maze lives in Sparks' slice** and shares its variables, counting and drawing. Mine, 2026-12-14.
30. **Fire in the Growing maze plants a seed of four cells, not one cell.** Mine, 2026-12-14, after the test showed a single cell dies before a second can be placed.
31. **The seed is three cells in a row and one under the first.** Mine, 2026-12-14, found by trying small patterns in the rule book: it fills the board with 828 cells and stops at generation 93.
