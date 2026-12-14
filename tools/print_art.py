#!/usr/bin/env python3
"""The things to print: the box, the cartridge labels and the manual.

    python3 tools/print_art.py        (or: make print)

Each is a page of HTML in build/print/, set in the landing page's type and
colours, and turned into a PDF to print and a PNG to look at by headless
Chrome. The method is Dot & Dash's. The painting is art/box.png
(art/README.md); the screens are docs/img's; the manual is MANUAL.md.

Writes print/. Needs Google Chrome ($CHROME) and the Python markdown
package. The fonts come from Google Fonts, so Chrome needs the network.

Sizes, in inches:
  box         5 5/8 by 7 1/2, front and back, as two pages
  label       3.4 by 2.75, with an eighth to bleed on every side
  end label   3.0 by 0.65
  manual      5 1/2 by 8 1/2
"""
import os, re, shutil, subprocess, sys

import markdown
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "print")
DOWN = os.path.join(ROOT, "print")
NAME = "hands-on-ca-lab"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,600;0,800;1,400&family=JetBrains+Mono:wght@400;700&display=swap">
<style>
:root {{ --bg:#08080c; --panel:#12121c; --line:#2a2a3c; --ink:#ecece6; --dim:#9a9aa8;
  --dot:#6fd26f; --hot:#f0a040; --ember:#e8603c; --deep:#2a6a4a;
  --mono:'JetBrains Mono', ui-monospace, Menlo, monospace; --sans:'Inter', system-ui, sans-serif; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html, body {{ background:var(--bg); color:var(--ink); font-family:var(--sans);
  -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
@page {{ size:{w}in {h}in; margin:0; }}
.page {{ width:{w}in; height:{h}in; position:relative; overflow:hidden; break-after:page; background:var(--bg); }}
h1 {{ font:800 1em/.92 var(--sans); text-transform:uppercase; letter-spacing:-.02em; }}
.caps {{ font:700 1em/1.3 var(--mono); letter-spacing:.22em; text-transform:uppercase; }}
.rules {{ display:block; background:linear-gradient(var(--deep) 0 21%, transparent 21% 39%, var(--hot) 39% 60%, transparent 60% 78%, var(--ember) 78%); }}
{css}
</style></head><body>
"""

BOX_CSS = """
.front .art { position:absolute; inset:0; background:url(box.png) center 100% / cover no-repeat; }
.front .shade { position:absolute; left:0; right:0; top:0; height:2.9in;
  background:linear-gradient(#08080c 0, #08080cf2 52%, #08080c00 100%); }
.front .foot { position:absolute; left:0; right:0; bottom:0; height:1.0in; background:linear-gradient(#08080c00 0, #08080cf5 62%); }
.front .brand { position:absolute; left:.4in; right:.4in; top:.34in; display:flex; justify-content:space-between; font-size:7.5px; color:var(--dim); }
.front h1 { position:absolute; left:.38in; top:.6in; font-size:66px; text-shadow:0 .03in .2in #000; }
.front h1 em { font-style:normal; color:var(--dot); }
.front .rules { position:absolute; left:.4in; right:.4in; top:1.98in; height:.17in; }
.front .tag { position:absolute; left:.4in; top:2.24in; font:italic 400 15px/1.3 var(--sans); }
.front .foot div { position:absolute; left:.4in; right:.4in; bottom:.3in; display:flex; justify-content:space-between; font-size:7px; }
.front .foot span:last-child { color:var(--dim); }

.back { padding:.42in .4in; }
.back h1 { font-size:27px; }
.back h1 em { font-style:normal; color:var(--dot); }
.back .rules { height:.11in; margin:.1in 0 .14in; }
.back .lead { font:600 14px/1.38 var(--sans); color:var(--hot); margin-bottom:.1in; }
.back p { font:400 10.6px/1.5 var(--sans); margin-bottom:.08in; }
.back .shots { display:grid; grid-template-columns:repeat(3,1fr); gap:.12in; margin:.14in 0 .04in; }
.back .shots img { width:100%; display:block; border:1px solid var(--line); image-rendering:pixelated; background:#000; }
.back .shots span { display:block; font:400 7px/1.35 var(--mono); letter-spacing:.08em; text-transform:uppercase; color:var(--dim); margin-top:.04in; }
.back ul { list-style:none; margin:.14in 0; display:grid; grid-template-columns:1fr 1fr 1fr; gap:.05in .14in; }
.back li { font:600 9.4px/1.35 var(--sans); padding-left:.15in; position:relative; }
.back li::before { content:""; position:absolute; left:0; top:.04in; width:.075in; height:.075in; background:var(--dot); }
.back .spec { position:absolute; left:.4in; right:.4in; bottom:.98in; border-top:1px solid var(--line); border-bottom:1px solid var(--line);
  padding:.09in 0; display:flex; justify-content:space-between; font-size:6.6px; color:var(--hot); }
.back .small { position:absolute; left:.4in; right:.4in; bottom:.32in; font:400 7.3px/1.5 var(--sans); color:var(--dim); }
.back .small b { color:var(--ink); }
"""

LABEL_CSS = """
.front .art { position:absolute; left:0; right:0; top:.92in; bottom:0; background:url(box.png) center 52% / cover no-repeat; }
.front .fade { position:absolute; left:0; right:0; bottom:0; height:.7in; background:linear-gradient(#08080c00, #08080cf2 70%); }
.front h1 { position:absolute; left:.28in; top:.3in; font-size:25px; }
.front h1 em { font-style:normal; color:var(--dot); }
.front .brand { position:absolute; right:.28in; top:.31in; font-size:5px; color:var(--dim); text-align:right; line-height:1.7; }
.front .rules { position:absolute; left:0; right:0; top:.8in; height:.12in; }
.front .foot { position:absolute; left:.28in; right:.28in; bottom:.24in; display:flex; justify-content:space-between; font-size:5.8px; }
.end h1 { position:absolute; left:.2in; top:.22in; font-size:17px; }
.end h1 em { font-style:normal; color:var(--dot); }
.end .brand { position:absolute; right:.2in; top:.3in; font-size:4.6px; color:var(--dim); }
.end .rules { position:absolute; left:0; right:0; top:0; height:.07in; }
"""

MANUAL_CSS = """
html, body { background:#fff; color:#15151c; }
@page { size:5.5in 8.5in; margin:.6in .55in .65in; }
@page cover { margin:0; }
.cover { page:cover; width:5.5in; height:8.5in; position:relative; overflow:hidden; break-after:page; background:var(--bg); color:var(--ink); }
.cover .art { position:absolute; inset:0; background:url(box.png) center 100% / cover no-repeat; }
.cover .shade { position:absolute; left:0; right:0; top:0; height:3.4in; background:linear-gradient(#08080c 0, #08080cf2 50%, #08080c00 100%); }
.cover .foot { position:absolute; left:0; right:0; bottom:0; height:1.1in; background:linear-gradient(#08080c00 0, #08080cf5 62%); }
.cover .brand { position:absolute; left:.45in; top:.45in; font-size:7.5px; color:var(--dim); }
.cover h1 { position:absolute; left:.43in; top:.75in; font-size:62px; }
.cover h1 em { font-style:normal; color:var(--dot); }
.cover .rules { position:absolute; left:.45in; right:.45in; top:2.08in; height:.17in; }
.cover .tag { position:absolute; left:.45in; top:2.36in; font:700 11px/1.3 var(--mono); letter-spacing:.3em; text-transform:uppercase; color:var(--hot); }
.cover .foot div { position:absolute; left:.45in; right:.45in; bottom:.4in; font-size:7px; color:var(--ink); }
.body { font:400 10.2px/1.52 var(--sans); }
.body h1 { display:none; }
.body h2 { font:800 17px/1.15 var(--sans); letter-spacing:-.01em; margin:.26in 0 .08in; padding-top:.07in; border-top:.05in solid var(--deep); break-after:avoid; }
.body h2:first-of-type { margin-top:0; }
.body h3 { font:800 13.5px/1.2 var(--sans); margin:.22in 0 .03in; break-after:avoid; }
.body p { margin:0 0 .075in; }
.body em { color:#444; }
.body h3 + p em { font:italic 400 10.5px/1.4 var(--sans); color:#a05a10; }
.body ul { margin:0 0 .08in .18in; }
.body li { margin-bottom:.03in; }
.body table { border-collapse:collapse; width:100%; margin:.06in 0 .12in; font-size:9px; break-inside:avoid; }
.body th, .body td { text-align:left; vertical-align:top; padding:.035in .06in .035in 0; border-bottom:1px solid #d5d5dc; }
.body th { font:700 7.5px/1.4 var(--mono); letter-spacing:.12em; text-transform:uppercase; color:#666; }
.body code { font:400 9px var(--mono); background:#f0f0f3; padding:0 .03in; }
.body a { color:#15151c; text-decoration:none; border-bottom:1px solid #bbb; }
.body .shot { float:right; width:1.55in; margin:.03in 0 .06in .14in; border:1px solid #15151c; image-rendering:pixelated; background:#000; }
.body .room { clear:both; }
.body .room p { orphans:3; widows:3; }
"""

TITLE = "Hands-on <em>CA</em> Lab"
ROOM_SHOTS = ["loom-rule-30", "read-puzzle", "ant-road", "sand-full-after", "spark-12", "wire-diodes",
              "forest-burning", "music-blinkers", "maze-done"]


def page(name, title, w, h, css, body):
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(HEAD.format(title=title, w=w, h=h, css=css) + body + "\n</body></html>\n")


def box():
    body = f"""<div class="page front">
  <div class="art"></div><div class="shade"></div>
  <div class="brand caps"><span>RetroVerse Studios</span><span>For the Atari 2600</span></div>
  <h1>Hands-on<br><em>CA</em> Lab</h1>
  <span class="rules"></span>
  <p class="tag">Small rules. Things nobody told them to do.</p>
  <div class="foot"><div class="caps"><span>Nine rooms of cellular automata &middot; 32K</span><span>Not made or endorsed by Atari</span></div></div>
</div>
<div class="page back">
  <h1>{TITLE}</h1>
  <span class="rules"></span>
  <p class="lead">A grid of cells, and a rule a child could follow. Then cloth with no pattern in it, an ant that builds a road, and a forest that burns in patches or all at once.</p>
  <p>The painting on the front is how a simple rule feels when it surprises you. These are what it looks like: nine rooms of green dots for the Atari 2600, each one a famous cellular automaton to poke at with a joystick. Push the stick and see what happens.</p>
  <p>There is no processor in the cartridge. The console's own 6507, from 1977, works out every cell.</p>
  <div class="shots">
    <div><img src="loom-rule-90.png" alt=""><span>The Loom: Rule 90's cloth.</span></div>
    <div><img src="sand-full-after.png" alt=""><span>The Sandpile: one grain, 5,984 topples.</span></div>
    <div><img src="maze-done.png" alt=""><span>Growing maze: this was four cells.</span></div>
  </div>
  <ul>
    <li>The Loom</li><li>Read the cloth</li><li>The Ant</li>
    <li>The Sandpile</li><li>Sparks</li><li>Wire</li>
    <li>Forest fire</li><li>Music box</li><li>Growing maze</li>
  </ul>
  <div class="spec caps"><span>One player</span><span>Joystick</span><span>32K cartridge, type 3E</span><span>No extra processor</span></div>
  <p class="small"><b>hands-on-ca.retroverse.studio</b> has the cartridge to play in a browser, and the manual.
  Made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The repository's AI-USE.md says how.
  The rules are other people's: the manual names them. Atari and Atari 2600 are trademarks of their owner, which has no part in this.</p>
</div>"""
    page("box", "Hands-on CA Lab: the box", 5.625, 7.5, BOX_CSS, body)


def label():
    body = f"""<div class="page front">
  <div class="art"></div><div class="fade"></div>
  <h1>{TITLE}</h1>
  <div class="brand caps">RetroVerse<br>Studios</div>
  <span class="rules"></span>
  <div class="foot caps"><span>Nine rooms of cellular automata</span><span>32K &middot; 3E</span></div>
</div>"""
    page("label", "Hands-on CA Lab: the label", 3.65, 3.0, LABEL_CSS, body)
    body = f"""<div class="page end">
  <span class="rules"></span>
  <h1>{TITLE}</h1>
  <span class="brand caps">RetroVerse Studios</span>
</div>"""
    page("label-end", "Hands-on CA Lab: the end label", 3.0, 0.65, LABEL_CSS, body)


def manual():
    with open(os.path.join(ROOT, "MANUAL.md")) as f:
        text = f.read()
    html = markdown.markdown(text, extensions=["tables"])
    # a screen beside each room, and each room kept from splitting where it can be
    for n, shot in enumerate(ROOM_SHOTS, 1):
        html, count = re.subn(rf"(<h3>{n}\. [^<]*</h3>)", rf'\1\n<img class="shot" src="{shot}.png" alt="">', html)
        if count != 1:
            sys.exit(f"print_art: MANUAL.md has no heading for room {n}")
    # each room in a block of its own, so a page does not end on a heading
    head, *rooms = re.split(r"(?=<h3>)", html)
    last, tail = rooms[-1].split("<h2>", 1)
    html = head + "".join(f'<div class="room">{r}</div>\n' for r in rooms[:-1] + [last]) + "<h2>" + tail
    body = f"""<div class="cover">
  <div class="art"></div><div class="shade"></div>
  <div class="brand caps">RetroVerse Studios &middot; For the Atari 2600</div>
  <h1>Hands-on<br><em>CA</em> Lab</h1>
  <span class="rules"></span>
  <p class="tag">The manual</p>
  <div class="foot"><div class="caps">Nine rooms of cellular automata</div></div>
</div>
<div class="body">
{html}
</div>"""
    page("manual", "Hands-on CA Lab: the manual", 5.5, 8.5, MANUAL_CSS, body)


def chrome(*args):
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--disable-gpu",
                    "--virtual-time-budget=10000", *args], check=True, capture_output=True)


def render(name, w, h, dpi, pages=1, shot=True):
    """build/print/name.html to print/hands-on-ca-lab-name.pdf, and a PNG of each page."""
    html = "file://" + os.path.join(OUT, name + ".html")
    pdf = os.path.join(DOWN, f"{NAME}-{name}.pdf")
    chrome("--no-pdf-header-footer", f"--print-to-pdf={pdf}", html)
    made = [pdf]
    if shot and pages == 1:
        png = os.path.join(DOWN, f"{NAME}-{name}.png")
        chrome(f"--window-size={round(w * 96)},{round(h * 96)}",
               f"--force-device-scale-factor={dpi / 96}", f"--screenshot={png}", html)
        made.append(png)
    elif shot:                                  # one tall shot, cut into its pages
        tall = os.path.join(OUT, name + "-all.png")
        chrome(f"--window-size={round(w * 96)},{round(h * 96) * pages}",
               f"--force-device-scale-factor={dpi / 96}", f"--screenshot={tall}", html)
        im = Image.open(tall)
        step = im.height // pages
        for n, side in zip(range(pages), ("front", "back")):
            png = os.path.join(DOWN, f"{NAME}-{name}-{side}.png")
            im.crop((0, n * step, im.width, (n + 1) * step)).save(png, optimize=True)
            made.append(png)
    for f in made:
        print(f"print_art: {os.path.relpath(f, ROOT)}, {os.path.getsize(f) // 1024}K")


def main():
    if not os.path.exists(CHROME):
        sys.exit(f"Chrome not found at {CHROME}. Set $CHROME.")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(DOWN, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "art", "box.png"), OUT)
    for name in set(ROOM_SHOTS) | {"loom-rule-90"}:
        im = Image.open(os.path.join(ROOT, "docs", "img", name + ".png"))
        im.crop((0, 0, im.width, im.height)).save(os.path.join(OUT, name + ".png"))
    box()
    label()
    manual()
    render("box", 5.625, 7.5, 200, pages=2)
    render("label", 3.65, 3.0, 300)
    render("label-end", 3.0, 0.65, 300)
    render("manual", 5.5, 8.5, 150, shot=False)
    chrome("--window-size=528,816", "--force-device-scale-factor=1.5",
           f"--screenshot={os.path.join(OUT, 'manual-cover.png')}", "file://" + os.path.join(OUT, "manual.html"))


if __name__ == "__main__":
    main()
