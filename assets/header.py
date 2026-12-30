"""The profile's header: the name and what I do, and Tabmancer, the robot of tabmancer, all over it. It strikes with its staff and
everything comes apart, rides the staff to the name, hops along the letters, looks out from behind them, and from four places
writes a small spell in the air that becomes a thing: a chip, a circuit board, a turning gear, a window with tabs.

Tabmancer is drawn and moved by a checkout of tabmancer (scripts/bit_stage.py, 0.9.0 or later): paths and SMIL, no script, no
picture. The first moment has everything in it, and so has the one picture for those who ask for less motion.

usage: <python with tabmancer's desktop extra> assets/header.py <tabmancer> assets/header.svg
(on Windows: the name and the line under it are Segoe UI, as shapes, so that they are the same everywhere)"""

import math
import random
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

sys.path[:0] = [str(Path(sys.argv[1]) / "scripts"), str(Path(sys.argv[1]) / "src")]

import banner_svg
import bit_stage
import bit_vectors
from bit_stage import FPS, Floor, Performer, act, hop
from bit_vectors import Clock, moved, num
from PySide6.QtGui import QColor, QFont, QGuiApplication, QRawFont

from tabmancer import bitart
from tabmancer.desktop import bitacts, bitair, bitfine, stafflight
from tabmancer.desktop.bitacts import CONJURE_S, during, ease, eyes, hang, mix
from tabmancer.desktop.bitlooks import raising
from tabmancer.desktop.pixelpictures import Square

W, H = 1400, 300
NAME, LINE = "Sinan Tüfekci", "Mechatronics engineer · robots, end to end"
CODE = 'build("robot", from_scratch=True)'
WRITES = ("blink()", "solder()", "spin()", "launch()")  # what it writes in the air, and what that becomes: a chip, a board, a gear, a window
NAME_AT, LINE_AT, SAID_AT = (72, 138), (32, 189), 243  # (how large, how low)
FILM = banner_svg.FILM
APP = QGuiApplication.instance() or QGuiApplication([])


# --- its colours ----------------------------------------------------------------------------------------------------------------

GROUND, NIGHT = ("#3d35a0", "#342c8c"), "#12102b"  # its cape's colour behind the words, from the top down; and the night where it stands
WHITE, PALE, MINT, LIT = "#ffffff", "#dcd9ff", "#8ff5cb", "#f0fff9"  # the name, the line under it, the line of code, what runs along the copper
FLOOR = "#4b4480"
MAGIC = ("#e8fff6", "#96facd", "#5ae2ac")  # the squares, from the brightest on


def night(from_x=770, to_x=830, side=10, seed=5):
    """The ground on the right: the one goes over into the other in squares."""
    rng, d = random.Random(seed), f"M{to_x} 0H{W}V{H}H{to_x}z"
    for y in range(0, H, side):
        for x in range(from_x, to_x, side):
            if rng.random() < ((x - from_x + side / 2) / (to_x - from_x)) ** 1.4:
                d += f"M{x} {y}h{side}v{side}h-{side}z"
    return f'<path fill="{NIGHT}" shape-rendering="crispEdges" d="{d}"/>'


# --- what is written ---------------------------------------------------------------------------------------------------------------

def glyphs(text, file, size, x, y):
    """A line of words as shapes, a letter each: (its path, its box). Nobody needs the font."""
    font, out = QRawFont(f"C:/Windows/Fonts/{file}", size, QFont.HintingPreference.PreferNoHinting), []
    marks = font.glyphIndexesForString(text)
    for mark, step in zip(marks, font.advancesForGlyphIndexes(marks, QRawFont.LayoutFlag.KernedAdvances), strict=True):
        path, d, i = font.pathForGlyph(mark), "", 0
        path.translate(x, y)
        while i < path.elementCount():
            e = path.elementAt(i)
            if e.isCurveTo():
                a, b = path.elementAt(i + 1), path.elementAt(i + 2)
                d += f"C{bit_vectors.row((e.x, e.y, a.x, a.y, b.x, b.y), 1)}"
                i += 2
            else:
                d += f"{'M' if e.isMoveTo() else 'L'}{bit_vectors.row((e.x, e.y), 1)}"
            i += 1
        if d:
            out.append((d + "Z", path.boundingRect()))
        x += step.x()
    return out


def whole(text, file, size, x, y):
    return "".join(d for d, _ in glyphs(text, file, size, x, y))


LETTERS = glyphs(NAME, "seguibl.ttf", NAME_AT[0], 90, NAME_AT[1])


def name(clock, downs):
    """The name, each letter pressed down as something lands on it; an edge of the ground's colour keeps it apart from what is behind it."""
    out = ""
    for n, (d, _) in enumerate(LETTERS):
        inner = f'<path d="{d}"/>'
        if downs.get(n):
            ways = []
            for i in range(clock.frames):
                y = sum(4 * math.exp(-7 * t) * math.sin(min(1.0, t / 0.06) * math.pi / 2) * math.cos(18 * max(0.0, t - 0.06))
                        for t in (i / FPS - down for down in downs[n]) if 0 <= t < 0.7)
                ways.append((0.0, y))
            inner = moved(clock, inner, "translate", ways, 0.12)
        out += inner
    return f'<g fill="{WHITE}" stroke="#3a3299" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{out}</g>'


