#!/usr/bin/env python3
"""Draws static/img/notes.svg: the sheet music behind the Demos section on the Music page.

Run from the repo root:  python3 tools/make_notes_svg.py

The music is made up, but the notation is correct. Every bar is in 4/4 and adds up to exactly
four beats; filled note heads always carry a stem; hollow heads are half notes (with a stem) or
whole notes (without); eighth notes are beamed in pairs or fours inside one half of a bar, so a
beam never crosses a barline or the middle of a bar; a lone eighth carries a flag and follows a
dotted quarter; stems go up for notes below the middle line and down for notes on or above it.
Change SEED for a different tune.
"""
import math, random
from pathlib import Path

SEED = 11
SP = 14.0                 # distance between staff lines
HALF = SP / 2             # one step of pitch (line to space)
BAR = 240.0               # width of one bar
LEAD, BEAT = 30.0, 48.0   # space after a barline, then the width of one beat
STEM = 49.0               # 3.5 spaces
RX, RY, TILT = 9.5, 6.8, -22
# (x where the staff starts, y of its top line, length): three staves, as in the original design
STAVES = [(0, 0, 1900), (260, 150, 1700), (560, 300, 1500)]

# One bar = a list of beats-long groups. q quarter, h half, w whole, 'h.' dotted half,
# 'q.' dotted quarter, e a lone flagged eighth, e2 / e4 two or four beamed eighths.
BARS = [
    ["q", "q", "q", "q"], ["h", "q", "q"], ["q", "e2", "q", "q"], ["e2", "e2", "h"],
    ["h.", "q"], ["q.", "e", "h"], ["w"], ["e4", "h"], ["q", "q", "h"], ["e2", "q", "e2", "q"],
    ["h", "h"], ["q", "q", "e4"], ["h", "q.", "e"], ["e2", "q", "h"], ["q", "h", "q"],
]
LENGTH = {"q": 1, "h": 2, "w": 4, "h.": 3, "q.": 1.5, "e": 0.5, "e2": 1, "e4": 2}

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

def staff(x0, y0, length, rng):
    lines, notes, p, last = [], [], rng.randint(3, 7), None
    def pitch():
        nonlocal p
        p = min(9, max(-1, p + rng.choice([-3, -2, -1, -1, 1, 1, 2, 3])))      # stays inside the staff: no ledger lines
        return p
    start = x0 + 12
    while start + BAR <= x0 + length:
        lines.append('<rect x="%s" y="%s" width="1.6" height="%s" class="l"/>' % (f(start + BAR), f(y0), f(4 * SP + 1.4)))
        bar = rng.choice([b for b in BARS if b is not last]); last = bar
        assert sum(LENGTH[g] for g in bar) == 4
        beat = 0.0
        for g in bar:
            x = start + LEAD + beat * BEAT
            if g in ("e2", "e4"):
                n = 2 if g == "e2" else 4
                ps = [pitch() for _ in range(n)]
                xs = [x + i * BEAT / 2 for i in range(n)]; ys = [y0 + q * HALF for q in ps]
                notes += [head(X, Y, "filled") for X, Y in zip(xs, ys)] + beamed(xs, ys, ps)
            else:
                q = pitch(); y = y0 + q * HALF; is_up = up(q); tip = y - STEM if is_up else y + STEM
                kind = "whole" if g == "w" else "half" if g in ("h", "h.") else "filled"
                if kind == "whole": x += 2
                notes.append(head(x, y, kind))
                if kind != "whole": notes.append(stem(x, y, tip, is_up))
                if g == "e": notes.append(flag(x, tip, is_up))
                if g.endswith("."): notes.append(dot(x, y, q))
            beat += LENGTH[g]
        start += BAR
    # the staff stops at its last barline, so there is never an empty, unfinished bar at the end
    lines += ['<rect x="%s" y="%s" width="%s" height="1.4" class="l"/>' % (f(x0), f(y0 + i * SP), f(start + 1.6 - x0)) for i in range(5)]
    return "".join(lines), "".join(notes)

def build():
    rng = random.Random(SEED)
    parts = [staff(x, y, n, rng) for x, y, n in STAVES]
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
