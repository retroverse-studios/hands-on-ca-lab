"""Music box, in the cycle-exact 6507, against its rule book.

    python3 tests/test_music.py        (after make)

Every frame the cartridge's cells, bar and generation must be the Python
room's, and the six sound registers must hold what the rule book says the
bar has just played, fading by one a frame. Whenever the cartridge has
caught up with its drawing, every dot must match too.

The test cannot hear. It shows what was sent to the sound chip.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
from vcs import TIA_REG             # noqa: E402
import music_model as mm            # noqa: E402

lab = Lab(os.path.join(ROOT, "build", "hands-on-ca-lab.bin"), os.path.join(ROOT, "build", "hands-on-ca-lab.sym"))
room = mm.MusicRoom()
room.kind = -1                          # the cartridge's first board comes with the first fire
r = []
wrong = []
frames_checked = pictures = notes = chords = rests = 0
heard = []                              # every column played: its note names
step_frames = []
vol = [0, 0]                            # what each voice's volume should be
voice = [None, None]                    # and its tone and pitch
since = 0
waits = 0


def reg(name):
    return lab.m.tia[TIA_REG[name]]


def col():
    c = lab.z("MCOL")
    return -1 if c == 255 else c


def gens():
    return lab.z("MGEN") | (lab.z("MGEN", 1) << 8)


def check(where):
    global frames_checked, pictures
    frames_checked += 1
    bad = []
    got = [lab.z("MCELL", i) for i in range(16)]
    if got != mm.pack(room.cells):
        bad.append("the cells differ")
    for name, value in (("MCX", room.x), ("MCY", room.y), ("MKIND", room.kind)):
        if lab.z(name) != value:
            bad.append(f"{name} is {lab.z(name)}, not {value}")
    if (col(), gens()) != (room.col, room.gen):
        bad.append(f"column {col()} of generation {gens()}, not {room.col} of {room.gen}")
    for v in (0, 1):
        if reg(f"AUDV{v}") != vol[v]:
            bad.append(f"voice {v} at volume {reg(f'AUDV{v}')}, not {vol[v]}")
        if vol[v] and (reg(f"AUDC{v}"), reg(f"AUDF{v}")) != voice[v]:
            bad.append(f"voice {v} plays {(reg(f'AUDC{v}'), reg(f'AUDF{v}'))}, not {voice[v]}")
    idle = lab.z("MDIRTY") == 0 and lab.z("MBDRAWN") == lab.z("MCOL") and lab.z("MTXT") == 0
    if idle:
        pictures += 1
        pic = lab.picture(rows=64)
        if pic != room.picture():
            bad.append(f"picture: {len(pic - room.picture())} dots too many, {len(room.picture() - pic)} missing")
    if bad and len(wrong) < 4:
        wrong.append(f"{where}, generation {room.gen}, column {room.col}: " + "; ".join(bad[:4]))


def frame(stick="", fire=False, where="", moved=True):
    """One frame. Returns True if the bar moved in it."""
    global notes, chords, rests, since, waits
    before = (col(), gens())
    lab.frame(stick, fire)
    if fire:
        room.fire()
    if moved:
        room.move(stick)
    else:                                       # a held stick: go where the cartridge went
        while room.x > lab.z("MCX"):
            room.move("L")
    for v in (0, 1):
        vol[v] = max(0, vol[v] - 1)
    since += 1
    stepped = (col(), gens()) != before
    if stepped:
        step_frames.append(since)
        waits += since > mm.TEMPO
        since = 0
        played = room.advance()
        if played is None:
            rests += 1
            heard.append("--")
        else:
            low, high = played
            vol[0], voice[0] = mm.VOLUME, mm.NOTES[low][:2]
            if high != low:
                vol[1], voice[1] = mm.VOLUME, mm.NOTES[high][:2]
                chords += 1
                heard.append(mm.NOTES[low][2] + "+" + mm.NOTES[high][2])
            else:
                vol[1] = 0
                notes += 1
                heard.append(mm.NOTES[low][2])
    check(where)
    return stepped


def run(n, where):
    for _ in range(n):
        frame(where=where)


def go(stick, n, where="moving the cursor"):
    for _ in range(n):
        frame(stick, where=where)
        frame(where=where)


def go_to(x, y):
    go("R" if x > room.x else "L", abs(x - room.x))
    go("D" if y > room.y else "U", abs(y - room.y))


def fresh(where):
    global since
    room.fresh()
    vol[0] = vol[1] = 0
    since = 0
    check(where)


def said(what):
    ok = not wrong
    r.append((ok, what if ok else what + " -- " + " | ".join(wrong)))
    wrong.clear()


# -- into the room ----------------------------------------------------------
lab.frames(40)
for _ in range(7):
    lab.press("D")
lab.frames(30)
r.append((lab.z("msel") == 7, "the menu's eighth room"))
lab.press(fire=True)
lab.frames(40)
r.append((lab.z("room") == 8 and lab.text(0, G) == "       MUSIC BOX        " and lab.text(72, G) == "FIRE TO START           ",
          f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(72, G).strip()!r}"))
r.append((reg("AUDV0") == 0 and reg("AUDV1") == 0, "and it is silent"))
lab.frame(fire=True)
fresh("the glider as laid")

# -- the glider ----------------------------------------------------------------
run(mm.TEMPO * mm.W, "the glider's first bar")
first = " ".join(heard[:mm.W]).rstrip(" -")
said(f"the glider's first bar, every frame checked: {first}")
r.append((lab.text(64, G) == mm.NAMES[0] and lab.text(72, G) == mm.KNOB, f"its name and the knob line: {lab.text(64, G).rstrip()!r}, {lab.text(72, G).rstrip()!r}"))
r.append((heard[:3] == ["D5", "D5+G5", "D5+E5"] and room.col == 15, "one cell is one voice; two or three cells are the lowest and the highest"))
# a note fades by one a frame
while not (frame(where="the second bar") and vol[0] == mm.VOLUME):
    pass
fade = [reg("AUDV0")]
for _ in range(mm.TEMPO - 1):
    frame(where="the second bar")
    fade.append(reg("AUDV0"))
r.append((room.gen == 1 and fade == list(range(mm.VOLUME, mm.VOLUME - mm.TEMPO, -1)), f"after the last column Life moves on; a note fades {fade}"))
run(mm.TEMPO * mm.W * 8, "eight more bars of the glider")
said(f"eight more bars: generation {room.gen}")
r.append((set(step_frames[1:]) == {mm.TEMPO}, f"the bar moves every {mm.TEMPO} frames, {60 / mm.TEMPO:.1f} columns a second, and never waits"))
silent = 0
while vol[0] or vol[1] or room.col < 6:
    frame(where="letting the notes die")
for _ in range(3):
    frame(where="letting the notes die")
    silent += reg("AUDV0") == 0 and reg("AUDV1") == 0
r.append((silent == 3, "past the glider's columns both voices fade to nothing"))

# -- the cursor and fire -----------------------------------------------------------
go("L", 18); go("U", 9)
r.append(((room.x, room.y) == (0, 0) and lab.z("MCX") == 0, "the cursor stops at the top left corner"))
frame(fire=True, where="a cell in the corner")
frame(where="a cell in the corner")
go("R", 18); go("D", 9)
r.append(((room.x, room.y) == (15, 7) and lab.z("MCX") == 15 and lab.z("MCY") == 7, "and at the bottom right"))
frame(fire=True, where="a cell in the corner")
run(mm.TEMPO * mm.W * 3, "after two cells put in the corners")
said("fire puts a cell in each corner, and three bars after that")
x0 = room.x
for _ in range(16):
    frame("L", moved=False, where="holding the stick")
moved = x0 - room.x
frame(where="letting go")
r.append((4 <= moved <= 5, f"the stick held for 16 frames moves the cursor {moved} cells"))
# fire just before the bar ends: the next generation must be worked out again
while not (room.col == 15 and since == mm.TEMPO - 1):
    frame(where="waiting for the end of the bar")
w0 = waits
frame(fire=True, where="fire on the bar's last frame")
run(mm.TEMPO * 4, "fire on the bar's last frame")
said(f"fire on the last frame of a bar: the bar waits {step_frames[-4] - mm.TEMPO} frames more for the new generation, and it is the right one")
r.append((waits == w0 + 1, "it waited once"))

# -- the other boards ------------------------------------------------------------------
lab.frame(reset=True)
fresh("three blinkers")
h0 = len(heard)
run(mm.TEMPO * mm.W * 4, "three blinkers")
bars = [" ".join(heard[h0 + i * mm.W:h0 + (i + 1) * mm.W]) for i in range(4)]
said(f"RESET: {lab.text(64, G).rstrip()!r}, four bars")
r.append((bars[0] == bars[2] and bars[1] == bars[3] and bars[0] != bars[1], "its tune is two bars long: " + bars[0].replace(" --", "").replace("-- ", "") + " | " + bars[1].replace(" --", "").replace("-- ", "")))
lab.frame(reset=True)
fresh("five cells")
run(mm.TEMPO * mm.W * 24, "five cells")
said(f"RESET: {lab.text(64, G).rstrip()!r}, 24 bars, to generation {room.gen}")
lab.frame(reset=True)
fresh("an empty box")
run(mm.TEMPO * mm.W, "an empty box")
r.append((not any(any(row) for row in room.cells) and reg("AUDV0") == 0 and reg("AUDV1") == 0 and lab.text(64, G) == mm.NAMES[3],
          f"RESET: {lab.text(64, G).rstrip()!r}: no cells, no sound, and the bar still goes round"))
# draw a blinker and hear it
go_to(4, 3)
for _ in range(3):
    frame(fire=True, where="drawing a blinker")
    go("R", 1, "drawing a blinker")
run(mm.TEMPO * mm.W * 3, "a blinker drawn by hand")
said("three cells drawn in a row there, and three bars")
lab.frame(reset=True)
fresh("the glider again")
run(mm.TEMPO * 6, "the glider again")
said("RESET a fourth time: the glider again")
lab.press(select=True)
lab.frames(40)
r.append((lab.z("room") == 0 and reg("AUDV0") == 0 and reg("AUDV1") == 0, "SELECT goes back to the menu, and the menu is silent"))
r.append((frames_checked > 3000 and pictures > 1500 and notes > 50 and chords > 50,
          f"{frames_checked} frames checked, the picture in {pictures} of them; {notes} single notes, {chords} pairs and {rests} silent columns played"))
lab.finish(r)
report(r)
