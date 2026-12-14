"""Sparks, as the cartridge plays it: the room's rule book.

Brian's Brain, Brian Silverman's rule. A cell is dark, lit or faded.
  - A dark cell lights if exactly two of its eight neighbours are lit.
  - A lit cell fades.
  - A faded cell goes dark.
The field is 48 cells by 32 and its edges are joined. On screen a cell is
two dots by two: a lit cell is all four, a faded cell its top two.
"""
from loom_model import lfsr_byte, LFSR_START

W, H = 48, 32
DARK, LIT, FADED = 0, 1, 2
KNOB = "FIRE PLANTS A SPARK     "


class SparkRoom:
    def __init__(self):
        self.lfsr = LFSR_START
        self.fill(LFSR_START)

    def fill(self, state):
        """A new field: about one cell in four lit. state: the shift
        register after the frame count is stirred in."""
        self.lfsr = state
        self.cells = []
        for _ in range(H):
            row = []
            for _ in range(W // 8):
                self.lfsr, a = lfsr_byte(self.lfsr)
                self.lfsr, b = lfsr_byte(self.lfsr)
                row += [(a & b) >> (7 - k) & 1 for k in range(8)]
            self.cells.append(row)
        self.x, self.y = W // 2, H // 2
        self.gen = 0
        self.plant = False

    def move(self, stick):
        if "R" in stick and self.x < W - 2:
            self.x += 1
        if "L" in stick and self.x > 0:
            self.x -= 1
        if "D" in stick and self.y < H - 1:
            self.y += 1
        if "U" in stick and self.y > 0:
            self.y -= 1

    def fire(self):
        self.plant = True

    def apply_plant(self):
        """A planted spark, two lit cells side by side under the cursor. The
        cartridge puts it in between generations: after the one that was
        being worked out when fire was pressed."""
        if self.plant:
            self.cells[self.y][self.x] = LIT
            self.cells[self.y][self.x + 1] = LIT
            self.plant = False

    def step(self):
        """One generation."""
        old = self.cells
        new = [[DARK] * W for _ in range(H)]
        for y in range(H):
            for x in range(W):
                c = old[y][x]
                if c == LIT:
                    new[y][x] = FADED
                elif c == DARK:
                    n = sum(old[(y + dy) % H][(x + dx) % W] == LIT
                            for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)
                    if n == 2:
                        new[y][x] = LIT
        self.cells = new
        self.gen = (self.gen + 1) % 10000

    def planes(self):
        """The two rows of bits the cartridge keeps for each row of cells:
        lit, and lit or faded. Six bytes each, the first cell in the highest bit."""
        def pack(row, states):
            return [sum(0x80 >> k for k in range(8) if row[8 * j + k] in states) for j in range(W // 8)]
        return [pack(r, (LIT,)) for r in self.cells], [pack(r, (LIT, FADED)) for r in self.cells]

    def picture(self):
        dots = set()
        for y in range(H):
            for x in range(W):
                c = self.cells[y][x]
                if c:
                    dots |= {(2 * x, 2 * y), (2 * x + 1, 2 * y)}
                if c == LIT:
                    dots |= {(2 * x, 2 * y + 1), (2 * x + 1, 2 * y + 1)}
        return dots

    def text(self):
        return f"GENERATIONS {self.gen:04d}        "

    def lit(self):
        return sum(c == LIT for row in self.cells for c in row)


if __name__ == "__main__":
    room = SparkRoom()
    room.cells = [[DARK] * W for _ in range(H)]
    room.x, room.y = 10, 10
    room.fire()
    room.apply_plant()
    room.step()
    # two lit cells side by side: both fade, and the two cells above and the two below light
    assert room.cells[10][10] == room.cells[10][11] == FADED
    assert [room.cells[9][10], room.cells[9][11], room.cells[11][10], room.cells[11][11]] == [LIT] * 4
    assert room.lit() == 4
    room.step()
    assert room.cells[10][10] == DARK and room.cells[9][10] == FADED
    r = SparkRoom()
    counts = []
    for _ in range(300):
        r.step()
        counts.append(r.lit())
    assert min(counts[50:]) > 0                         # it does not die out
    on, busy = r.planes()
    assert all(o & b == o for ro, rb in zip(on, busy) for o, b in zip(ro, rb))
    assert len(r.text()) == 24 and len(KNOB) == 24
    print(f"spark_model: 6 checks passed; from a random field, after 50 generations between {min(counts[50:])} and {max(counts[50:])} of 1536 cells are lit")
