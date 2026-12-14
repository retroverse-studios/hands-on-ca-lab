"""The Loom, in the cycle-exact 6507, against its rule book.

    python3 tests/test_loom.py        (after make)

The room is driven by the joystick. Every time it finishes a row, the Python
room (sims/loom_model.py) weaves one too, and the two must agree: every dot
of the cloth and the panel, the row kept in memory, the rule, where the
weaving has reached. Then the three checks every room owes.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
from loom_model import LoomRoom     # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = LoomRoom()
r = []
wrong = []                              # the first few disagreements, in words
rows_checked = 0


def cart_row():
    return [(lab.z("LROW", n) >> (7 - b)) & 1 for n in range(12) for b in range(8)]


def compare(where):
    global rows_checked
    rows_checked += 1
    got = {p for p in lab.picture() if p[1] < 72}
    want = room.picture()
    bad = []
    if got != want:
        bad.append(f"picture: {len(got - want)} dots too many, {len(want - got)} missing, e.g. {sorted(got ^ want)[:4]}")
    if cart_row() != room.row:
        bad.append("the row in memory")
    for name, value in (("LRULE", room.rule), ("LY", room.y), ("LICON", room.icon)):
        if lab.z(name) != value:
            bad.append(f"{name} is {lab.z(name)}, not {value}")
    if lab.z("cur") != 79 - 71:
        bad.append(f"the cursor's row: cur is {lab.z('cur')}")
    if bad and len(wrong) < 6:
        wrong.append(f"{where}, row {room.gen}: " + "; ".join(bad))


def run(frames, where):
    """Some frames with the stick alone; the rule book weaves whenever the cartridge does."""
    for _ in range(frames):
        gen = lab.z("LGEN")
        lab.frame()
        if lab.z("LGEN") != gen:
            room.weave()
            compare(where)


def weave(n, where):
    """Run until the cartridge has finished n more rows, checking each."""
    for _ in range(n):
        gen = lab.z("LGEN")
        for _ in range(40):
            lab.frame()
            if lab.z("LGEN") != gen:
                break
        else:
            wrong.append(f"{where}: no row in 40 frames")
            return
        room.weave()
        compare(where)


def tap(stick="", fire=False):
    """One frame of a push, between rows, so cartridge and model take it at the same row."""
    for _ in range(40):
        if lab.z("LPH") == 0 and lab.z("LWAIT") >= 2 and lab.z("LFRESH") == 0:
            break
        run(1, "while waiting to push")
    lab.frame(stick, fire)
    if fire:
        room.flip()
    if stick == "R":
        room.move(1)
    if stick == "L":
        room.move(-1)
    if stick == "U":
        room.sow_dot()
    if stick == "D":
        room.sow_random(lab.z("LSEED") | (lab.z("LSEED", 1) << 8))
    run(1, "letting go")                # or the next push would not be a new one


def set_rule(rule):
    """As a player would: along the icons, firing on each answer that differs."""
    for _ in range(8):
        if ((room.rule ^ rule) >> (7 - room.icon)) & 1:
            tap(fire=True)
        if room.rule == rule:
            break
        tap("R")


def said(what, n=None):
    """Check and clear the list of disagreements."""
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
r.append((lab.text(0, G) == "    HANDS-ON CA LAB     " and lab.text(24, G).startswith("> THE LOOM"),
          f"the menu: {lab.text(0, G).strip()!r}, {lab.text(24, G).rstrip()!r}"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 1 and lab.text(0, G) == "        THE LOOM        " and lab.text(72, G) == "RANDOM. FIRE TO START   ",
          f"fire opens the Loom's help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
lab.frame(fire=True)
for _ in range(120):
    if lab.z("LFRESH") == 0 and lab.z("LST") == 1:
        break
    run(1, "the fresh start")
r.append((lab.z("LFRESH") == 0, "the fresh start finishes: cloth cleared, panel drawn"))

# -- Rule 30 from one dot, right round the screen ---------------------------
weave(70, "Rule 30")
said("Rule 30 from one dot, 70 rows, past the bottom and round to the top: every dot as the rule book has it")
run(8, "settling")
r.append((lab.text(72, G) == room.text() == "RULE 030    CHAOS       ", f"the text line: {lab.text(72, G)!r}"))

# -- the controls -------------------------------------------------------------
for _ in range(3):
    tap("R")
tap(fire=True)
weave(12, "a flip")
run(8, "settling")
r.append((room.rule == 14 and lab.z("LRULE") == 14 and lab.text(72, G) == room.text(),
          f"three right and fire turns over the answer for 100: Rule 30 becomes Rule 14: {lab.text(72, G).rstrip()!r}"))
said("and the cloth follows Rule 14 from the next row")

tap("L"); tap("L"); tap("L"); tap("L")
r.append((room.icon == 7 and lab.z("LICON") == 7, "left from the first icon goes round to the last"))
tap("R")
r.append((room.icon == 0 and lab.z("LICON") == 0, "and right from the last to the first"))

set_rule(90)
tap("U")
weave(70, "Rule 90")
run(8, "settling")
said("Rule 90 from a fresh dot, 70 rows")
r.append((lab.text(72, G) == room.text() == "RULE 090    TRIANGLES   ", f"its name: {lab.text(72, G)!r}"))

set_rule(110)
tap("D")
weave(70, "Rule 110")
said("Rule 110 from a random row, 70 rows: the shift register and the rule both as the rule book has them")
r.append((lab.z("LSEED") | (lab.z("LSEED", 1) << 8) == room.lfsr, "and the register left where the rule book leaves it"))

rng = random.Random(2026)
rules = [0, 255, 204, 51, 184] + [rng.randrange(256) for _ in range(12)]
for rule in rules:
    set_rule(rule)
    tap("D" if rule % 2 else "U")
    weave(14, f"Rule {rule}")
run(8, "settling")
said(f"{len(rules)} more rules, 14 rows each, from dots and random rows: {' '.join(map(str, rules))}")
r.append((lab.text(72, G) == room.text(), f"the text line keeps up: {lab.text(72, G).rstrip()!r}"))

# -- RESET and SELECT -----------------------------------------------------------
lab.frame(reset=True)
room.reset()
for _ in range(120):
    run(1, "after RESET")
    if lab.z("LFRESH") == 0:
        break
weave(20, "after RESET")
run(8, "settling")
said("RESET: Rule 30 from one dot on clear cloth again, 20 rows")
r.append((lab.text(72, G) == "RULE 030    CHAOS       ", "and the text line says so"))
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0 and lab.text(0, G) == "    HANDS-ON CA LAB     ", "SELECT goes back to the menu"))

r.append((rows_checked > 400, f"{rows_checked} rows compared in all"))
lab.finish(r)
report(r)
