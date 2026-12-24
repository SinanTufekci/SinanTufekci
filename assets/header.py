"""The profile's header: the name and what I do, and Bit, the robot of tabmancer, about them. Two of them:

  letters   Bit has the whole picture: it comes flying, goes along the letters of the name, plays hide and seek behind
            them, slides down, lights the four words as it hops along them, flies a figure eight, dances, and is off.
  chain     Bit is the robot at the end of the chain the words name: a pulse goes from the microcontroller along the
            copper to the driver and on to Bit, who does what it says, and the feedback goes back.

Bit is drawn and moved by a checkout of tabmancer (scripts/bit_stage.py): paths and SMIL, no script, no picture.

usage: <tabmancer>/.venv/Scripts/python assets/header.py <tabmancer> letters|chain assets/header.svg
(on Windows: the name is written with Segoe UI Bold, as shapes, so that Bit's feet meet the letters everywhere)"""

import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(sys.argv[1]) / "scripts"), str(Path(sys.argv[1]) / "src")]

import bit_stage
import bit_vectors
from bit_stage import FPS, Floor, Performer, act, hop
from bit_vectors import Clock, moved, num
from PySide6.QtGui import QFont, QGuiApplication, QRawFont

from tabmancer.desktop import bitair
from tabmancer.desktop.bitacts import ease, eyes, hang, mix, reach, up

W, H = 1400, 300
ACCENT, LIT = "#d97757", "#ffc2a6"
FEEDBACK = "#6cb4ff"
SANS = "'Segoe UI', system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Mono', 'SF Mono', Menlo, Consolas, monospace"
NAME = "Sinan Tüfekci"
WORDS = ("firmware", "PCB", "control", "the tools around them")
CHAR = 14.06  # a letter of the lower line is so wide
APP = QGuiApplication.instance() or QGuiApplication([])


# --- what is written ---------------------------------------------------------------------------------------------------

def letters():
    """The name's letters as shapes: (letter, path, its box: left, top, right, bottom)."""
    font, x, out = QRawFont("C:/Windows/Fonts/segoeuib.ttf", 72.0, QFont.HintingPreference.PreferNoHinting), 90.0, []
    marks = font.glyphIndexesForString(NAME)
    for letter, mark, step in zip(NAME, marks, font.advancesForGlyphIndexes(marks, QRawFont.LayoutFlag.KernedAdvances), strict=True):
        path = font.pathForGlyph(mark)
        if not path.isEmpty():
            path.translate(x, 128.0)
            box, d, i = path.boundingRect(), "", 0
            while i < path.elementCount():
                e = path.elementAt(i)
                if e.isCurveTo():
                    a, b = path.elementAt(i + 1), path.elementAt(i + 2)
                    d += f"C{bit_vectors.row((e.x, e.y, a.x, a.y, b.x, b.y), 1)}"
                    i += 2
                else:
                    d += f"{'M' if e.isMoveTo() else 'L'}{bit_vectors.row((e.x, e.y), 1)}"
                i += 1
            out.append((letter, d + "Z", (box.left(), box.top(), box.right(), box.bottom())))
        x += step.x()
    return out


def spring(clock, inner, downs, deep):
    """Pressed down as something lands on it (deep below 0: knocked up), and back again."""
    def at(t):
        return sum(deep * math.exp(-7 * s) * math.sin(min(1.0, s / 0.06) * math.pi / 2) * math.cos(18 * max(0.0, s - 0.06))
                   for s in (t - d for d in downs) if 0 <= s < 0.7)
    return moved(clock, inner, "translate", [(0.0, at(i / FPS)) for i in range(clock.frames)], 0.12) if downs else inner


def name(clock, downs):
    """The name; a dark edge keeps it apart from what passes behind it."""
    shapes = "".join(spring(clock, f'<path d="{d}"/>', downs.get(n, ()), 4.0) for n, (_, d, _) in enumerate(letters()))
    return f'<g fill="#e6e3dd" stroke="#0b101a" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{shapes}</g>'


