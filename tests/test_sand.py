"""The Sandpile, in the cycle-exact 6507, against its rule book.

    python3 tests/test_sand.py        (after make)

A sandpile ends the same whatever order its cells topple in, and takes the
same number of topples. So the test compares whenever the cartridge's pile
has come to rest: every cell's grains in the cartridge's memory, every dot
of the picture, the count of topples and the most so far, with the Python
room (sims/sand_model.py) given the same grains.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
from sand_model import SandRoom, N, RANDOM, FULL, EMPTY, KNOB     # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = SandRoom()
r = []
wrong = []
compared = 0
topples = frames_sliding = 0


def register():
    return lab.z("SSEED") | (lab.z("SSEED", 1) << 8)


def bcd(name):
    return int(f"{lab.z(name, 1):02X}{lab.z(name):02X}")


def settle(where, limit=6000):
    """Run until the pile is still and the text written, then compare."""
    global compared, frames_sliding
    for n in range(limit):
        if lab.z("SFR") == 0 and lab.z("SBUSY") == 0 and lab.z("SDIRTY") == 0:
            break
        lab.frame()
    else:
        wrong.append(f"{where}: not still after {limit} frames")
        return 0
    frames_sliding += n
    compared += 1
    bad = []
    ram = lab.m.e3ram[1]
    cells = [[ram[y * N + x] for x in range(N)] for y in range(N)]
    if cells != room.cells:
        n_bad = sum(cells[y][x] != room.cells[y][x] for y in range(N) for x in range(N))
        bad.append(f"{n_bad} cells differ")
    got = {p for p in lab.picture() if p[1] < 64}
    if got != room.picture():
        bad.append(f"picture: {len(got - room.picture())} dots too many, {len(room.picture() - got)} missing")
    for name, value in (("SX", room.x), ("SY", room.y), ("SKIND", room.kind), ("SUN", 0), ("SPH", 0)):
        if lab.z(name) != value:
            bad.append(f"{name} is {lab.z(name)}, not {value}")
    if bcd("SSL") != min(room.slide, 9999) or bcd("SMO") != min(room.most, 9999):
        bad.append(f"slide {bcd('SSL')} and most {bcd('SMO')}, not {room.slide} and {room.most}")
    if lab.text(64, G) != room.text():
        bad.append(f"text {lab.text(64, G)!r}, not {room.text()!r}")
    if lab.z("cur") != 79 - 2 * room.y:
        bad.append(f"the cursor's row: cur is {lab.z('cur')}")
    if any(lab.z("SFULL", i) for i in range(N)):
        bad.append("a row still counted as having a full cell")
    if bad and len(wrong) < 5:
        wrong.append(f"{where}: " + "; ".join(bad))
    return n


def drop(where):
    global topples
    lab.frame(fire=True)
    topples += room.drop()
    lab.frame()
    return settle(where)


def go(stick, times=1):
    for _ in range(times):
        lab.frame(stick)
        room.move(stick)
        lab.frame()


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
for _ in range(3):
    lab.press("D")
lab.frames(20)
r.append((lab.text(48, G).startswith("> THE SANDPILE"), f"the menu's fourth room: {lab.text(48, G).rstrip()!r}"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 4 and lab.text(0, G) == "      THE SANDPILE      " and lab.text(72, G) == "FIRE TO START           ",
          f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
room.fill(RANDOM, register())
lab.frame()
n = settle("the first pile")
said(f"a random pile of 1 to 3 grains a cell, laid in {n} frames: every cell and every dot as the rule book has them")
r.append((lab.text(72, G) == KNOB, f"the knob line: {lab.text(72, G)!r}"))

# -- grains in the middle ------------------------------------------------------
slides = []
for i in range(12):
    drop(f"grain {i + 1} in the middle")
    slides.append(room.slide)
said(f"twelve grains in the middle; the slides were {slides}")
r.append((max(slides) > 0, f"the biggest of them, {max(slides)} topples, is on the status line as MOST: {lab.text(64, G).rstrip()!r}"))

# -- the cursor -------------------------------------------------------------------
go("L", 20); go("U", 20)
r.append(((room.x, room.y) == (0, 0) and lab.z("SX") == 0 and lab.z("SY") == 0, "the cursor stops at the top left corner"))
for i in range(6):
    drop("a grain in the corner")
said("six grains in the corner, where two of every four are lost over the edge")
go("R", 40); go("D", 40)
r.append(((room.x, room.y) == (31, 31) and lab.z("SX") == 31 and lab.z("SY") == 31, "and at the bottom right"))
drop("a grain in the far corner")
rng = random.Random(7)
for i in range(40):
    tx, ty = rng.randrange(N), rng.randrange(N)
    go("R" if tx > room.x else "L", abs(tx - room.x))
    go("D" if ty > room.y else "U", abs(ty - room.y))
    drop(f"grain at {tx},{ty}")
said("40 grains dropped all over the pile, each compared once it came to rest")

# -- holding fire ---------------------------------------------------------------------
held = 0
for _ in range(240):
    busy, was = lab.z("SBUSY"), lab.m.e3ram[1][room.y * N + room.x]
    lab.frame(fire=True)
    # a grain went down if the pile is now sliding, or the cell under the cursor has changed
    if not busy and (lab.z("SBUSY") or lab.m.e3ram[1][room.y * N + room.x] != was):
        held += 1
        topples += room.drop()
lab.frame()
settle("after holding fire")
said(f"fire held for four seconds drops grain after grain: {held} of them")
r.append((held >= 5, "more than a handful"))

# -- the other piles -----------------------------------------------------------------
lab.frame(reset=True)
room.fill(FULL, register())
lab.frame()
settle("a full pile")
said("RESET: a full pile, three grains in every cell")
r.append((all(c == 3 for row in room.cells for c in row) and len(room.picture()) == 3 * N * N, "3,072 grains, 3,072 dots"))
big = drop("one grain on a full pile")
said(f"one grain on it: {room.slide} topples, which took the cartridge {big} frames, {big / 60:.0f} seconds")
r.append((room.slide > 5000 and bcd("SSL") == room.slide, f"and the count reads {bcd('SSL')}"))
lab.frame(reset=True)
room.fill(EMPTY, register())
lab.frame()
settle("an empty table")
r.append((not room.picture() and not {p for p in lab.picture() if p[1] < 64}, "RESET again: an empty table"))
for i in range(5):
    drop("a grain on the empty table")
said("five grains on it: the fourth topples, one grain each way")
lab.frame(reset=True)
room.fill(RANDOM, register())
lab.frame()
settle("a random pile again")
said("RESET a third time: a random pile again")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0, "SELECT goes back to the menu"))

r.append((compared > 60, f"{compared} piles at rest compared; {topples} topples in all, about {topples * 60 // max(frames_sliding, 1)} a second"))
lab.finish(r)
report(r)
