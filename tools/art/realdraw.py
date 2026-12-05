"""Small vector helpers for props drawn as real objects in the chapter 1 silhouette style:
pure black, the detail carried by an accurate outline and by real see-through gaps (CUT),
as on truck.png. Coordinates are world units; `s` is pixels per unit (drawn large, reduced).
"""
import math

K = (0, 0, 0, 255)
CUT = (0, 0, 0, 0)


def poly(d, s, pts, fill=K):
    d.polygon([(x * s, y * s) for x, y in pts], fill=fill)


def line(d, s, pts, w=1.0, fill=K):
    d.line([(x * s, y * s) for x, y in pts], fill=fill, width=max(1, int(round(w * s))), joint="curve")


def rect(d, s, x0, y0, x1, y1, fill=K):
    d.rectangle([min(x0, x1) * s, min(y0, y1) * s, max(x0, x1) * s, max(y0, y1) * s], fill=fill)


def rrect(d, s, x0, y0, x1, y1, r, fill=K):
    d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], radius=r * s, fill=fill)


def disc(d, s, cx, cy, r, fill=K):
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=fill)


def oval(d, s, cx, cy, rx, ry, fill=K):
    d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=fill)


def ring(d, s, cx, cy, r, w, fill=K):
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], outline=fill, width=max(1, int(round(w * s))))


def arc(d, s, cx, cy, r, a0, a1, w, fill=K):
    d.arc([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], a0, a1, fill=fill,
          width=max(1, int(round(w * s))))


def smooth(pts, n=8, closed=False):
    """Catmull-Rom through pts."""
    p = list(pts)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
        segs = len(p)
    else:
        ext = [p[0]] + p + [p[-1]]
        segs = len(p) - 1
    out = []
    for i in range(segs):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(p[-1])
    return out


def truss(d, s, x0, x1, top0, bot0, bays, chord=2.2, web=1.2, top1=None, bot1=None, posts=False):
    """Lattice girder seen from the side: two chords and a zigzag web. Depth may taper."""
    top1 = top0 if top1 is None else top1
    bot1 = bot0 if bot1 is None else bot1
    line(d, s, [(x0, top0 + chord / 2), (x1, top1 + chord / 2)], chord)
    line(d, s, [(x0, bot0 - chord / 2), (x1, bot1 - chord / 2)], chord)
    for i in range(bays):
        a, b = i / bays, (i + 1) / bays
        xa, xb = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
        ta, tb = top0 + (top1 - top0) * a, top0 + (top1 - top0) * b
        ba, bb = bot0 + (bot1 - bot0) * a, bot0 + (bot1 - bot0) * b
        line(d, s, [(xa, ta), (xb, bb)] if i % 2 == 0 else [(xa, ba), (xb, tb)], web)
        if posts:
            line(d, s, [(xa, ta), (xa, ba)], web)
    if posts:
        line(d, s, [(x1, top1), (x1, bot1)], web)


def mast(d, s, x0, x1, y0, y1, bays, leg=2.4, web=1.0, x0b=None, x1b=None, cross=True):
    """Lattice tower: two legs (may taper from top x0..x1 to bottom x0b..x1b), girts and bracing."""
    x0b = x0 if x0b is None else x0b
    x1b = x1 if x1b is None else x1b
    line(d, s, [(x0, y0), (x0b, y1)], leg)
    line(d, s, [(x1, y0), (x1b, y1)], leg)
    for i in range(bays):
        a, b = i / bays, (i + 1) / bays
        ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b
        la, lb = x0 + (x0b - x0) * a, x0 + (x0b - x0) * b
        ra, rb = x1 + (x1b - x1) * a, x1 + (x1b - x1) * b
        line(d, s, [(la, ya), (ra, ya)], web)
        line(d, s, [(la, ya), (rb, yb)], web)
        if cross:
            line(d, s, [(ra, ya), (lb, yb)], web)
    line(d, s, [(x0b, y1), (x1b, y1)], web)


def ladder(d, s, x, y0, y1, w=7.0, gap=6.0, rail=0.9):
    line(d, s, [(x, y0), (x, y1)], rail)
    line(d, s, [(x + w, y0), (x + w, y1)], rail)
    y = y0 + gap / 2
    while y < y1:
        line(d, s, [(x, y), (x + w, y)], rail * 0.8)
        y += gap


def railing(d, s, x0, x1, y, h=22.0, gap=30.0, w=1.0, mid=True):
    """Guard rail standing on y: posts, a top rail and a mid rail. Posts block nothing."""
    n = max(1, int(round((x1 - x0) / gap)))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        line(d, s, [(x, y), (x, y - h)], w)
    line(d, s, [(x0, y - h), (x1, y - h)], w * 1.2)
    if mid:
        line(d, s, [(x0, y - h / 2), (x1, y - h / 2)], w * 0.8)


def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    c, sn = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * sn, cy + (x - cx) * sn + (y - cy) * c) for x, y in pts]
