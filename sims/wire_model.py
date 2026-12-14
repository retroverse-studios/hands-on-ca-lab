"""Wire, as the cartridge plays it: the room's rule book.

Wireworld, Brian Silverman's rule. A cell is empty, wire, a spark's head or
a spark's tail.
  - A head becomes a tail.
  - A tail becomes wire.
  - Wire becomes a head if one or two of its eight neighbours are heads.
  - Empty stays empty.
The board is 48 cells by 32. Its edges are walls: nothing is beyond them.
On screen a cell is two dots by two: wire is its top left dot, a tail its
top two, a head all four.
"""
W, H = 48, 32
EMPTY, WIRE, HEAD, TAIL = 0, 1, 2, 3
KNOB = "FIRE: WIRE, SPARK, NONE "
NAMES = ["A CLOCK AND A LONG WIRE ", "TWO DIODES              ", "AN EMPTY BOARD          "]
CLOCK, DIODES, BLANK = 0, 1, 2


def _board():
    return [[EMPTY] * W for _ in range(H)]


def _line(b, x0, y0, x1, y1):
    """A straight wire, across or down."""
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            b[y][x] = WIRE


def _loop(b, x0, y0, x1, y1):
    _line(b, x0, y0, x1, y0)
    _line(b, x0, y1, x1, y1)
    _line(b, x0, y0, x0, y1)
    _line(b, x1, y0, x1, y1)


def _diode(b, x, y, flip):
    """A diode in a wire along row y, its gap at column x. A spark gets
    through from the side that has the two cells above and below the wire's
    end; flip puts those on the right."""
    b[y][x] = EMPTY
    side = x + 1 if flip else x - 1
    for dy in (-1, 1):
        b[y + dy][x] = WIRE
        b[y + dy][side] = WIRE


def clock_board():
    """A loop with one spark going round it, and a wire off the loop that
    winds over the board to a dead end."""
    b = _board()
    _loop(b, 3, 3, 13, 9)
    b[3][5], b[3][4] = HEAD, TAIL               # going right along the top
    _line(b, 8, 10, 8, 14)                      # off the middle of the bottom side
    _line(b, 8, 14, 44, 14)
    _line(b, 44, 14, 44, 20)
    _line(b, 3, 20, 44, 20)
    _line(b, 3, 20, 3, 26)
    _line(b, 3, 26, 44, 26)
    return b


def diodes_board():
    """A clock whose sparks go two ways, each through a diode. The two
    diodes face opposite ways, so sparks pass one and stop at the other."""
    b = _board()
    _loop(b, 3, 12, 11, 18)
    b[12][5], b[12][4] = HEAD, TAIL
    _line(b, 12, 15, 20, 15)                    # off the middle of the right side
    _line(b, 20, 6, 20, 24)
    _line(b, 20, 6, 44, 6)
    _line(b, 20, 24, 44, 24)
    _diode(b, 31, 6, False)
    _diode(b, 31, 24, True)
    return b


BOARDS = [clock_board, diodes_board, _board]
DIODE_OUT = ((44, 6), (44, 24))                 # the far ends of the two diodes' wires


def step_cells(old):
    new = _board()
    for y in range(H):
        for x in range(W):
            c = old[y][x]
            if c == HEAD:
                new[y][x] = TAIL
            elif c == TAIL:
                new[y][x] = WIRE
            elif c == WIRE:
                n = sum(old[y + dy][x + dx] == HEAD
                        for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                        if (dx or dy) and 0 <= y + dy < H and 0 <= x + dx < W)
                new[y][x] = HEAD if n in (1, 2) else WIRE
    return new


