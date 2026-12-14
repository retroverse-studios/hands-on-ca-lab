"""The Sandpile, as the cartridge plays it: the room's rule book.

Per Bak, Chao Tang and Kurt Wiesenfeld's sandpile, 1987. Each cell holds
grains. A cell with four or more gives one grain to each of its four
neighbours. Grains pushed off the table are lost. The order in which cells
topple changes neither the pile that is left nor how many topples it took,
so the cartridge may topple in any order and must still end here.

On screen a cell is two dots by two, and its grains are its lit dots.
"""
from loom_model import lfsr_byte, LFSR_START

N = 32                    # cells each way
LEFT = 16                 # the pile's left edge on the 96-dot picture
RANDOM, FULL, EMPTY = 0, 1, 2
KIND_NAMES = ("RANDOM", "FULL  ", "EMPTY ")
KNOB = "FIRE: GRAIN  RESET: NEW "
# The dots lit for 0 to 4 grains: (top left, top right, bottom left, bottom right).
DOTS = ((0, 0, 0, 0), (1, 0, 0, 0), (1, 0, 0, 1), (1, 1, 0, 1), (1, 1, 1, 1))


class SandRoom:
    def __init__(self):
        self.lfsr = LFSR_START
        self.kind = RANDOM
        self.most = 0
        self.fill(RANDOM, LFSR_START)

    def fill(self, kind, state):
        """A new pile. state: the shift register after the frame count is stirred in."""
        self.kind = kind
        self.lfsr = state
        self.cells = [[0] * N for _ in range(N)]
        for y in range(N):
            for j in range(N // 4):
                if kind == RANDOM:
                    self.lfsr, b = lfsr_byte(self.lfsr)
                    # each pair of bits becomes 1, 2, 2 or 3 grains: one more than
                    # the bits set in it. A pile a little short of sliding.
                    hi, lo = b & 0xAA, b & 0x55
                    b = ((hi | (lo << 1)) & 0xAA) | (~((hi >> 1) ^ lo) & 0x55)
                else:
                    b = 0xFF if kind == FULL else 0
                for k in range(4):
                    self.cells[y][4 * j + k] = (b >> (6 - 2 * k)) & 3
        self.x = self.y = N // 2
        self.slide = 0
        self.most = 0

    def move(self, stick):
        if "R" in stick and self.x < N - 1:
            self.x += 1
        if "L" in stick and self.x > 0:
            self.x -= 1
        if "D" in stick and self.y < N - 1:
            self.y += 1
        if "U" in stick and self.y > 0:
            self.y -= 1

    def drop(self):
        """A grain under the cursor, and everything that follows from it."""
        self.cells[self.y][self.x] += 1
        self.slide = 0
        todo = [(self.x, self.y)]
        while todo:
            x, y = todo.pop()
            while self.cells[y][x] >= 4:
                self.cells[y][x] -= 4
                self.slide += 1
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < N and 0 <= ny < N:
                        self.cells[ny][nx] += 1
                        if self.cells[ny][nx] >= 4:
                            todo.append((nx, ny))
        self.most = max(self.most, self.slide)
        return self.slide

    def picture(self):
        dots = set()
        for y in range(N):
            for x in range(N):
                tl, tr, bl, br = DOTS[min(self.cells[y][x], 4)]
                px, py = LEFT + 2 * x, 2 * y
                for on, dx, dy in ((tl, 0, 0), (tr, 1, 0), (bl, 0, 1), (br, 1, 1)):
                    if on:
                        dots.add((px + dx, py + dy))
        return dots

    def text(self):
        return f"SLIDE {min(self.slide, 9999):04d}  MOST  {min(self.most, 9999):04d}  "


def survey():
    """How big are the slides, for each kind of starting pile?"""
    import random
    out = []
    for kind in (RANDOM, FULL, EMPTY):
        room = SandRoom()
        room.fill(kind, 0x1234)
        first = room.drop()
        rng = random.Random(4)
        sizes = []
        for _ in range(2000):
            room.x, room.y = rng.randrange(N), rng.randrange(N)
            sizes.append(room.drop())
        late = sizes[1000:]
        out.append((KIND_NAMES[kind].strip(), first, max(sizes), sum(1 for s in late if s == 0) / 10,
                    sum(1 for s in late if s >= 50) / 10, sorted(late)[-1]))
    return out


if __name__ == "__main__":
    room = SandRoom()
    room.fill(EMPTY, 1)
    for _ in range(3):
        assert room.drop() == 0
    assert room.cells[16][16] == 3 and len(room.picture()) == 3
    assert room.drop() == 1 and room.cells[16][16] == 0                      # the fourth grain topples it
    assert [room.cells[16][15], room.cells[16][17], room.cells[15][16], room.cells[17][16]] == [1, 1, 1, 1]
    a, b = SandRoom(), SandRoom()
    a.fill(FULL, 1); b.fill(FULL, 1)
    a.drop()
    b.cells[b.y][b.x] += 1                                                    # the same, toppling row by row instead
    n = 0
    while any(c >= 4 for row in b.cells for c in row):
        for y in range(N):
            for x in range(N):
                if b.cells[y][x] >= 4:
                    b.cells[y][x] -= 4
                    n += 1
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= nx < N and 0 <= ny < N:
                            b.cells[ny][nx] += 1
    assert a.cells == b.cells and a.slide == n                                # any order: the same pile, the same count
    assert len(room.text()) == 24 and len(KNOB) == 24
    r = SandRoom()
    assert all(1 <= c <= 3 for row in r.cells for c in row) and 1900 < sum(map(sum, r.cells)) < 2200
    print("sand_model: 6 checks passed")
    print("  pile     first grain   biggest of 2000   later: no slide   50 or more   biggest")
    for name, first, big, none, fifty, late in survey():
        print(f"  {name:8} {first:11}   {big:15}   {none:14.0f}%   {fifty:9.0f}%   {late:7}")
