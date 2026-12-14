"""Forest fire, in the cycle-exact 6507, against its rule book.

    python3 tests/test_forest.py        (after make)

The cartridge works a generation out a row at a time, in place. So at the
end of every frame each row is checked on its own: the rows the cartridge
has done must be the Python room's next generation, and the rows it has
not must be this one, in memory and on screen. The Python room is given
lightning and growth when the cartridge's own variables say it has done
them, so the two use the same random numbers in the same order.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import forest_model as fm           # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = fm.ForestRoom()
r = []
wrong = []
frames_checked = rows_checked = counts_checked = 0
gen_frames = []
COUNT, TOP, BOT, LAY = 6, 8, 9, 10
nxt = None


def gens():
    return lab.z("FGEN") | (lab.z("FGEN", 1) << 8)


def bcd(name):
    return int(f"{lab.z(name, 1):02X}{lab.z(name):02X}")


def register():
    return lab.z("FSEED") | (lab.z("FSEED", 1) << 8)


def check(where):
    """Every row, as far as the cartridge has got."""
    global nxt, frames_checked, rows_checked, counts_checked
    ph, row = lab.z("FPH"), lab.z("FROW")
    if ph >= LAY:
        return
    frames_checked += 1
    bad = []
    if ph < COUNT:
        done, half = 0, None                    # between generations
        counts_checked += 1
        if (bcd("FTREES"), bcd("FBURNT")) != (room.trees, room.burnt):
            bad.append(f"{bcd('FTREES')} trees and {bcd('FBURNT')} burnt, not {room.trees} and {room.burnt}")
        if register() != room.lfsr:
            bad.append("the shift register differs")
    else:
        done = row + (1 if ph in (TOP, BOT) else 0)
        half = row if ph == BOT else None       # this row's dots are half drawn
        if nxt is None:
            nxt = room.burnt_next()
    ram = lab.m.e3ram[1]
    by_row = [set() for _ in range(fm.H)]
    for x, y in lab.picture(rows=64):
        by_row[y // 2].add((x, y))
    for y in range(fm.H):
        cells = nxt[y] if y < done else room.cells[y]
        got = tuple([ram[p * 256 + y * 8 + j] for j in range(6)] for p in range(2))
        if got != fm.row_bits(cells):
            bad.append(f"row {y} in memory")
        if y == half:
            continue
        drawn = nxt[y] if (ph >= COUNT and y < row) else room.cells[y]
        if by_row[y] != fm.row_dots(drawn, y):
            bad.append(f"row {y} on screen")
        rows_checked += 1
    for name, value in (("FCX", room.x), ("FCY", room.y)):
        if lab.z(name) != value:
            bad.append(f"{name} is {lab.z(name)}, not {value}")
    if gens() != room.gen:
        bad.append(f"generation {gens()}, not {room.gen}")
    if bad and len(wrong) < 4:
        wrong.append(f"{where}, generation {room.gen}, step {ph}, row {row}: " + "; ".join(bad[:4]))


def frame(stick="", fire=False, where="", moved=True):
    """One frame. Returns True if the cartridge finished a generation in it."""
    global nxt
    before = gens()
    lab.frame(stick, fire)
    if fire:
        room.fire()
    if moved:
        room.move(stick)
    else:                                       # a held stick: go where the cartridge went
        while room.x > lab.z("FCX"):
            room.move("L")
    done = gens() != before
    if done:
        while room.grown < fm.GROWS:
            room.grow_one()
        room.burn()
        nxt = None
    sync()
    check(where)
    return done


def sync():
    """Lightning and growth, as far as the cartridge has done them."""
    global nxt
    ph = lab.z("FPH")
    if room.pending and not lab.z("FPEND"):
        room.strike()                           # the cartridge has struck
        nxt = None
    want = fm.GROWS if ph > 2 else lab.z("FK") if ph == 2 else 0
    while room.grown < want:
        room.grow_one()
        nxt = None


def run_gens(n, where):
    for _ in range(n):
        for f in range(1, 200):
            if frame(where=where):
                gen_frames.append(f)
                break
        else:
            wrong.append(f"{where}: no generation in 200 frames")
            return


def go(stick, n, where="moving the cursor"):
    for _ in range(n):
        frame(stick, where=where)
        frame(where=where)


def go_to(x, y):
    go("R" if x > room.x else "L", abs(x - room.x))
    go("D" if y > room.y else "U", abs(y - room.y))


def nearest(state):
    return min(((x - room.x) ** 2 + (y - room.y) ** 2, x, y) for y in range(fm.H) for x in range(fm.W) if room.cells[y][x] == state)[1:]


def strike(where):
    """Fire, and run until the fire is out. Returns the generations it took."""
    frame(fire=True, where=where)
    while room.pending:
        frame(where=where)
    n = 0
    while room.burning() and n < 400:
        run_gens(1, where)
        n += 1
    run_gens(1, where)
    return n


def lay(where):
    global nxt
    room.fill(register())
    nxt = None
    n = 0
    while lab.z("FPH") >= LAY and n < 300:
        lab.frame()
        n += 1
    sync()
    check(where)
    return n


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


def status():
    for _ in range(3):
        while lab.z("FPH") != 5:                # just after the counts are drawn
            frame(where="waiting for the status line")
        frame(where="waiting for the status line")
    return lab.text(64, G)


# -- into the room ----------------------------------------------------------
lab.frames(40)
for _ in range(6):
    lab.press("D")
lab.frames(30)
r.append((lab.z("msel") == 6, "the menu's seventh room"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 7 and lab.text(0, G) == "      FOREST FIRE       " and lab.text(72, G) == "FIRE TO START           ",
          f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
n = lay("the forest as laid")
said(f"a random forest of {room.trees} trees laid in {n} frames: memory, picture and count as the rule book has them")
r.append((lab.text(72, G) == fm.KNOB, f"the knob line: {lab.text(72, G)!r}"))

# -- growth --------------------------------------------------------------------
gen_frames.clear()
t0 = room.trees
run_gens(30, "growing")
said(f"30 generations of growth, every row checked every frame: {t0} trees became {room.trees}")
quiet = sum(gen_frames) / len(gen_frames)
r.append((max(gen_frames) < 12, f"with no fire a generation takes {quiet:.1f} frames, {max(gen_frames)} at most: {60 / quiet:.1f} generations a second"))
text = status()
r.append((text == room.text(), f"the status line: {text!r}"))

# -- lightning -------------------------------------------------------------------
x, y = nearest(fm.EMPTY)
go_to(x, y)
b0, t0 = room.burnt, room.trees
frame(fire=True, where="lightning on an empty cell")
run_gens(2, "lightning on an empty cell")
r.append((room.burnt == b0 and not room.burning(), "lightning on an empty cell does nothing"))
x, y = nearest(fm.TREE)
go_to(x, y)
gen_frames.clear()
t0 = room.trees
took = strike("an early strike")
early = room.burnt
said(f"lightning on a tree with {t0} trees standing: {early} burnt, in {took} generations")
text = status()
r.append((text == room.text(), f"the status line after it: {text!r}"))
burn_avg = sum(gen_frames) / len(gen_frames)

# -- the corners ---------------------------------------------------------------------
go("L", 50); go("U", 34)
r.append(((room.x, room.y) == (0, 0) and lab.z("FCX") == 0 and lab.z("FCY") == 0, "the cursor stops at the top left corner"))
strike("a strike in the top left corner")
go("R", 50); go("D", 34)
r.append(((room.x, room.y) == (47, 31) and lab.z("FCX") == 47 and lab.z("FCY") == 31, "and at the bottom right"))
strike("a strike in the bottom right corner")
x0 = room.x
for _ in range(16):
    frame("L", moved=False, where="holding the stick")
moved = x0 - room.x
frame(where="letting go")
said(f"strikes in both corners, and the stick held for 16 frames, which moves the cursor {moved} cells")
r.append((4 <= moved <= 5, "a cell every four frames"))

# -- a full forest --------------------------------------------------------------------
while room.trees < 960:
    run_gens(1, "growing a full forest")
said(f"growth to {room.trees} trees, in {room.gen} generations in all")
go_to(*nearest(fm.TREE))
gen_frames.clear()
t0 = room.trees
took = strike("a late strike")
late = room.burnt
said(f"lightning with {t0} trees standing: {late} burnt, in {took} generations")
r.append((late > 5 * early and late > 600, f"{late} against {early}: the full forest burns nearly whole"))
fire_avg = sum(gen_frames) / len(gen_frames)
r.append((max(gen_frames) < 60, f"while it burns a generation takes {fire_avg:.1f} frames, {max(gen_frames)} at most"))
text = status()
r.append((text == room.text(), f"the status line after it: {text!r}"))

# -- RESET, SELECT ----------------------------------------------------------------------
lab.frame(reset=True)
lay("after RESET")
run_gens(6, "after RESET")
said(f"RESET: a new forest of {room.trees} trees, and 6 generations")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0, "SELECT goes back to the menu"))
r.append((frames_checked > 1000, f"{frames_checked} frames checked: {rows_checked} rows, and the counts and the random numbers {counts_checked} times"))
lab.finish(r)
report(r)
