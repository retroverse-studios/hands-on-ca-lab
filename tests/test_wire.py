"""Wire, in the cycle-exact 6507, against its rule book.

    python3 tests/test_wire.py        (after make)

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
import wire_model as wm             # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = wm.WireRoom()
r = []
wrong = []
frames_checked = rows_checked = 0
gen_frames = []
changes = {wm.EMPTY: 0, wm.WIRE: 0, wm.HEAD: 0, wm.TAIL: 0}
BEGIN, TOP, BOT, LAY = 1, 6, 7, 8
cache = {}


def rows_of(cells):
    """For each row: its three rows of bits, and its dots."""
    key = id(cells)
    if key not in cache:
        cache.clear()
        cache[key] = ([(wm.pack(row, (wm.HEAD,)), wm.pack(row, (wm.TAIL,)), wm.pack(row, (wm.WIRE, wm.HEAD, wm.TAIL)))
                       for row in cells], [wm.row_dots(row, y) for y, row in enumerate(cells)], cells)
    return cache[key]


nxt = None


def gens():
    return lab.z("WGEN") | (lab.z("WGEN", 1) << 8)


def check(where):
    """Every row, as far as the cartridge has got."""
    global nxt, frames_checked, rows_checked
    ph, row = lab.z("WPH"), lab.z("WROW")
    if ph >= LAY:
        return
    frames_checked += 1
    if ph == BEGIN:
        done, half = 0, None                    # between generations
    else:
        done = row + (1 if ph in (TOP, BOT) else 0)
        half = row if ph == BOT else None       # this row's dots are half drawn
        if nxt is None:
            nxt = wm.step_cells(room.cells)
    cur_bits, cur_dots, _ = rows_of(room.cells)
    if done:
        nxt_bits = [(wm.pack(rw, (wm.HEAD,)), wm.pack(rw, (wm.TAIL,)), wm.pack(rw, (wm.WIRE, wm.HEAD, wm.TAIL))) for rw in nxt[:done]]
    ram = lab.m.e3ram[1]
    pic = lab.picture(rows=64)
    by_row = [set() for _ in range(wm.H)]
    for x, y in pic:
        by_row[y // 2].add((x, y))
    bad = []
    for y in range(wm.H):
        got = tuple([ram[p * 256 + y * 8 + j] for j in range(6)] for p in range(3))
        want = nxt_bits[y] if y < done else cur_bits[y]
        if got != tuple(want):
            bad.append(f"row {y} in memory")
        if y == half:
            continue
        drawn = y < row and ph != BEGIN
        want_dots = wm.row_dots(nxt[y], y) if drawn else cur_dots[y]
        if by_row[y] != want_dots:
            bad.append(f"row {y} on screen")
        rows_checked += 1
    for name, value in (("WCX", room.x), ("WCY", room.y), ("WKIND", room.kind)):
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
        while room.x > lab.z("WCX"):
            room.move("L")
    done = gens() != before
    if done:
        room.step()
        nxt = None
    if room.pending and not lab.z("WPEND"):
        changes[room.cells[room.y][room.x]] += 1
        room.apply()                            # the cartridge has changed the cell
        nxt = None
        cache.clear()
    check(where)
    return done


def run_gens(n, where):
    for _ in range(n):
        for f in range(1, 120):
            if frame(where=where):
                gen_frames.append(f)
                break
        else:
            wrong.append(f"{where}: no generation in 120 frames")
            return


def go(stick, n, where="moving the cursor"):
    for _ in range(n):
        frame(stick, where=where)
        frame(where=where)


def go_to(x, y):
    go("R" if x > room.x else "L", abs(x - room.x))
    go("D" if y > room.y else "U", abs(y - room.y))


def fire_and_wait(where):
    frame(fire=True, where=where)
    for _ in range(120):
        if not room.pending:
            return
        frame(where=where)
    wrong.append(f"{where}: fire was never taken")


def lay(where):
    global nxt
    nxt = None
    n = 0
    while lab.z("WPH") >= LAY and n < 300:
        lab.frame()
        n += 1
    check(where)
    return n


def cart(x, y):
    """The cell at (x, y), from the cartridge's memory."""
    ram = lab.m.e3ram[1]
    bit = 0x80 >> (x & 7)
    i = y * 8 + (x >> 3)
    if ram[i] & bit:
        return wm.HEAD
    if ram[256 + i] & bit:
        return wm.TAIL
    return wm.WIRE if ram[512 + i] & bit else wm.EMPTY


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
for _ in range(5):
    lab.press("D")