def words(clock, lit, ups=None):
    """The line under the name and the four words; lit: when each lights up."""
    x, out = 92.0, ""
    for n, word in enumerate(WORDS):
        long = len(word) * CHAR
        tones = []
        for i in range(clock.frames):
            on = max((min(1.0, (i / FPS - t) / 0.08) * max(0.0, 1 - (i / FPS - t) / 1.1) for t in lit.get(n, ()) if i / FPS >= t), default=0.0)
            tones.append(tuple(mix(int(ACCENT[k:k + 2], 16), int(LIT[k:k + 2], 16), on) for k in (1, 3, 5)))
        light = clock.animate("fill", tones, 6, lambda v: "#" + "".join(f"{round(c):02x}" for c in v)) if lit.get(n) else ""
        out += spring(clock, f'<text x="{num(x)}" y="238" textLength="{num(long)}" fill="{ACCENT}">{light}{word}</text>', (ups or {}).get(n, ()), -6.0)
        x += long + CHAR
        if n < 3:
            out += f'<text x="{num(x)}" y="238" fill="#56606c">→</text>'
            x += 2 * CHAR
    return (f'<g stroke="#0a0f18" stroke-width="5" stroke-linejoin="round" paint-order="stroke"><text x="92" y="182" font-family="{SANS}" '
            f'font-size="32" fill="#9aa3ad">Mechatronics engineer · robots, end to end</text><g font-family="{MONO}" font-size="24">{out}</g></g>')


def word_at(n):
    """A word's left and right."""
    left = 92 + sum(len(w) + 3 for w in WORDS[:n]) * CHAR
    return left, left + len(WORDS[n]) * CHAR


# --- letters: Bit has the whole picture -----------------------------------------------------------------------------------

