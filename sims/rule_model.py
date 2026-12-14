"""Rule 30: the rule book. One-dimensional cellular automata, as cloth.

A row is 96 cells. Each cell of the next row is decided by the three cells
above it: the one to its left, itself, and the one to its right. Three cells
can be in eight states, so a rule is eight answers, one bit each, and there
are 256 rules. The rule's number is those eight bits read as a byte, the way
Stephen Wolfram numbered them in 1983: bit 7 answers 111, bit 0 answers 000.

Nothing here draws. play.py shows it, experiments.py measures it, and a
cartridge, when there is one, will be tested against it.
"""
import random

W = 96            # cells in a row: the lab kit's picture is 96 dots wide
ROWS = 64         # rows of cloth on screen; the kit's other 16 rows hold the panel

WRAP, WALL = "wrap", "wall"


def step(row, rule, edge=WRAP):
    """The row under this one. With WALL, the cells past both ends are empty."""
    n = len(row)
    out = [0] * n
    for i in range(n):
        if edge == WRAP:
            left, right = row[i - 1], row[(i + 1) % n]
        else:
            left = row[i - 1] if i else 0
            right = row[i + 1] if i < n - 1 else 0
        out[i] = (rule >> (left * 4 + row[i] * 2 + right)) & 1
    return out


def dot_seed(n=W):
    row = [0] * n
    row[n // 2] = 1
    return row


def random_seed(rng, n=W, one_in=2):
    return [1 if rng.randrange(one_in) == 0 else 0 for _ in range(n)]


def sparse_seed(rng, n=W, dots=3):
    row = [0] * n
    for x in rng.sample(range(n), dots):
        row[x] = 1
    return row


def weave(seed, rule, rows, edge=WRAP):
    """The seed and the rows under it: a list of `rows` rows."""
    cloth = [list(seed)]
    while len(cloth) < rows:
        cloth.append(step(cloth[-1], rule, edge))
    return cloth


def flip(rule, case):
    """The rule with its answer for one of the eight cases (0 to 7) turned over."""
    return rule ^ (1 << case)


class Loom:
    """Cloth that scrolls. The newest row is last; the oldest falls off the top."""

    def __init__(self, rule=30, seed=None, edge=WRAP, rows=ROWS):
        self.rule, self.edge, self.rows = rule, edge, rows
        self.cloth = [list(seed if seed is not None else dot_seed())]
        self.woven = 1                      # rows made since the seed

    def weave(self):
        self.cloth.append(step(self.cloth[-1], self.rule, self.edge))
        if len(self.cloth) > self.rows:
            self.cloth.pop(0)
        self.woven += 1

    def reseed(self, seed):
        """A fresh row under the cloth; what is woven stays and scrolls away."""
        self.cloth.append(list(seed))
        if len(self.cloth) > self.rows:
            self.cloth.pop(0)
        self.woven = 1


class Reading:
    """Read the cloth: a hidden rule wove the top piece. Set the eight answers
    until your piece, from the same seed, is the same cloth. Two rules that
    weave the same piece from this seed both count."""

    PIECE = 30                              # rows in each piece

    def __init__(self, rng, hard=False):
        self.seed = dot_seed() if hard else random_seed(rng)
        self.hidden = rng.randrange(256)
        self.target = weave(self.seed, self.hidden, self.PIECE)
        self.guess = 0
        self.flips = 0

    def mine(self):
        return weave(self.seed, self.guess, self.PIECE)

    def flip(self, case):
        self.guess = flip(self.guess, case)
        self.flips += 1

    def solved(self):
        return self.mine() == self.target


class Run:
    """The shuttle run: the cloth scrolls up past a shuttle that stays on one
    screen row. Each new row the shuttle may stay or move one cell left or
    right. Meeting a live cell ends the run. Every `stretch` rows the rule
    changes and a new sparse seed is sown, so the change can be seen coming."""

    SHUTTLE_ROW = 8                         # counted from the top of the screen

    def __init__(self, rng, rules, stretch=ROWS, dots=3):
        self.rng, self.rules, self.stretch, self.dots = rng, list(rules), stretch, dots
        self.loom = Loom(rule=self.rules[0], seed=[0] * W)
        for _ in range(ROWS - 1):           # an empty screen to start on
            self.loom.cloth.insert(0, [0] * W)
        self.loom.cloth = self.loom.cloth[-ROWS:]
        self.sown = 0
        self._sow()
        self.x = W // 2
        self.score = 0
        self.over = False

    def _sow(self):
        self.loom.rule = self.rng.choice(self.rules)
        self.loom.reseed(sparse_seed(self.rng, dots=self.dots))
        self.sown = 0

    def row(self, push):
        """One new row. push is -1, 0 or 1."""
        if self.over:
            return
        self.sown += 1
        if self.sown >= self.stretch:
            self._sow()
        else:
            self.loom.weave()
        self.x = (self.x + push) % W
        if self.loom.cloth[self.SHUTTLE_ROW][self.x]:
            self.over = True
        else:
            self.score += 1