lab.frames(30)
r.append((lab.z("msel") == 5, "the menu's sixth room"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 6 and lab.text(0, G) == "          WIRE          " and lab.text(72, G) == "FIRE TO START           ",
          f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
n = lay("the clock as laid")
said(f"the first board, the clock, laid in {n} frames: memory and picture as the rule book has them")
r.append((lab.text(64, G) == wm.NAMES[0] and lab.text(72, G) == wm.KNOB, f"its name and the knob line: {lab.text(64, G).rstrip()!r}, {lab.text(72, G).rstrip()!r}"))

# -- the clock -----------------------------------------------------------------
gen_frames.clear()
run_gens(150, "the clock")
said("150 generations of the clock, every row checked every frame")
clock_avg = sum(gen_frames) / len(gen_frames)
r.append((max(gen_frames) < 20, f"a generation takes {clock_avg:.1f} frames on average, {max(gen_frames)} at most: {60 / clock_avg:.1f} generations a second"))
r.append((room.gen == 150 and any(cart(x, 26) == wm.HEAD for x in range(3, 45)) and cart(44, 26) in (wm.WIRE, wm.TAIL),
          "by then the first spark has run the whole long wire, and another is on its last stretch"))

# -- fire ------------------------------------------------------------------------
go_to(30, 14)                                   # on the long wire
before = changes[wm.WIRE]
while room.cells[14][30] != wm.WIRE or any(c != wm.WIRE for c in room.cells[14][27:34]):
    frame(where="waiting for a quiet wire")
fire_and_wait("fire on wire")
r.append((changes[wm.WIRE] == before + 1, "fire on wire makes it a spark's head"))
fire_and_wait("fire on what is now a tail")
r.append((changes[wm.TAIL] + changes[wm.HEAD] == 1 and room.cells[14][30] == wm.EMPTY, "fire again a generation later, on its tail, takes the cell away: the wire is cut"))
run_gens(40, "after cutting the wire")
fire_and_wait("fire on the gap")
r.append((room.cells[14][30] == wm.WIRE and changes[wm.EMPTY] == 1, "fire on the gap mends it"))
run_gens(40, "after mending the wire")
said("those three changes, and 80 generations after them, as the rule book has them")

# -- the corners --------------------------------------------------------------------
go("L", 50); go("U", 34)
r.append(((room.x, room.y) == (0, 0) and lab.z("WCX") == 0 and lab.z("WCY") == 0, "the cursor stops at the top left corner"))
fire_and_wait("a wire in the corner")
go("R", 1)
fire_and_wait("a wire in the corner")
fire_and_wait("a spark in the corner")
run_gens(4, "a spark in the top left corner")
go("R", 50); go("D", 34)
r.append(((room.x, room.y) == (47, 31) and lab.z("WCX") == 47 and lab.z("WCY") == 31, "and at the bottom right"))
fire_and_wait("a wire in the corner")
go("L", 1)
fire_and_wait("a wire in the corner")
fire_and_wait("a spark in the corner")
run_gens(4, "a spark in the bottom right corner")
said("a wire and a spark in each of those corners: nothing comes round from the far edge")

x0 = room.x
for _ in range(16):
    frame("L", moved=False, where="holding the stick")
moved = x0 - room.x
run_gens(2, "after holding the stick")
said(f"the stick held for 16 frames moves the cursor {moved} cells")
r.append((4 <= moved <= 5, "a cell every four frames"))

# -- the diodes -----------------------------------------------------------------------
lab.frame(reset=True)
room.fresh()
lay("the diodes as laid")
r.append((room.kind == wm.DIODES and lab.text(64, G) == wm.NAMES[1], f"RESET: the next board, {lab.text(64, G).rstrip()!r}"))
gen_frames.clear()
out = [0, 0]
for _ in range(260):
    run_gens(1, "the diodes")
    for i, (x, y) in enumerate(wm.DIODE_OUT):
        out[i] += cart(x, y) == wm.HEAD
said("260 generations of the diodes")
diode_avg = sum(gen_frames) / len(gen_frames)
r.append((out[0] > 3 and out[1] == 0, f"in the cartridge's memory {out[0]} sparks reached the end of the top wire and {out[1]} the end of the bottom one; {60 / diode_avg:.1f} generations a second"))

# -- the empty board --------------------------------------------------------------------
lab.frame(reset=True)
room.fresh()
lay("the empty board")
r.append((room.kind == wm.BLANK and not lab.picture(rows=64) and lab.text(64, G) == wm.NAMES[2], f"RESET again: {lab.text(64, G).rstrip()!r}, and nothing on it"))
gen_frames.clear()
run_gens(10, "the empty board")
blank_avg = sum(gen_frames) / len(gen_frames)
# a small loop, drawn by hand, and a spark in it
for dx, dy, n in (("R", "", 5), ("", "D", 3), ("L", "", 5), ("", "U", 3)):
    for _ in range(n):
        fire_and_wait("drawing a loop")
        go(dx or dy, 1, "drawing a loop")
loop_cells = sum(c == wm.WIRE for row in room.cells for c in row)
fire_and_wait("a spark in the loop")
run_gens(1, "a loop drawn by hand")
both_ways = room.heads()
run_gens(59, "a loop drawn by hand")
said(f"an empty board runs at {60 / blank_avg:.1f} generations a second; a loop of {loop_cells} cells drawn on it by hand, a spark put in, and 60 generations")
r.append((loop_cells == 16 and both_ways == 2 and room.heads() == 0 and sum(c == wm.WIRE for row in room.cells for c in row) == 16,
          "a spark put on a wire has no tail, so it runs both ways: two sparks went round the loop, met and were gone"))

lab.frame(reset=True)
room.fresh()
lay("the clock again")
run_gens(5, "the clock again")
said("RESET a third time: the clock again")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0, "SELECT goes back to the menu"))
r.append((frames_checked > 2000, f"{frames_checked} frames checked, {rows_checked} rows"))
lab.finish(r)
report(r)
