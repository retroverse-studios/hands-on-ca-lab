"""Growing maze, as the cartridge plays it: the room's rule book.

The Maze rule, B3/S12345: Life with one change.
  - An empty cell with exactly three live neighbours is born (as in Life).
  - A live cell with one to five live neighbours stays (Life: two or three).
  - Every other cell is empty.
The board is 48 cells by 32 and its edges are joined. On screen a cell is
two dots by two.
"""
from loom_model import lfsr_byte, LFSR_START

W, H = 48, 32
KNOB = "FIRE: SEED  RESET: NEXT "
SEED, RANDOM, BLANK = 0, 1, 2
KINDS = 3
# The seed: the cells of rows 15, 16 and 17 in columns 16 to 31, two bytes a row.
SEED_ROWS = [(0x00, 0x00), (0x01, 0xC0), (0x01, 0x00)]     # four cells: three in a row and one under the first


def step_cells(old):
    new = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            n = sum(old[(y + dy) % H][(x + dx) % W] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)
            new[y][x] = 1 if (n == 3 and not old[y][x]) or (old[y][x] and 1 <= n <= 5) else 0
    return new


def pack(row):
    return [sum(0x80 >> k for k in range(8) if row[8 * j + k]) for j in range(W // 8)]


def row_dots(row, y):
    return {(2 * x + i, 2 * y + j) for x, c in enumerate(row) if c for i in (0, 1) for j in (0, 1)}


class MazeRoom:
    def __init__(self):
        self.kind = -1
        self.fresh(LFSR_START)

    def fresh(self, state):
        """The next board. state: the shift register after the frame count is stirred in."""
        self.kind = (self.kind + 1) % KINDS
        self.lfsr = state
        self.cells = [[0] * W for _ in range(H)]
        if self.kind == SEED:
            for i, (a, b) in enumerate(SEED_ROWS):
                for k in range(8):
                    self.cells[15 + i][16 + k] = a >> (7 - k) & 1
                    self.cells[15 + i][24 + k] = b >> (7 - k) & 1
        elif self.kind == RANDOM:               # about one cell in four
            for y in range(H):
                for j in range(W // 8):
                    self.lfsr, a = lfsr_byte(self.lfsr)
                    self.lfsr, b = lfsr_byte(self.lfsr)
                    for k in range(8):
                        self.cells[y][8 * j + k] = (a & b) >> (7 - k) & 1
        self.x, self.y = W // 2, H // 2
        self.gen = 0
        self.pending = 0                # rows of a seed still to go in
        self.px = self.py = 0

    def move(self, stick):
        if "R" in stick and self.x < W - 3:     # a seed is three cells wide and two tall
            self.x += 1
        if "L" in stick and self.x > 0:
            self.x -= 1
        if "D" in stick and self.y < H - 2:
            self.y += 1
        if "U" in stick and self.y > 0:
            self.y -= 1

    def fire(self):
        """A seed where the cursor is now. Nothing if one is still going in."""
        if not self.pending:
            self.pending, self.px, self.py = 2, self.x, self.y

    def apply_row(self):
        """One row of the seed, as the cartridge does it between generations:
        three cells in a row, then one under the first. Each is turned over,
        so a seed on live cells cuts them out."""
        if self.pending == 2:
            for i in range(3):
                self.cells[self.py][self.px + i] ^= 1
        elif self.pending == 1:
            self.cells[self.py + 1][self.px] ^= 1
        self.pending = max(0, self.pending - 1)

    def apply(self):
        while self.pending:
            self.apply_row()

    def step(self):
        self.cells = step_cells(self.cells)
        self.gen = (self.gen + 1) % 10000

    def alive(self):
        return sum(map(sum, self.cells))

    def picture(self):
        dots = set()
        for y, row in enumerate(self.cells):
            dots |= row_dots(row, y)
        return dots

    def text(self):
        return f"GENERATIONS {self.gen:04d}        "


def settle(room, limit=600):
    """Run until the board repeats. Returns (generations, the length of the repeat, live cells)."""
    seen = {}
    while room.gen < limit:
        key = tuple(map(tuple, room.cells))
        if key in seen:
            return seen[key], room.gen - seen[key], room.alive()
        seen[key] = room.gen
        room.step()
    return None, None, room.alive()


if __name__ == "__main__":
    # a block of four stays; a lone cell dies; a pair stays (each has one neighbour)
    r = MazeRoom()
    r.cells = [[0] * W for _ in range(H)]
    for x, y in ((5, 5), (6, 5), (5, 6), (6, 6), (20, 20), (30, 10), (31, 10)):
        r.cells[y][x] = 1
    r.step()
    assert r.cells[5][5] and r.cells[6][6] and not r.cells[20][20] and r.cells[10][30] and r.cells[10][31] and r.alive() == 6
    # a cell with six neighbours dies
    r.cells = [[0] * W for _ in range(H)]
    for x, y in ((9, 9), (10, 9), (11, 9), (9, 10), (10, 10), (11, 10), (10, 11)):
        r.cells[y][x] = 1
    r.step()
    assert not r.cells[10][10]
    # fire plants a seed, and a second on the same place takes it away
    r.cells = [[0] * W for _ in range(H)]
    r.x, r.y = 0, 0
    r.fire(); r.apply()
    assert r.cells[0][:4] == [1, 1, 1, 0] and r.cells[1][:2] == [1, 0] and r.alive() == 4
    r.fire(); r.apply()
    assert r.alive() == 0
    # the seed grows, and stops
    r = MazeRoom()
    assert r.kind == SEED
    start = r.alive()
    marks = {}
    probe = MazeRoom()
    for g in (10, 20, 40, 80):
        while probe.gen < g:
            probe.step()
        marks[g] = probe.alive()
    at, period, cells = settle(r)
    assert at is not None and cells > 500, (at, period, cells, marks)
    seed_note = (f"the seed of {start} cells has {marks[10]} after 10 generations, {marks[20]} after 20, {marks[40]} after 40; "
                 f"it stops changing at generation {at} with {cells} of 1536 cells alive" + ("" if period == 1 else f", repeating every {period}"))
    r.fresh(LFSR_START)
    assert r.kind == RANDOM and 300 < r.alive() < 470
    at2, period2, cells2 = settle(r)
    r.fresh(LFSR_START)
    assert r.kind == BLANK and r.alive() == 0
    r.fresh(LFSR_START)
    assert r.kind == SEED
    assert len(r.text()) == 24 and len(KNOB) == 24
    print(f"maze_model: 6 checks passed; {seed_note}; the random board settles at generation {at2} with {cells2} alive, repeating every {period2}")
