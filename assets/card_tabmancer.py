"""The tabmancer card's scene: a team in Space, with Tabmancer itself beside it. One of the team asks you and has your answer, and
one that was closed comes back as the staff strikes. Drawn by a checkout of tabmancer (scripts/, 0.9.0 or later): its folder
has to be on sys.path before this is imported (cards.py does that)."""

import math
import re
from dataclasses import replace

import banner_svg as b
import bit_stage
from bit_stage import FPS, Floor, Performer, act
from bit_vectors import Clock, moved, num
from PySide6.QtGui import QColor, QGuiApplication

from tabmancer.desktop import bitfine, stafflight
from tabmancer.desktop.bitacts import CONJURE_S, ease
from tabmancer.desktop.pixelpictures import Square

APP = QGuiApplication.instance() or QGuiApplication([])
GREEN = ("#e8fff6", "#96facd", "#5ae2ac", "#26967a")
LONG, K = 15.0, 2.0
bit_stage.bit_vectors.LOOSE |= {"cape": 1.0, "head": 0.5}  # the card is seen at half its size
b.ASKS_AT = 18.0  # the bubble a little nearer to its head than in the banner
CLOSES, STRIKE = 3.2, 9.4 + CONJURE_S


class Taken:
    """A painter that only keeps the squares it is given."""

    def __init__(self):
        self.squares = []

    def fillRect(self, x, y, w, _h, ink):
        self.squares.append(Square(x + w / 2, y + w / 2, w, QColor(ink)))


def drawn(clock, paint, begins, ends):
    pictures = []
    for i in range(round(clock.seconds * b.FILM)):
        p = Taken()
        if begins <= i / b.FILM <= ends:
            paint(p, i / b.FILM)
        pictures.append(p.squares)
    return b.film(clock, pictures)


def robot(clock):
    home, ground, size = 676.0, 388.0, 1.12
    p = Performer({"here": Floor(home - 60, home + 60, ground, size)}, home)
    p.stand("here", home)
    p.life.land_bounce = 0
    p.play(LONG, [(0.3, act("wave", 1.3, eyes_="happy")), (4.2, act("look", 1.3, facing=-1)), (CLOSES + 3.4, act("yes", 0.9)),
                  (STRIKE - CONJURE_S, act("conjure", 1.6, facing=-1)), (STRIKE + 1.6, act("cheer", 1.6, eyes_="happy"))])
    s = p.steps[round(STRIKE * FPS) + 1]
    foot = bitfine.staff_ends(s.seen.pose)[1]
    big = s.size * bit_stage.K
    at = s.x + (foot.x() - bitfine.BOX[0] / 2) * big, s.y + bit_stage.MIDDLE * s.size + (foot.y() - bitfine.BOX[1] + 1) * big
    defs, moving, stands = bit_stage.bit(p.steps, 0.9, size * 2.6)
    thrown = stafflight.Thrown(1.0)
    hit = drawn(clock, lambda q, t: thrown.draw(q, *at, t - STRIKE), STRIKE, STRIKE + 0.6)
    return defs, b.either(moving + hit, stands), at


