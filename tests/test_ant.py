"""The Ant, in the cycle-exact 6507, against its rule book.

    python3 tests/test_ant.py        (after make)

After every frame the test reads how many steps the cartridge's ant has
taken and gives the Python ant (sims/ant_model.py) the same number. Then
the two must agree: every dot of the field, where the ant is, which way it
faces. It runs past step 11,000, by which time the ant is building its road.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
from ant_model import AntRoom, KNOB, road_start     # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
ant = AntRoom()
r = []
wrong = []
compared = 0
per_frame = []                          # steps taken in each frame


def steps():
    return int("".join(f"{lab.z('ASTEPS', i):02X}" for i in (2, 1, 0)))


def compare(where, picture=True):
    global compared
    compared += 1
    bad = []
    for name, value in (("AX", ant.x), ("AY", ant.y), ("ADIR", ant.dir), ("ACX", ant.cx), ("ACY", ant.cy)):
        if lab.z(name) != value:
            bad.append(f"{name} is {lab.z(name)}, not {value}")
    if picture:
        got = {p for p in lab.picture() if p[1] < 64}
        if got != ant.picture():
            bad.append(f"field: {len(got - ant.picture())} dots too many, {len(ant.picture() - got)} missing")
    if lab.z("cur") != 79 - ant.cy:
        bad.append(f"the cursor's row: cur is {lab.z('cur')}")
    if bad and len(wrong) < 5:
        wrong.append(f"{where}, step {ant.steps}: " + "; ".join(bad))


def frame(stick="", fire=False, where="", picture=True):
    before = steps()
    lab.frame(stick, fire)
    if fire:
        ant.flip()                      # the cartridge takes the controls before the ant steps
    ant.move(stick)
    n = steps() - before
    per_frame.append(n)
    ant.step(n)
    compare(where, picture)


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
lab.press("D")
lab.press("D")
lab.frames(20)
r.append((lab.text(40, G).startswith("> THE ANT"), f"the menu's third room: {lab.text(40, G).rstrip()!r}"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 2 and lab.text(0, G) == "        THE ANT         " and lab.text(72, G) == "STEPS. FIRE TO START    ",
          f"fire opens the Ant's help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
for _ in range(60):
    lab.frame()
    if lab.z("AFR") == 0:
        break
r.append((lab.z("AFR") == 0 and steps() == 0 and not {p for p in lab.picture() if p[1] < 64},
          "the fresh start: a dark field, no steps taken"))
r.append((lab.text(72, G) == KNOB, f"the knob line: {lab.text(72, G)!r}"))

# -- slowly at first ----------------------------------------------------------
per_frame.clear()
while ant.steps < 20:
    frame(where="the slow start")
slow = len(per_frame)
said(f"the first 20 steps, a dot at a time, every frame compared ({slow} frames: about {slow / 60:.0f} seconds)")
r.append((max(per_frame) == 1 and 16 * 19 <= slow <= 16 * 21, "one step every 16 frames to begin with"))
while ant.steps < 500:
    frame(where="speeding up")
said("on to step 500, quicker: one every other frame, then four a frame")
r.append((lab.text(64, G).startswith("STEPS 000"), f"the count on the status line: {lab.text(64, G).rstrip()!r}"))

# -- full speed, to the road --------------------------------------------------
per_frame.clear()
n = 0
while ant.steps < 11200:
    n += 1
    frame(where="full speed", picture=(n % 10 == 0))
said(f"to step {ant.steps} at full speed, the ant compared every frame and the field every tenth")
rate = sum(per_frame) / len(per_frame)
r.append((min(per_frame) >= 10, f"full speed: {rate:.0f} steps a frame on average, {min(per_frame)} at fewest: about {rate * 60:.0f} a second"))
road = road_start()
r.append((road is not None and road < 11200, f"the rule book says the road begins at step {road}, so the cartridge's ant is on it"))
for _ in range(20):
    lab.frame()
ant.step(steps() - ant.steps)
shown = lab.text(64, G)
r.append((shown.startswith("STEPS 0") and abs(int(shown[6:12]) - steps()) < 16 * 40,
          f"the count keeps up: {shown.rstrip()!r} with the ant at {steps()}"))

# -- the cursor and fire -------------------------------------------------------
for stick in ("R" * 1,) * 12 + ("D",) * 9 + ("L",) * 3 + ("U",) * 2:
    frame(stick, where="moving the cursor")
r.append(((ant.cx, ant.cy) == (57, 27) and lab.z("ACX") == 57 and lab.z("ACY") == 27, "the stick moves the cursor: 12 right, 9 down, 3 left, 2 up"))
was = (ant.cx, ant.cy) in ant.lit
frame(fire=True, where="fire")
frame(where="fire")
r.append((((ant.cx, ant.cy) in ant.lit) != was or (ant.x, ant.y) == (ant.cx, ant.cy), "fire turns over the dot under the cursor"))
for _ in range(40):
    frame(where="after a flip")
for _ in range(100):
    frame("L", where="to the left edge")
for _ in range(70):
    frame("U", where="to the top")
r.append(((ant.cx, ant.cy) == (0, 0) and lab.z("ACX") == 0 and lab.z("ACY") == 0, "the cursor stops at the left edge and the top"))
for _ in range(100):
    frame("RD", where="to the far corner")
r.append(((ant.cx, ant.cy) == (94, 63) and lab.z("ACX") == 94 and lab.z("ACY") == 63, "and at the right edge and the bottom"))
said("the ant and the field stay as the rule book has them through all of that")

# -- RESET and SELECT -----------------------------------------------------------
lab.frame(reset=True)
ant.reset()
for _ in range(60):
    lab.frame()
    if lab.z("AFR") == 0:
        break
ant.step(steps())
compare("after RESET")
for _ in range(40):
    frame(where="after RESET")
said("RESET: a dark field and the ant back in the middle, slow again")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0, "SELECT goes back to the menu"))

r.append((compared > 1000, f"{compared} frames compared in all"))
lab.finish(r)
report(r)