def line():
    return f'<path fill="{PALE}" d="{whole(LINE, "segoeui.ttf", LINE_AT[0], 92, LINE_AT[1])}"/>'


UNIT = 3
BOLD = f'fill="{MINT}" stroke="{MINT}" stroke-width="1"'  # a little more than its squares: it is read on a phone too
TYPES = (1.75, 0.075)  # from when it is written again, and how long a letter takes


def said(clock, strike):
    """The line below: as a spell, in squares, that comes apart as the staff strikes and is written again."""
    wide = stafflight.code_wide(CODE, UNIT)
    spots = stafflight.code_spots(CODE, 93 + wide / 2, SAID_AT, UNIT)
    d = "".join(f"M{x} {y}h{UNIT}v{UNIT}h-{UNIT}z" for _, x, y in stafflight.code_cells(CODE, spots, UNIT))
    stands = f'<path {BOLD} d="{d}"/>'
    cursor = f'<path fill="{WHITE}" shape-rendering="crispEdges" d="M{93 + wide + 2 * UNIT} {SAID_AT - 4 * UNIT}h{2 * UNIT}v{8 * UNIT}h-{2 * UNIT}z"/>'
    if clock is None:
        return stands + cursor
    begins, each = TYPES
    ends = begins + each * len(CODE)
    rows = ""
    for n, _ in enumerate(CODE):
        of = "".join(f"M{x} {y}h{UNIT}v{UNIT}h-{UNIT}z" for k, x, y in stafflight.code_cells(CODE, spots, UNIT) if k == n)
        if of:
            rows += banner_svg.on_off(clock, f'<path {BOLD} d="{of}"/>', [(strike, begins + each * n)], True)
    falls = drawn(clock, lambda q, t: stafflight.draw_code(q, CODE, spots, t - strike, unit=UNIT, holds=0.0, times=[0.004 * n for n in range(len(CODE))]), strike, strike + 0.6)
    places = []
    for i in range(clock.frames):
        t = i / FPS
        n = max(0, min(len(CODE), int((t - begins) / each))) if strike <= t < ends else len(CODE)
        at = 93 if n == 0 else spots[n - 1][0] + stafflight.code_wide(CODE[n - 1], UNIT) / 2 + 2 * UNIT if n < len(CODE) else 93 + wide + 2 * UNIT
        places.append(f"{num(at - 93 - wide - 2 * UNIT)} 0")
    kept = [i for i, v in enumerate(places) if i == 0 or v != places[i - 1]]
    goes = (f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="{";".join(places[i] for i in kept)}" '
            f'keyTimes="{";".join(num(i / clock.frames, 4) for i in kept)}" {clock.tail()}/>')
    return f"{rows}{falls}<g>{goes}{blink(cursor, 1.0)}</g>"


# --- squares ----------------------------------------------------------------------------------------------------------------------

class Taken:
    """A painter that only keeps the squares it is given."""

    def __init__(self):
        self.squares = []

    def fillRect(self, x, y, w, _h, ink):
        self.squares.append(Square(x + w / 2, y + w / 2, w, QColor(ink)))


def drawn(clock, paint, begins, ends):
    """What the app paints between two seconds, as a film of squares. paint(p, t)."""
    pictures = []
    for i in range(round(clock.seconds * FILM)):
        p = Taken()
        if begins <= i / FILM <= ends:
            paint(p, i / FILM)
        pictures.append(p.squares)
    return banner_svg.film(clock, pictures)


def there(clock, inner, spans, other=False):
    """Seen from one second to another (other: but then). By its opacity: a part that comes and goes by itself is seen in a
    group that is hidden."""
    said = [num(float(any(a <= i / FPS < b for a, b in spans) != other)) for i in range(clock.frames)]
    return f'<g opacity="{said[0]}">{clock.steps("opacity", said)}{inner}</g>'


def picture(rows, inks, unit):
    """A picture of squares from lines of signs: a path for each colour, those side by side as one."""
    out = ""
    for sign, ink in inks.items():
        d = ""
        for j, line in enumerate(rows):
            i = 0
            while i < len(line):
                if line[i] == sign:
                    k = i
                    while k < len(line) and line[k] == sign:
                        k += 1
                    d += f"M{i * unit} {j * unit}h{(k - i) * unit}v{unit}h{-(k - i) * unit}z"
                    i = k
                else:
                    i += 1
        if d:
            out += f'<path fill="{ink}" d="{d}"/>'
    return f'<g shape-rendering="crispEdges">{out}</g>'


def cells(rows):
    return [(i, j, c) for j, line in enumerate(rows) for i, c in enumerate(line) if c not in " "]


# --- the four things ------------------------------------------------------------------------------------------------------------------

INKS = {"#": "#2f2b57", "=": "#7a72bd", "o": "#8a929c", "g": "#17473a", "G": "#359a7c", "c": "#e0a458", "w": "#c9cfd6", "b": "#6cb4ff", "k": "#0b0f15",
        "e": "#5ae2ac", "y": "#e8c468", "t": "#8ff5cb", "C": "#b9a9ff"}
