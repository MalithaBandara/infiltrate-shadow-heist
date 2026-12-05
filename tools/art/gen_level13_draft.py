"""Draft art for level 13 "The Quarantine Line" (chapter 2).

Generates, into art/chapter2/level13/:
  bg13_far.png      far background, tileable, opaque          (parallax ~0.2, like bgmg*.png)
  bg13_mid.png      midground, tileable, transparent sky      (parallax ~0.5 - new layer)
  *13.png           new foreground props, power-of-two, stretch-to-box
  level13_play.png  the playfield (props laid out along the level), transparent
  level13_preview.png  all three layers stitched, with beat labels
  level13_preview.html  scrolling preview with real parallax

Nothing here is loaded by the game. Run from the repo root:
  python tools/art/gen_level13_draft.py
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "resources")
OUT = os.path.join(ROOT, "art", "chapter2", "level13")
os.makedirs(OUT, exist_ok=True)

W, H = 2172, 724          # same size as bgmg5/6.png
rnd = random.Random(13)


# ---------------------------------------------------------------- helpers
def vgrad(w, h, stops):
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, w, 3), np.float32)
    for c in range(3):
        out[:, :, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    return Image.fromarray(out.astype(np.uint8), "RGB")


def wblur(img, r):
    """Gaussian blur that wraps horizontally, so the layer stays tileable."""
    w, h = img.size
    big = Image.new(img.mode, (w * 3, h))
    for i in range(3):
        big.paste(img, (i * w, 0))
    return big.filter(ImageFilter.GaussianBlur(r)).crop((w, 0, w * 2, h))


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def wrapped(draw_fn, lay):
    """Run draw_fn(draw, dx) at -W, 0 and +W so shapes crossing the seam wrap."""
    d = ImageDraw.Draw(lay)
    for dx in (-W, 0, W):
        draw_fn(d, dx)


def tree(d, x, y, length, ang, width, col, depth=0):
    if length < 5 or depth > 7:
        return
    x2 = x + math.cos(ang) * length
    y2 = y - math.sin(ang) * length
    d.line([(x, y), (x2, y2)], fill=col, width=max(1, int(width)))
    n = 2 if rnd.random() < 0.8 else 3
    for _ in range(n):
        tree(d, x2, y2, length * rnd.uniform(0.6, 0.8), ang + rnd.uniform(-0.6, 0.6),
             width * 0.68, col, depth + 1)


def pylon(d, x, base, h, col):
    top = base - h
    d.polygon([(x - 16, base), (x - 4, top), (x + 4, top), (x + 16, base)], outline=col)
    for i in range(6):
        t0, t1 = i / 6, (i + 1) / 6
        w0, w1 = 16 - 12 * t0, 16 - 12 * t1
        y0, y1 = base - h * t0, base - h * t1
        d.line([(x - w0, y0), (x + w1, y1)], fill=col)
        d.line([(x + w0, y0), (x - w1, y1)], fill=col)
    d.line([(x - 16, base), (x - 4, top)], fill=col, width=2)
    d.line([(x + 16, base), (x + 4, top)], fill=col, width=2)
    for k, aw in ((0.98, 30), (0.84, 38), (0.70, 30)):
        y = base - h * k
        d.line([(x - aw, y), (x + aw, y)], fill=col, width=2)


# ---------------------------------------------------------------- far background
def make_far():
    img = vgrad(W, H, [(0, (7, 13, 27)), (0.40, (16, 30, 54)), (0.70, (38, 62, 92)),
                       (0.86, (66, 94, 122)), (1, (26, 42, 60))]).convert("RGBA")

    stars = layer()
    sd = ImageDraw.Draw(stars)
    for _ in range(170):
        x, y = rnd.randrange(W), rnd.randrange(int(H * 0.42))
        a = rnd.randint(40, 130)
        sd.point((x, y), fill=(200, 215, 235, a))
    img.alpha_composite(stars)

    moon_x, moon_y = 1480, 170
    glow = layer()
    ImageDraw.Draw(glow).ellipse([moon_x - 110, moon_y - 110, moon_x + 110, moon_y + 110],
                                 fill=(150, 185, 220, 70))
    img.alpha_composite(wblur(glow, 60))
    md = ImageDraw.Draw(img)
    md.ellipse([moon_x - 24, moon_y - 24, moon_x + 24, moon_y + 24], fill=(226, 234, 242, 255))
    md.ellipse([moon_x - 6, moon_y - 12, moon_x + 6, moon_y - 2], fill=(205, 216, 228, 255))
    md.ellipse([moon_x + 4, moon_y + 4, moon_x + 14, moon_y + 12], fill=(208, 218, 230, 255))

    clouds = layer()

    def cl(d, dx):
        r2 = random.Random(5)
        for _ in range(26):
            x, y = r2.randrange(W) + dx, r2.randint(40, 380)
            w, h = r2.randint(180, 520), r2.randint(18, 60)
            dark = r2.random() < 0.55
            col = (9, 16, 30, r2.randint(70, 130)) if dark else (70, 98, 130, r2.randint(30, 70))
            d.ellipse([x - w // 2, y - h // 2, x + w // 2, y + h // 2], fill=col)
    wrapped(cl, clouds)
    img.alpha_composite(wblur(clouds, 28))

    xs = np.arange(W)
    hills = (492 + 26 * np.sin(2 * np.pi * 2 * xs / W + 1.1) + 13 * np.sin(2 * np.pi * 5 * xs / W + 0.4)
             + 6 * np.sin(2 * np.pi * 11 * xs / W + 2.0))
    d = ImageDraw.Draw(img)
    d.polygon([(0, H)] + [(int(x), int(hills[x])) for x in range(0, W, 3)] + [(W, int(hills[0])), (W, H)],
              fill=(46, 72, 100))

    def skyline(base, hmin, hmax, col, seed, lay):
        r2 = random.Random(seed)

        def fn(d, dx):
            r3 = random.Random(seed)
            x = 0
            while x < W:
                bw = r3.randint(26, 84)
                env = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(2 * math.pi * 3 * x / W + seed))
                bh = int(r3.randint(hmin, hmax) * env) + 12
                kind = r3.random()
                x0, x1 = x + dx, x + dx + bw
                if kind < 0.22:      # broken top
                    pts = [(x0, base), (x0, base - bh)]
                    for k in range(1, 5):
                        pts.append((x0 + bw * k / 5, base - bh + r3.randint(0, 26)))
                    pts += [(x1, base - bh + r3.randint(4, 30)), (x1, base)]
                    d.polygon(pts, fill=col)
                else:
                    d.rectangle([x0, base - bh, x1, base], fill=col)
                    if kind > 0.86:  # mast
                        d.line([(x0 + bw // 2, base - bh), (x0 + bw // 2, base - bh - r3.randint(16, 44))],
                               fill=col, width=2)
                    elif kind > 0.74:  # water tank
                        d.rectangle([x0 + 6, base - bh - 12, x0 + 22, base - bh], fill=col)
                x += bw + r3.randint(0, 10)
        wrapped(fn, lay)

    far = layer()
    skyline(566, 50, 150, (50, 78, 106, 255), 3, far)
    img.alpha_composite(far)

    haze = layer()
    hz = np.zeros((H, W, 4), np.uint8)
    yy = np.arange(H)
    a = np.clip(1 - np.abs(yy - 560) / 90.0, 0, 1) * 105
    hz[:, :, 0], hz[:, :, 1], hz[:, :, 2] = 92, 124, 154
    hz[:, :, 3] = a[:, None].astype(np.uint8)
    haze = Image.fromarray(hz, "RGBA")
    img.alpha_composite(haze)

    near = layer()
    skyline(606, 36, 120, (30, 50, 72, 255), 8, near)
    img.alpha_composite(near)

    py = layer()
    px = [140 + i * W // 4 for i in range(4)]

    def pyl(d, dx):
        for i, x in enumerate(px):
            pylon(d, x + dx, 622, 168, (22, 38, 56, 255))
            x2 = px[(i + 1) % 4] + dx + (W if i == 3 else 0)
            for k, aw in ((0.98, 30), (0.84, 38)):
                for side in (-1, 1):
                    ya = 622 - 168 * k
                    pts = []
                    for t in range(21):
                        tt = t / 20
                        pts.append((x + dx + side * aw + (x2 - x - dx) * tt, ya + 34 * 4 * tt * (1 - tt)))
                    d.line(pts, fill=(22, 38, 56, 200), width=1)
    wrapped(pyl, py)
    img.alpha_composite(py)

    haze2 = Image.fromarray(np.dstack([hz[:, :, :3], (np.clip(1 - np.abs(yy - 625) / 50.0, 0, 1) * 70)
                                       [:, None].repeat(W, 1).astype(np.uint8)]), "RGBA")
    img.alpha_composite(haze2)

    g = vgrad(W, H, [(0, (16, 27, 40)), (1, (7, 12, 20))]).convert("RGBA")
    mask = Image.new("L", (W, H), 0)
    gy = 640 + 5 * np.sin(2 * np.pi * 4 * xs / W)
    ImageDraw.Draw(mask).polygon([(0, H)] + [(int(x), int(gy[x])) for x in range(0, W, 4)] +
                                 [(W, int(gy[0])), (W, H)], fill=255)
    img.paste(g, (0, 0), mask)

    arr = np.asarray(img.convert("RGB")).astype(np.int16)
    arr += np.random.default_rng(13).integers(-3, 4, arr.shape[:2])[:, :, None]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    out.save(os.path.join(OUT, "bg13_far.png"), optimize=True)
    return out


# ---------------------------------------------------------------- midground
def make_mid():
    img = layer()
    base = 646
    C = (11, 20, 33, 255)

    trees = layer()

    def tr(d, dx):
        r2 = random.Random(21)
        global rnd
        keep = rnd
        rnd = random.Random(77)
        for _ in range(9):
            x = r2.randrange(W) + dx
            tree(d, x, base, r2.randint(60, 105), math.pi / 2 + r2.uniform(-0.12, 0.12),
                 r2.randint(6, 9), (24, 40, 58, 255))
        rnd = keep
    wrapped(tr, trees)
    img.alpha_composite(trees)

    fog = layer()

    def fg(d, dx):
        r2 = random.Random(4)
        for _ in range(16):
            x, y = r2.randrange(W) + dx, r2.randint(560, 640)
            w, h = r2.randint(220, 520), r2.randint(16, 40)
            d.ellipse([x - w // 2, y - h // 2, x + w // 2, y + h // 2], fill=(86, 116, 146, r2.randint(40, 80)))
    wrapped(fg, fog)
    img.alpha_composite(wblur(fog, 22))

    blk = layer()

    def cabins(d, dx):
        # portacabins
        x = 1230 + dx
        d.rectangle([x, base - 58, x + 160, base], fill=C)
        d.rectangle([x + 150, base - 58, x + 330, base], fill=C)
        d.rectangle([x + 40, base - 114, x + 210, base - 58], fill=C)
        for wx, wy in ((x + 20, base - 44), (x + 96, base - 44), (x + 200, base - 44), (x + 70, base - 100)):
            d.rectangle([wx, wy, wx + 34, wy + 18], outline=(34, 54, 76, 255))
        d.rectangle([x + 268, base - 46, x + 292, base], outline=(34, 54, 76, 255))
        d.line([(x + 36, base - 114), (x + 214, base - 114)], fill=(34, 54, 76, 255), width=2)
        # watchtower
        x = 420 + dx
        for lx in (x, x + 70):
            d.line([(lx, base), (lx + (12 if lx == x else -12), base - 190)], fill=C, width=6)
        for i in range(4):
            y0, y1 = base - i * 47, base - (i + 1) * 47
            d.line([(x + i * 3, y0), (x + 70 - (i + 1) * 3, y1)], fill=C, width=2)
            d.line([(x + 70 - i * 3, y0), (x + (i + 1) * 3, y1)], fill=C, width=2)
        d.rectangle([x - 14, base - 250, x + 84, base - 188], fill=C)
        d.polygon([(x - 26, base - 250), (x + 35, base - 276), (x + 96, base - 250)], fill=C)
        d.rectangle([x - 4, base - 236, x + 74, base - 214], fill=(70, 100, 128, 255))
        d.line([(x + 35, base - 236), (x + 35, base - 214)], fill=C, width=3)
        d.rectangle([x - 22, base - 192, x + 92, base - 186], fill=C)
        # concrete blocks
        for bx in (880, 940, 1010, 1900, 1960):
            d.polygon([(bx + dx, base), (bx + dx + 8, base - 30), (bx + dx + 44, base - 30), (bx + dx + 52, base)],
                      fill=C)
    wrapped(cabins, blk)
    img.alpha_composite(blk)

    # fence line with razor wire
    fence = layer()
    top = base - 108
    mesh = Image.new("L", (W, H), 0)
    mdr = ImageDraw.Draw(mesh)
    for k in range(-H, W + H, 11):
        mdr.line([(k, top), (k + 108, base)], fill=150, width=1)
        mdr.line([(k + 108, top), (k, base)], fill=150, width=1)
    band = Image.new("L", (W, H), 0)
    ImageDraw.Draw(band).rectangle([0, top, W, base], fill=255)
    mesh = Image.composite(mesh, Image.new("L", (W, H), 0), band)
    fence.paste(Image.new("RGBA", (W, H), C), (0, 0), mesh)
    fd = ImageDraw.Draw(fence)
    span = W // 24
    for i in range(24):
        x = i * span
        fd.rectangle([x, top - 16, x + 4, base], fill=C)
        fd.line([(x + 2, top - 16), (x + 14, top - 28)], fill=C, width=3)
        if i % 5 == 2:
            fd.rectangle([x + 30, top + 26, x + 62, top + 50], fill=(128, 112, 52, 255))
            fd.polygon([(x + 46, top + 30), (x + 38, top + 46), (x + 54, top + 46)], fill=C)
    fd.rectangle([0, top - 2, W, top + 1], fill=C)
    fd.rectangle([0, base - 3, W, base], fill=C)
    for x in range(0, W, 13):
        fd.ellipse([x - 9, top - 24, x + 9, top - 6], outline=C, width=2)
    img.alpha_composite(fence)

    # floodlight masts with warm glow
    masts = layer()
    glow = layer()
    cone = layer()
    md, gd, cd = ImageDraw.Draw(masts), ImageDraw.Draw(glow), ImageDraw.Draw(cone)
    for i in range(4):
        x = 250 + i * W // 4
        topy = base - 286
        md.rectangle([x - 3, topy, x + 3, base], fill=C)
        md.rectangle([x - 30, topy - 4, x + 30, topy + 2], fill=C)
        for lx in (-26, -8, 10):
            md.rectangle([x + lx, topy + 2, x + lx + 16, topy + 12], fill=C)
            md.rectangle([x + lx + 2, topy + 10, x + lx + 14, topy + 14], fill=(255, 232, 190, 255))
        gd.ellipse([x - 70, topy - 56, x + 70, topy + 84], fill=(255, 206, 140, 120))
        cd.polygon([(x - 28, topy + 12), (x + 28, topy + 12), (x + 170, base), (x - 170, base)],
                   fill=(255, 214, 160, 38))
    img.alpha_composite(wblur(cone, 14))
    img.alpha_composite(wblur(glow, 34))
    img.alpha_composite(masts)

    gr = vgrad(W, H - base, [(0, (10, 18, 30)), (1, (6, 10, 17))]).convert("RGBA")
    img.paste(gr, (0, base))
    img.save(os.path.join(OUT, "bg13_mid.png"), optimize=True)
    return img


# ---------------------------------------------------------------- foreground props
INK = (4, 6, 9, 255)
EDGE = (34, 48, 64, 255)
SS = 2  # supersample


def prop(name, unit_w, unit_h, pot_w, pot_h, draw_fn):
    """draw_fn(d, s) draws in unit coordinates scaled by s. Saved stretched to pot_w x pot_h."""
    s = 3 * SS
    im = Image.new("RGBA", (int(unit_w * s), int(unit_h * s)), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im), s, im)
    im = im.resize((pot_w, pot_h), Image.LANCZOS)
    im.save(os.path.join(OUT, name), optimize=True)
    return im, (unit_w, unit_h)


def R(d, s, x0, y0, x1, y1, fill=INK, **kw):
    d.rectangle([x0 * s, y0 * s, x1 * s, y1 * s], fill=fill, **kw)


def L(d, s, pts, fill=EDGE, width=1.0):
    d.line([(x * s, y * s) for x, y in pts], fill=fill, width=max(1, int(width * s)))


def P(d, s, pts, fill=INK):
    d.polygon([(x * s, y * s) for x, y in pts], fill=fill)


def draw_road(d, s, im):
    r2 = random.Random(2)
    R(d, s, 0, 4, 256, 40)
    L(d, s, [(0, 4.5), (256, 4.5)], EDGE, 1)
    for x in range(0, 256, 32):
        L(d, s, [(x, 5), (x, 12)], (20, 30, 42, 255), 0.7)
    L(d, s, [(0, 12), (256, 12)], (16, 24, 34, 255), 0.7)
    for _ in range(26):
        x = r2.uniform(2, 254)
        for k in range(3):
            L(d, s, [(x + k, 4.5), (x + k + r2.uniform(-2, 2), r2.uniform(0.3, 3))], INK, 0.5)
    for _ in range(40):
        x, y = r2.uniform(0, 256), r2.uniform(15, 38)
        L(d, s, [(x, y), (x + r2.uniform(2, 9), y + r2.uniform(-1, 1))], (12, 18, 26, 255), 0.5)


def draw_booth(d, s, im):
    R(d, s, 8, 26, 102, 150)
    P(d, s, [(0, 28), (6, 16), (110, 12), (110, 28)])
    L(d, s, [(0, 28), (110, 28)], EDGE, 1)
    R(d, s, 54, 46, 94, 86, fill=(232, 178, 96, 235))
    R(d, s, 54, 46, 94, 86, fill=None, outline=INK, width=int(2 * s))
    L(d, s, [(74, 46), (74, 86)], INK, 2)
    L(d, s, [(54, 70), (94, 70)], INK, 1.5)
    R(d, s, 62, 62, 72, 86)                       # someone's chair back, in silhouette
    R(d, s, 18, 58, 44, 150, fill=None, outline=EDGE, width=int(1 * s))
    R(d, s, 38, 100, 41, 106, fill=EDGE)
    L(d, s, [(30, 16), (30, 0)], INK, 1.5)
    R(d, s, 84, 6, 96, 14)
    R(d, s, 86, 10, 94, 14, fill=(255, 226, 170, 255))
    for y in (110, 122, 134):
        L(d, s, [(52, y), (98, y)], (14, 20, 28, 255), 0.7)


def draw_boom_post(d, s, im):
    R(d, s, 4, 8, 18, 60)
    R(d, s, 0, 54, 22, 60)
    d.ellipse([2 * s, 0, 20 * s, 18 * s], fill=INK)
    d.ellipse([8 * s, 6 * s, 14 * s, 12 * s], fill=EDGE)
    R(d, s, 7, 26, 15, 30, fill=(170, 46, 40, 255))


def draw_boom_arm(d, s, im):
    for i in range(10):
        col = (156, 44, 38, 255) if i % 2 == 0 else (150, 158, 166, 255)
        R(d, s, i * 19, 2, (i + 1) * 19, 8, fill=col)
    R(d, s, 0, 2, 190, 8, fill=None, outline=INK, width=int(0.6 * s))
    R(d, s, 0, 0, 12, 10)


def draw_barrier(d, s, im):
    P(d, s, [(0, 44), (0, 36), (14, 26), (20, 2), (50, 2), (56, 26), (70, 36), (70, 44)])
    L(d, s, [(20, 2.5), (50, 2.5)], EDGE, 1)
    L(d, s, [(14, 26), (56, 26)], (16, 24, 34, 255), 0.7)
    R(d, s, 28, 12, 42, 18, fill=(150, 130, 56, 255))


def draw_mast(d, s, im):
    R(d, s, 27, 16, 33, 280)
    R(d, s, 22, 268, 38, 280)
    L(d, s, [(28, 16), (28, 268)], EDGE, 0.6)
    for y in range(40, 260, 44):
        R(d, s, 25, y, 35, y + 3)
    P(d, s, [(8, 2), (52, 2), (56, 16), (4, 16)])
    P(d, s, [(10, 16), (50, 16), (46, 22), (14, 22)], fill=(255, 236, 196, 255))
    L(d, s, [(30, 2), (30, -2)], INK, 1)


def draw_sign(d, s, im):
    R(d, s, 20, 30, 24, 90)
    P(d, s, [(22, 0), (44, 38), (0, 38)])
    P(d, s, [(22, 6), (39, 35), (5, 35)], fill=(170, 146, 58, 255))
    R(d, s, 20.5, 14, 23.5, 26)
    R(d, s, 20.5, 28.5, 23.5, 31.5)
    R(d, s, 6, 44, 38, 58, fill=(130, 136, 142, 255))
    for i in range(4):  # hatch instead of words (no text to localise)
        P(d, s, [(8 + i * 8, 58), (14 + i * 8, 58), (18 + i * 8, 44), (12 + i * 8, 44)], fill=INK)


def draw_wash(d, s, im):
    R(d, s, 0, 20, 12, 200)
    R(d, s, 318, 20, 330, 200)
    R(d, s, 0, 20, 330, 40)
    L(d, s, [(0, 40.5), (330, 40.5)], EDGE, 1)
    R(d, s, 10, 8, 320, 16)                      # feed pipe
    for x in (40, 110, 180, 250, 300):
        R(d, s, x, 16, x + 6, 20)
    P(d, s, [(12, 40), (40, 40), (12, 70)])
    P(d, s, [(318, 40), (290, 40), (318, 70)])
    for side in (14, 300):
        for i in range(4):                       # plastic strip curtains
            x = side + i * 4.5
            R(d, s, x, 40, x + 3.5, 150 + (i % 2) * 8, fill=(30, 44, 58, 150))
    R(d, s, 152, 0, 178, 8)
    R(d, s, 158, 2, 172, 8, fill=(214, 150, 50, 255))
    for x in range(20, 320, 24):
        P(d, s, [(x, 20), (x + 12, 20), (x + 6, 40), (x - 6, 40)], fill=(120, 104, 44, 255))


def draw_wall(d, s, im):
    R(d, s, 0, 22, 128, 300)
    L(d, s, [(0, 22.5), (128, 22.5)], EDGE, 1)
    L(d, s, [(0.5, 22), (0.5, 300)], (20, 30, 42, 255), 0.8)
    for y in (110, 200):
        L(d, s, [(0, y), (128, y)], (14, 21, 30, 255), 0.7)
    r2 = random.Random(9)
    for _ in range(7):
        x = r2.uniform(8, 120)
        L(d, s, [(x, 23), (x + r2.uniform(-2, 2), r2.uniform(50, 130))], (10, 15, 22, 255), r2.uniform(1, 3))
    for x in (30, 98):
        d.ellipse([(x - 3) * s, 60 * s, (x + 3) * s, 66 * s], fill=(14, 21, 30, 255))
        d.ellipse([(x - 3) * s, 240 * s, (x + 3) * s, 246 * s], fill=(14, 21, 30, 255))
    for x in (0, 62, 124):
        L(d, s, [(x + 2, 22), (x + 2, 6), (x + 10, 0)], INK, 2)
    for x in range(-6, 134, 10):
        d.ellipse([(x - 8) * s, 2 * s, (x + 8) * s, 18 * s], outline=INK, width=int(1.2 * s))


def draw_gate(d, s, im):
    R(d, s, 0, 0, 120, 6)
    R(d, s, 0, 184, 120, 190)
    R(d, s, 0, 0, 6, 190)
    R(d, s, 114, 0, 120, 190)
    for x in range(14, 114, 10):
        R(d, s, x, 6, x + 2.4, 184)
    L(d, s, [(6, 184), (114, 6)], INK, 3)
    R(d, s, 0, 92, 120, 97)
    R(d, s, 44, 76, 76, 112, fill=(170, 146, 58, 255))
    P(d, s, [(60, 80), (72, 106), (48, 106)])
    for x in (16, 96):
        d.ellipse([(x - 6) * s, 180 * s, (x + 6) * s, 192 * s], fill=INK)


