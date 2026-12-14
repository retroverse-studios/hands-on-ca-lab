"""Write the cartridge's tables from the rooms' models.

    python3 tools/make_tables.py build/gen

help.inc       every room's help page, for the data slice
loom_tab.inc   the Loom's panel picture and its rules' names
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "sims"))
import loom_model  # noqa: E402
import sand_model  # noqa: E402
import wire_model  # noqa: E402
import music_model  # noqa: E402

# A help page: the picture row of each of seven lines, then the lines, 24 characters each.
HELP = [
    ("Loom", (0, 16, 24, 32, 48, 56, 72), [
        "        THE LOOM        ",
        "3 CELLS ABOVE DECIDE THE",
        "CELL BELOW. 8 CASES, 8  ",
        "ANSWERS: THAT IS A RULE ",
        "STICK PICKS A CASE. FIRE",
        "FLIPS IT. UP DOT, DOWN  ",
        "RANDOM. FIRE TO START   ",
    ]),
    ("Ant", (0, 16, 24, 32, 40, 48, 72), [
        "        THE ANT         ",
        "AN ANT WALKS ON DOTS. ON",
        "A DARK DOT IT TURNS     ",
        "RIGHT, ON A LIT DOT LEFT",
        "IT FLIPS THE DOT AND    ",
        "STEPS ON. WAIT FOR 10000",
        "STEPS. FIRE TO START    ",
    ]),
    ("Read", (0, 16, 24, 32, 40, 48, 72), [
        "     READ THE CLOTH     ",
        "A HIDDEN RULE WOVE THE  ",
        "TOP PIECE. SET THE 8    ",
        "ANSWERS UNTIL YOUR PIECE",
        "BELOW IS THE SAME. FIRE ",
        "FLIPS. UP: NEW. DOWN: A ",
        "HARD ONE. FIRE TO START ",
    ]),
    ("Sand", (0, 16, 24, 32, 40, 48, 72), [
        "      THE SANDPILE      ",
        "A CELL WITH 4 GRAINS    ",
        "TOPPLES: ONE GRAIN TO   ",
        "EACH NEIGHBOUR. THEY MAY",
        "TOPPLE TOO. FIRE DROPS A",
        "GRAIN. RESET: A NEW PILE",
        "FIRE TO START           ",
    ]),
    ("Spark", (0, 16, 24, 32, 40, 48, 72), [
        "         SPARKS         ",
        "A DARK CELL LIGHTS IF 2 ",
        "OF ITS 8 NEIGHBOURS ARE ",
        "LIT. LIT CELLS FADE, AND",
        "FADED CELLS GO DARK. SO ",
        "NOTHING CAN SIT STILL.  ",
        "FIRE TO START           ",
    ]),
    ("Wire", (0, 16, 24, 32, 40, 48, 72), [
        "          WIRE          ",
        "A SPARK RUNS ALONG WIRE.",
        "WIRE LIGHTS IF 1 OR 2 OF",
        "ITS NEIGHBOURS ARE LIT. ",
        "FIRE: WIRE, SPARK, NONE.",
        "RESET: THE NEXT BOARD   ",
        "FIRE TO START           ",
    ]),
    ("Forest", (0, 16, 24, 32, 40, 48, 72), [
        "      FOREST FIRE       ",
        "FIRE SPREADS FROM A TREE",
        "TO THE TREES BESIDE IT. ",
        "NEW TREES KEEP GROWING. ",
        "STRIKE EARLY, THEN LATE:",
        "WHAT CHANGES?           ",
        "FIRE TO START           ",
    ]),
    ("Music", (0, 16, 24, 32, 40, 48, 72), [
        "       MUSIC BOX        ",
        "LIFE IS THE SCORE. A BAR",
        "SWEEPS ACROSS AND PLAYS ",
        "EACH CELL IT MEETS: HIGH",
        "ROWS ARE HIGH NOTES.    ",
        "THEN LIFE MOVES ON ONE. ",
        "FIRE TO START           ",
    ]),
    ("Maze", (0, 16, 24, 32, 40, 48, 72), [
        "      GROWING MAZE      ",
        "LIFE WITH ONE CHANGE: A ",
        "CELL LIVES ON WITH 1 TO ",
        "5 NEIGHBOURS, NOT 2 OR  ",
        "3. FOUR CELLS GROW INTO ",
        "A MAZE, AND THEN STOP.  ",
        "FIRE TO START           ",
    ]),
]


def text(s):
    assert all(32 <= ord(c) <= 95 for c in s), s
    return '        .byte "' + s + '"\n'


def help_inc():
    out = "; Help pages, in the data slice. Made by tools/make_tables.py: do not edit.\n"
    out += "HelpLo  .byte " + ", ".join(f"<Help{n}" for n, _, _ in HELP) + "\n"
    out += "HelpHi  .byte " + ", ".join(f">Help{n}" for n, _, _ in HELP) + "\n"
    for name, rows, lines in HELP:
        assert len(rows) == 7 and len(lines) == 7, name
        out += f"\nHelp{name}\n        .byte " + ", ".join(map(str, rows)) + "\n"
        for line in lines:
            assert len(line) == 24, (name, line, len(line))
            out += text(line)
    return out


def loom_inc():
    out = "; The Loom's tables. Made by tools/make_tables.py from sims/loom_model.py: do not edit.\n"
    dots = loom_model.panel()
    out += "; The panel, rows 64 to 70, twelve bytes a row, answers' middles dark.\nLoomIcons\n"
    for y in range(loom_model.ICON_ROW, loom_model.ICON_ROW + 7):
        row = [sum(0x80 >> b for b in range(8) if (n * 8 + b, y) in dots) for n in range(12)]
        out += "        .byte " + ",".join(f"${b:02X}" for b in row) + "\n"
    out += "LoomX   .byte " + ",".join(str(loom_model.icon_x(i)) for i in range(8)) + "   ; the middle of each icon\n"
    out += "LoomMask .byte $80,$40,$20,$10,$08,$04,$02,$01          ; the rule's bit for each icon\n"
    names = sorted(loom_model.NAMES.items())
    out += f"LOOM_NAMES = {len(names)}\n"
    out += "LoomNameRule .byte " + ",".join(str(r) for r, _ in names) + "\n"
    out += "LoomNameLo .byte " + ",".join(f"<LoomN{i}" for i in range(len(names) + 1)) + "\n"
    out += "LoomNameHi .byte " + ",".join(f">LoomN{i}" for i in range(len(names) + 1)) + "\n"
    for i, (_, n) in enumerate(names):
        out += f"LoomN{i}" + text(f"{n:<12}")[7:]
    out += f"LoomN{len(names)}" + text(" " * 12)[7:]
    return out


def sand_inc():
    out = "; The Sandpile's tables. Made by tools/make_tables.py from sims/sand_model.py: do not edit.\n"
    out += "; A cell is two dots by two. For the cell's place in its byte, 0 to 3:\n"
    out += "SNotPair .byte " + ",".join(f"${0xFF ^ (0xC0 >> (2 * s)):02X}" for s in range(4)) + "   ; everything but its two dots\n"
    for name, (a, b) in (("STopPat", (0, 1)), ("SBotPat", (2, 3))):
        out += f"{name}  ; grains times 4, plus the place: the dots lit on that row\n"
        for n in range(5):
            d = sand_model.DOTS[n]
            out += "        .byte " + ",".join(f"${((d[a] * 0x80 | d[b] * 0x40) >> (2 * s)):02X}" for s in range(4)) + "\n"
    return out


def wire_inc():
    """Wire's built-in boards: sims/wire_model.py's."""
    def row(bs):
        return "        .byte " + ",".join(f"${b:02X}" for b in bs)
    out = ["; Generated by tools/make_tables.py from sims/wire_model.py. Do not edit.", ""]
    starts, sparks_all = [], []
    for i, (wire, sparks) in enumerate(wire_model.tables()):
        out.append(f"; Board {i}'s wire: six bytes a row, 32 rows.")
        out.append(f"WireTab{i}")
        out += [row(r) for r in wire]
        starts.append(len(sparks_all))
        for y, heads, tails in sparks:
            sparks_all += [y] + heads + tails
        sparks_all.append(0xFF)
    starts.append(len(sparks_all))              # the empty board: no sparks
    sparks_all.append(0xFF)
    out += ["", "; Each board's sparks: a row, six bytes of heads, six of tails; $FF ends a board's.", "WireSparks"]
    out += [row(sparks_all[i:i + 13]) for i in range(0, len(sparks_all), 13)]
    out += ["; Where each board's sparks start in that list.", "WireSparkAt " + row(starts).strip()]
    out += ["; The boards' names.", "WireNames"]
    out += [f'        .byte "{n}"' for n in wire_model.NAMES]
    return "\n".join(out) + "\n"


def music_inc():
    """The Music box's tables: sims/music_model.py's boards and notes."""
    m = music_model

    def row(bs):
        return "        .byte " + ",".join(f"${b:02X}" for b in bs)
    pats = []
    for n in range(16):                         # four cells, the first in bit 3: 24 dots, 5 lit and 1 dark a cell
        bits = 0
        for k in range(4):
            if n & (8 >> k):
                bits |= 0b111110 << (18 - 6 * k)
        pats.append(((bits >> 16) & 255, (bits >> 8) & 255, bits & 255))
    out = ["; Generated by tools/make_tables.py from sims/music_model.py. Do not edit.", "",
           "; Four cells as 24 dots: the first, second and third byte."]
    for i in range(3):
        out.append(f"MusicPat{i} " + row([p[i] for p in pats]).strip())
    out += ["; The bar beside each column of cells: its strip of the picture, and its dot there.",
            "MusicBarStrip " + row([(6 * c + 5) >> 3 for c in range(m.W)]).strip(),
            "MusicBarMask " + row([0x80 >> ((6 * c + 5) & 7) for c in range(m.W)]).strip(),
            "; Each row's note, top row first: the tone (AUDC) and the pitch (AUDF). " + " ".join(n[2] for n in m.NOTES),
            "MusicNoteC " + row([n[0] for n in m.NOTES]).strip(),
            "MusicNoteF " + row([n[1] for n in m.NOTES]).strip(),
            "; The boards: sixteen bytes each, two a row.", "MusicPats"]
    out += [row(m.pack(m.pattern(k))) for k in range(len(m.PATTERNS))]
    out += ["; Their names.", "MusicNames"] + [f'        .byte "{n}"' for n in m.NAMES]
    return "\n".join(out) + "\n"


def main():
    gen = sys.argv[1]
    os.makedirs(gen, exist_ok=True)
    for name, body in (("help.inc", help_inc()), ("loom_tab.inc", loom_inc()), ("sand_tab.inc", sand_inc()), ("wire_tab.inc", wire_inc()), ("music_tab.inc", music_inc())):
        with open(os.path.join(gen, name), "w") as f:
            f.write(body)


if __name__ == "__main__":
    main()