def on_letters():
    small, less, near, big = 0.42, 0.37, 0.80, 0.95  # on the letters, under the words, behind the name, on the right
    box = [b for _, _, b in letters()]
    S, _, n1, _, n2, T, _, f, _, k, _, i2 = box
    at = {key: (b[0] + b[2]) / 2 for key, b in zip(("S", "i", "n", "a", "m", "T", "u", "f", "e", "k", "c", "j"), box, strict=True)}
    ground, under = 262.0, 297.0
    floors = {"S": Floor(S[0] + 8, S[2] - 8, S[1] + 2, small), "nan": Floor(n1[0] + 6, n2[2] - 4, n1[1] + 1, small),
              "T": Floor(T[0] + 6, T[2] - 6, T[1], small), "f": Floor(f[0] + 8, f[2] - 2, f[1] + 1, small),
              "k": Floor(k[0], k[0] + 14, k[1], small), "j": Floor(at["j"] - 3, at["j"] + 3, i2[1], small),
              "right": Floor(930, 1310, ground, big),
              "under": Floor(40, 900, under, less)}
    p = Performer(floors)
    p.rise = 5.0
    downs, lit, wups = {}, {}, {}

    def lands_on(letter, t):
        downs.setdefault(letter, []).append(t)

    # it comes from far away, over the right side, and lands on the last letter but two
    p.fly([(0.0, 1376, 40, 0.05), (0.55, 1210, 120, 0.16), (1.1, 960, 130, 0.30), (1.5, 740, 66, 0.40), (1.85, 600, 60, small),
           (2.25, at["k"] + 4, k[1], small)], lands=True, stars=((0.6, 1.3),), fades=(0.2, 0.0))
    p.stand("k", at["k"])
    lands_on(9, 2.25)
    t_f, t_t = 3.8, 4.45
    cues = [(2.5, act("wave", 0.95, eyes_="happy")), (t_f - 0.3, hop("f", at["f"], 0.3)), (t_t - 0.4, hop("T", at["T"], 0.4)),
            (4.62, act("spin", 0.75))]
    lands_on(7, t_f)
    lands_on(5, t_t)
    p.play(5.42, cues)

    # hide and seek: behind the letters, seen only over their feet's line
    wall = 129.0
    hides = [(p.now, 1e9)]
    start, low = p.x, 215.0

    def behind(k):  # off the T, over its back
        y = mix(T[1], low, k) - 30 * k * (1 - k)
        return bitair.base(NOBODY, lift=1.0, squash=1.04, knees=0.5, left=up(-8), right=up(-8), lids=eyes("happy"), look=(1.5, 1.5)), [], mix(
            start, at["u"], ease(k)), y, small, None

    p.by_hand(0.42, behind)
    clip_from = 5.42 + 0.42 * 0.45

    def peek(x, way_, mood, tall=136.0, deep=262.0):
        def moment(k):
            out = ease(k / 0.16) * ease((1 - k) / 0.13)
            look_ = math.sin(k * 9.0)
            pose = bitair.base(NOBODY, lift=0.0, turn=16 * way_ * look_, tilt=5 * way_ * look_, look=(2.8 * way_ * look_, 0.4), blush=mood == "happy",
                               lids=eyes(mood), left=reach(15, 47, front=False), right=reach(95, 47, front=False), antenna=14 * math.cos(k * 14) * (1 - k))
            return pose, [], x, mix(deep, tall, out), near, None
        return moment

    p.by_hand(0.98, peek(at["e"] + 10, 1, "wide"))
    p.by_hand(0.12, lambda k: (bitair.base(NOBODY), [], mix(at["e"], at["a"] + 6, ease(k)), low + 60, near, None))
    p.by_hand(0.98, peek(at["a"] + 6, -1, "happy"))
    p.by_hand(0.1, lambda k: (bitair.base(NOBODY), [], at["a"], low + 60, small, None))
    up_at, frm = p.now, p.x
    lands = up_at + 0.5

    def out_again(k):  # up from behind, onto the S
        y = mix(low, S[1] + 2, ease(k * 1.25)) - 18 * math.sin(math.pi * min(1.0, k * 1.02))
        pose = bitair.base(NOBODY, squash=1.05, turn=-16, lean=-7 * math.cos(k * 3), left=up(-10), right=up(-10), knees=0.6 * math.sin(math.pi * k),
                           lids=eyes("happy"), look=(-2, mix(-2, 2, k)))
        return pose, [], mix(frm, at["S"], k), y, small, None

    p.by_hand(0.5, out_again)
    hides = [(clip_from, up_at + 0.24)]
    p.stand("S", at["S"], 1.2)
    lands_on(0, lands)
    t = lands
    p.play(t + 0.85, [(t + 0.2, act("worried", 0.6, facing=-1))])

    # down the S's side and past the lines, to the lower edge
    x0, x1 = p.x, S[0] - 38

    def slide(k):
        down = ease((k - 0.12) / 0.88) ** 1.2
        hold = ease(k / 0.15) * ease((0.80 - k) / 0.1)
        pose = bitair.base(NOBODY, squash=1.05, lift=0.0, lean=-6 * hold, turn=14 * hold, tilt=4 * hold, left_foot=2.0, right_foot=1.0,
                           right=up(2) if hold > 0.3 else hang(40), left=up(-12) if k < 0.8 else hang(48), lids=eyes("happy" if k < 0.75 else "wide"),
                           look=(1.0, 2.6), antenna=-20 * hold)
        return (pose, [], mix(x0, x1, ease(k / 0.24)), mix(S[1] + 2, under, down) - 6 * math.sin(math.pi * min(1.0, k / 0.25)), mix(small, less, ease(k)),
                None)

    p.by_hand(0.95, slide)
    p.stand("under", x1, 1.2)
    p.rise = 15.0
    p.play(p.now + 0.17, [])
    # under the four words, and up against each with its head: it lights
    for n in range(4):
        middle = sum(word_at(n)) / 2
        p.run(middle - 16)
        t = p.now
        lit[n], wups[n] = [t + 0.17], [t + 0.17]
        p.play(t + 0.37, [(t, hop("under", middle + 16, 0.36))])
    p.run(815)

    # off, the figure eight, and down on the right
    p.crouch(0.4)
    t, x = p.now, p.x
    mid, wide, tall, long = (1080.0, 180.0), 225.0, 56.0, 3.3
    eight = [(t + 1.2 + long * n / 16, mid[0] + wide * math.sin(math.tau * n / 16), mid[1] + tall * math.sin(2 * math.tau * n / 16),
              0.58 + 0.10 * math.cos(math.tau * n / 16)) for n in range(17)]
    down = t + 1.2 + long + 0.8
    p.fly([(t, x, under, less), (t + 0.35, x + 8, under - 22, 0.40), (t + 0.8, 940, 232, 0.52), *eight, (down - 0.5, 1150, 210, 0.86), (down, 1130, ground, big)],
          lands=True, off=True, stars=((t + 1.9, t + 2.6), (t + 3.7, t + 4.3)), glitter=(t + 1.2, t + 1.2 + long))
    p.stand("right", 1130, 1.2)
    ends = down + 4.75
    p.play(ends, [(down + 0.25, act("dance", 1.55, eyes_="happy")), (down + 1.85, act("idea", 1.3)), (down + 3.15, act("cheer", 1.6, eyes_="happy"))])
    p.crouch(0.4)
    t, x = p.now, p.x
    p.fly([(t, x, ground, big), (t + 0.3, x + 4, ground - 22, 0.92), (t + 0.8, 1210, 170, 0.5), (t + 1.3, 1330, 96, 0.2), (t + 1.5, 1376, 40, 0.05)],
          off=True, fades=(0.0, 0.25))
    p.wait(0.1)
    print(f"down on the right at {down:.2f}, off at {t:.2f}, gone at {p.now:.2f} of {len(p.steps) / FPS:g}")

    clock = Clock(len(p.steps), FPS)
    defs, moving, stands = bit_stage.bit(p.steps, down + 0.9, big)
    tall_ = [f"{num(wall)}" if any(a <= i / FPS < b for a, b in hides) else num(ground + 1) if i / FPS > down - 1 else str(H) for i in range(clock.frames)]
    defs += f'<clipPath id="wall"><rect width="{W}" height="{H}">{clock.steps("height", tall_)}</rect></clipPath>'
    # the floor on the right is there while it is on it
    there = [(ease((i / FPS - down + 0.1) / 0.45) * ease((t + 0.55 - i / FPS) / 0.4), 1.0) for i in range(clock.frames)]
    line = '<path d="M-200 0H200" stroke="#3a4352" stroke-width="1.6" stroke-linecap="round"/>'
    floor = f'<g transform="translate(1130 {num(ground)})">'
    floor_moving = floor + moved(clock, line, "scale", [(max(0.001, a), b) for a, b in there], 0.01) + "</g>"
    said = name(clock, downs) + words(clock, lit, wups)
    return defs, f'{floor_moving}<g clip-path="url(#wall)">{moving}</g>{said}', f"{floor}{line}</g>{stands}" + name(clock, {}) + words(clock, {})


