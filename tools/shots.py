"""Pictures of the rooms, played from the cartridge in the 6507 model.

    python3 tools/shots.py            writes docs/img/*.png

The model draws no television picture, so these are the 96 by 80 dots of
the cartridge's picture memory, each dot four pixels square, in the kit's
green. The cursor is not in that memory and is not shown.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
from labtest import Lab         # noqa: E402
from PIL import Image           # noqa: E402

SCALE = 4
GREEN, BLACK = (104, 208, 96), (0, 0, 0)


def save(lab, name):
    img = Image.new("RGB", (96, 80), BLACK)
    for x, y in lab.picture():
        img.putpixel((x, y), GREEN)
    img = img.resize((96 * SCALE, 80 * SCALE), Image.NEAREST)
    path = os.path.join(ROOT, "docs", "img", name)
    img.save(path)
    print(path)


def tap(lab, stick="", fire=False, wait=8, reset=False):
    lab.frame(stick, fire, reset)
    lab.frames(wait)


def loom():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    save(lab, "menu.png")
    tap(lab, fire=True, wait=40)
    save(lab, "loom-help.png")
    tap(lab, fire=True, wait=4 * 62)
    save(lab, "loom-rule-30.png")
    # Rule 30 is 00011110; Rule 90 is 01011010: turn over the answers for 110 and 010.
    tap(lab, "R"); tap(lab, fire=True)
    for _ in range(4):
        tap(lab, "R")
    tap(lab, fire=True)
    tap(lab, "U", wait=4 * 60)
    save(lab, "loom-rule-90.png")


def ant():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    lab.press("D")
    lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "ant-help.png")
    tap(lab, fire=True, wait=60 * 6)
    save(lab, "ant-early.png")
    lab.frames(60 * 4)
    save(lab, "ant-tangle.png")
    lab.frames(60 * 8)
    save(lab, "ant-road.png")


def read():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "read-help.png")
    tap(lab, fire=True, wait=120)
    for _ in range(3):                  # a few answers on, so the bottom piece is not blank
        tap(lab, fire=True, wait=4)
        tap(lab, "R"); tap(lab, "R")
    lab.frames(120)
    save(lab, "read-puzzle.png")
    hidden, sym = lab.z("RHID"), lab.z
    for _ in range(16):                 # then solve it, as the test does
        icon = sym("LICON")
        if ((sym("LRULE") ^ hidden) >> (7 - icon)) & 1:
            tap(lab, fire=True, wait=4)
        if sym("LRULE") == hidden:
            break
        tap(lab, "R")
    lab.frames(160)
    save(lab, "read-solved.png")


def sand():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    for _ in range(3):
        lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "sand-help.png")
    tap(lab, fire=True, wait=60)
    save(lab, "sand-pile.png")
    for _ in range(600):                # hold fire for ten seconds
        lab.frame(fire=True)
    lab.frames(600)
    save(lab, "sand-after.png")
    tap(lab, reset=True, wait=60)       # a full pile, and one grain on it
    tap(lab, fire=True, wait=60 * 20)
    save(lab, "sand-full-sliding.png")
    lab.frames(60 * 40)
    save(lab, "sand-full-after.png")


def spark():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    for _ in range(4):
        lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "spark-help.png")
    tap(lab, fire=True, wait=50)
    save(lab, "spark-start.png")

    def gens():
        return int(f"{lab.z('BGEN', 1):02X}{lab.z('BGEN'):02X}")

    def whole():                        # stop between generations, when the picture is all of one
        g = gens()
        while gens() == g:
            lab.frame()

    while gens() < 12:
        lab.frame()
    whole()
    save(lab, "spark-12.png")
    start, n = gens(), lab.n
    while gens() < 120:
        lab.frame()
    whole()
    print(f"generations {start} to {gens()}: {(lab.n - n) / (gens() - start):.1f} frames each")
    save(lab, "spark-120.png")


def wire():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    for _ in range(5):
        lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "wire-help.png")

    def gens():
        return lab.z("WGEN") | (lab.z("WGEN", 1) << 8)

    def run_to(n):                      # stop between generations
        while gens() < n or lab.z("WPH") != 1:
            lab.frame()

    tap(lab, fire=True, wait=30)
    run_to(100)
    save(lab, "wire-clock.png")
    tap(lab, reset=True, wait=30)
    run_to(75)
    save(lab, "wire-diodes.png")


def forest():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    for _ in range(6):
        lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "forest-help.png")
    tap(lab, fire=True, wait=60)
    save(lab, "forest-start.png")

    def trees():
        return int(f"{lab.z('FTREES', 1):02X}{lab.z('FTREES'):02X}")

    def between():                      # not while a row is half drawn
        while lab.z("FPH") == 9:
            lab.frame()

    while trees() < 960:
        lab.frame()
    between()
    save(lab, "forest-full.png")
    tap(lab, fire=True, wait=1)
    g = lab.z("FGEN")
    while (lab.z("FGEN") - g) % 256 < 10:
        lab.frame()
    between()
    save(lab, "forest-burning.png")
    for _ in range(600):
        lab.frame()
    between()
    save(lab, "forest-after.png")


def music():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    for _ in range(7):
        lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "music-help.png")
    tap(lab, fire=True, wait=8 * 2 + 5)
    save(lab, "music-glider.png")
    tap(lab, reset=True, wait=8 * 8 + 5)
    save(lab, "music-blinkers.png")


def maze():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
    lab.frames(40)
    for _ in range(8):
        lab.press("D")
    tap(lab, fire=True, wait=40)
    save(lab, "maze-help.png")
    tap(lab, fire=True, wait=40)
    save(lab, "maze-seed.png")

    def gens():
        return int(f"{lab.z('BGEN', 1):02X}{lab.z('BGEN'):02X}")

    def run_to(n):                      # stop between generations
        while gens() < n or lab.z("BPH") > 2:
            lab.frame()

    run_to(20)
    save(lab, "maze-20.png")
    run_to(45)
    save(lab, "maze-45.png")
    run_to(95)
    save(lab, "maze-done.png")


if __name__ == "__main__":
    loom()
    spark()
    wire()
    forest()
    music()
    maze()
    sand()
    read()
    ant()
