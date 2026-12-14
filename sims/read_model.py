"""Read the cloth, as the cartridge plays it: the room's rule book.

A hidden rule weaves the top piece from a first row. The player sets the
eight answers, and their rule weaves the bottom piece from the same first
row. When the two pieces are the same cloth, the rule has been read. Two
rules that weave the same piece from this first row both count.
"""
from rule_model import W, weave, dot_seed
from loom_model import panel, lfsr_byte, LFSR_START

PIECE = 30                # rows in a piece
TOP, BOTTOM = 0, 34       # the picture row each piece starts on
EASY, HARD = 0, 1         # a random first row, or one dot


class ReadRoom:
    def __init__(self):
        self.lfsr = LFSR_START
        self.kind = EASY
        self.hidden = 0
        self.seed = [0] * W
        self.clean()

    def clean(self):
        self.guess = 0
        self.flips = 0
        self.icon = 0
        self.solved = False

    def new(self, kind, state):
        """A new puzzle. state: the shift register after the cartridge has
        stirred the frame count in. A puzzle that all eight answers off
        would solve is passed over for the next."""
        self.kind = kind
        self.lfsr = state
        self.clean()
        self.passed = 0                 # puzzles passed over on the way to this one
        while True:
            self.lfsr, self.hidden = lfsr_byte(self.lfsr)
            if kind == HARD:
                self.seed = dot_seed()
            else:
                row = []
                for _ in range(W // 8):
                    self.lfsr, b = lfsr_byte(self.lfsr)
                    row += [(b >> (7 - k)) & 1 for k in range(8)]
                self.seed = row
            if self.target() != self.mine():
                return
            self.passed += 1

    def reset(self):
        """RESET: the same puzzle, every answer off again."""
        self.clean()

    def target(self):
        return weave(self.seed, self.hidden, PIECE)

    def mine(self):
        return weave(self.seed, self.guess, PIECE)

    # -- the controls ----------------------------------------------------
    def move(self, way):
        self.icon = (self.icon + way) % 8

    def flip(self):
        self.guess ^= 1 << (7 - self.icon)
        self.flips = (self.flips + 1) % 100

    def settle(self):
        """Once the bottom piece has been woven again: is it the same cloth?"""
        self.solved = self.target() == self.mine()

    # -- what is on screen -------------------------------------------------
    def picture(self):
        dots = panel(self.guess)
        for top, piece in ((TOP, self.target()), (BOTTOM, self.mine())):
            dots |= {(x, top + y) for y, row in enumerate(piece) for x in range(W) if row[x]}
        return dots

    def text(self):
        if self.solved:
            return f"RULE {self.guess:03d}    IN {self.flips:02d} FLIPS "
        return f"FLIPS {self.flips:02d}    COPY THE TOP"

    def same_cloth(self):
        """Every rule that weaves the top piece from this first row."""
        t = self.target()
        return [r for r in range(256) if weave(self.seed, r, PIECE) == t]


if __name__ == "__main__":
    room = ReadRoom()
    room.new(EASY, 0x1234)
    assert room.same_cloth() == [room.hidden]              # a random row: one rule only
    assert not room.solved and len(room.text()) == 24
    room.guess = room.hidden
    room.settle()
    assert room.solved and len(room.text()) == 24
    hard = ReadRoom()
    hard.new(HARD, 0x1234)
    assert hard.hidden in hard.same_cloth() and 0 not in hard.same_cloth()
    shared = 0
    for state in range(1, 400):
        r = ReadRoom()
        r.new(HARD, state)
        assert r.target() != weave(r.seed, 0, PIECE)       # never a puzzle that is solved before it starts
        shared += len(r.same_cloth()) > 1
    print(f"read_model: 5 checks passed; of 399 hard puzzles, {shared} can be solved by more than one rule")