def raised(clock, head, foot):
    """It is closed: its squares fall; the staff's come, and it rises again."""
    there = b.stands_there(head)
    x, y = head.x * K, head.y * K
    r = head.r * K
    grid = [(i * 6.0, j * 6.0) for i in range(-5, 6) for j in range(-5, 6) if math.hypot(i, j) * 6 <= r]
    comes = STRIKE + 0.62

    def paint(q, t):
        for n, (dx, dy) in enumerate(grid):
            one = (n * 37 % 101) / 101
            if t < comes:
                u = (t - CLOSES - 0.15 * one) / 0.6
                if 0 <= u < 1 or u < 0:
                    u = max(0.0, u)
                    stafflight._box(q, x + dx * (1 + 0.4 * u), y + dy + (r - dy) * u * u, 6 * (1 - u) + 1, b.mixed(head.tint, "#1b2030", u))
            if STRIKE + 0.05 <= t < comes:
                u = min(1.0, max(0.0, (t - STRIKE - 0.05 - 0.2 * one) / 0.36))
                if 0 < u:
                    v = ease(u)
                    stafflight._box(q, foot[0] + (x + dx - foot[0]) * v, foot[1] + (y + dy - foot[1]) * v - 46 * math.sin(math.pi * v), 3 + 3 * u, QColor(GREEN[n % 3]))

    ring = f'<circle cx="{num(x)}" cy="{num(y)}" r="{num(r - 1)}" fill="none" stroke="#56606c" stroke-width="1.6" stroke-dasharray="4 5"/>'
    sizes = []
    for i in range(clock.frames):
        s = i / FPS - comes
        q = 0.22 * math.exp(-6 * s) * math.cos(17 * s) if 0 <= s < 0.8 else 0.0
        sizes.append((1 + q, 1 - q))
    body = f'<g transform="translate({num(x)} {num(y)})scale({num(K)})">{moved(clock, there, "scale", sizes, 0.01)}</g>'
    away = [(CLOSES, comes)]
    said = [num(float(not any(a <= i / FPS < c for a, c in away))) for i in range(clock.frames)]
    moving = f'<g opacity="{said[0]}">{clock.steps("opacity", said)}{body}</g>{b.on_off(clock, ring, [(CLOSES + 0.5, comes)])}{drawn(clock, paint, CLOSES, comes)}'
    return b.either(moving, f'<g transform="translate({num(x)} {num(y)})scale({num(K)})">{there}</g>')


def scene():
    """(what goes into its defs, the scene)."""
    clock = Clock(round(LONG * FPS), FPS)
    bends = {("lead", "api"): 7, ("lead", "ui"): -8, ("you", "ui"): 12, ("lead", "qa"): 6}
    M = b.Message
    scene = b.Scene(LONG, [M("lead", "api", 0.4), M("api", "lead", 2.6, "done"), M("you", "ui", 6.0, "own.answer"), M("lead", "api", 8.0), M("ui", "lead", 11.4, "done")],
                    bends, ("ui", 1.6))
    heads = {h.name: h for h in (b.Head("api", "claude", 52, 34, "working"), b.Head("lead", "claude", 126, 74, "working", lead=True),
                                 b.Head("ui", "agy", 208, 66, "waiting"))}
    qa = b.Head("qa", "codex", 50, 110, "working")
    you = b.Head("you", "", 222, 126, "")
    ties = "".join(f'<path d="{b.wire(x, y, bend)[0]}" fill="none" stroke="{b.TEAM}" stroke-opacity=".5" stroke-width="1.4"/>' for x, y, bend in (
        (heads["lead"], heads["api"], 7), (heads["lead"], heads["ui"], -8), (heads["lead"], qa, 6)))
    ties += f'<path d="{b.link(you, heads["ui"], bends)[0]}" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.2"/>'
    still = "".join(f'<g transform="translate({num(h.x)} {num(h.y)})">{b.stands_there(replace(h, state="asks") if h.name == "ui" else h)}</g>' for h in heads.values())
    space, flows = b.in_space(scene, heads, you, clock, still)
    asks = b.question(heads["ui"], clock, scene, flows)
    names = "".join(f'<text x="{num(h.x)}" y="{num(h.y + h.r + 12)}" fill="{"#e6e3dd" if h.lead else "#b9bfc8"}">{h.name}</text>' for h in (*heads.values(), qa))
    names += f'<text x="{num(you.x)}" y="{num(you.y + 19)}" fill="#8b949e">you</text>'
    defs, bit, foot = robot(clock)
    picture = (f'<rect width="840" height="420" fill="#0c0e13"/><g transform="scale({num(K)})">{ties}{space}<g font-family="{b.MONO}" font-size="10.5" text-anchor="middle">{names}</g>{asks}</g>'
               f'{raised(clock, qa, foot)}')
    shades = "".join(re.sub(r"^<(\w+)", rf'<\1 id="{name}"', shade) for shade, name in b.SHADES.items())
    line = '<path d="M560 388.5H800" stroke="#3a4352" stroke-width="1.8" stroke-linecap="round"/>'
    return defs + shades, picture + line + bit