CHIP = ["     o  o  o  o  o     ", "     o  o  o  o  o     ", "   ==================  ", "   =################=  ", "ooo=#k##############=ooo", "   =################=  ",
        "   =################=  ", "ooo=################=ooo", "   =################=  ", "   =################=  ", "ooo=################=ooo", "   =################=  ",
        "   =################=  ", "ooo=################=ooo", "   =################=  ", "   ==================  ", "     o  o  o  o  o     ", "     o  o  o  o  o     "]
BOARD = ["GGGGGGGGGGGGGGGGGGGGGGGGGG", "GyygggggggggggggggggggyyG", "GyygccccccccggggggccggyyG", "GggggggggggcggggggcCcgggG", "GgggkkkkggggcccccccgcgggG",
         "GgwgkkkkgwggggggggggcgggG", "GgccckkkccccccggggggcgggG", "GgwgkkkkgwgggcgggggocgggG", "GgggkkkkggggggcggggooggG ", "GggggcggggggggccccccggggG",
         "GggggcgggggggggggggggggG ", "GggggcccccccccgggcccccggG", "GyyggggggggggcggcgggggyyG", "GyygggggggggggccgggggyyG ", "GGGGGGGGGGGGGGGGGGGGGGGGGG"]
BOARD = ["G" * 25] + ["G" + line.strip("G ")[:23].ljust(23, "g") + "G" for line in BOARD[1:-1]] + ["G" * 25]
WINDOW = ["=" * 26, "=" + "#" * 24 + "=", "=#tttttt#oooo#oooo" + "#" * 7 + "=", "=#tttttt#oooo#oooo" + "#" * 7 + "=", "=" * 26, *["=" + "k" * 24 + "="] * 11, "=" * 26]


def gear_rows(turn, r=8.4, teeth=8, size=20):
    """A gear, turned so far."""
    out = []
    for j in range(size):
        line = ""
        for i in range(size):
            x, y = i + 0.5 - size / 2, j + 0.5 - size / 2
            far, a = math.hypot(x, y), math.atan2(y, x) + turn
            edge = r + (1.5 if math.cos(a * teeth) > 0.05 else -0.7)
            line += " " if far > edge else "k" if far < 2.2 else "o" if far > r - 2.6 or far < 3.6 else "=" if math.cos(a * 4) > 0.3 else "#"
        out.append(line)
    return out


def gear(clock, unit, turning=None):
    """It turns while turning says so."""
    if clock is None:
        return picture(gear_rows(0.0), INKS, unit)
    out = ""
    for k in range(4):
        spans, i = [], 0
        while i < clock.frames:
            turned = turning(i / FPS)
            if int(turned * 4) % 4 == k:
                j = i
                while j < clock.frames and int(turning(j / FPS) * 4) % 4 == k:
                    j += 1
                spans.append((i / FPS, j / FPS))
                i = j
            else:
                i += 1
        out += banner_svg.on_off(clock, picture(gear_rows(k * math.tau / 32), INKS, unit), spans)
    return out


def blink(inner, seconds=1.2, first=1):
    return f'<g>{inner}<animate attributeName="opacity" calcMode="discrete" values="{first};{1 - first}" keyTimes="0;.5" dur="{seconds}s" repeatCount="indefinite"/></g>'


def rect(x, y, w, tall, ink, unit):
    return f'<path fill="{ink}" shape-rendering="crispEdges" d="M{num(x * unit)} {num(y * unit)}h{num(w * unit)}v{num(tall * unit)}h{num(-w * unit)}z"/>'


def lines_in(clock, unit):
    """What is written in the window: a line after the other."""
    lines = ((1.5, 6, (("e", 2), (None, 1), ("w", 7))), (1.5, 8, ((None, 3), ("o", 5), (None, 1), ("b", 6))), (1.5, 10, ((None, 3), ("o", 9), (None, 1), ("C", 4))),
             (1.5, 12, (("e", 2), (None, 1))))
    out = ""
    for x, y, words in lines:
        for ink, wide in words:
            if ink:
                out += rect(x, y, wide, 1, INKS[ink], unit)
            x += wide
    cursor = rect(4.5, 12, 2, 1, "#e8fff6", unit)
    return out + (blink(cursor) if clock else cursor)


def thing(n, clock, unit, turning=None):
    """One of the four: its picture and what goes on in it. (Its size: SIZES.)"""
    if n == 0:
        led = rect(16, 4, 2, 2, "#5ae2ac", unit)
        code = "".join(rect(6 + a, 7 + 2 * k, wide, 1, INKS["="], unit) for k, (a, wide) in enumerate(((0, 6), (2, 7), (2, 4))))
        return picture(CHIP, INKS, unit) + code + (blink(led, 0.9) if clock else led)
    if n == 1:
        lamps = rect(20, 4, 1, 1, "#ffe0b0", unit) + rect(5, 9, 1, 1, "#ffe0b0", unit)
        return picture(BOARD, INKS, unit) + (blink(lamps, 1.1) if clock else lamps)
    if n == 2:
        return gear(clock, unit, turning)
    return picture(WINDOW, INKS, unit) + lines_in(clock, unit)


