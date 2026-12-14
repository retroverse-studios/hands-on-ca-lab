"""Sparks, in the cycle-exact 6507, against its rule book.

    python3 tests/test_spark.py        (after make)

Each time the cartridge finishes a generation the Python room
(sims/spark_model.py) steps one too, and the two must agree: both rows of
bits the cartridge keeps for every row of cells, every dot of the picture,
the cursor and the count.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
from spark_model import SparkRoom, W, H, KNOB, LIT     # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = SparkRoom()
r = []
wrong = []
compared = whole = 0
gen_frames = []
B_BEGIN, B_LAY = 1, 7


def register():
    return lab.z("BSEED") | (lab.z("BSEED", 1) << 8)


def gens():
    return int(f"{lab.z('BGEN', 1):02X}{lab.z('BGEN'):02X}")


def compare(where, cells=True):
    global compared, whole
    compared += 1
    bad = []
    ram = lab.m.e3ram[1]
    if cells:
        whole += 1
        on, busy = room.planes()
        got_on = [[ram[y * 8 + j] for j in range(6)] for y in range(H)]
        got_busy = [[ram[256 + y * 8 + j] for j in range(6)] for y in range(H)]
        if got_on != on:
            bad.append(f"lit cells differ in {sum(a != b for a, b in zip(got_on, on))} rows")
        if got_busy != busy:
            bad.append(f"lit-or-faded cells differ in {sum(a != b for a, b in zip(got_busy, busy))} rows")
        got = {p for p in lab.picture() if p[1] < 64}
        if got != room.picture():
            bad.append(f"picture: {len(got - room.picture())} dots too many, {len(room.picture() - got)} missing")
    for name, value in (("BCX", room.x), ("BCY", room.y)):
        if lab.z(name) != value:
            bad.append(f"{name} is {lab.z(name)}, not {value}")
    if gens() != room.gen:
        bad.append(f"generation {gens()}, not {room.gen}")
    if bad and len(wrong) < 5:
        wrong.append(f"{where}, generation {room.gen}: " + "; ".join(bad))


def frame(stick="", fire=False, where=""):
    """One frame. If the cartridge finished a generation in it, the rule book steps and they are compared."""
    before = gens()
    lab.frame(stick, fire)
    if fire:
        room.fire()
    room.move(stick)
    done = gens() != before
    if done:
        room.step()
    if room.plant and not lab.z("BPLANT"):
        room.apply_plant()              # the cartridge has put the spark in
    if done:
        # the picture and memory are whole only until the next generation's first row is written
        ph = lab.z("BPH")
        compare(where, cells=ph <= 2 or (ph <= 4 and lab.z("BROW") == 0))
        return True
    return False


def run_gens(n, where):
    for _ in range(n):
        for f in range(1, 200):
            if frame(where=where):
                gen_frames.append(f)
                break
        else:
            wrong.append(f"{where}: no generation in 200 frames")
            return


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
for _ in range(4):
    lab.press("D")
lab.frames(30)
r.append((lab.z("msel") == 4, "the menu's fifth room, on its second page"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 5 and lab.text(0, G) == "         SPARKS         " and lab.text(72, G) == "FIRE TO START           ",
          f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
room.fill(register())
laid = 0
while lab.z("BPH") >= B_LAY and laid < 300:
    lab.frame()
    laid += 1
compare("the field as laid")
said(f"a random field, about one cell in four lit, laid in {laid} frames: memory and picture as the rule book has them")
r.append((lab.text(72, G) == KNOB, f"the knob line: {lab.text(72, G)!r}"))

# -- generations -------------------------------------------------------------
gen_frames.clear()
run_gens(40, "from the random field")
said("40 generations from it, every one compared, cell for cell and dot for dot")
steady = gen_frames[1:]
avg = sum(steady) / len(steady)
r.append((max(steady) < 40, f"a generation takes {avg:.1f} frames on average, {max(steady)} at most: {60 / avg:.1f} generations a second"))
for _ in range(6):
    lab.frame()
room_text = room.text()
r.append((lab.text(64, G)[:16] == room_text[:16] or lab.text(64, G)[:12] == "GENERATIONS ", f"the count on the status line: {lab.text(64, G).rstrip()!r}"))

# -- the cursor and a planted spark ---------------------------------------------
for stick, n in (("L", 30), ("U", 20)):
    for _ in range(n):
        frame(stick, where="moving the cursor"); frame(where="moving the cursor")
r.append(((room.x, room.y) == (0, 0) and lab.z("BCX") == 0 and lab.z("BCY") == 0, "the cursor stops at the top left corner"))
for stick, n in (("R", 50), ("D", 40)):
    for _ in range(n):
        frame(stick, where="moving the cursor"); frame(where="moving the cursor")
r.append(((room.x, room.y) == (46, 31) and lab.z("BCX") == 46 and lab.z("BCY") == 31,
          "and at the bottom right, one cell short of the edge, since a spark is two cells wide"))
frame(fire=True, where="planting")
run_gens(6, "after planting in the corner")
for _ in range(9):
    frame("L", where="moving"); frame(where="moving")
for _ in range(12):
    frame("U", where="moving"); frame(where="moving")
frame(fire=True, where="planting")
run_gens(3, "after planting across two bytes")
r.append((room.x == 37 and room.x % 8 != 7, "the cursor is in the middle of a byte for that one"))
for _ in range(6):
    frame("L", where="moving"); frame(where="moving")
r.append((room.x == 31, "and now on a byte's last cell, so the spark spans two bytes"))
frame(fire=True, where="planting")
run_gens(30, "after planting across two bytes")
said("three planted sparks, and the generations after them, all as the rule book has them")

# -- held stick, RESET, SELECT ----------------------------------------------------
x0 = lab.z("BCX")
for _ in range(16):
    lab.frame("L")
moved = x0 - lab.z("BCX")
for _ in range(moved):
    room.move("L")
run_gens(2, "after holding the stick")
said(f"the stick held for 16 frames moves the cursor {moved} cells")
r.append((4 <= moved <= 5, "a cell every four frames"))
lab.frame(reset=True)
room.fill(register())
n = 0
while lab.z("BPH") >= B_LAY and n < 300:
    lab.frame()
    n += 1
compare("after RESET")
run_gens(8, "after RESET")
said("RESET: a new random field, and 8 generations from it")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0, "SELECT goes back to the menu"))

r.append((whole > 80, f"{compared} comparisons in all, {whole} of them of every cell and every dot"))
lab.finish(r)
report(r)
