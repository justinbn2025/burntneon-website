#!/usr/bin/env python3
"""Draws static/img/notes.svg: the sheet music behind the Demos section on the Music page.

Run from the repo root:  python3 tools/make_notes_svg.py

The tune is made up, but the notation is correct.

Rhythm: every bar is in 4/4 and adds up to exactly four beats, rests included. The rhythm of
each bar is written out in RHYTHMS below; only the pitches are random (change SEED for others).

Symbols: filled note heads always carry a stem; hollow heads are half notes (with a stem) or
whole notes (without); eighth notes are beamed in pairs or fours inside one half of a bar, so a
beam never crosses a barline or the middle of a bar; a lone eighth carries a flag; stems go up
for notes below the middle line and down for notes on or above it; a dot sits in a space.

Rests: a whole rest hangs from the second line down, alone and centred in a narrow bar; a half
rest sits on the middle line; quarter and eighth rests stand where their beat falls; a dotted
quarter rest is a quarter rest with a dot in the third space.

Spacing: each note or rest is given room according to how long it lasts, so a bar is filled from
barline to barline and nothing is bunched at the left. The room grows by about 1.5 times each time
the length doubles (an eighth 1, a quarter 1.5, a half 2.25, a whole 3.4), which is how engraved
music is spaced, so busy bars come out wider than quiet ones.
"""
import math, random
from pathlib import Path

SEED = 11
SP = 14.0                 # distance between staff lines
HALF = SP / 2             # one step of pitch (line to space)
LEAD = 26.0               # room between a barline and the first note of the bar
UNIT = 31.0               # room given to one eighth note; longer values get more (see room())
STEM = 49.0               # 3.5 spaces
RX, RY, TILT = 9.5, 6.8, -22
# (x where the staff starts, y of its top line, length): three staves, as in the original design
STAVES = [(0, 0, 1900), (260, 150, 1700), (560, 300, 1500)]

# The rhythm of every bar, staff by staff. q quarter, h half, w whole, 'h.' dotted half,
# 'q.' dotted quarter, e a lone flagged eighth, e2 / e4 two or four beamed eighths.
# Rests: qr quarter, 'qr.' dotted quarter, hr half, wr whole (a whole bar), er eighth.
RHYTHMS = [
    [["h", "q", "q"], ["e2", "e2", "h"], ["q", "qr", "q", "q"], ["q.", "e", "h"], ["e4", "q", "q"],
     ["h", "er", "e", "q"], ["q", "q", "h"], ["wr"], ["e2", "q", "h"], ["q", "q", "q", "q"]],
    [["q", "q", "e2", "q"], ["h.", "q"], ["qr.", "e", "h"], ["e4", "e2", "q"], ["h", "hr"],
     ["q", "q", "q", "q"], ["q", "q", "h"], ["w"], ["e2", "q", "h"]],
    [["e2", "q", "h"], ["q", "q", "qr", "q"], ["h", "q.", "e"], ["er", "e", "q", "h"], ["e4", "h"],
     ["h.", "qr"], ["q", "e2", "q", "q"], ["h", "h"]],
]
LENGTH = {"q": 1, "h": 2, "w": 4, "h.": 3, "q.": 1.5, "e": 0.5, "e2": 1, "e4": 2,
          "qr": 1, "qr.": 1.5, "hr": 2, "wr": 4, "er": 0.5}

def room(beats):
    """Width given to a note or rest lasting this many beats: 1.5 times wider for each doubling."""
    return UNIT * (beats / 0.5) ** math.log2(1.5)

def f(v): return ("%.1f" % v).rstrip("0").rstrip(".")

def ellipse(cx, cy, rx, ry, deg, n=28, reverse=False):
    a = math.radians(deg); pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    if reverse: pts.reverse()
    return "M" + "L".join("%s %s" % (f(x), f(y)) for x, y in pts) + "z"

def head(x, y, kind):
    if kind == "filled":
        return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" transform="rotate(%d %s %s)"/>' % (f(x), f(y), RX, RY, TILT, f(x), f(y))
    if kind == "half":      # hollow, tilted, with a slim opening
        return '<path fill-rule="evenodd" d="%s%s"/>' % (ellipse(x, y, RX, RY, TILT), ellipse(x, y, 7.3, 3.1, TILT - 6, reverse=True))
    return '<path fill-rule="evenodd" d="%s%s"/>' % (ellipse(x, y, 11.5, 7.0, 0), ellipse(x, y, 5.4, 4.7, 60, reverse=True))   # whole