# --- chain: Bit at the end of it --------------------------------------------------------------------------------------------

MX, MY, SIZE = 902, 148, 80  # the microcontroller
DX, DY = 1066, 214  # the driver
PAD = (1172, 266, 196)  # what Bit stands on: left, top, how wide


def traces():
    """The copper: in from the left, to the driver, to Bit's pad, and the feedback's way back."""
    into = [f"M{MX - 68} {MY + 64 + k * 18}H{MX - 44}L{MX - 22} {MY + 24 + k * 18}H{MX - 6}" for k in range(3)]
    on = [f"M{MX + SIZE} {MY + 18 + k * 14}H{MX + SIZE + 22 + k * 6}L{DX - 24 - (3 - k) * 4} {DY + 7 + k * 8}H{DX - 6}" for k in range(4)]
    out = [f"M{DX + 40} {DY + 9 + k * 9}H{DX + 66 - k * 8}L{DX + 92 - k * 7} {PAD[1] + 2.5 + k * 3.5}H{PAD[0]}" for k in range(3)]
    back = f"M{PAD[0] + 98} {PAD[1] + 12}V{PAD[1] + 24}H{MX + 40}V{MY + SIZE + 8}"
    return into, on, out, back


def pulses(clock, path, trips, long, colour):
    """A point that goes along a trace at these seconds, for so long each."""
    times, ways = [0.0], [0.0]
    trips = sorted(trips)
    assert all(b - a > long for a, b in zip(trips, [*trips[1:], clock.seconds], strict=True)), "one at a time on a trace"
    for t in trips:
        times += [t, t + long, t + long]
        ways += [0.0, 1.0, 0.0]
    times, ways = [*times, clock.seconds], [*ways, 0.0]
    seen = ["visible" if any(t <= i / FPS < t + long for t in trips) else "hidden" for i in range(clock.frames)]
    return (f'<circle r="3.2" fill="{colour}" visibility="{seen[0]}">{clock.steps("visibility", seen)}<animateMotion path="{path}" calcMode="linear" '
            f'keyPoints="{";".join(num(w) for w in ways)}" keyTimes="{";".join(num(t / clock.seconds, 4) for t in times)}" {clock.tail()}/></circle>')