ROWS = (CHIP, BOARD, gear_rows(0.0), WINDOW)
SIZES = tuple((max(len(line) for line in rows), len(rows)) for rows in ROWS)


# --- Tabmancer ---------------------------------------------------------------------------------------------------------------------

stafflight.GLYPHS.update({"T": (5, 31, 4, 4, 4, 4, 4, 4)})


GONE, BORN = 1.30, (2.05, 1.85, 1.78, 1.78)  # after a spell begins: its letters go, and the thing is there


def casts(t, left, way, how):
    """Its staff goes up and writes, and sends the letters off; way: to which side. how: "swing" it, "twirl" it once round in its
    hand, "turn" round with it, or in the "air"."""
    lifts = ease(t / 0.24) * (1 - 0.8 * ease((t - 1.22) / 0.14)) * ease(left / 0.25)
    writing, after = during(t, 0.24, 0.86, 0.1), ease((t - 1.24) / 0.18) * ease(left / 0.25)
    swing = 34 * ease((t - 1.2) / 0.11) * ease(left / 0.4) - 20 * during(t, 0.98, 1.23, 0.12)
    pose = raising(lifts, t)
    turn = 10 * math.sin((t - 0.24) / 0.62 * math.pi - math.pi / 2) * writing + 15 * way * after
    round_ = 360 * way * ease((t - 0.92) / 0.42)
    if how == "twirl":
        swing = round_ if t < 1.36 else 26 * ease(left / 0.4)
    more = {"turn": turn, "body": 0.7 * turn}
    if how == "turn" and 0.92 < t < 1.36:
        more = {"turn": round_, "body": round_}
    if how == "air":
        kick = math.sin(t * 6.0)
        more |= {"lift": 6.0, "knees": 0.35, "left_foot": 2.0 + kick, "right_foot": 2.0 - kick, "steps": (1.6 * kick, -1.6 * kick), "blown": (0.1 * kick, 0.3)}
    return replace(pose, aim=swing + 7 * math.sin(t * 15) * writing, flare=1 + 0.7 * lifts + 0.5 * during(t, 1.2, 1.5, 0.08), left=hang(20 + 44 * after + 26 * lifts),
                   lids=eyes("happy") if t > 1.8 or 0.92 < t < 1.2 else pose.lids, look=(2.8 * way, -0.6) if t > 1.3 else pose.look, **more)


for how_ in ("swing", "twirl", "turn"):
    bitacts.ACTS[f"cast {how_}"] = lambda n, how_=how_: bitart.Frame(casts(n.t, n.left, n.way, how_))


class Actor(Performer):
    """Performer, and what the header asks for besides: its staff under it, a way of its own through the air."""

    def go(self, seconds, moment, quick=1.6, hard=()):
        """So long by hand: moment(share gone, seconds gone) says (pose, x, its feet's y, size, more); more: jet, ride, side, marks."""
        count = round(seconds * FPS)
        for i in range(count):
            pose, x, y, size, more = moment(i / count, i / FPS)
            pose = bitart.themed(pose, bit_stage.ACCENT)
            if self.body.now:
                self.body.step(pose, quick=quick, hard=("lift", *hard))
            else:
                self.body.snap(pose)
            seen = bitfine.fine(self.body.show(pose))
            if more.get("ride"):
                seen = replace(seen, ride=max(0.001, more["ride"]), side=more.get("side", 1.0), staff=1.0)
            self.put(bit_stage.Step(bit_stage.Seen(seen, more.get("marks", []), more.get("jet"), False), x, y - bit_stage.MIDDLE * size, size, 1.0))
        self.life = None


def seated(side, tilt, t):
    """On its staff, side on, a hand before the other on it."""
    d, bob = side, math.sin(t * 5.0)
    return bitfine.Fine(lift=6.0 + bob, staff=1.0, left=bitart.Arm("reach", to=(55 + 18 * d - 5, 73.0), front=True), right=bitart.Arm("reach", to=(55 + 18 * d + 5, 73.0), front=True),
                        turn=26.0 * d, body=24.0 * d, lean=tilt, tilt=-0.5 * tilt, knees=0.55, steps=(-5.0 * d, -3.0 * d), left_foot=0.6, right_foot=1.4, pitch=(-14.0 * d, -14.0 * d),
                        lids=eyes("happy"), look=(2.0 * d, -0.4), blown=(-0.75 * d, 0.1), beacon=1.0, chest=1.0)


plain_flames = bit_vectors.flames


def flames(gradients, prefix):
    """Its staff's flame by opacity: a picture of it that is visible would be seen in a robot that is hidden."""
    made = plain_flames(gradients, prefix)
    made["s"] = (made["s"].replace('visibility="hidden"', 'opacity="0"').replace('visibility="visible"', 'opacity="1"')
                 .replace('attributeName="visibility"', 'attributeName="opacity"').replace("hidden", "0").replace("visible", "1"))
    return made


