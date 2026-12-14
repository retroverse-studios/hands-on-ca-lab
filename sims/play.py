"""Rule 30: play it.

    python3 play.py            the loom
    python3 play.py --rule 90  start on another rule
    python3 play.py --seed 42  the same random rows every time

Keys
    1              THE LOOM: set the rule and watch the cloth
    2              READ THE CLOTH: a hidden rule wove the top piece; match it
    3              the same, from one dot (harder: some rules look alike)
    4              THE RUN: steer the shuttle through the cloth
    left, right    choose one of the eight cases (in the run: steer)
    space          turn that case's answer over (fire on a cartridge)
    up, down       weave faster or slower
    D              sow one dot          (the loom)
    S              sow a random row     (the loom)
    E              join the ends, or put walls there (the loom)
    N              a new puzzle or a new run
    P              pause
    Q or Esc       quit

It needs only Python and the Tk that comes with it.
"""
import argparse
import glob
import os
import random
import sys


def _find_tcl():
    """In a virtual environment made by uv, Tk looks for its own files in the
    wrong folder and will not start. Point it at the Python it came from."""
    for var, pattern, marker in (("TCL_LIBRARY", "tcl8*", "init.tcl"), ("TK_LIBRARY", "tk8*", "tk.tcl")):
        if var in os.environ:
            continue
        for folder in sorted(glob.glob(os.path.join(sys.base_prefix, "lib", pattern))):
            if os.path.exists(os.path.join(folder, marker)):
                os.environ[var] = folder
                break


_find_tcl()
import tkinter as tk  # noqa: E402  (after the folders are set)

from rule_model import W, ROWS, WRAP, WALL, dot_seed, random_seed, flip, Loom, Reading, Run  # noqa: E402

DOT = 7                                   # screen pixels to a cell
PANEL = 16 * DOT                          # the kit's last 16 rows
INK, PAPER, DIM, RED = "#e8e0c8", "#101418", "#56606a", "#d05040"
# The rules experiments.py found fair to fly: a way through from most columns.
FAIR = [54, 150, 158, 182, 188, 190, 214, 230, 246]
SPEEDS = [2, 4, 8, 15, 30, 60]            # rows a second


