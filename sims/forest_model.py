"""Forest fire, as the cartridge plays it: the room's rule book.

A cell is empty, a tree or on fire.
  - A burning cell becomes empty.
  - A tree catches if a cell beside it, above, below, left or right, is burning.
  - Before every generation four cells are picked at random, and each one
    that is empty grows a tree.
  - Lightning is the player's: fire sets the tree under the cursor alight.
The forest is 48 cells by 32 and its edges are walls. On screen a cell is
two dots by two: a tree is its top left dot, a burning cell all four.

The rule with random growth and random lightning is Drossel and Schwabl's,
1992. Here the player is the lightning.
"""
from loom_model import lfsr_byte, LFSR_START

W, H = 48, 32
EMPTY, TREE, FIRE = 0, 1, 2
GROWS = 4
KNOB = "FIRE: STRIKE RESET: NEW "


class ForestRoom:
    def __init__(self):
        self.fill(LFSR_START)

    def fill(self, state):
        """A new forest, a tree in about every other cell. state: the shift
        register after the frame count is stirred in."""
        self.lfsr = state
        self.cells = []
        for _ in range(H):
            row = []
            for _ in range(W // 8):
                self.lfsr, a = lfsr_byte(self.lfsr)
                row += [a >> (7 - k) & 1 for k in range(8)]
            self.cells.append(row)
        self.trees = sum(map(sum, self.cells))
        self.burnt = 0
        self.x, self.y = W // 2, H // 2
        self.gen = 0
        self.grown = 0                  # cells picked so far for this generation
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

    def strike(self):
        """Lightning, between generations. It starts a new count of the burnt."""
        if self.pending:
            self.pending = False
            if self.cells[self.y][self.x] == TREE:
                self.cells[self.y][self.x] = FIRE
                self.trees -= 1
                self.burnt = 1

    def grow_one(self):
        self.lfsr, a = lfsr_byte(self.lfsr)
        self.lfsr, b = lfsr_byte(self.lfsr)
        y, x = a & 31, (b * 3) >> 4
        if self.cells[y][x] == EMPTY:
            self.cells[y][x] = TREE
            self.trees += 1
        self.grown += 1

    def burnt_next(self):
        """The cells after the fire has moved one step."""
        old = self.cells
        new = [[EMPTY] * W for _ in range(H)]
        for y in range(H):
            for x in range(W):
                if old[y][x] == TREE:
                    near = any(0 <= y + dy < H and 0 <= x + dx < W and old[y + dy][x + dx] == FIRE
                               for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    new[y][x] = FIRE if near else TREE
        return new

    def burn(self):
        new = self.burnt_next()
        caught = sum(c == FIRE for row in new for c in row)
        self.trees -= caught
        self.burnt += caught
        self.cells = new
        self.gen = (self.gen + 1) % 65536
        self.grown = 0

    def step(self):
        """A whole generation: lightning, growth, fire."""
        self.strike()
        while self.grown < GROWS:
            self.grow_one()
        self.burn()

    def burning(self):
        return sum(c == FIRE for row in self.cells for c in row)

    def text(self):
        return f"TREES {self.trees:04d}  BURNT {self.burnt:04d}  "


def row_bits(row):
    def pack(state):
        return [sum(0x80 >> k for k in range(8) if row[8 * j + k] == state) for j in range(W // 8)]
    return pack(FIRE), pack(TREE)


def row_dots(row, y):
    dots = set()
    for x, c in enumerate(row):
        if c:
            dots.add((2 * x, 2 * y))
        if c == FIRE:
            dots |= {(2 * x + 1, 2 * y), (2 * x, 2 * y + 1), (2 * x + 1, 2 * y + 1)}
    return dots


def strike_tree(room, near=(W // 2, H // 2)):
    """Put the cursor on the tree nearest a place, strike it, and run until the fire is out."""
    best = min(((x - near[0]) ** 2 + (y - near[1]) ** 2, x, y) for y in range(H) for x in range(W) if room.cells[y][x] == TREE)
    room.x, room.y = best[1], best[2]
    room.fire()
    room.step()
    while room.burning():
        room.step()
    return room.burnt


if __name__ == "__main__":
    r = ForestRoom()
    assert 650 < r.trees < 890 and r.text().startswith("TREES 0")
    # fire goes to the four cells beside it, not the corners, and not past the edge
    r.cells = [[TREE] * W for _ in range(H)]
    r.trees = W * H
    r.x, r.y = 0, 0
    r.fire(); r.strike()
    assert r.cells[0][0] == FIRE and r.burnt == 1
    r.burn()
    assert r.cells[0][0] == EMPTY and r.cells[0][1] == FIRE and r.cells[1][0] == FIRE and r.cells[1][1] == TREE
    assert r.cells[0][W - 1] == TREE and r.cells[H - 1][0] == TREE and r.burnt == 3
    while r.burning():
        r.burn()
    assert r.trees == 0 and r.burnt == W * H and r.gen == W + H - 1
    # lightning on an empty cell does nothing
    r.fire(); r.strike()
    assert r.burnt == W * H and not r.burning()
    # growth: every cell is reached, and the forest fills
    for _ in range(1200):
        r.step()
    assert r.trees > 1450, r.trees
    assert len(r.text()) == 24 and len(KNOB) == 24
    # the size of a fire against how full the forest is
    r = ForestRoom()
    first = r.trees
    early = strike_tree(r)
    sizes = []
    for target in (850, 900, 950, 1000, 1050):
        r2 = ForestRoom()
        while r2.trees < target:
            r2.step()
        sizes.append((target, strike_tree(r2)))
    assert early < 200 and sizes[-1][1] > 600, (early, sizes)
    print(f"forest_model: 6 checks passed; the forest starts with {first} trees of 1536, and a strike in the middle burns {early}; "
          + "; ".join(f"at {t} trees, {b}" for t, b in sizes))