bit_vectors.flames = flames
LOOSE = 2.45  # how much further off than in the window a frame may be, at size 1: the page shows it at some 0.6 of its size
bit_vectors.LOOSE |= {"cape": 2.3, "head": 0.6}


def robot(steps, still):
    """bit_stage.bit, with fewer keys."""
    whole = bit_vectors.film
    bit_vectors.film = lambda frames, fps, prefix="b", slack=(): whole(frames, fps, prefix, [LOOSE / s.size for s in steps] if slack else ())
    try:
        return bit_stage.bit(steps, still, 1.0)
    finally:
        bit_vectors.film = whole


def staff_foot(p, at):
    """Where the foot of its staff is at a second."""
    s = p.steps[round(at * FPS) + 1]
    big = s.size * bit_stage.K
    spot = bitfine.staff_ends(s.seen.pose)[1]
    return s.x + (spot.x() - bitfine.BOX[0] / 2) * big, s.y + bit_stage.MIDDLE * s.size + (spot.y() - bitfine.BOX[1] + 1) * big


SIDE = 5  # pixels a square of a thing
DARK = ("#0b0f15", "#2f2b57")  # inks nobody sees flying before the night
PLACES = ((896, 220), (896, 90), (1314, 218), (1314, 84))  # the middle of the chip, the board, the gear and the window
WAYS = (  # the copper: from which to which, and where it goes
    (0, 1, ((896, 175), (896, 128))), (1, 3, ((958, 62), (1002, 18), (1204, 18), (1249, 62))), (3, 2, ((1314, 126), (1314, 170))))


def ties(clock, born, apart):
    """The copper between the things, there from when both are; and a square that runs along it."""
    out = still_ = ""
    for n, (a, b, way) in enumerate(WAYS):
        d = "M" + "L".join(f"{num(x)} {num(y)}" for x, y in way)
        line_ = f'<path d="{d}" fill="none" stroke="{MINT}" stroke-opacity=".6" stroke-width="2.4"/>'
        still_ += line_
        if clock:
            pulse = f'<path d="M-3-3h6v6h-6z" fill="{LIT}"><animateMotion path="{d}" dur="{num(0.5 + 0.45 * (n == 1), 2)}s" repeatCount="indefinite"/></path>'
            out += banner_svg.on_off(clock, line_ + pulse, [(apart + 0.05, max(born[a], born[b]))], True)
    return out or still_


def arc(a, b, u, high):
    """Thrown from one place (x, y, size) to another, so much higher than the straight way."""
    return mix(a[0], b[0], u), mix(a[1], b[1], u) - 4 * high * u * (1 - u), mix(a[2], b[2], ease(u))