def lights(clock, inner, when, low, fade=0.5):
    """Something that lights up at these seconds, and goes out again."""
    values = [(max([low, *(1 - (1 - low) * min(1.0, (i / FPS - t) / fade) for t in when if t <= i / FPS)]),) for i in range(clock.frames)]
    return f'<g opacity="{num(values[0][0])}">{clock.animate("opacity", values, 0.03, lambda v: num(v[0]))}{inner}</g>'


def board(clock, commands, answers, knocks):
    """The microcontroller, a crystal, an LED, passives and the driver on their copper; what runs along it, and when."""
    into, on, out, back = traces()
    drawn = "".join(f'<path d="{path}" fill="none" stroke="{colour}" stroke-opacity="0.3" stroke-width="2.4" stroke-linecap="round" '
                    f'stroke-linejoin="round"/>' for path, colour in [*((p, ACCENT) for p in into + on + out), (back, FEEDBACK)])
    drawn += "".join(f'<circle cx="{x}" cy="{y}" r="4.2" fill="#0d1320" stroke="#b07a62" stroke-width="2"/>' for x, y in (
        (MX - 68, MY + 64), (MX - 68, MY + 82), (MX - 68, MY + 100), (MX + 40, MY + SIZE + 8)))
    for x, y in ((MX + SIZE + 34, MY + 18), (MX - 40, MY + 37)):
        drawn += (f'<rect x="{x - 7}" y="{y - 3.5}" width="14" height="7" rx="1.5" fill="#3a3140"/>'
                  f'<rect x="{x - 7}" y="{y - 3.5}" width="3.5" height="7" fill="#c9cfd6"/><rect x="{x + 3.5}" y="{y - 3.5}" width="3.5" height="7" fill="#c9cfd6"/>')
    if clock:
        for k, path in enumerate(into):
            drawn += pulses(clock, path, [c + 0.07 * k for c in commands], 0.42, "#ffb08f")
        for k, path in enumerate(on):
            drawn += pulses(clock, path, [c + 0.52 + 0.05 * k for c in commands] + [c + 0.05 * k for c in knocks], 0.45, "#ffb08f")
        for k, path in enumerate(out):
            drawn += pulses(clock, path, [c + 1.08 + 0.05 * k for c in commands] + [c + 0.55 + 0.05 * k for c in knocks], 0.34, "#ffb08f")
        drawn += "".join(pulses(clock, back, [a + gap for a in answers], 0.95, "#a8d4ff") for gap in (0.0, 0.14))
    pins = ""
    for k in range(8):
        o = 9 + k * 9
        pins += (f'<path d="M{MX - 6} {MY + o + 1.75}h6M{MX + SIZE} {MY + o + 1.75}h6M{MX + o + 1.75} {MY - 6}v6M{MX + o + 1.75} {MY + SIZE}v6" '
                 'stroke="#8a929c" stroke-width="3.5"/>')
    edge = f'<rect x="{MX}" y="{MY}" width="{SIZE}" height="{SIZE}" rx="5" fill="none" stroke="#ffb08f" stroke-width="1.6"/>'
    chip = (f'{pins}<rect x="{MX}" y="{MY}" width="{SIZE}" height="{SIZE}" rx="5" fill="url(#chip)" stroke="#3a4352" stroke-width="1.5"/>'
            f'<rect x="{MX + 8}" y="{MY + 8}" width="{SIZE - 16}" height="{SIZE - 16}" rx="3" fill="none" stroke="#fff" stroke-opacity="0.04"/>'
            f'<circle cx="{MX + 12}" cy="{MY + 12}" r="3" fill="#0b0f15" stroke="#3a4352"/>')
    if clock:
        chip += lights(clock, edge, [c + 0.45 for c in commands] + knocks, 0.0)
        chip = spring(clock, chip, knocks, 3.0)
    led = f'<circle cx="{MX - 21}" cy="{MY + 7}" r="3.4" fill="#7ee0a1"/>'
    drawn += (chip + f'<rect x="{MX + 12}" y="{MY + SIZE + 16}" width="26" height="12" rx="6" fill="url(#metal)" stroke="#5a636e"/>'
              f'<rect x="{MX - 28}" y="{MY + 2}" width="14" height="10" rx="1.5" fill="#1f3a2b"/>'
              + (lights(clock, led, commands + [a + 0.95 for a in answers] + knocks, 0.2) if clock else led))
    legs = "".join(f'<path d="M{DX - 6} {DY + 6.75 + k * 9}h6M{DX + 34} {DY + 6.75 + k * 9}h6" stroke="#8a929c" stroke-width="3.5"/>' for k in range(4))
    drawn += (f'{legs}<rect x="{DX}" y="{DY}" width="34" height="42" rx="3" fill="url(#chip)" stroke="#3a4352" stroke-width="1.5"/>'
              f'<path d="M{DX + 12} {DY}a5 5 0 0 0 10 0" fill="#0b0f15" stroke="#3a4352"/>')
    x, y, wide = PAD
    drawn += (f'<rect x="{x}" y="{y}" width="{wide}" height="12" rx="3" fill="url(#chip)" stroke="#3a4352" stroke-width="1.5"/>'
              + (lights(clock, contacts(), [c + 1.42 for c in commands] + [c + 0.89 for c in knocks], 0.3, 0.7) if clock else contacts()))
    return drawn