def pack(row, states):
    return [sum(0x80 >> k for k in range(8) if row[8 * j + k] in states) for j in range(W // 8)]


def row_dots(row, y):
    dots = set()
    for x, c in enumerate(row):
        if c:
            dots.add((2 * x, 2 * y))
        if c in (HEAD, TAIL):
            dots.add((2 * x + 1, 2 * y))
        if c == HEAD:
            dots |= {(2 * x, 2 * y + 1), (2 * x + 1, 2 * y + 1)}
    return dots


class WireRoom:
    def __init__(self):
        self.kind = -1
        self.fresh()

    def fresh(self):
        """The next board: RESET goes round them."""
        self.kind = (self.kind + 1) % len(BOARDS)
        self.cells = BOARDS[self.kind]()
        self.x, self.y = W // 2, H // 2
        self.gen = 0
        self.pending = False

    def move(self, stick):
        if "R" in stick and self.x < W - 1:
            self.x += 1
        if "L" in stick and self.x > 0:
            self.x -= 1
        if "D" in stick and self.y < H - 1:
            self.y += 1
        if "U" in stick and self.y > 0:
            self.y -= 1

    def fire(self):
        self.pending = True

    def apply(self):
        """Fire, as the cartridge does it between generations: an empty cell
        becomes wire, wire becomes a spark's head, and a head or tail is
        taken away, wire and all."""
        if self.pending:
            c = self.cells[self.y][self.x]
            self.cells[self.y][self.x] = {EMPTY: WIRE, WIRE: HEAD, HEAD: EMPTY, TAIL: EMPTY}[c]
            self.pending = False

    def step(self):
        self.cells = step_cells(self.cells)
        self.gen = (self.gen + 1) % 65536

    def heads(self):
        return sum(c == HEAD for row in self.cells for c in row)

    def picture(self):
        dots = set()
        for y, row in enumerate(self.cells):
            dots |= row_dots(row, y)
        return dots

    def text(self):
        return NAMES[self.kind]


def tables():
    """For the cartridge: each built-in board's wire, six bytes a row, and
    its sparks: for each row that has one, the row, six bytes of heads and
    six of tails."""
    out = []
    for make in BOARDS[:2]:
        b = make()
        wire = [pack(r, (WIRE, HEAD, TAIL)) for r in b]
        sparks = [(y, pack(r, (HEAD,)), pack(r, (TAIL,))) for y, r in enumerate(b) if HEAD in r or TAIL in r]
        out.append((wire, sparks))
    return out


if __name__ == "__main__":
    checks = 0
    # a spark runs along a wire a cell a generation, and dies at the end
    r = WireRoom()
    r.cells = _board()
    _line(r.cells, 2, 5, 12, 5)
    r.cells[5][3], r.cells[5][2] = HEAD, TAIL
    for g in range(1, 10):
        r.step()
        assert r.cells[5][3 + g] == HEAD and r.cells[5][2 + g] == TAIL and r.heads() == 1
    r.step(); r.step(); r.step()
    assert r.heads() == 0 and all(c in (EMPTY, WIRE) for row in r.cells for c in row)
    checks += 1
    # fire: empty, wire, head, empty
    r.cells = _board()
    r.x, r.y = 7, 7
    seen = []
    for _ in range(3):
        r.fire(); r.apply(); seen.append(r.cells[7][7])
    assert seen == [WIRE, HEAD, EMPTY]
    checks += 1
    # a head on its own in a wire sends a spark both ways
    r.cells = _board()
    _line(r.cells, 2, 5, 12, 5)
    r.cells[5][7] = HEAD
    r.step()
    assert r.cells[5][6] == HEAD and r.cells[5][8] == HEAD and r.cells[5][7] == TAIL
    checks += 1
    # and in a loop the two meet on the far side and are gone
    r.cells = _board()
    _loop(r.cells, 2, 2, 7, 5)
    r.cells[2][4] = HEAD
    for _ in range(20):
        r.step()
    assert r.heads() == 0
    checks += 1
    # the clock: one spark in the loop for ever, and a new spark down the long wire every lap
    r = WireRoom()
    assert r.kind == CLOCK
    end = []
    for g in range(400):
        r.step()
        if r.cells[26][44] == HEAD:
            end.append(r.gen)
    lap = end[1] - end[0]
    assert len(end) > 4 and all(b - a == lap for a, b in zip(end, end[1:])), end
    checks += 1
    # the diodes: sparks reach the end of one wire and never the other
    r.fresh()
    assert r.kind == DIODES
    got = [0, 0]
    for g in range(600):
        r.step()
        for i, (x, y) in enumerate(DIODE_OUT):
            got[i] += r.cells[y][x] == HEAD
    assert (got[0] == 0) != (got[1] == 0), got
    assert r.heads() < 12                       # and the board does not fill with sparks
    checks += 1
    r.fresh()
    assert r.kind == BLANK and not r.picture()
    r.fresh()
    assert r.kind == CLOCK
    assert all(len(n) == 24 for n in NAMES + [KNOB])
    t = tables()
    assert len(t[0][0]) == 32 and sum(len(s) * 13 + 1 for _, s in t) + 1 < 256
    checks += 1
    print(f"wire_model: {checks} checks passed; the clock sends a spark down the long wire every {lap} generations, "
          f"first there at generation {end[0]}; of the two diodes the {'top' if got[0] else 'bottom'} one lets sparks through "
          f"({max(got)} in 600 generations)")
