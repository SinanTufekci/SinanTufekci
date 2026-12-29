"""The profile's project cards: six of one kind, so that they read as a set and stay legible at half the page's width.

Each is 840 x 420, the project's name and one line at the bottom left, and above them the thing itself: a render or a
window of the application where there is one, and a drawing that moves as the real one does where there is not.
Complete in every frame, and still for those who ask for less motion.

usage: python assets/cards.py <folder with the projects' checkouts>
(needs Pillow, for the pictures, and film/ for Kirmen Studio and LinKit Studio: see there)"""

import base64
import io
import json
import math
import re
import sys
from html import escape
from pathlib import Path

from PIL import Image, ImageEnhance

HERE = Path(__file__).resolve().parent
FILM = HERE.parent / "film"  # the frames of the two cards that are filmed; not in the repository
W, H = 840, 420
SANS = "'Segoe UI', system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Mono', 'SF Mono', Menlo, Consolas, monospace"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.still{display:inline!important}.moving{display:none!important}}"


def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def picture(path, box, wide=1280, light=1.0):
    """A part of a picture, twice as wide as the card, as an <image> that fills it."""
    part = Image.open(path).convert("RGB").crop(box)
    if part.width > wide:
        part = part.resize((wide, wide * H // W), Image.Resampling.LANCZOS)
    if light != 1:
        part = ImageEnhance.Brightness(part).enhance(light)
    out = io.BytesIO()
    part.save(out, "WEBP", quality=86, method=6)
    data = base64.b64encode(out.getvalue()).decode()
    return f'<image href="data:image/webp;base64,{data}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>'


def shot(folder, name, box, more=""):
    """A picture out of film/, as an <image> where it belongs on the card."""
    data = base64.b64encode((FILM / folder / f"{name}.webp").read_bytes()).decode()
    return f'<image href="data:image/webp;base64,{data}" x="{box[0]}" y="{box[1]}" width="{box[2]}" height="{box[3]}"{more}/>'


def reel(folder, boxes, long):
    """Pictures shown one after another, round and round: (style, scene). Each stays a hair longer than its turn, so that
    there is never a moment without one."""
    count = len(boxes)
    style = (f"@keyframes shown{{0%{{visibility:visible}}{100 / count + .05:.4f}%,100%{{visibility:hidden}}}}"
             f".f{{visibility:hidden;animation:shown {long}s step-end infinite}}.f:first-child{{visibility:visible}}")
    return style, "<g>" + "".join(shot(folder, f"{k:03}", box, f' class="f" style="animation-delay:{long * k / count - long:.4f}s"') for k, box in enumerate(boxes)) + "</g>"


def card(name, line, scene, about, style="", defs="", shade=0.0):
    """The frame all six share. shade: how dark the foot is, for the words to be read over a picture."""
    foot = f'<rect y="150" width="{W}" height="270" fill="url(#foot)"/>' if shade else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{escape(name)}</title>
<desc id="d">{escape(about)}</desc>
<style>{style}{STILL}</style>
<defs><clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121826"/><stop offset="1" stop-color="#0a0d14"/></linearGradient>
<linearGradient id="foot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0d14" stop-opacity="0"/><stop offset=".62" stop-color="#0a0d14" stop-opacity="{shade}"/><stop offset="1" stop-color="#0a0d14" stop-opacity="{min(1, shade + .08):.2f}"/></linearGradient>{defs}</defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/>
{scene}
{foot}</g>
<text x="36" y="350" font-family="{SANS}" font-size="50" font-weight="700" letter-spacing="-.8" fill="#f3f5f9">{escape(name)}</text>
<text x="37" y="389" font-family="{SANS}" font-size="25" fill="#b6c0cf">{escape(line)}</text>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="19" fill="none" stroke="#fff" stroke-opacity=".11" stroke-width="2"/>
</svg>
"""


# --- cycloidgen: the drive, turning as it does -------------------------------------------------------------------------

PINS, RING, PIN, ECC = 16, 146.0, 11.0, 6.2  # ring pins, their circle, their radius, the eccentric


def disc(steps=720):
    """The disc's outline about its own centre: the curve that touches every ring pin."""
    out = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        lean = math.atan2(math.sin((1 - PINS) * t), RING / (ECC * PINS) - math.cos((1 - PINS) * t))
        out.append((RING * math.cos(t) - PIN * math.cos(t + lean) - ECC * math.cos(PINS * t),
                    -RING * math.sin(t) + PIN * math.sin(t + lean) + ECC * math.sin(PINS * t)))
    return out


def touches():
    """How far the disc is from touching the ring pins, at worst, over a turn of the eccentric: a check of disc()."""
    shape, worst = disc(2880), 0.0
    for k in range(12):
        turn = 2 * math.pi * k / 12
        c, s = math.cos(-turn / (PINS - 1)), math.sin(-turn / (PINS - 1))
        at = [(x * c - y * s + ECC * math.cos(turn), x * s + y * c + ECC * math.sin(turn)) for x, y in shape]
        for p in range(PINS):
            px, py = RING * math.cos(2 * math.pi * p / PINS), RING * math.sin(2 * math.pi * p / PINS)
            worst = max(worst, abs(min(math.hypot(x - px, y - py) for x, y in at) - PIN))
    return worst


def cycloidgen(_):
    outline = "M" + "L".join(f"{num(x)} {num(y)}" for x, y in disc()) + "Z"
    six = [(82 * math.cos(math.pi * k / 3), 82 * math.sin(math.pi * k / 3)) for k in range(6)]
    hole = 11 + ECC
    holes = "".join(f"M{num(x - hole)} {num(y)}a{hole} {hole} 0 1 0 {2 * hole} 0a{hole} {hole} 0 1 0 {-2 * hole} 0Z" for x, y in six)
    centre = "M-27 0a27 27 0 1 0 54 0a27 27 0 1 0 -54 0Z"
    ring = "".join(f'<circle cx="{num(RING * math.cos(2 * math.pi * k / PINS))}" cy="{num(RING * math.sin(2 * math.pi * k / PINS))}" r="{PIN}"/>' for k in range(PINS))
    pins = "".join(f'<circle cx="{num(x)}" cy="{num(y)}" r="11"/>' for x, y in six)
    style = ("@keyframes turn{to{transform:rotate(360deg)}}@keyframes back{to{transform:rotate(-360deg)}}"
             ".crank{animation:turn 5s linear infinite}.level{animation:back 5s linear infinite}.slow{animation:back 75s linear infinite}")
    defs = ('<radialGradient id="glow"><stop offset="0" stop-color="#3d6bff" stop-opacity=".34"/><stop offset="1" stop-color="#3d6bff" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="steel" x1="-150" y1="-150" x2="150" y2="150" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8fb6ff"/><stop offset="1" stop-color="#3f73e6"/></linearGradient>')
    scene = f"""<circle cx="612" cy="196" r="330" fill="url(#glow)"/>
<g transform="translate(612 196)"><circle r="172" fill="#0c1222" stroke="#5b78b8" stroke-opacity=".7" stroke-width="2"/>
<path d="M-200 0H200M0 -190V190" stroke="#8fb0ff" stroke-opacity=".28" stroke-dasharray="16 5 3 5"/>
<g fill="#ff8a4c">{ring}</g>
<g class="crank"><g transform="translate({ECC} 0)"><g class="level"><g class="slow"><path d="{outline}{holes}{centre}" fill="url(#steel)" fill-rule="evenodd" stroke="#cfe0ff" stroke-width="1.6"/></g></g>
<circle r="25" fill="#17203a" stroke="#8fb0ff" stroke-width="1.6"/></g><circle r="9" fill="#dfe9ff"/><circle cx="17" r="3.4" fill="#ff8a4c"/></g>
<g class="slow" fill="#52d6a4">{pins}</g></g>
<g font-family="{MONO}" font-size="23" fill="#8fa6d6"><text x="37" y="70">15:1</text><text x="37" y="104">16 pins, 15 lobes</text></g>"""
    return card("cycloidgen", "Cycloidal drives, from numbers to parts", scene,
                "A 15:1 cycloidal drive turning: the disc goes round on its eccentric, touching all sixteen ring pins, and turns the output pins slowly the other way.",
                style, defs)


# --- LinKit Studio: the five-bar set, filmed in the application's own scene ---------------------------------------------

def linkit(_):
    """What stands still is one picture, and the arms are one a frame. The pictures are in film/, which is not in the
    repository: they are rendered by LinKit Studio itself, its own solver taking the tool round a figure eight."""
    long = 8
    told = json.loads((FILM / "film.json").read_text())
    tips, count = told["tip"], len(told["tip"])

    def moves(name, places):
        """Through all the places and back to the first, evenly."""
        steps = "".join(f"{num(100 * k / count)}%{{transform:translate({num(x)}px,{num(y)}px)}}" for k, (x, y) in enumerate([*places, places[0]]))
        return f"@keyframes {name}{{{steps}}}.{name}{{transform:translate({num(places[0][0])}px,{num(places[0][1])}px);animation:{name} {long}s linear infinite}}"

    knobs = []
    for motor in zip(*told["q"], strict=True):
        low, high = min(motor), max(motor)
        knobs.append([(49 + 168 * (q - low) / (high - low), 0) for q in motor])
    style, arms = reel("", told["at"], long)
    style += f"@keyframes trail{{to{{stroke-dashoffset:-78}}}}.trail{{animation:trail {long}s linear infinite}}" + moves("tip", tips) + moves("one", knobs[0]) + moves("two", knobs[1])
    eight = "M" + "L".join(f"{num(x)} {num(y)}" for x, y in told["path"][:-1]) + "Z"
    defs = ('<radialGradient id="glow"><stop offset="0" stop-color="#ff8a1f" stop-opacity=".34"/><stop offset=".55" stop-color="#8a5a3a" stop-opacity=".16"/><stop offset="1" stop-color="#ff7f00" stop-opacity="0"/></radialGradient>')
    knob = 'r="12" fill="#ff8a1f" stroke="#ffe2c2" stroke-width="2.5"'
    scene = f"""<ellipse cx="590" cy="190" rx="370" ry="270" fill="url(#glow)"/>
{shot("", "base", told["base"])}
<path d="{eight}" fill="none" stroke="#ff9d45" stroke-opacity=".6" stroke-width="2.4" stroke-dasharray="3 6"/>
{arms}
<path class="trail" d="{eight}" pathLength="100" fill="none" stroke="#ff8a1f" stroke-width="4.5" stroke-opacity=".92" stroke-linecap="round" stroke-dasharray="22 78" stroke-dashoffset="22"/>
<circle class="tip" r="7.5" fill="#ff8a1f" stroke="#ffe2c2" stroke-width="2.5"/>
<g font-family="{SANS}" font-size="22" font-weight="600" fill="#c3cddb"><text x="37" y="76">Motor 1</text><text x="37" y="154">Motor 2</text></g>
<path d="M41 104H225M41 182H225" stroke="#2b3650" stroke-width="7" stroke-linecap="round"/>
<g transform="translate(0 104)"><circle class="one" {knob}/></g><g transform="translate(0 182)"><circle class="two" {knob}/></g>"""
    return card("LinKit Studio", "Build a mechanism, then drive the real one", scene,
                "The LinKit five-bar set in LinKit Studio: two motors on an orange grid plate take the tool round a figure eight, a slider for each motor.", style, defs)


# --- agent-intern: work goes out, and comes back done ------------------------------------------------------------------

def intern(root):
    source = (root / "agent-intern/assets/social-preview.svg").read_text(encoding="utf-8")
    logos = re.findall(r'xlink:href="(data:image/png;base64,[^"]+)"', source)
    rows = list(zip(("Antigravity", "Codex", "opencode", "Copilot", "Cursor"), ("#f5b94a", "#7c9cff", "#e2e8f0", "#c3a6ff", "#7ad9a8"), logos, strict=True))
    long = 10
    style = f"@keyframes flow{{to{{stroke-dashoffset:-30}}}}.flow{{animation:flow .6s linear infinite}}@keyframes work{{0%,59.9%{{opacity:1}}60%,100%{{opacity:0}}}}@keyframes done{{0%,59.9%{{opacity:0}}60%,100%{{opacity:1}}}}.w{{animation:work {long}s infinite}}.d{{opacity:0;animation:done {long}s infinite}}"
    out = []
    for k, (name, colour, logo) in enumerate(rows):
        y, late = 48 + 54 * k, -(k * 3.7 % long)
        path = f"M214 156C330 156 340 {y} 452 {y}"
        out.append(f"""<path d="{path}" fill="none" stroke="#3a465c" stroke-width="2.6" stroke-dasharray="2 8" stroke-linecap="round"/>
<g class="w" style="animation-delay:{late:.1f}s"><path class="flow" d="{path}" fill="none" stroke="{colour}" stroke-width="4" stroke-dasharray="9 6"/><rect x="684" y="{y - 17}" width="120" height="34" rx="17" fill="{colour}" fill-opacity=".13"/><text x="744" y="{y + 7}" text-anchor="middle" font-family="{MONO}" font-size="19" fill="{colour}">working</text></g>
<g class="d" style="animation-delay:{late:.1f}s"><rect x="684" y="{y - 17}" width="120" height="34" rx="17" fill="#34d399" fill-opacity=".16"/><text x="744" y="{y + 7}" text-anchor="middle" font-family="{MONO}" font-size="19" fill="#4fe0ae">done ✓</text></g>
<rect x="454" y="{y - 21}" width="42" height="42" rx="11" fill="#eef2f8"/><image href="{logo}" x="457" y="{y - 18}" width="36" height="36" clip-path="inset(0 round 8px)"/>
<text x="512" y="{y + 8}" font-family="{SANS}" font-size="24" font-weight="600" fill="#eef2f8">{name}</text>""")
    defs = '<radialGradient id="glow"><stop offset="0" stop-color="#6b8cff" stop-opacity=".25"/><stop offset="1" stop-color="#6b8cff" stop-opacity="0"/></radialGradient>'
    scene = f"""<circle cx="140" cy="156" r="280" fill="url(#glow)"/>{"".join(out)}
<rect x="38" y="96" width="176" height="120" rx="20" fill="#0f1730" stroke="#7f9bff" stroke-width="2.6"/>
<text x="126" y="156" text-anchor="middle" font-family="{MONO}" font-size="46" font-weight="700" fill="#a9bcff">&gt;_</text><text x="126" y="194" text-anchor="middle" font-family="{SANS}" font-size="21" font-weight="600" fill="#d3dcff">your agent</text>"""
    return card("agent-intern", "One MCP server, other coding CLIs as sub-agents", scene,
                "Your coding agent hands tasks to Antigravity, Codex, opencode, Copilot and Cursor at the same time; each works, and reports done.", style, defs)


# --- the three that are pictures: renders, and a window of the application --------------------------------------------------------------------

def kirmen(_):
    """The loop at the top of Kirmen Studio's page, wound by the application's geometry and rendered for the site."""
    told = json.loads((FILM / "kirmen-cut/film.json").read_text())
    style, wound = reel("kirmen-cut", [told["box"]] * told["count"], 8)
    return card("Kirmen Studio", "Filament winding: G-code and 3D simulation", shot("kirmen-cut", "base", (0, 0, W, H)) + wound,
                "A gas tank turns on a filament winding machine while the carriage goes to and fro, laying black carbon fibre over it in a helical pattern.", style)


def perfboard(root):
    style = "@keyframes led{0%,49%{opacity:1}55%,94%{opacity:0}100%{opacity:1}}.led{animation:led 1.6s infinite}"
    defs = '<radialGradient id="led"><stop offset="0" stop-color="#ffb3a6" stop-opacity=".9"/><stop offset=".25" stop-color="#ff4a3d" stop-opacity=".45"/><stop offset="1" stop-color="#ff2a1f" stop-opacity="0"/></radialGradient>'
    scene = picture(root / "perfstudio/docs/images/board-3d.png", (60, 215, 1400, 885)) + '<circle class="led" cx="235" cy="158" r="78" fill="url(#led)"/>'
    return card("Perfboard Studio", "From a schematic to a soldered board", scene,
                "Perfboard Studio's 3D view: an NE555 blinker built on a 2 by 8 cm perfboard, its red LED blinking.", style, defs, shade=.8)


def tabmancer(root):
    # what the crop cuts in two at its edges fades out, and the session that needs you asks for it
    style = "@keyframes ask{0%{transform:scale(1);opacity:.9}70%,100%{transform:scale(1.35);opacity:0}}.ask{animation:ask 2.4s ease-out infinite}"
    defs = """<radialGradient id="hide"><stop offset=".55" stop-color="#0d0d10"/><stop offset="1" stop-color="#0d0d10" stop-opacity="0"/></radialGradient>
<linearGradient id="side"><stop offset=".4" stop-color="#0d0d10"/><stop offset="1" stop-color="#0d0d10" stop-opacity="0"/></linearGradient>"""
    scene = picture(root / "tabmancer/docs/canvas-space.png", (400, 242, 1240, 662), light=1.45) + """<ellipse cx="620" cy="14" rx="105" ry="75" fill="url(#hide)"/><rect width="44" height="420" fill="url(#side)"/>
<g transform="translate(430 82)"><circle class="ask" r="29" fill="none" stroke="#ff5a4f" stroke-width="2.5"/></g>
<g class="moving" fill="#c9fff0">""" + "".join(f"""<circle r="5" opacity="0"><animateMotion path="{path}" dur="{long}s" begin="{late}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" dur="{long}s" begin="{late}s" repeatCount="indefinite"/></circle>"""
                                                  for path, long, late in (("M142 94L252 160", 2.2, 0), ("M304 158L408 96", 2.6, 0.9), ("M146 266L252 194", 3.0, 1.6))) + "</g>"
    return card("tabmancer", "Every coding-agent session in one window", scene,
                "tabmancer's Space view: sessions as small robots, a team of them sending each other messages, and one that needs you.", style, defs, shade=.97)


CARDS = {"kirmen-studio": kirmen, "linkit-studio": linkit, "cycloidgen": cycloidgen, "perfboard-studio": perfboard, "agent-intern": intern, "tabmancer": tabmancer}

if __name__ == "__main__":
    if touches() > 0.05:
        sys.exit(f"the disc misses its pins by {touches():.3f}")
    for name, draw in CARDS.items():
        out = HERE / f"card-{name}.svg"
        out.write_text(draw(Path(sys.argv[1])), encoding="utf-8", newline="\n")
        print(f"{out.name}  {out.stat().st_size / 1024:.0f} KB")