def contacts():
    x, y, wide = PAD
    return "".join(f'<rect x="{num(x + 14 + n * (wide - 40) / 7)}" y="{y + 4}" width="12" height="4" rx="1" fill="#ffb08f"/>' for n in range(8))


def on_chain():
    big, small = 0.76, 0.40
    home = PAD[0] + PAD[2] / 2
    floors = {"pad": Floor(PAD[0] + 40, PAD[0] + PAD[2] - 40, PAD[1], big), "chip": Floor(MX + 12, MX + SIZE - 12, MY - 6, small),
              "driver": Floor(DX + 10, DX + 24, DY, small)}
    p = Performer(floors, home)
    p.stand("pad", home)
    p.life.land_bounce = 0
    commands = [0.3, 2.9, 5.4, 7.2, 10.4]
    there = [c + 1.45 for c in commands]
    answers, knocks = [], []
    cues = [(0.35, act("look", 1.0, eyes_="left"))]
    for n, (name_, long, more) in enumerate((("wave", 1.15, {"eyes_": "happy"}), ("jump", 0.8, {"eyes_": "happy"}), ("spin", 0.8, {}), ("dance", 2.0, {"eyes_": "happy"}))):
        cues.append((there[n], act(name_, long, **more)))
        if name_ == "jump":
            cues.append((there[n] + 0.8, act("jump", 0.8, **more)))
            long = 1.6
        answers.append(there[n] + long)
        if n:
            cues.append((commands[n] + 0.6, act("look", 0.8, eyes_="left")))
    p.play(there[4], cues)
    # it is told to fly: over the chips and back, and onto the microcontroller
    p.crouch(0.4, -1)
    t, x = p.now, p.x
    long, centre, wide, tall = 3.0, (1096.0, 130.0), 210.0, 37.0
    eight = [(t + 1.0 + long * n / 16, centre[0] + wide * math.cos(math.tau * n / 16), centre[1] - tall * math.sin(2 * math.tau * n / 16),
              0.50 - 0.06 * math.cos(math.tau * n / 16)) for n in range(17)]
    down = t + 1.0 + long + 1.0
    chip = MX + SIZE / 2
    p.fly([(t, x, PAD[1], big), (t + 0.35, x + 10, PAD[1] - 34, 0.70), *eight, (down - 0.6, 1030, 92, small), (down, chip, MY - 6, small)], lands=True, off=True,
          stars=((t + 2.2, t + 3.0),), glitter=(t + 1.0, t + 1.0 + long))
    knocks.append(down)
    p.rise = 22.0
    p.stand("chip", chip, 1.3)
    more = down + 1.75
    p.play(down + 2.85, [(down + 0.3, act("look", 0.6, eyes_="down")), (down + 0.95, act("jump", 0.8, eyes_="happy")), (more + 0.1, act("wave", 1.0, eyes_="happy"))])
    knocks.append(more - 0.12)
    # home by the driver
    t = p.now
    p.play(t + 1.0, [(t, hop("driver", DX + 17, 0.5)), (t + 0.55, act("tap", 0.4))])
    p.crouch(0.3)
    t, x = p.now, p.x
    back = t + 1.7
    p.fly([(t, x, DY, small), (t + 0.3, x + 4, DY - 26, 0.42), (t + 0.9, 1190, 128, 0.58), (back - 0.45, home + 14, 190, 0.72), (back, home, PAD[1], big)],
          lands=True, off=True)
    p.stand("pad", home, 1.2)
    answers.append(back + 0.1)
    print(f"on the chip at {down:.2f}, home at {back:.2f}")
    commands.append(back - 0.95)
    there.append(back + 0.5)
    p.play(there[5] + 2.25, [(there[5], act("cheer", 1.75, eyes_="happy"))])
    answers.append(there[5] + 0.8)

    clock = Clock(len(p.steps), FPS)
    defs, moving, stands = bit_stage.bit(p.steps, there[0] + 0.55, big)
    defs += ('<linearGradient id="chip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e2532"/><stop offset="1" stop-color="#11161f"/>'
             '</linearGradient><linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d6dbe0"/><stop offset="1" '
             'stop-color="#7d8590"/></linearGradient>')
    lit = {0: commands, 1: [c + 0.5 for c in commands], 2: [c + 1.05 for c in commands], 3: [a + 0.95 for a in answers]}
    return (defs, board(clock, commands, answers, knocks) + moving + name(clock, {}) + words(clock, lit),
            board(None, [], [], []) + stands + name(clock, {}) + words(clock, {}))