def performance():
    """(the robot, all that happens: when)."""
    small, near, big, ground, home = 0.34, 0.74, 0.86, 270.0, 1098.0
    box = [b for _, b in LETTERS]
    S, _, n1, _, n2, T, _, f, e, k, _, _ = box
    floors = {"stage": Floor(990, 1210, ground, big), "S": Floor(S.left() + 8, S.right() - 8, S.top() + 2, small), "n": Floor(n1.left() + 8, n2.right() - 6, n1.top() + 1, small),
              "T": Floor(T.left() + 6, T.right() - 6, T.top(), small), "k": Floor(k.left() + 2, k.left() + 18, k.top(), small)}
    p, on = Actor(floors, home), {"downs": {}, "casts": [], "blows": []}

    def lands_on(letter, t):
        on["downs"].setdefault(letter, []).append(t)

    def cast(how, at, facing):
        """One of its spells: from now on, written about there."""
        on["casts"].append((p.now, at))
        return act(f"cast {how}", 1.95, facing=facing)

    # it stands there; a blow, and everything comes apart
    p.stand("stage", home)
    p.life.land_bounce = 0
    on["strike"] = 0.95 + CONJURE_S
    p.play(2.05, [(0.1, act("look", 0.8, eyes_="happy", facing=-1)), (0.95, act("conjure", 1.15, facing=-1))])
    # onto its staff, and over to the name
    s_at = (S.left() + S.right()) / 2
    way = [(0.0, home, ground, big), (0.35, home + 4, ground - 14, big), (0.85, 1010, 190, 0.68), (1.4, 780, 96, 0.50), (1.95, 480, NAME_AT[1] - 52, small), (2.45, 210, NAME_AT[1] - 60, small),
           (2.8, 52, NAME_AT[1] - 30, small), (3.05, 40, NAME_AT[1] + 4, small), (3.3, 62, NAME_AT[1] - 14, small), (3.62, s_at, S.top() + 2, small)]

    def rides(_u, t):
        x, y, size = bit_stage.way(way, t)
        (x0, y0, _), (x1, y1, _) = bit_stage.way(way, t - 0.05), bit_stage.way(way, t + 0.05)
        side = 1 - 2 * ease(t / 0.3) + 2 * ease((t - 2.85) / 0.35)
        side = side if abs(side) > 0.05 else 0.05
        up = max(-24.0, min(24.0, math.degrees(math.atan2(y1 - y0, abs(x1 - x0) + 4)))) * side
        sits = ease(t / 0.3) * ease((3.62 - t) / 0.28)
        pose = seated(1 if side > 0 else -1, 0.7 * up, t)
        if sits < 0.6:
            pose = replace(pose, knees=0.4, right=hang(14), left=hang(40), lean=0.0, look=(2.0 * side, 2.0))
        return pose, x, y, size, {"ride": sits, "side": side}

    p.go(3.62, rides)
    # along the letters
    p.rise = 7.0
    p.stand("S", s_at, 0.9)
    t = p.now
    lands_on(0, t)
    p.play(t + 0.12, [])
    p.play(p.now + 1.72, [(p.now, cast("swing", (236, 40), 1))])
    t = p.now - 0.15
    p.play(t + 0.62, [(t + 0.2, hop("n", n1.left() + 14, 0.38))])
    lands_on(2, t + 0.58)
    p.run(n2.right() - 16)
    lands_on(4, p.now)
    t = p.now
    tee = (T.left() + T.right()) / 2
    p.play(t + 1.15, [(t, hop("T", tee, 0.4)), (t + 0.45, act("spin", 0.62))])
    lands_on(5, t + 0.4)
    # down behind them, and it looks out
    low, wall, x0 = NAME_AT[1] + 84, NAME_AT[1] + 1.0, p.x
    hides, e_at = p.now + 0.16, (e.left() + e.right()) / 2 + 6

    def behind(u, _t):
        pose = bitair.base(NOBODY, squash=1.04, knees=0.5, left=bitacts.up(-8), right=hang(60), lids=eyes("happy"), look=(1.5, 1.5))
        return pose, mix(x0, e_at, ease(u)), mix(T.top(), low, u) - 30 * u * (1 - u), mix(small, near, ease((u - 0.6) / 0.4)), {}

    def peeks(u, _t):
        out, looks = ease(u / 0.18) * ease((1 - u) / 0.14), math.sin(u * 8.5)
        pose = bitair.base(NOBODY, turn=16 * looks, tilt=5 * looks, look=(2.8 * looks, 0.4), blush=u > 0.5, lids=eyes("wide" if u < 0.5 else "happy"),
                           left=bitacts.reach(15, 47, front=False), right=bitacts.reach(95, 47, front=False), staff=0.0)
        return pose, e_at, mix(low + 40, NAME_AT[1] + 6, out), near, {}

    k_at = k.left() + 12

    def out_again(u, _t):
        pose = bitair.base(NOBODY, squash=1.05, turn=16, lean=5 * math.cos(u * 3), left=bitacts.up(-10), right=hang(50), knees=0.6 * math.sin(math.pi * u), lids=eyes("happy"),
                           look=(2, mix(-2, 2, u)))
        return pose, mix(e_at, k_at, u), mix(low, k.top(), ease(u * 1.25)) - 16 * math.sin(math.pi * min(1.0, u * 1.02)), small, {}

    p.go(0.36, behind)
    p.go(1.15, peeks)
    p.go(0.42, out_again)
    on["behind"] = (hides, p.now - 0.2, wall)
    # the second, from up there
    p.stand("k", k_at, 1.0)
    lands_on(9, p.now)
    p.play(p.now + 0.15, [])
    p.play(p.now + 1.72, [(p.now, cast("twirl", (668, 42), 1))])
    # a leap over to the stage, once round in the air, down on a knee
    a, b, d = (p.x, k.top(), small), (1080.0, ground, big), 1

    def leaps(u, t):
        spin = 360 * ease((u - 0.1) / 0.62)
        pose = replace(raising(ease(u / 0.2), t), knees=0.9 * math.sin(math.pi * min(1.0, u * 1.1)), turn=14 + spin, body=10 + spin, left=hang(66), lids=eyes("happy" if u < 0.7 else "focused"),
                       left_foot=2.0, right_foot=1.5, look=(2.0, 2.0 * u), blown=(-0.5, -0.9 * u), flare=1.6)
        return pose, *arc(a, b, u, 40), {}

    p.go(1.0, leaps, hard=("turn", "body"))
    down, kneels = p.now, 0.95
    on["blows"].append(down)

    def kneel(u, _t):
        made, marks = bitair.knelt(SimpleNamespace(land_for=kneels * FPS, land_bounce=(1 - u) * kneels * FPS, land_cool=1.0, direction=d, waiting=False))
        return bitfine.Fine(**made), b[0], ground, big, {"marks": marks}

    p.go(kneels, kneel, quick=2.4)
    p.stand("stage", b[0])
    p.life.land_bounce = 0
    # up, and the third one from the air
    p.crouch(0.3)
    a, t0 = (p.x, ground, big), p.now
    air = [(0.0, *a), (0.3, 1086, 246, 0.80), (0.75, 1128, 196, 0.64), (1.4, 1160, 178, 0.60), (2.0, 1128, 188, 0.60), (2.5, 1146, 180, 0.60)]
    begins = 0.55
    on["casts"].append((t0 + begins, (1140, 42)))

    def floats(_u, t):
        x, y, size = bit_stage.way(air, t)
        if t < begins:
            pose, _, push = bit_stage.in_air(air, t, t)
            return pose, x, y, size, {"jet": 1.12 if push else 0.0}
        return casts(t - begins, 1.95 - t + begins, 1, "air"), x, y, size, {"jet": 0.8}

    p.go(2.45, floats)
    # onto the gear, which turns under it
    a = (p.x, bit_stage.way(air, 2.45)[1], 0.60)
    gx, gy = PLACES[2][0], PLACES[2][1] - 9.2 * SIDE
    c = (gx, gy, 0.44)

    def over_to(u, _t):
        pose = bitair.base(NOBODY, squash=1.04, knees=0.8 * math.sin(math.pi * u), turn=20, body=14, lean=6 - 10 * u, left=bitacts.up(-6), right=hang(50), lids=eyes("happy"), look=(2.2, 2.0))
        return pose, *arc(a, c, u, 26), {}

    p.go(0.5, over_to)
    on["rides"] = p.now
    long = 2.0

    def staggers(u, t):
        much, a_ = 0.45 + 0.75 * u, t * 11.0
        sway = math.sin(t * 4.6)
        pose = bitair.base(NOBODY, turn=-24, body=-18, lean=11 * sway * much, tilt=-9 * sway * much, hip=(2.5 * sway * much, 0.0), left=hang(62 + 26 * math.sin(t * 9)), right=hang(58 - 26 * math.sin(t * 9 + 1)),
                           steps=(7 * math.sin(a_), -7 * math.sin(a_)), left_foot=4.5 * max(0.0, math.cos(a_)), right_foot=4.5 * max(0.0, -math.cos(a_)), look=(-1.5, 2.6),
                           lids=eyes("happy" if u < 0.35 else "wide"), staff=1.0, blown=(0.5, 0.2))
        x = 15 * math.sin(t * 2.3) * much
        return pose, gx + x, gy + x * x / 90 - 2 * abs(math.cos(a_)), 0.44, {}

    p.go(long, staggers, quick=2.0)
    a, b = (p.x, gy, 0.44), (home, ground, big)

    def off_it(u, _t):
        spin = -360 * ease((u - 0.05) / 0.8)
        pose = bitair.base(NOBODY, knees=0.8, turn=-14 + spin, body=-10 + spin, left=bitacts.up(10), right=bitacts.up(4), lids=eyes("wide"), look=(-2, 2), left_foot=2, right_foot=2, staff=1.0)
        return pose, *arc(a, b, u, 34), {}

    p.go(0.72, off_it, hard=("turn", "body"))
    on["off"] = p.now
    p.stand("stage", home, 1.3)
    p.play(p.now + 1.35, [(p.now + 0.22, act("dizzy", 1.1))])
    # the last one, turning round; and it is glad
    p.play(p.now + 1.95, [(p.now, cast("turn", (1090, 42), 1))])
    t = p.now
    p.play(t + 2.45, [(t, act("dance", 1.75, eyes_="happy"))])
    return p, on


