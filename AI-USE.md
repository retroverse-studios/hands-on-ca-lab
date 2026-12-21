# How AI was used to make Hands-on CA Lab

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them.

## What generative AI models did

- Proposed the ideas, in a list of cellular automaton games Michael asked for.
- Wrote the 6507 assembly in [`src/`](src/): the nine rooms, The Loom, Read the cloth, The Ant, The Sandpile, Sparks, Wire, Forest fire, the Music box and the Growing maze, and the lab's own routines for the kit's fixed part.
- Wrote the Python in [`sims/`](sims/): each room's rule book, the Python loom, and the experiments that count what the 256 rules do.
- Wrote the tests in [`tests/`](tests/) and the tools in [`tools/`](tools/) that make the cartridge's tables and its screenshots.
- Drafted the documents: the brief, the rooms' specs, the decisions, the README and the manual, [`MANUAL.md`](MANUAL.md).
- Chose the Music box's notes and wrote its sound, the only sound in the cartridge.
- Painted the two paintings, the one on the landing page and the one on the box, with a generative image model running on my own machine. [`art/README.md`](art/README.md) has the prompts, the seeds, and what was changed by program afterwards.
- Wrote the landing page, [`index.html`](index.html), after the pages of the sibling labs, and the script that sets the box, the labels and the printed manual, [`tools/print_art.py`](tools/print_art.py).

The screens in `docs/img/` are made by `tools/shots.py` from the cartridge's picture memory. Nothing here was drawn by hand.

The cartridge is built on the lab kit, copied into [`kit/`](kit/) from [atari-lab-kit](https://github.com/retroverse-studios/atari-lab-kit). The kit is also my project and was also made with generative AI models.

## What I did

I asked for the list of ideas, tried the first one in Python, and decided it should be a lab of rooms and not a set of separate cartridges. I direct the work. I am a long-time watcher of the scene, not a 2600 expert. I check the work by playing it. I do not review the code line by line; the automated checks below do that job.

## The song

*The Only Way to Know*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the manual, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## The trailer

The trailer at the top of the game's page was made with [Trailerwright](https://github.com/retroverse-studios/trailerwright). The gameplay in it is recorded from the cartridge, played by a program. Generative AI models wrote the narration and made the paintings, the music and the voice. Michael Borck chose the style, watched the first versions of the studio's trailers and asked for changes. [How the trailers are made](https://trailerwright.retroverse.studio/making-trailers.html).

## What AI did not make

The tools the cartridge is built and run with were written by people: the [dasm](https://dasm-assembler.github.io/) assembler and the [Stella](https://stella-emu.github.io/) emulator, and Python. The emulator on the landing page is Stellerator, from [6502.ts](https://github.com/6502ts/6502.ts) by Christian Speckner. The image model and the painters whose work it learned from are not mine either.

The rules are other people's. Cellular automata begin with John von Neumann and Stanislaw Ulam. The Loom's 256 rules, and their numbers, are Stephen Wolfram's, from 1983. Matthew Cook proved what Rule 110 can do. The Ant is Chris Langton's, from 1986. The Sandpile is Per Bak, Chao Tang and Kurt Wiesenfeld's, from 1987. Sparks is Brian Silverman's rule, Brian's Brain, and Wire is his Wireworld. The forest-fire rule is Barbara Drossel and Franz Schwabl's, from 1992. The Music box plays John Conway's Game of Life, from 1970, and its notes rest on Eckhard Stolberg's list of the sound chip's frequencies.

## How the work is checked

- I play every cartridge in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. This cartridge was first built on 2026-12-14. I also have an UnoCart and a Wi-Fi cartridge, and will test on those after that.
- Each room has its rule written in Python. The tests play the cartridge in the kit's model of the console's 6507, by joystick, and hold it to the Python: for The Loom every dot of every row woven, about 600 rows over 20 rules; for Read the cloth both pieces after every flip; for The Ant the ant's place every frame and the field's dots past step 11,200; for The Sandpile every cell and every dot each time the pile comes to rest, 70 times; for Sparks every cell and every dot after each generation, 106 times; for Wire every row of the board every frame, about 6,900 frames; for Forest fire the same, with the counts and the random numbers, about 2,000 frames; for the Music box the cells and every value sent to the sound chip, 6,000 frames; for the Growing maze every row every frame, about 4,000 frames. No program can hear, so how the Music box sounds is checked by playing it.
- The tests also check that every frame is 262 TV lines, that no read or write strays, and that the stack stays clear of the variables.
- The Python rule books have checks of their own, among them Rule 30's first rows as printed since 1983. `make test` runs everything.
- The model of the console the tests run in is part of the kit, so it too was made with generative AI models.
- The Music box's sound is checked as the values sent to the sound chip. A program cannot say whether it is pleasant.
- The years, names and stories in the manual were checked on the web on 2026-12-14 by a research agent, a generative AI model too, and corrected from its report. [`docs/sources.md`](docs/sources.md) lists each claim, where it was found, and the few that could not be confirmed. I have not read those sources myself.

Mistakes may remain. If you find one, please open an issue or send a pull request: <https://github.com/retroverse-studios/hands-on-ca-lab/issues>.

## The project history

The work up to 2026-12-14, nine rooms, the manual, the page and the paintings, was done before the project was put under git, so it arrives as one first commit. That commit carries a `Co-Authored-By` line, and so will later commits made with AI help. If a commit is not marked, do not read that as made without AI: treat the whole of the project as made with AI help.