class Nobody:
    waiting = False
    direction, beat, hover_spin = 1, 0, 0


NOBODY = Nobody()


# --- the page -----------------------------------------------------------------------------------------------------------------

SAID = {"letters": "Bit, a small robot, comes flying on its jetpack, lands on the letters of the name, hides behind them, slides down, lights "
                   "up the four words as it hops along them, flies a figure eight, dances and is off again.",
        "chain": "Beside the name a microcontroller sends pulses along copper traces to a driver and on to Bit, a small robot, who does what "
                 "they say, and feedback goes back."}


def main(which: str, out: str) -> None:
    defs, moving, stands = {"letters": on_letters, "chain": on_chain}[which]()
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{NAME}</title>
<desc id="d">{NAME}, mechatronics engineer building robots end to end, from firmware and PCBs to control and the tools around them. {SAID[which]}</desc>
<style>@media (prefers-reduced-motion:reduce){{.still{{display:inline!important}}.moving{{display:none!important}}}}</style>
<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1320"/><stop offset="1" stop-color="#080b12"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity="0.025"/></pattern>
{defs}</defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/><rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>
<g class="moving">{moving}</g>
<g class="still"><set attributeName="display" to="none"/>{stands}</g>
</svg>
'''
    Path(out).write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote {out}: {len(svg.encode()):,} bytes")


if __name__ == "__main__":
    main(sys.argv[2], sys.argv[3])