class Nobody:
    waiting = False
    direction, beat, hover_spin = 1, 0, 0


NOBODY = Nobody()


def film():
    """(gradients, what moves, what stands where nothing may)."""
    p, on = performance()
    clock, unit = Clock(len(p.steps), FPS), SIDE
    strike, begun = on["strike"], on["casts"]
    born = [t + BORN[n] for n, (t, _) in enumerate(begun)]
    print(f"{clock.seconds:.1f} s; spells at {[round(t, 1) for t, _ in begun]}, on the gear at {on['rides']:.1f}")
    defs, moving, stands = robot(p.steps, 0.0)
    hides, back_at, wall = on["behind"]
    tall = [num(wall) if hides <= i / FPS < back_at else str(H) for i in range(clock.frames)]
    defs += f'<clipPath id="wall"><rect width="{W}" height="{H}">{clock.steps("height", tall)}</rect></clipPath>'
    over, back, still_ = "", "", ""
    for n, (cx, cy) in enumerate(PLACES):
        wide, high = SIZES[n]
        left, top = cx - wide * unit / 2, cy - high * unit / 2
        apart, since = strike + 0.06 + 0.06 * abs(n - 1.5), born[n]

        def turning(t, since=since, apart=apart):
            return (0.55 * (t - since)) % 1 if t >= since else 0.0 if t > apart else 0.55 * (t + clock.seconds - since) % 1

        made = thing(n, clock, unit, turning)
        hops = [(1.0, 1.0)] * clock.frames
        for i in range(clock.frames):
            for s, much in ((i / FPS - since, 0.14), *(((i / FPS - on["rides"], 0.07), (i / FPS - on["off"] + 0.72, 0.06)) if n == 2 else ())):
                if 0 <= s < 0.7:
                    q = much * math.exp(-7 * s) * math.cos(20 * s)
                    hops[i] = (1 + q, 1 - q)
        made = f'<g transform="translate({num(-wide * unit / 2)} {num(-high * unit / 2)})">{made}</g>'
        back += there(clock, f'<g transform="translate({num(cx)} {num(cy)})">{moved(clock, made, "scale", hops, 0.01)}</g>', [(apart, since)], True)
        still_ += f'<g transform="translate({num(left)} {num(top)})">{thing(n, None, unit)}</g>'
        # apart: its squares fall and are gone
        rng = random.Random(n)
        few = [(left + (i + 1) * unit, top + (j + 1) * unit, INKS[c], rng.random(), rng.random()) for i, j, c in cells(ROWS[n]) if i % 2 == j % 2 == 0 and INKS[c] not in DARK]

        def falls(q, t, few=few, apart=apart, cx=cx):
            for x, y, ink, one, two in few:
                u = (t - apart - 0.12 * one) / (0.45 + 0.2 * two)
                if u < 1:
                    u = max(0.0, u)
                    stafflight._box(q, x + (x - cx) * 0.5 * u + (one - 0.5) * 30 * u, y - 26 * u + 90 * u * u, unit * 2 * (1 - u) + 1, QColor(ink))

        over += drawn(clock, falls, apart, apart + 0.75)
        # written in the air; the letters go there and lie down as the thing
        word, (at, (wx, wy)) = WRITES[n], begun[n]
        spots, many = stafflight.code_spots(word, wx, wy, 3), len(word)

        def writes(q, t, word=word, spots=spots, at=at, many=many):
            s, gap = t - at - 0.24, 0.62 / many
            if s < 0:
                return
            stafflight.draw_code(q, word, spots, s, unit=3, holds=9.0, times=[k * gap for k in range(many)])
            seen = min(many, int(s / gap) + 1)
            if seen < many or int(s * 6) % 2:
                x, y = spots[seen - 1]
                for j in range(7):
                    q.fillRect(round(x + stafflight.code_wide(word[seen - 1], 3) / 2) + 3, round(y) - 10 + 3 * j, 3, 3, QColor(MAGIC[0]))

        over += drawn(clock, writes, at + 0.2, at + GONE - 0.01)
        inked = stafflight.code_cells(word, spots, 3)
        ends = [(left + (i + 0.5) * unit, top + (j + 0.5) * unit, INKS[c]) for i, j, c in cells(ROWS[n]) if (i + j) % 2 == 0 and INKS[c] not in DARK]
        rng.shuffle(ends)
        flies = [(inked[k % len(inked)][1:], end, rng.random(), rng.random()) for k, end in enumerate(ends[:84])]

        def goes(q, t, flies=flies, since=since, begins=at + GONE):
            for (x, y), (ex, ey, ink), one, two in flies:
                u = max(0.0, min(1.0, (t - begins - 0.10 * one) / (since - begins - 0.12)))
                v = ease(u)
                bend = math.sin(math.pi * v)
                tone = QColor(MAGIC[1 if u < 0.5 else 2]) if u < 0.85 else QColor(ink)
                stafflight._box(q, mix(x, ex, v) + bend * (one - 0.5) * 46, mix(y, ey, v) - bend * (14 + 30 * two), mix(3, SIDE + 1, u) + 2 * bend, tone)

        over += drawn(clock, goes, at + GONE, since - 0.01)
    floor = f'<path d="M984 270H1212" stroke="{FLOOR}" stroke-width="1.6" stroke-linecap="round"/>'
    for at in (strike, *on["blows"]):
        foot, thrown = staff_foot(p, at), stafflight.Thrown(0.8)
        over += drawn(clock, lambda q, t, at=at, foot=foot, thrown=thrown: thrown.draw(q, *foot, t - at), at, at + 0.6)
    return (defs, f'{floor}{ties(clock, born, strike)}{back}<g clip-path="url(#wall)">{moving}</g>{name(clock, on["downs"])}{said(clock, strike)}{over}',
            f"{floor}{ties(None, born, strike)}{still_}{stands}{name(None, {})}{said(None, strike)}")