def up(p): return p > 4                    # below the middle line: stem up
def stem_x(x, is_up): return x + 7.4 if is_up else x - 9.6      # left edge of a 2.2-wide stem
def stem(x, y, tip, is_up):
    top, bottom = (tip, y - 1.5) if is_up else (y + 1.5, tip)
    return '<rect x="%s" y="%s" width="2.2" height="%s"/>' % (f(stem_x(x, is_up)), f(top), f(bottom - top))

def flag(x, tip, is_up):
    sx = stem_x(x, is_up) + 2.2
    if is_up:  return '<path d="M%s %sc2 12 16 14 14 32c-2-10-9-14-14-15z"/>' % (f(sx), f(tip))
    return '<path d="M%s %sc2-12 16-14 14-32c-2 10-9 14-14 15z"/>' % (f(sx), f(tip))

def dot(x, y, p):
    return '<circle cx="%s" cy="%s" r="2.7"/>' % (f(x + 17), f(y - HALF if p % 2 == 0 else y))     # a dot sits in a space

def rest(kind, x, y0):
    """A rest, drawn against the staff whose top line is at y0."""
    if kind == "wr":      # a block hanging from the second line down
        return '<rect x="%s" y="%s" width="19" height="7.4"/>' % (f(x - 9.5), f(y0 + SP))
    if kind == "hr":      # a block sitting on the middle line
        return '<rect x="%s" y="%s" width="19" height="7.4"/>' % (f(x - 9.5), f(y0 + 2 * SP - 7.4 + 1.4))
    if kind == "qr":
        d = ("M-2.6 0L5.6 10.6C2.4 14.4 1.6 18.6 6.2 25L5.2 26.2C1 23.4-4.6 25.6-0.4 33.6L-1.8 34.6"
             "C-9 27.4-6.4 20.6 0.4 21.6L-6.4 12.6C-2.6 9.4-2.2 5.6-4.6 1.4z")
        return '<path transform="translate(%s %s)" d="%s"/>' % (f(x), f(y0 + 10.5), d)
    if kind == "qr.":     # a quarter rest with a dot in the third space
        return rest("qr", x, y0) + '<circle cx="%s" cy="%s" r="2.7"/>' % (f(x + 13), f(y0 + 1.5 * SP))
    # eighth rest: a dot in the third space with a hook and a slanted stroke
    d = "M6.6 0L8.6 0.4L1.6 22L-0.6 22L5 4.6C2.6 7.4-0.6 8.4-3.4 7.4L-3 5.6C0.6 6 4.4 4 6.6 0z"
    return ('<g transform="translate(%s %s) scale(1.2)"><circle cx="-3.6" cy="4.4" r="3.5"/><path d="%s"/></g>' % (f(x), f(y0 + 16), d))

def beamed(xs, ys, ps):
    """Two or four eighths under one beam: one stem direction for the group, a gently sloped beam."""
    is_up = up(max(ps, key=lambda p: abs(p - 4)))
    sgn = -1 if is_up else 1
    t0, t1 = ys[0] + sgn * STEM, ys[-1] + sgn * STEM
    lim = HALF * (1 if len(xs) == 2 else 1.5)                # keep the slope gentle
    if abs(t1 - t0) > lim:
        if (t1 > t0) == is_up: t1 = t0 + math.copysign(lim, t1 - t0) if not is_up else t1
        mid = (t0 + t1) / 2; d = math.copysign(lim / 2, t1 - t0); t0, t1 = mid - d, mid + d
    sx = [stem_x(x, is_up) for x in xs]
    line = lambda X: t0 + (t1 - t0) * (X - sx[0]) / (sx[-1] - sx[0])
    # push the beam outwards until every stem is long enough
    need = max(0.0, max((40.0 - sgn * (line(X) - y)) for X, y in zip(sx, ys)))
    t0 += sgn * need; t1 += sgn * need
    out = [stem(x, y, line(X) + (0 if is_up else 0), is_up) for x, y, X in zip(xs, ys, sx)]
    th = 6.5 * (1 if is_up else -1)
    a, b = sx[0], sx[-1] + 2.2
    ya, yb = line(sx[0]), line(sx[-1])
    out.append('<path d="M%s %sL%s %sL%s %sL%s %sz"/>' % (f(a), f(ya), f(b), f(yb), f(b), f(yb + th), f(a), f(ya + th)))
    return out

