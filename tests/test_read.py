"""Read the cloth, in the cycle-exact 6507, against its rule book.

    python3 tests/test_read.py        (after make)

The room is driven by the joystick. Whenever it has finished weaving, the
Python room (sims/read_model.py) must agree with it: every dot of both
pieces and the panel, the hidden rule, the player's rule, whether it is
solved, and the text line.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
from read_model import ReadRoom, EASY, HARD     # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = ReadRoom()
r = []
wrong = []
compared = 0
longest = 0                             # frames a weaving took


def register():
    return lab.z("LSEED") | (lab.z("LSEED", 1) << 8)


def settle(where):
    """Run until the cartridge has nothing left to weave or write, then compare."""
    global compared, longest
    for n in range(600):
        if lab.z("RPH") == 0 and lab.z("LFRESH") == 0 and lab.z("LDIRTY") == 0:
            break
        lab.frame()
    else:
        wrong.append(f"{where}: still weaving after 600 frames")
        return
    longest = max(longest, n)
    room.settle()
    compared += 1
    bad = []
    got = {p for p in lab.picture() if p[1] < 72}
    want = room.picture()
    if got != want:
        bad.append(f"picture: {len(got - want)} dots too many, {len(want - got)} missing, e.g. {sorted(got ^ want)[:3]}")
    for name, value in (("RHID", room.hidden), ("LRULE", room.guess), ("RSOLVED", int(room.solved)),
                        ("LICON", room.icon), ("RKIND", room.kind)):
        if lab.z(name) != value:
            bad.append(f"{name} is {lab.z(name)}, not {value}")
    if lab.text(72, G) != room.text():
        bad.append(f"text {lab.text(72, G)!r}, not {room.text()!r}")
    if bad and len(wrong) < 5:
        wrong.append(f"{where}: " + "; ".join(bad))


def tap(stick="", fire=False):
    lab.frame(stick, fire)
    if fire and room.solved:
        room.new(room.kind, register())
    elif fire:
        room.flip()
    if stick == "U":
        room.new(EASY, register())
    if stick == "D":
        room.new(HARD, register())
    if stick == "R":
        room.move(1)
    if stick == "L":
        room.move(-1)
    lab.frame()


def set_rule(rule, check_each=False):
    """As a player would: along the icons, firing on each answer that differs."""
    for _ in range(8):
        if ((room.guess ^ rule) >> (7 - room.icon)) & 1:
            tap(fire=True)
            if check_each:
                settle(f"after a flip to Rule {room.guess}")
        if room.guess == rule:
            break
        tap("R")


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
lab.press("D")
lab.frames(20)
r.append((lab.text(32, G).startswith("> READ THE CLOTH"), f"the menu's second room: {lab.text(32, G).rstrip()!r}"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 3 and lab.text(0, G) == "     READ THE CLOTH     " and lab.text(72, G) == "HARD ONE. FIRE TO START ",
          f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
room.new(EASY, register())
lab.frame()
settle("the first puzzle")
said(f"the first puzzle, from a random row: both pieces as the rule book has them (hidden Rule {room.hidden})")
r.append((lab.text(72, G) == "FLIPS 00    COPY THE TOP", f"the text line: {lab.text(72, G)!r}"))

# -- solve it ----------------------------------------------------------------
set_rule(room.hidden, check_each=True)
settle("solved")
said(f"turning over each answer that differs, checked after every flip, {room.flips} flips")
r.append((room.solved and lab.z("RSOLVED") == 1 and lab.text(72, G) == f"RULE {room.hidden:03d}    IN {room.flips:02d} FLIPS ",
          f"it is read: {lab.text(72, G)!r}"))

# -- the next, flips in a hurry, RESET -------------------------------------------
tap(fire=True)
settle("the next puzzle")
r.append((not room.solved and room.flips == 0 and lab.z("RFLIPS") == 0, f"fire, once it is read, gives the next (hidden Rule {room.hidden})"))
tap(fire=True); lab.frames(2); tap("R"); tap(fire=True); lab.frames(1); tap(fire=True); tap("R"); tap("R"); tap(fire=True)
settle("flips in a hurry")
said("four flips without waiting for the weaving: it starts again each time and ends right")
tap("L"); tap("L"); tap("L"); tap("L")
r.append((room.icon == 7 and lab.z("LICON") == 7, "left goes round from the first icon to the last"))
hidden = room.hidden
lab.frame(reset=True)
room.reset()
lab.frame()
settle("after RESET")
said("RESET: the same puzzle, every answer off, no flips")
r.append((room.hidden == hidden and lab.z("RHID") == hidden and lab.z("RFLIPS") == 0, "and it is the same hidden rule"))

# -- hard puzzles ------------------------------------------------------------------
passed = other = 0
for n in range(60):
    tap("D")
    settle(f"hard puzzle {n + 1}")
    passed += room.passed
    same = [x for x in room.same_cloth() if x != room.hidden]
    if same and not other:
        set_rule(same[0])
        settle("a different rule, the same cloth")
        if room.solved and lab.z("RSOLVED") == 1 and room.guess != room.hidden:
            other = (room.hidden, room.guess)
    if passed and other and n >= 7:
        break
said(f"{n + 1} puzzles from one dot")
r.append((bool(other), f"a different rule that weaves the same cloth counts: hidden Rule {other and other[0]}, read as Rule {other and other[1]}"))
r.append((passed > 0, f"{passed} puzzles that all answers off would solve were passed over"))

tap("U")
settle("an easy one again")
said("up: a puzzle from a random row again")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0, "SELECT goes back to the menu"))

r.append((compared > 15, f"{compared} finished weavings compared; the longest took {longest} frames, {longest / 60:.1f} seconds"))
lab.finish(r)
report(r)