# --- the page -----------------------------------------------------------------------------------------------------------------------

DOES = ("Tabmancer, a small white robot in a cape, strikes with its staff, rides it to the name, hops along the letters and looks out from behind them. From "
        "four places it writes small spells in the air, and they become a chip, a circuit board, a turning gear, which it rides, and a window with tabs.")


def main(out):
    defs, moving, stands = film()
    top, foot = GROUND
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{NAME}</title>
<desc id="d">{NAME}, mechatronics engineer, robots end to end. Under it a line of code, {CODE.replace(chr(34), '&quot;')}. {DOES}</desc>
<style>@media (prefers-reduced-motion:reduce){{.still{{display:inline!important}}.moving{{display:none!important}}}}</style>
<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{foot}"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity="0.03"/></pattern>
<clipPath id="all"><rect width="{W}" height="{H}" rx="18"/></clipPath>
{defs}</defs>
<g clip-path="url(#all)"><rect width="{W}" height="{H}" fill="url(#bg)"/>{night()}<rect width="{W}" height="{H}" fill="url(#grid)"/>
{line()}
<g class="moving">{moving}</g>
<g class="still"><set attributeName="display" to="none"/>{stands}</g></g>
</svg>
'''
    Path(out).write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote {out}: {len(svg.encode()):,} bytes")


if __name__ == "__main__":
    main(sys.argv[2])
