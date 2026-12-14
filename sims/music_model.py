"""Music box, as the cartridge plays it: the room's rule book.

Conway's Life, on a board 16 cells by 8 whose edges are joined. A bar
crosses the board a column every 8 frames. Each cell it meets plays a note:
the higher the row, the higher the note. There are two voices, so of the
cells in a column the lowest and the highest sound. After the last column
Life moves on one generation and the bar starts again.

Life: a cell with three live neighbours is alive next; a live cell with two
stays alive; every other cell is empty.

The notes are the 2600's own, and it has few that are in tune with each
other. These eight are C, D, E, A, then C, D, E, G an octave up, from the
table in the atari-2600 skill's gotchas.md, which was checked against
Eckhard Stolberg's frequency list.
"""
W, H = 16, 8
TEMPO = 8                               # frames a column
VOLUME = 10                             # a note starts here and drops 1 a frame
KNOB = "FIRE: CELL  RESET: NEXT "
NAMES = ["A GLIDER                ", "THREE BLINKERS          ", "FIVE CELLS              ", "AN EMPTY BOX            "]
# For each row, top first: the tone (AUDC), the pitch (AUDF) and the note's name.
NOTES = [(4, 19, "G5"), (4, 23, "E5"), (4, 26, "D5"), (4, 29, "C5"),
         (12, 11, "A4"), (12, 15, "E4"), (12, 17, "D4"), (12, 19, "C4")]
PATTERNS = [
    [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)],
    [(1, 1), (2, 1), (3, 1), (7, 3), (7, 4), (7, 5), (11, 6), (12, 6), (13, 6)],
    [(8, 2), (9, 2), (7, 3), (8, 3), (8, 4)],
    [],
]


def life(old):
    new = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            n = sum(old[(y + dy) % H][(x + dx) % W] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)
            new[y][x] = 1 if n == 3 or (n == 2 and old[y][x]) else 0
    return new


def pattern(kind):
    cells = [[0] * W for _ in range(H)]
    for x, y in PATTERNS[kind]:
        cells[y][x] = 1
    return cells


def pack(cells):
    """Sixteen bytes: two a row, the first cell in the highest bit."""
    return [sum(0x80 >> k for k in range(8) if row[8 * j + k]) for row in cells for j in range(2)]


class MusicRoom:
    def __init__(self):
        self.kind = -1
        self.fresh()

    def fresh(self):
        """The next board: RESET goes round them."""
        self.kind = (self.kind + 1) % len(PATTERNS)
        self.cells = pattern(self.kind)
        self.col = -1                   # the bar has not started
        self.gen = 0
        self.x, self.y = W // 2, H // 2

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
        self.cells[self.y][self.x] ^= 1

    def advance(self):
        """The bar's next column. Returns the rows that sound: (lowest note,
        highest note), the same row twice for one cell, or None for silence."""
        if self.col == W - 1:
            self.cells = life(self.cells)
            self.gen = (self.gen + 1) % 65536
            self.col = -1
        self.col += 1
        rows = [y for y in range(H) if self.cells[y][self.col]]
        return (rows[-1], rows[0]) if rows else None

    def picture(self):
        """A cell is 5 dots by 7 in a space of 6 by 8. The bar is the column
        of dots to the right of its cells."""
        dots = set()
        for y in range(H):
            for x in range(W):
                if self.cells[y][x]:
                    dots |= {(6 * x + i, 8 * y + j) for i in range(5) for j in range(7)}
        if self.col >= 0:
            dots |= {(6 * self.col + 5, j) for j in range(8 * H)}
        return dots

    def text(self):
        return NAMES[self.kind]


def tune(room, bars=1):
    out = []
    for _ in range(W * bars):
        n = room.advance()
        out.append("--" if n is None else NOTES[n[0]][2] if n[0] == n[1] else NOTES[n[0]][2] + "+" + NOTES[n[1]][2])
    return " ".join(out)


if __name__ == "__main__":
    # the glider: five cells always, back where it began after 64 generations
    c = pattern(0)
    g = c
    for i in range(1, 65):
        g = life(g)
        assert sum(map(sum, g)) == 5
        assert (g == c) == (i == 64)
    # three blinkers: every second generation the same
    b = pattern(1)
    assert life(life(b)) == b and life(b) != b
    # five cells: what becomes of them
    f, seen, n = pattern(2), [], 0
    while f not in seen and n < 2000:
        seen.append(f)
        f = life(f)
        n += 1
    settle, period, left = seen.index(f), n - seen.index(f), sum(map(sum, f))
    # the bar: lowest and highest, and Life after the last column
    r = MusicRoom()
    first = [r.advance() for _ in range(W)]
    assert first[0] == (2, 2) and first[1] == (2, 0) and first[2] == (2, 1) and first[3:] == [None] * 13
    assert r.gen == 0 and r.col == 15
    r.advance()
    assert r.gen == 1 and r.col == 0
    r.fire()
    assert r.cells[r.y][r.x] == 1
    r.fire()
    assert r.cells[r.y][r.x] == 0
    for _ in range(3):
        r.fresh()
    assert r.kind == 3 and not r.picture()
    r.fresh()
    assert r.kind == 0
    assert all(len(s) == 24 for s in NAMES + [KNOB])
    assert len(pack(pattern(0))) == 16 and pack(pattern(0))[:6] == [0x40, 0, 0x20, 0, 0xE0, 0]
    r = MusicRoom()
    print(f"music_model: 6 checks passed; the glider's first bar is {tune(r).rstrip(' -')}; "
          f"the five cells settle after {settle} generations into a pattern of {left} cells that repeats every {period}")
