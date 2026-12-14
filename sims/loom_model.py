"""The Loom, as the cartridge plays it: the room's rule book.

The cartridge's room is tested against this, row for row and dot for dot.
rule_model.py has the rule itself; this adds what the room does with it:
a cloth of 64 rows that the weaving sweeps down and round, the panel of
eight cases under it, the two seeds, and the line of text.
"""
from rule_model import W, step, dot_seed

ROWS = 64                 # rows of cloth: picture rows 0 to 63
ICON_ROW = 64             # the panel: rows 64 to 70, and the cursor on row 71
TEXT_ROW = 72
START_RULE = 30
LFSR_START = 0xACE1

# Rules worth a name on the text line. Twelve characters at most.
NAMES = {
    0: "BLANK", 30: "CHAOS", 51: "INVERT", 60: "PASCAL", 90: "TRIANGLES",
    110: "A COMPUTER", 170: "SLIDE LEFT", 184: "TRAFFIC", 204: "COPY",
    240: "SLIDE RIGHT", 255: "SOLID",
}


def icon_x(i):
    """The column of the middle of icon i (0 on the left), where its answer's dot and the cursor go."""
    return 12 * i + 5


def panel(rule=None):
    """The dots of the panel. Icon i shows case 7 - i: three cells over one.
    A cell is a ring of 8 dots; its middle dot is lit if the cell is on.
    With rule None, the answers' middles are left dark (the ROM's picture)."""
    dots = set()

    def cell(x, y, on):
        for dx in range(3):
            for dy in range(3):
                if (dx, dy) != (1, 1) or on:
                    dots.add((x + dx, y + dy))

    for i in range(8):
        case = 7 - i
        for k in range(3):
            cell(12 * i + 4 * k, ICON_ROW, (case >> (2 - k)) & 1)
        cell(12 * i + 4, ICON_ROW + 4, rule is not None and (rule >> case) & 1)
    return dots


def lfsr_byte(state):
    """Eight steps of a 16-bit shift register, taps $B400. Returns (state, its low byte)."""
    for _ in range(8):
        carry = state & 1
        state >>= 1
        if carry:
            state ^= 0xB400
    return state, state & 0xFF


class LoomRoom:
    def __init__(self):
        self.lfsr = LFSR_START
        self.reset()

    def reset(self):
        """RESET, and the room's start: Rule 30 from one dot on clear cloth."""
        self.rule = START_RULE
        self.cloth = [[0] * W for _ in range(ROWS)]
        self.y = 0                      # the row the next weave writes
        self.row = [0] * W              # the row last woven
        self.icon = 0
        self.sow = "dot"
        self.gen = 0

    # -- the controls ----------------------------------------------------
    def move(self, way):
        self.icon = (self.icon + way) % 8

    def flip(self):
        self.rule ^= 1 << (7 - self.icon)

    def sow_dot(self):
        self.sow = "dot"

    def sow_random(self, state):
        """state: the shift register after the cartridge has stirred the frame count in."""
        self.sow = "random"
        self.lfsr = state

    # -- a generation ----------------------------------------------------
    def weave(self):
        if self.sow == "dot":
            self.row = dot_seed()
        elif self.sow == "random":
            row = []
            for _ in range(W // 8):
                self.lfsr, b = lfsr_byte(self.lfsr)
                row += [(b >> (7 - k)) & 1 for k in range(8)]
            self.row = row
        else:
            self.row = step(self.row, self.rule)
        self.sow = None
        self.cloth[self.y] = list(self.row)
        self.y = (self.y + 1) % ROWS
        self.cloth[self.y] = [0] * W    # a dark row ahead of the weaving
        self.gen += 1

    # -- what is on screen -------------------------------------------------
    def picture(self):
        dots = {(x, y) for y in range(ROWS) for x in range(W) if self.cloth[y][x]}
        return dots | panel(self.rule)

    def text(self):
        return f"RULE {self.rule:03d}    {NAMES.get(self.rule, ''):<12}"


if __name__ == "__main__":
    room = LoomRoom()
    for _ in range(200):
        room.weave()
    assert room.gen == 200 and room.y == 200 % ROWS and not any(room.cloth[room.y])
    assert room.text() == "RULE 030    CHAOS       " and len(room.text()) == 24
    assert len(panel()) == 8 * 4 * 8 + 12, len(panel())    # 32 rings of 8 dots, and 12 lit middles
    assert all(len(n) <= 12 for n in NAMES.values())
    s, b = lfsr_byte(LFSR_START)
    assert s != LFSR_START and 0 <= b < 256
    print("loom_model: 5 checks passed")