def staff(x0, y0, length, rhythms, rng):
    lines, notes, p = [], [], rng.randint(3, 7)
    def pitch(steps=(-3, -2, -1, -1, 1, 1, 2, 3)):
        nonlocal p
        p = min(9, max(-1, p + rng.choice(steps)))      # stays inside the staff: no ledger lines
        return p
    start, k = x0 + 12, 0
    while True:
        bar = rhythms[k % len(rhythms)]; k += 1
        assert sum(LENGTH[g] for g in bar) == 4, bar
        if bar == ["wr"]:                       # a silent bar is narrow, with its rest in the middle
            width = 2 * LEAD + 2.2 * UNIT
        else:                                   # every eighth inside a beamed group gets its own room
            width = LEAD + sum(room(0.5) * (2 if g == "e2" else 4) if g in ("e2", "e4") else room(LENGTH[g]) for g in bar)
        if start + width > x0 + length: break
        x = start + LEAD
        for g in bar:
            if g in ("e2", "e4"):
                n = 2 if g == "e2" else 4
                ps = [pitch()] + [pitch((-2, -1, -1, 1, 1, 2)) for _ in range(n - 1)]      # beamed notes move by small steps
                xs = [x + i * room(0.5) for i in range(n)]; ys = [y0 + q * HALF for q in ps]
                notes += [head(X, Y, "filled") for X, Y in zip(xs, ys)] + beamed(xs, ys, ps)
                x += n * room(0.5)
                continue
            if g.endswith("r") or g == "qr.":
                notes.append(rest(g, start + width / 2 if g == "wr" else x, y0))
            else:
                q = pitch(); y = y0 + q * HALF; is_up = up(q); tip = y - STEM if is_up else y + STEM
                kind = "whole" if g == "w" else "half" if g in ("h", "h.") else "filled"
                hx = x + 2 if kind == "whole" else x
                notes.append(head(hx, y, kind))
                if kind != "whole": notes.append(stem(x, y, tip, is_up))
                if g == "e": notes.append(flag(x, tip, is_up))
                if g.endswith("."): notes.append(dot(x, y, q))
            x += room(LENGTH[g])
        start += width
        lines.append('<rect x="%s" y="%s" width="1.6" height="%s" class="l"/>' % (f(start), f(y0), f(4 * SP + 1.4)))
    # the staff stops at its last barline, so there is never an empty, unfinished bar at the end
    lines += ['<rect x="%s" y="%s" width="%s" height="1.4" class="l"/>' % (f(x0), f(y0 + i * SP), f(start + 1.6 - x0)) for i in range(5)]
    return "".join(lines), "".join(notes)

def build():
    rng = random.Random(SEED)
    parts = [staff(x, y, n, r, rng) for (x, y, n), r in zip(STAVES, RHYTHMS)]
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 760" width="1500" height="760"><defs>'
            '<linearGradient id="f" gradientUnits="userSpaceOnUse" x1="0" y1="760" x2="1500" y2="0">'
            '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".22" stop-color="#fff" stop-opacity=".2"/>'
            '<stop offset=".55" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="1"/>'
            '</linearGradient><mask id="m"><rect width="1500" height="760" fill="url(#f)"/></mask></defs>'
            '<style>.l{fill:rgba(255,250,240,.16)}.o{fill:#d2691e;opacity:.42}</style>'
            '<g mask="url(#m)"><g transform="translate(-260 680) rotate(-24) scale(1.35)">'
            + "".join(l for l, _ in parts) + '<g class="o">' + "".join(n for _, n in parts) + "</g></g></g></svg>\n")

if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    out = root / "static" / "img" / "notes.svg"
    if not out.parent.exists(): out = Path("notes.svg")
    out.write_text(build(), encoding="utf-8")
    print("wrote", out, out.stat().st_size, "bytes")
