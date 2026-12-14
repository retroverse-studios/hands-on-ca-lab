# The paintings

Two paintings, both made with a generative image model on Michael's own machine, with the local tool `limn` and the model `juggernautXL_v9`. They are in the manner of a 1981 game box: grander than the cartridge, on purpose. The landing page says so, and shows the real screens beside them.

The model cannot spell, so the prompts ask for no lettering. All type is set by the page and by `tools/print_art.py`.

## What is used

| File | Used for | Seed |
| --- | --- | --- |
| `hero-11.png` | The landing page, as `assets/art/hero.jpg` | 11 |
| `box.png` | The box front, the label and the manual's cover | 47, then changed: see below |

## The commands

Each was run with three seeds, 11, 23 and 47; the box again with 81, 333 and 2600.

```
limn -m juggernautXL_v9 -s 1344x768 --seed 11 --negative "$NEG" -o hero-11.png \
  "1981 vintage video game box art, epic airbrushed science fiction painting: an endless dark plain tiled with a vast grid of glowing square cells stretching to the horizon, some cells lit orange and green and some dark, patterns of lit cells spreading across the grid like frost and like fire, in the distance a colossal glowing triangle made of nested smaller triangles rising into a vast black starry sky, $STYLE"

limn -m juggernautXL_v9 -s 832x1216 --seed 47 --negative "$NEG" -o box-47.png \
  "1981 vintage video game box art, epic airbrushed science fiction painting: a colossal glowing triangle made of nested smaller triangles towering into a black starry sky, below it a dark plain tiled with a vast grid of glowing square cells, some lit orange and green and some dark, lit cells spreading outward in branching maze patterns, $STYLE"
```

`STYLE`: immense scale, heroic low angle, deep shadows, rich saturated gouache and airbrush, 1980s pulp science fiction paperback cover illustration

`NEG`: text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, robot, android, person, man, woman, face, window, plants, television, keyboard

The second run of the box added "an empty dark plain" and "nobody there" to the prompt, and "figure, silhouette, human, traveller" to `NEG`.

## What was changed afterwards

`box-47.png` had a small cloaked figure standing in the light at the foot of the triangle, though the prompt forbade people. A few lines of Python (Pillow) painted a soft glow over it. The result is `box.png`. Nothing else was retouched.

## What was not used, and why

| File | Why not |
| --- | --- |
| `hero-23.png`, `hero-47.png` | A plain pyramid with no cells in it; 47's ground is pyramids, not squares |
| `box-11.png` | A floating block: no triangle of triangles |
| `box-23.png`, `box-2600.png` | A figure too large to paint out |
| `box-81.png`, `box-333.png` | Outlines and diamonds: nothing that looks like Rule 90 |

The triangle of triangles is the reason for the choice: it is what Rule 90 weaves in the Loom.

## Licence

CC BY-NC-SA 4.0, with the documents: `../LICENSE-DOCS`.
