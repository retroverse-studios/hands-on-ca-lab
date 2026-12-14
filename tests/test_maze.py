"""Growing maze, in the cycle-exact 6507, against its rule book.

    python3 tests/test_maze.py        (after make)

The cartridge works a generation out a row at a time, in place. So at the
end of every frame each row is checked on its own: the rows the cartridge
has done must be the Python room's next generation, and the rows it has
not must be this one, in memory and on screen.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import maze_model as zm             # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = zm.MazeRoom()
room.kind = -1                          # the cartridge's first board comes with the first fire
r = []
wrong = []
frames_checked = rows_checked = 0
gen_frames = []
COUNT, TOP, BOT, LAY = 3, 5, 6, 7
nxt = None


def gens():
    return int(f"{lab.z('BGEN', 1):02X}{lab.z('BGEN'):02X}")


def register():
    return lab.z("BSEED") | (lab.z("BSEED", 1) << 8)


def check(where):
    global nxt, frames_checked, rows_checked
    ph, row = lab.z("BPH"), lab.z("BROW")
    if ph >= LAY:
        return
    frames_checked += 1
    if ph < COUNT:
        done, busy = 0, None                    # between generations
    else:
        done = row + (1 if ph in (TOP, BOT) else 0)
        busy = row if ph in (TOP, BOT) else None        # this row is in memory but not all drawn
        if nxt is None:
            nxt = zm.step_cells(room.cells)
    ram = lab.m.e3ram[1]
    by_row = [set() for _ in range(zm.H)]
    for x, y in lab.picture(rows=64):
        by_row[y // 2].add((x, y))
    bad = []
    for y in range(zm.H):
        cells = nxt[y] if y < done else room.cells[y]
        if [ram[y * 8 + j] for j in range(6)] != zm.pack(cells):
            bad.append(f"row {y} in memory")
        if y == busy:
            continue
        if by_row[y] != zm.row_dots(cells, y):
            bad.append(f"row {y} on screen")
        rows_checked += 1
    for name, value in (("BCX", room.x), ("BCY", room.y), ("BKIND", room.kind)):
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
        while room.x > lab.z("BCX"):
            room.move("L")
    done = gens() != before
    if done:
        room.step()
        nxt = None
    while room.pending > lab.z("BPLANT"):
        room.apply_row()                        # the cartridge has put a row of the seed in
        nxt = None
    check(where)
    return done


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


def fire_and_wait(where):
    frame(fire=True, where=where)
    for _ in range(200):
        if not room.pending:
            return
        frame(where=where)
    wrong.append(f"{where}: fire was never taken")


def fresh(where):
    global nxt
    room.fresh(register())
    nxt = None
    n = 0
    while lab.z("BPH") >= LAY and n < 300:
        lab.frame()
        n += 1
    check(where)
    return n


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
for _ in range(8):
    lab.press("D")
lab.frames(30)
r.append((lab.z("msel") == 8, "the menu's ninth room"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 9 and lab.text(0, G) == "      GROWING MAZE      " and lab.text(72, G) == "FIRE TO START           ",
          f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
n = fresh("the seed as laid")
said(f"the first board, a seed of {room.alive()} cells, laid in {n} frames")
r.append((room.alive() == 4 and lab.text(72, G) == zm.KNOB, f"the knob line: {lab.text(72, G)!r}"))

# -- the seed grows and stops ----------------------------------------------------
run_gens(100, "the seed growing")
said(f"100 generations from the seed, every row checked every frame: {room.alive()} cells")
grow = sum(gen_frames) / len(gen_frames)
r.append((max(gen_frames) < 40, f"a generation takes {grow:.1f} frames on average, {max(gen_frames)} at most: {60 / grow:.1f} generations a second"))
still = [f for f in gen_frames[94:]]
before = [row[:] for row in room.cells]
gen_frames.clear()
run_gens(5, "the maze at rest")
r.append((room.cells == before and room.alive() == 828, f"by generation 93 it has stopped, with {room.alive()} cells; at rest a generation takes {sum(gen_frames) / len(gen_frames):.1f} frames"))
for _ in range(40):
    frame(where="the count")
r.append((lab.text(64, G)[:12] == "GENERATIONS ", f"the status line: {lab.text(64, G).rstrip()!r}"))

# -- fire, the corners -------------------------------------------------------------
a0 = room.alive()
c0 = [room.cells[room.y][room.x + i] for i in range(3)] + [room.cells[room.y + 1][room.x]]
fire_and_wait("fire on the maze")
c1 = [room.cells[room.y][room.x + i] for i in range(3)] + [room.cells[room.y + 1][room.x]]
r.append((c1 == [1 - c for c in c0], f"fire on the finished maze turns four cells over: {a0} cells became {room.alive()}"))
run_gens(6, "after fire")
go("L", 50); go("U", 34)
r.append(((room.x, room.y) == (0, 0) and lab.z("BCX") == 0 and lab.z("BCY") == 0, "the cursor stops at the top left corner"))
fire_and_wait("fire in the corner")
run_gens(3, "after fire in the corner")
go("R", 50); go("D", 34)
r.append(((room.x, room.y) == (45, 30) and lab.z("BCX") == 45 and lab.z("BCY") == 30, "and at the bottom right, with room for a seed"))
fire_and_wait("fire in the corner")
run_gens(3, "after fire in the corner")
x0 = room.x
for _ in range(16):
    frame("L", moved=False, where="holding the stick")
moved = x0 - room.x
frame(where="letting go")
said(f"fire in the middle and in both corners, and the generations after; the stick held for 16 frames moves the cursor {moved} cells")
r.append((4 <= moved <= 5, "a cell every four frames"))

# -- the other boards ------------------------------------------------------------------
lab.frame(reset=True)
fresh("the random board")
a0 = room.alive()
run_gens(20, "the random board")
said(f"RESET: a random board of {a0} cells, and 20 generations: {room.alive()} cells")
r.append((room.kind == zm.RANDOM and 300 < a0 < 470 and room.alive() > 700, "it becomes a maze within a few generations"))
lab.frame(reset=True)
fresh("the empty board")
r.append((room.kind == zm.BLANK and not lab.picture(rows=64), "RESET again: an empty board"))
# two seeds, planted by hand
go("L", 10); go("U", 6)
fire_and_wait("planting a seed")
go("R", 21); go("D", 9)
frame(fire=True, where="planting a seed")
frame(where="planting a seed")
frame(fire=True, where="fire again at once")       # ignored while the first is going in, or a second seed
while room.pending:
    frame(where="planting a seed")
run_gens(30, "two seeds planted by hand")
said(f"two seeds planted on it, one across two bytes, and 30 generations: {room.alive()} cells")
r.append((room.alive() > 200, "they grow as the built-in one does"))
lab.frame(reset=True)
fresh("the seed again")
run_gens(5, "the seed again")
said("RESET a third time: the seed again")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0, "SELECT goes back to the menu"))
r.append((frames_checked > 2500, f"{frames_checked} frames checked, {rows_checked} rows"))
lab.finish(r)
report(r)
