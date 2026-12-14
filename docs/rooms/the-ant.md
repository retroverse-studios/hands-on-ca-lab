# The Ant

**The idea, in one sentence:** an ant that only ever turns and flips the dot it stands on makes a mess for ten thousand steps and then, with nothing changed, starts to build a straight road.

**The term:** Langton's ant, from Chris Langton, 1986. The road is called the highway. Nobody has proved the ant always builds one.

**The "wait, what?" moment:** about a quarter of a minute in, at step 9,895 on this field, a thin diagonal line starts to grow out of the tangle and does not stop.

## The screen

![The tangle](../img/ant-tangle.png) ![The road](../img/ant-road.png)

- **Rows 0 to 63: the field**, 96 dots by 64, its edges joined. The ant starts in the middle facing up. The ant is not drawn: the dot that changes is where it is.
- **Row 64:** `STEPS 012345`, brought up to date every 16 frames.
- **Row 72:** `STICK AND FIRE FLIP DOTS`.
- The cursor is the player's, not the ant's.

## The rule

On a dark dot the ant turns right. On a lit dot it turns left. Either way it turns the dot over and steps forward one.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Move the cursor |
| Fire | Turn over the dot under the cursor |
| RESET | A dark field, the ant back in the middle |
| SELECT | Back to the menu |

Turning dots over in the road's way is the experiment: the ant falls back into a tangle and, so far as anyone has seen, finds a road again.

## The pace

The ant starts slowly so that the rule can be watched, then runs as fast as the console can.

| Steps taken | Pace |
| --- | --- |
| Under 20 | One every 16 frames |
| 20 to 99 | One every other frame |
| 100 to 499 | Four a frame |
| 500 on | As many as there is time for: 25 a frame on average, about 1,500 a second |

Because the edges are joined, the road goes off one side, comes back on the other and in time runs into the tangle, and the mess begins again.

## The model

`sims/ant_model.py`. Its own check finds the step at which the road begins on this field: 9,895.

## What it must reproduce

`tests/test_ant.py`. After every frame the test reads how many steps the cartridge's ant has taken and gives the Python ant the same number. The ant's place and facing are compared every frame, and every dot of the field every frame at the slow paces and every tenth frame at full speed, past step 11,200. Then the cursor to all four edges, fire, RESET and SELECT.

## What it costs

A step is 3.5 timer ticks at most: one call of the kit's `FlipDot`, a turn, a move and the count.

## Not in the room

- A choice of pace, or a pause.
- Ants with other rules (turmites), or more than one ant.
- The puzzle in `../../../ideas/ca-langtons-ant.md`: place a few dots to steer the ant to a goal.
