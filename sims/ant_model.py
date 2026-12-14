"""The Ant, as the cartridge plays it: the room's rule book.

Chris Langton's ant, 1986. The ant stands on a dot. If the dot is dark it
turns right; if lit, left. It turns the dot over and steps forward. The
field is 96 dots by 64 and its edges are joined.
"""
W, H = 96, 64
START = (48, 32)
CURSOR = (48, 20)
MOVES = ((0, -1), (1, 0), (0, 1), (-1, 0))      # up, right, down, left
TEXT_ROW, KNOB_ROW = 64, 72
KNOB = "STICK AND FIRE FLIP DOTS"


class AntRoom:
    def __init__(self):
        self.reset()

    def reset(self):
        self.lit = set()
        self.x, self.y = START
        self.dir = 0
        self.steps = 0
        self.cx, self.cy = CURSOR

    def step(self, n=1):
        for _ in range(n):
            here = (self.x, self.y)
            if here in self.lit:
                self.dir = (self.dir - 1) % 4
                self.lit.remove(here)
            else:
                self.dir = (self.dir + 1) % 4
                self.lit.add(here)
            dx, dy = MOVES[self.dir]
            self.x = (self.x + dx) % W
            self.y = (self.y + dy) % H
            self.steps = (self.steps + 1) % 1000000

    def move(self, stick):
        """One frame of the stick held: the cursor a dot each way pushed."""
        if "R" in stick and self.cx < 94:
            self.cx += 1
        if "L" in stick and self.cx > 0:
            self.cx -= 1
        if "D" in stick and self.cy < H - 1:
            self.cy += 1
        if "U" in stick and self.cy > 0:
            self.cy -= 1

    def flip(self):
        self.lit ^= {(self.cx, self.cy)}

    def picture(self):
        return set(self.lit)

    def text(self):
        return f"STEPS {self.steps:06d}"


def road_start(limit=30000):
    """The first step from which the ant repeats every 104 steps, two dots
    along and two down each time: Langton's highway. None if not by `limit`."""
    ant = AntRoom()
    seen = []
    for n in range(limit):
        seen.append((ant.x, ant.y, ant.dir))
        ant.step()
    def wrapped(d, size):                       # a difference on joined edges, as a small signed number
        return (d + size // 2) % size - size // 2

    for start in range(limit - 1040):
        x, y, d = seen[start]
        sx = wrapped(seen[start + 104][0] - x, W)
        sy = wrapped(seen[start + 104][1] - y, H)
        if abs(sx) != 2 or abs(sy) != 2:
            continue
        if all(seen[start + 104 * k][2] == d
               and wrapped(seen[start + 104 * k][0] - x - k * sx, W) == 0
               and wrapped(seen[start + 104 * k][1] - y - k * sy, H) == 0
               for k in range(2, 10)):
            return start
    return None


if __name__ == "__main__":
    ant = AntRoom()
    ant.step()
    assert (ant.x, ant.y, ant.dir) == (49, 32, 1) and ant.lit == {START}     # dark: right, lit, on
    ant.step(3)
    assert (ant.x, ant.y) == START and len(ant.lit) == 4                     # a square, back at the start
    ant.step()
    assert ant.dir == 3 and START not in ant.lit                             # lit: left, dark
    ant = AntRoom()
    ant.step(11000)
    assert len(ant.lit) > 500
    assert ant.text() == "STEPS 011000" and len(KNOB) == 24
    start = road_start()
    assert start is not None, "no road within 30,000 steps on this field"
    print(f"ant_model: 5 checks passed; on a 96 by 64 field the road starts at step {start}")