class Game:
    def __init__(self, root, rule, seed):
        self.root = root
        self.rng = random.Random(seed)
        self.canvas = tk.Canvas(root, width=W * DOT, height=ROWS * DOT + PANEL, bg=PAPER, highlightthickness=0)
        self.canvas.pack()
        self.image = tk.PhotoImage(width=W, height=ROWS)
        self.shown = None
        self.case = 0
        self.speed = 3
        self.paused = False
        self.push = 0
        self.mode = "loom"
        self.loom = Loom(rule=rule)
        self.reading = self.run = None
        root.bind("<Key>", self.key)
        root.bind("<KeyRelease-Left>", lambda e: self.release(-1))
        root.bind("<KeyRelease-Right>", lambda e: self.release(1))
        self.tick()

    # -- input -----------------------------------------------------------
    def release(self, way):
        if self.push == way:
            self.push = 0

    def key(self, e):
        k = e.keysym.lower()
        if k in ("q", "escape"):
            self.root.destroy()
            return
        if k == "1":
            self.mode = "loom"
        elif k in ("2", "3"):
            self.mode, self.reading = "read", Reading(self.rng, hard=(k == "3"))
        elif k == "4":
            self.mode, self.run = "run", Run(self.rng, FAIR)
        elif k == "n" and self.mode == "read":
            self.reading = Reading(self.rng, hard=self.reading.seed == dot_seed())
        elif k == "n" and self.mode == "run":
            self.run = Run(self.rng, FAIR)
        elif k == "p":
            self.paused = not self.paused
        elif k == "up":
            self.speed = min(self.speed + 1, len(SPEEDS) - 1)
        elif k == "down":
            self.speed = max(self.speed - 1, 0)
        elif k in ("left", "right"):
            way = -1 if k == "left" else 1
            if self.mode == "run":
                self.push = way
            else:
                self.case = (self.case - way) % 8      # the panel runs 111 down to 000
        elif k == "space" and self.mode == "loom":
            self.loom.rule = flip(self.loom.rule, self.case)
        elif k == "space" and self.mode == "read" and not self.reading.solved():
            self.reading.flip(self.case)
        elif self.mode == "loom" and k == "d":
            self.loom.reseed(dot_seed())
        elif self.mode == "loom" and k == "s":
            self.loom.reseed(random_seed(self.rng))
        elif self.mode == "loom" and k == "e":
            self.loom.edge = WALL if self.loom.edge == WRAP else WRAP
        self.draw()

    # -- time ------------------------------------------------------------
    def tick(self):
        if not self.paused:
            if self.mode == "loom":
                self.loom.weave()
            elif self.mode == "run":
                self.run.row(self.push)
        self.draw()
        self.root.after(1000 // SPEEDS[self.speed], self.tick)

    # -- picture ---------------------------------------------------------
    def rows(self):
        if self.mode == "loom":
            return self.loom.cloth
        if self.mode == "run":
            return self.run.loom.cloth
        r = self.reading
        gap = [[0] * W for _ in range(ROWS - 2 * r.PIECE)]
        return r.target + gap + r.mine()

    def draw(self):
        rows = self.rows()
        rows = rows + [[0] * W for _ in range(ROWS - len(rows))]
        data = " ".join("{" + " ".join(INK if c else PAPER for c in row) + "}" for row in rows)
        self.image.put(data)
        self.shown = self.image.zoom(DOT)
        c = self.canvas
        c.delete("all")
        c.create_image(0, 0, image=self.shown, anchor="nw")
        if self.mode == "run":
            x, y = self.run.x * DOT, Run.SHUTTLE_ROW * DOT
            c.create_rectangle(x, y, x + DOT, y + DOT, fill=RED, outline=RED)
        self.panel()

    def panel(self):
        c, top = self.canvas, ROWS * DOT
        c.create_line(0, top, W * DOT, top, fill=DIM)
        rule = {"loom": self.loom.rule, "read": self.reading.guess if self.reading else 0,
                "run": self.run.loom.rule if self.run else 0}[self.mode]
        s = DOT * 2
        for n, case in enumerate(range(7, -1, -1)):          # 111 on the left, 000 on the right
            x, y = 16 + n * (s * 3 + 22), top + 18
            for k in range(3):
                on = (case >> (2 - k)) & 1
                c.create_rectangle(x + k * s, y, x + k * s + s - 2, y + s - 2, fill=INK if on else PAPER, outline=DIM)
            on = (rule >> case) & 1
            c.create_rectangle(x + s, y + s + 4, x + 2 * s - 2, y + 2 * s + 2, fill=INK if on else PAPER, outline=DIM)
            if case == self.case and self.mode != "run":
                c.create_rectangle(x - 5, y - 5, x + 3 * s + 3, y + 2 * s + 8, outline=RED, width=2)
        if self.mode == "loom":
            text = f"RULE {rule}\n{self.loom.edge.upper()}  {SPEEDS[self.speed]}/s"
        elif self.mode == "read":
            done = self.reading.solved()
            text = f"RULE {rule}\n" + (f"READ IN {self.reading.flips}" if done else f"FLIPS {self.reading.flips}")
        else:
            text = f"RULE {rule}\n{'ENDED ' if self.run.over else ''}{self.run.score}"
        c.create_text(W * DOT - 12, top + PANEL // 2, text=text, fill=INK, anchor="e", font=("Courier", 18, "bold"), justify="right")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--check", action="store_true", help="open no window: run every mode for a moment and stop")
    args = ap.parse_args()
    root = tk.Tk()
    root.title("Rule 30")
    game = Game(root, args.rule % 256, args.seed)
    if args.check:
        root.withdraw()

        class K:                                            # a pretend key press
            def __init__(self, keysym):
                self.keysym = keysym
        for k in "1 space Left space d s e 2 space Right space n 3 4 Left Right n p p Up Down".split():
            game.key(K(k))
            for _ in range(3):
                root.update()
        game.run.row(0)
        print("play.py: every mode drew")
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
