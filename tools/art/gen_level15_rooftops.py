"""Level 15 "Skyline" (chapter 2, rooftops, alone): draft art, layout and scrolling demo.

  python tools/art/gen_level15_rooftops.py

Writes into art/chapter2/level15/:
  bg15_far.png        far background, tileable, opaque (0.2x): night sky and the city seen from height
  bg15_mid.png        midground, tileable, transparent (0.5x): the nearer towers
  *15.png             foreground props (drawn in gen_level15_props.py), power-of-two, stretch-to-box
  level15_play.png    the playfield, transparent
  level15_preview.png all layers stitched, with beat labels and the numbered solution
  level15_preview.html scrolling demo with parallax and the moving parts
Nothing here is loaded by the game.
"""
import glob
import json
import os
import random
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_level13_draft as g13  # noqa: E402
import gen_level15_props as gp  # noqa: E402
from gen_level13_draft import EDGE, INK, RES, ROOT, H, W, layer, vgrad, wblur, wrapped  # noqa: E402

OUT = os.path.join(ROOT, "art", "chapter2", "level15")
os.makedirs(OUT, exist_ok=True)

PX = 2
TOP = 124                   # world y at the top of a phone screen
BOTTOM = 480
VIEW_H = (BOTTOM - TOP) * PX
LEVEL_W = 7600

# every tower top the player can stand on: (x0, x1, top y)
TOWERS = [(0, 520, 440),
          (580, 700, 440), (700, 920, 392),
          (984, 1420, 440),
          (1490, 1700, 440), (1700, 1900, 344),
          (2160, 2420, 344), (2420, 2760, 440),
          (3210, 3760, 344),
          (3830, 5100, 440),
          (5290, 6000, 296),
          (6480, 7600, 440)]
BRIDGE = (1900, 2160, 344)              # scaffold bridge, in the wind
BOOM = (2420, 3060, 344)                # top of the crane's jib
CR_X, CR_Y = 2420, 124                  # top-left of the crane's box
CAB = (CR_X + gp.CR_CAB[0], CR_X + gp.CR_CAB[1], CR_Y + gp.CR_CAB[2] - 53)   # cab roof: cover on the jib
HOOK_X = 3135
DK_X = HOOK_X - gp.DK_TIP[0]            # the derrick's box: its boom tip is over the street
BEAMS = [4040 + i * 104 for i in range(5)]      # steel beams, 40 wide; a 64 pane follows each
SG_X, SG_Y = 4020, 150                  # the billboard's box
WIRES = [(SG_X + 196, 0.0), (SG_X + 404, 1.58)]   # x, seconds its cycle runs behind the first
WIRE_OFF, WIRE_ON = 1.8, 1.2
GONDOLA = (5100, 440, 296)              # x, low stop, high stop (deck level)
BMU_X, BMU_Y = 5090, 296 - gp.BMU_H     # the cradle crane's box
SHEAVES = tuple(BMU_X + x for x in gp.BMU_SHEAVES)
ROPE_Y = BMU_Y + gp.BMU_ROPE_Y
ROVER = (5600, 5880)
ZIP = ((5930, 200), (6620, 344))
DRONE = (2470, 3100)
DRONE_Y, DRONE_SPEED = 152, 90
WIND = (1900, 2160)

BEATS = [(0, "1  The run"), (1450, "2  Wind bridge"), (2380, "3  The crane"),
         (3780, "4  Glass roof"), (4900, "5  The cradle"), (5880, "6  The line")]

STEPS = [
    (300, 330, "Run. Every gap between towers is a fall, so jump it: none is wider than 70."),
    (640, 330, "Step up 48 onto the higher half, then jump down across the next gap."),
    (1660, 330, "Climb the lift room: a 96 mantle."),
    (2030, 240, "Scaffold bridge. The wind between the towers pushes you back: tap forward to cross."),
    (2556, 300, "Wait under the crane cab until the drone has gone over, heading back the way you came."),
    (2850, 240, "Run the jib. The drone turns and follows, but it is slower than you."),
    (3135, 300, "Swing from the derrick's hook to the next tower."),
    (3795, 300, "Jump down to the lower roof."),
    (4164, 400, "Glass roof. A pane cracks and falls once you step on it; the steel beams stay. "
                "Wait on a beam until the wire stops arcing, then cross."),
    (4372, 400, "The same at the second wire. Walk on without stopping and it stops as you reach it."),
    (5050, 330, "Pull the lever and ride the window cleaners' cradle up."),
    (5400, 250, "Crouch behind the air-conditioning unit until the rover turns away, "
                "then switch it off from behind."),
    (5990, 160, "Jump into the cable and slide down to the hospital roof."),
    (7480, 300, "The roof door: into the hospital."),
]


def pot(n):
    p = 32
    while p < n * 3 and p < 2048:
        p *= 2
    return p


def prop(name, unit_w, unit_h, draw_fn):
    """Drawn at 8 px per unit; saved stretched to a power-of-two box (3x, capped at 2048)."""
    s = 8
    im = Image.new("RGBA", (int(unit_w * s), int(unit_h * s)), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im), s, im)
    im.resize((pot(unit_w), pot(unit_h)), Image.LANCZOS).save(os.path.join(OUT, name), optimize=True)
    return im, (unit_w, unit_h)


def make_props():
    """Every prop is drawn in gen_level15_props.py from a real object."""
    return {key: prop(name, w, h, fn) for key, name, w, h, fn in gp.PROPS}


# ---------------------------------------------------------------- backgrounds
def towers_band(lay, seed, col, top_lo, top_hi, wmin, wmax, gap, win=None, clutter=False):
    """A row of towers that rise from below the frame: no ground, so the eye reads height.
    Crowns vary as real skylines do: flat roofs, setbacks, stepped tops with a spire."""
    def fn(d, dx):
        r = random.Random(seed)
        x = -40
        while x < W + 40:
            bw = r.randint(wmin, wmax)
            top = r.randint(top_lo, top_hi)
            x0, x1 = x + dx, x + dx + bw
            d.rectangle([x0, top, x1, H], fill=col)
            kind = r.random()
            crown = r.random()
            if crown < 0.22:                             # one setback
                inset = r.randint(3, max(4, bw // 4))
                d.rectangle([x0 + inset, top - r.randint(14, 46), x1 - inset, top], fill=col)
            elif crown < 0.36:                           # stepped top and a spire
                y, inset = top, 0
                for _ in range(3):
                    inset += max(3, bw // 7)
                    hgt = r.randint(10, 26)
                    if x1 - inset - (x0 + inset) < 6:
                        break
                    d.rectangle([x0 + inset, y - hgt, x1 - inset, y], fill=col)
                    y -= hgt
                mx = (x0 + x1) // 2
                d.polygon([(mx - 3, y), (mx, y - r.randint(30, 80)), (mx + 3, y)], fill=col)
            elif crown < 0.5:                            # plant room
                pw = max(8, bw // 2)
                px = x0 + r.randint(2, max(3, bw - pw - 2))
                d.rectangle([px, top - r.randint(8, 20), px + pw, top], fill=col)
            if clutter:
                if kind > 0.75:                          # mast
                    mx = x0 + r.randint(6, max(7, bw - 6))
                    d.line([(mx, top), (mx, top - r.randint(40, 110))], fill=col, width=3)
                elif kind > 0.5:                         # water tank on legs
                    tx = x0 + r.randint(6, max(7, bw - 46))
                    d.rectangle([tx, top - 34, tx + 38, top - 12], fill=col)
                    d.polygon([(tx - 2, top - 34), (tx + 19, top - 46), (tx + 40, top - 34)], fill=col)
                    for lx in (tx + 4, tx + 34):
                        d.line([(lx, top - 12), (lx, top)], fill=col, width=3)
            if win:
                ww, wh, sx, sy = win[1:]
                for wy in range(top + 14, H, sy):
                    for wx in range(x0 + 8, x1 - ww - 4, sx):
                        if r.random() < 0.9:
                            d.rectangle([wx, wy, wx + ww, wy + wh], fill=win[0])
            x += bw + r.randint(*gap)
    wrapped(fn, lay)


def haze_band(centre, spread, alpha, col=(92, 124, 154)):
    yy = np.arange(H)
    a = np.clip(1 - np.abs(yy - centre) / float(spread), 0, 1) * alpha
    hz = np.zeros((H, W, 4), np.uint8)
    hz[:, :, 0], hz[:, :, 1], hz[:, :, 2] = col
    hz[:, :, 3] = a[:, None].astype(np.uint8)
    return Image.fromarray(hz, "RGBA")


def make_far():
    img = vgrad(W, H, [(0, (6, 11, 24)), (0.35, (14, 27, 50)), (0.62, (34, 57, 88)),
                       (0.82, (62, 90, 120)), (1, (78, 106, 134))]).convert("RGBA")
    r = random.Random(151)
    stars = layer()
    sd = ImageDraw.Draw(stars)
    for _ in range(220):
        sd.point((r.randrange(W), r.randrange(int(H * 0.5))), fill=(200, 215, 235, r.randint(40, 140)))
    img.alpha_composite(stars)
    mx, my = 610, 128
    glow = layer()
    ImageDraw.Draw(glow).ellipse([mx - 120, my - 120, mx + 120, my + 120], fill=(150, 185, 220, 70))
    img.alpha_composite(wblur(glow, 64))
    md = ImageDraw.Draw(img)
    md.ellipse([mx - 26, my - 26, mx + 26, my + 26], fill=(226, 234, 242, 255))
    md.ellipse([mx - 8, my - 12, mx + 4, my - 2], fill=(205, 216, 228, 255))
    md.ellipse([mx + 5, my + 5, mx + 15, my + 13], fill=(208, 218, 230, 255))

    clouds = layer()

    def cl(d, dx):
        r2 = random.Random(52)
        for _ in range(22):
            x, y = r2.randrange(W) + dx, r2.randint(30, 330)
            w, h = r2.randint(200, 560), r2.randint(16, 52)
            col = (9, 16, 30, r2.randint(60, 120)) if r2.random() < 0.55 else (70, 98, 130, r2.randint(26, 60))
            d.ellipse([x - w // 2, y - h // 2, x + w // 2, y + h // 2], fill=col)
    wrapped(cl, clouds)
    img.alpha_composite(wblur(clouds, 28))

    b1 = layer()
    towers_band(b1, 31, (62, 90, 118, 255), 400, 560, 22, 60, (0, 6))
    img.alpha_composite(b1)
    img.alpha_composite(haze_band(640, 200, 120))
    b2 = layer()
    towers_band(b2, 32, (44, 68, 94, 255), 360, 600, 34, 90, (2, 20), clutter=True)
    img.alpha_composite(b2)
    img.alpha_composite(haze_band(700, 190, 130))
    b3 = layer()
    towers_band(b3, 33, (29, 47, 68, 255), 300, 640, 60, 130, (30, 110), win=((24, 40, 58, 255), 5, 7, 11, 15),
                clutter=True)
    img.alpha_composite(b3)

    fog = layer()                                        # cloud bank far below: the street is out of sight

    def fg(d, dx):
        r2 = random.Random(9)
        for _ in range(26):
            x, y = r2.randrange(W) + dx, r2.randint(640, 730)
            w, h = r2.randint(260, 620), r2.randint(30, 70)
            d.ellipse([x - w // 2, y - h // 2, x + w // 2, y + h // 2], fill=(104, 134, 164, r2.randint(50, 100)))
    wrapped(fg, fog)
    img.alpha_composite(wblur(fog, 26))

    arr = np.asarray(img.convert("RGB")).astype(np.int16)
    arr += np.random.default_rng(15).integers(-3, 4, arr.shape[:2])[:, :, None]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    out.save(os.path.join(OUT, "bg15_far.png"), optimize=True)
    return out


def make_mid():
    img = layer()
    C = (16, 28, 44, 255)
    towers_band(img, 71, C, 150, 560, 150, 300, (70, 220), win=((25, 42, 62, 255), 13, 18, 26, 34), clutter=True)
    d = ImageDraw.Draw(img)
    # one dead tower crane on the skyline, drawn clear of the seam
    cx, base = 1180, 300
    d.rectangle([cx - 5, 60, cx + 5, base + 300], fill=C)
    for y in range(70, base + 280, 22):
        d.line([(cx - 5, y), (cx + 5, y + 22)], fill=(25, 42, 62, 255), width=2)
    d.rectangle([cx - 110, 78, cx + 300, 86], fill=C)
    d.line([(cx, 40), (cx + 290, 80)], fill=C, width=2)
    d.line([(cx, 40), (cx - 100, 80)], fill=C, width=2)
    d.rectangle([cx - 4, 36, cx + 4, 80], fill=C)
    d.rectangle([cx - 104, 86, cx - 70, 112], fill=C)
    d.line([(cx + 230, 86), (cx + 230, 190)], fill=C, width=2)
    fog = layer()

    def fg(dd, dx):
        r2 = random.Random(44)
        for _ in range(18):
            x, y = r2.randrange(W) + dx, r2.randint(620, 730)
            w, h = r2.randint(260, 560), r2.randint(26, 60)
            dd.ellipse([x - w // 2, y - h // 2, x + w // 2, y + h // 2], fill=(86, 116, 146, r2.randint(40, 80)))
    wrapped(fg, fog)
    img.alpha_composite(wblur(fog, 24))
    img.save(os.path.join(OUT, "bg15_mid.png"), optimize=True)
    return img


# ---------------------------------------------------------------- playfield
def res(name):
    return Image.open(os.path.join(RES, name)).convert("RGBA")


def clip(name, i=0):
    fs = sorted(glob.glob(os.path.join(ROOT, "art", "frames", "player", name, "*.png")))
    return Image.open(fs[i if i >= 0 else len(fs) + i]).convert("RGBA")


def make_play(p):
    play = Image.new("RGBA", (LEVEL_W * PX, VIEW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(play)

    def Y(y):
        return (y - TOP) * PX

    def put(im, x, w, h, bottom, flip=False):
        im = im.resize((max(1, int(round(w * PX))), max(1, int(round(h * PX)))), Image.LANCZOS)
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        px, py = int(round(x * PX)), int(round(Y(bottom - h)))
        if py < 0:                                       # tall props may poke above the frame
            im = im.crop((0, -py, im.width, im.height))
            py = 0
        play.alpha_composite(im, (px, py))

    def newp(key, x, bottom, flip=False):
        im, (w, h) = p[key]
        put(im, x, w, h, bottom, flip)

    def man(im, x, bottom):
        put(im, x, im.width * 0.375, im.height * 0.375, bottom)

    # towers: black masonry to the bottom of the frame, a stone coping, sash windows with sills
    r = random.Random(150)
    frame, glass, sill = (17, 26, 37, 255), (8, 13, 20, 255), (22, 33, 46, 255)
    for x0, x1, top in TOWERS:
        d.rectangle([x0 * PX, Y(top), x1 * PX - 1, VIEW_H], fill=INK)
        n = max(1, (x1 - x0 - 16) // 38)
        pitch = (x1 - x0 - 16) / n
        for wy in range(top + 22, BOTTOM, 46):
            for i in range(n):
                wx = x0 + 8 + i * pitch + (pitch - 22) / 2
                d.rectangle([wx * PX, Y(wy), (wx + 22) * PX, Y(wy + 30)], fill=glass, outline=frame)
                d.line([((wx + 11) * PX, Y(wy)), ((wx + 11) * PX, Y(wy + 30))], fill=frame)
                d.line([(wx * PX, Y(wy + 14)), ((wx + 22) * PX, Y(wy + 14))], fill=frame)
                d.rectangle([(wx - 2) * PX, Y(wy + 30), (wx + 24) * PX, Y(wy + 32)], fill=sill)
                k = r.random()
                if k < 0.16:                             # broken pane
                    d.polygon([((wx + 1) * PX, Y(wy + 14)), ((wx + 5) * PX, Y(wy + 5)), ((wx + 8) * PX, Y(wy + 10)),
                               ((wx + 10) * PX, Y(wy + 3)), ((wx + 10) * PX, Y(wy + 14))], fill=INK)
                elif k < 0.26:                           # boarded up
                    d.rectangle([wx * PX, Y(wy), (wx + 22) * PX, Y(wy + 30)], fill=(5, 8, 12, 255), outline=frame)
                    for by in (8, 19):
                        d.line([(wx * PX, Y(wy + by)), ((wx + 22) * PX, Y(wy + by + 3))], fill=frame)
        d.rectangle([(x0 - 3) * PX, Y(top), (x1 + 3) * PX - 1, Y(top + 4)], fill=INK)                  # coping
        d.rectangle([(x0 - 1) * PX, Y(top + 7), (x1 + 1) * PX - 1, Y(top + 9)], fill=(9, 14, 21, 255))  # string course
        d.line([((x0 - 3) * PX, Y(top)), ((x1 + 3) * PX - 1, Y(top))], fill=EDGE, width=2)
    # where one tower has two heights: no coping overhang or window on the step face
    for x, hi in ((700, 392), (1700, 344), (2420, 344)):
        d.rectangle([(x - 4) * PX, Y(hi + 5), (x + 4) * PX, Y(440) - 1], fill=INK)

    # 1 the run
    newp("stair", 6, 440, flip=True)
    man(clip("idle"), 172, 440)
    newp("ac", 300, 440)
    newp("turbine", 452, 440)
    man(clip("jump", 20), 520, 418)
    newp("antenna", 592, 440)
    newp("mushroom", 790, 392)
    newp("tank", 1010, 440)
    newp("ac", 1250, 440)
    newp("gooseneck", 1540, 440)
    newp("turbine", 1590, 440)
    # 2 wind bridge
    man(clip("climb", 70), 1640, 440)
    newp("mushroom", 1770, 344)
    newp("bridge", BRIDGE[0], BRIDGE[2] + gp.BR_H - gp.BR_DECK)
    man(clip("windwalk"), 1990, 344)
    newp("windsock", 2180, 344)
    # 3 the crane, and the derrick on the far roof whose hook hangs over the street
    newp("crane", CR_X, CR_Y + gp.CR_H)
    newp("derrick", DK_X, 344)
    put(res("hook.png"), HOOK_X - 7, 14, 109, 262)
    man(clip("idle"), 2530, 344)
    man(clip("swing", 26), HOOK_X - 40, 356)
    newp("tank", 3440, 344)
    newp("gooseneck", 3660, 344)
    # 4 glass roof: the atrium below shows through
    gx0, gx1 = BEAMS[0], BEAMS[-1] + 104
    for i in range(BOTTOM - 440):
        c = int(30 - 22 * i / 40)
        d.rectangle([gx0 * PX, Y(440 + i), gx1 * PX, Y(441 + i)], fill=(c // 2, int(c * 0.8), c + 6, 255))
    for bx in BEAMS:
        newp("beam", bx, 480)
        newp("pane", bx + 40, 446)
    newp("sign", SG_X, SG_Y + gp.SG_H)
    man(clip("idle"), 4138, 440)
    newp("mushroom", 3900, 440)
    newp("ac", 4690, 440)
    newp("turbine", 4900, 440)
    # 5 the cradle
    put(res("lever_top.png"), 5048, 5, 40, 428)
    put(res("lever_bottom.png"), 5030, 40, 20, 440)
    newp("bmu", BMU_X, 296)
    newp("ac", 5440, 296)
    man(clip("crouch", -1), 5386, 296)
    put(res("robot_body.png"), 5700, 56, 56, 286)
    put(res("robot_wheel.png"), 5704, 20, 20, 296)
    put(res("robot_wheel.png"), 5732, 20, 20, 296)
    newp("mushroom", 5820, 296)
    # 6 the line
    (zx0, zy0), (zx1, zy1) = ZIP
    newp("zipmast", zx0 - gp.ZM_W, 296)
    pts = []
    for k in range(41):
        t = k / 40
        pts.append(((zx0 + (zx1 - zx0) * t) * PX, Y(zy0 + (zy1 - zy0) * t + 16 * 4 * t * (1 - t) * 0.5)))
    d.line(pts, fill=(0, 0, 0, 255), width=3)
    newp("zipmast", zx1, 440, flip=True)
    man(clip("jump", 22), 6240, 380)
    newp("heli", 6710, 440)
    newp("hsign", 7340, 440)
    newp("exit", 7440, 440)
    play.save(os.path.join(OUT, "level15_play.png"), optimize=True)
    return play


def tile_to(img, width, height):
    s = height / img.height
    t = img.resize((int(img.width * s), height), Image.LANCZOS)
    out = Image.new("RGBA", (width, height))
    for x in range(0, width, t.width):
        out.paste(t, (x, 0))
    return out


def make_preview(far, mid, play, p):
    w = LEVEL_W * PX
    out = tile_to(far.convert("RGBA"), w, VIEW_H)
    out.alpha_composite(tile_to(mid, w, VIEW_H))
    out.alpha_composite(play)
    gim, (gw, gh) = p["gondola"]
    gim = gim.resize((gw * PX, gh * PX), Image.LANCZOS)
    gy = GONDOLA[1] - gp.GO_FLOOR
    out.alpha_composite(gim, (GONDOLA[0] * PX, (gy - TOP) * PX))
    d = ImageDraw.Draw(out)
    for sx in SHEAVES:
        d.line([(sx * PX, (ROPE_Y - TOP) * PX), (sx * PX, (gy - TOP) * PX)], fill=(0, 0, 0, 255), width=2)
    for wx, _ in WIRES:
        d.line([(wx * PX, (346 - TOP) * PX), (wx * PX + 6, (390 - TOP) * PX), (wx * PX - 5, (414 - TOP) * PX),
                (wx * PX, (440 - TOP) * PX)], fill=(190, 225, 255, 255), width=3)
    dimg = Image.open(os.path.join(OUT, "drone13.png")).convert("RGBA").resize((72 * PX, 32 * PX), Image.LANCZOS)
    out.alpha_composite(dimg, (2800 * PX, (DRONE_Y - TOP) * PX))
    try:
        font = ImageFont.truetype(os.path.join(RES, "BebasNeue-Regular.ttf"), 40)
        small = ImageFont.truetype(os.path.join(RES, "BebasNeue-Regular.ttf"), 26)
    except OSError:
        font = small = ImageFont.load_default()
    for x, label in BEATS:
        d.line([(x * PX, 0), (x * PX, 60)], fill=(255, 220, 150, 200), width=2)
        d.text((x * PX + 12, 10), label, fill=(255, 226, 170, 255), font=font)
    for n, (x, y, _) in enumerate(STEPS, 1):
        cx, cy = x * PX, (y - TOP) * PX
        d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(255, 214, 150, 255))
        d.text((cx, cy), str(n), fill=(10, 14, 20, 255), font=small, anchor="mm")
    out.convert("RGB").save(os.path.join(OUT, "level15_preview.png"), optimize=True)


def surfaces():
    """What stops the drone's cone: (x0, x1, top y)."""
    return ([list(t) for t in TOWERS] + [list(BRIDGE), list(BOOM), list(CAB)]
            + [[SG_X + 16, SG_X + 544, SG_Y]])


HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Level 15 art preview</title>
<style>
  html,body{margin:0;background:#05080c;color:#cfd8e3;font:14px/1.45 system-ui,sans-serif}
  #bar{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;padding:10px 16px}
  #bar b{font-weight:600;margin-right:8px}
  #beats{display:contents}
  button{background:#16212e;color:#cfd8e3;border:1px solid #2c3d50;border-radius:6px;padding:5px 10px;cursor:pointer}
  button:hover{background:#1e2c3c}
  label{display:inline-flex;gap:5px;align-items:center}
  #view{position:relative;width:100%;aspect-ratio:1540/712;max-height:76vh;overflow:hidden;background:#000;touch-action:none;cursor:grab}
  .l{position:absolute;inset:0;background-repeat:repeat-x;background-size:auto 100%}
  #world{position:absolute;left:0;top:0;transform-origin:0 0}
  #world img.play{position:absolute;left:0;top:0;display:block;max-width:none}
  .drone,.mv{position:absolute}
  .drone img,.mv img{position:absolute;left:0;top:0;max-width:none}
  .blade{position:absolute;max-width:none;animation:spin .14s linear infinite}
  @keyframes spin{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.12)}}
  .cone{position:absolute;background:rgba(255,90,70,.26)}
  .rope{position:absolute;width:2px;background:#000}
  .arc{position:absolute;width:6px;margin-left:-3px;border-radius:3px;background:linear-gradient(#fff,#bfe2ff);
       box-shadow:0 0 14px 5px rgba(150,205,255,.85);opacity:0}
  .arc.on{opacity:1}
  .arc.tell{opacity:.9;height:10px!important;width:10px;margin-left:-5px;border-radius:50%}
  .gust{position:absolute;height:2px;background:linear-gradient(90deg,rgba(210,228,245,0),rgba(210,228,245,.55),rgba(210,228,245,0));
        animation:gust 1.1s linear infinite}
  @keyframes gust{from{transform:translateX(0);opacity:0}15%{opacity:1}85%{opacity:1}to{transform:translateX(-560px);opacity:0}}
  .step{position:absolute;width:36px;height:36px;margin:-18px 0 0 -18px;border-radius:50%;background:#ffd696;color:#0a0e14;
        font-weight:700;font-size:18px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 3px rgba(0,0,0,.45)}
  #beat{position:absolute;left:14px;top:10px;font-size:15px;color:#ffe2aa;text-shadow:0 1px 3px #000}
  #scrub{width:100%;margin:0;display:block}
  #steps{margin:10px 16px 4px;padding:0;list-style:none;display:grid;gap:4px}
  #steps li{display:flex;gap:10px}
  #steps li span{flex:none;width:24px;height:24px;border-radius:50%;background:#ffd696;color:#0a0e14;font-weight:700;
        display:flex;align-items:center;justify-content:center;font-size:13px}
  p{margin:8px 16px;color:#8b9aab}
</style></head><body>
<div id="bar"><b>Level 15 - Skyline</b>
  <span id="beats"></span>
  <label><input type="checkbox" id="cfar" checked>Background</label>
  <label><input type="checkbox" id="cmid" checked>Midground</label>
  <label><input type="checkbox" id="cplay" checked>Foreground</label>
  <label><input type="checkbox" id="cmv" checked>Moving parts</label>
  <label><input type="checkbox" id="cst" checked>Solution</label>
</div>
<div id="view">
  <div class="l" id="far" style="background-image:url(bg15_far.png)"></div>
  <div class="l" id="mid" style="background-image:url(bg15_mid.png)"></div>
  <div id="world"><img class="play" id="play" src="level15_play.png" alt="" draggable="false"></div>
  <div id="beat"></div>
</div>
<input id="scrub" type="range" min="0" max="1000" value="0" aria-label="Scroll the level">
<ol id="steps"></ol>
<p>Drag the picture, use the slider or the arrow keys. Background moves at 0.2x, midground at 0.5x,
foreground at 1x. The frame is what a phone shows: world y 124 to 480, and the camera never moves up
or down, so every roof sits in that band. Moving here: the drone (90 units a second), the wind on
the bridge, the two wires (1.2 s live, 1.8 s dead, the second 1.58 s behind the first) and the cradle.</p>
<script>
const LEVEL=__LEVEL__, VH=__VH__, PX=__PX__, TOP=__TOP__, BOTTOM=__BOTTOM__, DY=__DY__, DSPEED=__DSPEED__;
const BEATS=__BEATS__, DRONE=__DRONE__, SURF=__SURF__, STEPS=__STEPS__, WIRES=__WIRES__, WOFF=__WOFF__, WON=__WON__;
const GON=__GON__, GOF=__GOF__, GOW=__GOW__, GOH=__GOH__, SHEAVES=__SHEAVES__, SHY=__SHY__, WIND=__WIND__;
const view=document.getElementById('view'), scrub=document.getElementById('scrub');
const far=document.getElementById('far'), mid=document.getElementById('mid'), world=document.getElementById('world');
const stepsEl=document.getElementById('steps');
world.style.width=(LEVEL*PX)+'px'; world.style.height=VH+'px';
let cam=0, lastBeat=-1;
function maxCam(){return LEVEL*PX - view.clientWidth*VH/view.clientHeight;}
function beatOf(wx){let i=0;BEATS.forEach((b,k)=>{if(wx>=b[0])i=k;});return i;}
function draw(){
  const k=view.clientHeight/VH, x=cam*k;
  far.style.backgroundPositionX=(-x*0.2)+'px';
  mid.style.backgroundPositionX=(-x*0.5)+'px';
  world.style.transform='translate('+(-x)+'px,0) scale('+k+')';
  const bi=beatOf(cam/PX+250);
  document.getElementById('beat').textContent=BEATS[bi][1];
  if(bi!==lastBeat){lastBeat=bi;stepsEl.innerHTML='';
    STEPS.forEach((s,n)=>{if(beatOf(s[0])===bi){const li=document.createElement('li');
      const sp=document.createElement('span');sp.textContent=n+1;li.appendChild(sp);
      li.appendChild(document.createTextNode(s[2]));stepsEl.appendChild(li);}});}
  scrub.value=Math.round(1000*cam/maxCam());
}
function setCam(v){cam=Math.max(0,Math.min(maxCam(),v));draw();}
scrub.addEventListener('input',()=>setCam(maxCam()*scrub.value/1000));
let drag=null;
view.addEventListener('pointerdown',e=>{drag={x:e.clientX,c:cam};view.setPointerCapture(e.pointerId);});
view.addEventListener('pointermove',e=>{if(drag)setCam(drag.c-(e.clientX-drag.x)*VH/view.clientHeight);});
view.addEventListener('pointerup',()=>drag=null);
view.addEventListener('wheel',e=>{e.preventDefault();setCam(cam+(e.deltaX||e.deltaY));},{passive:false});
addEventListener('keydown',e=>{if(e.key==='ArrowRight')setCam(cam+120);if(e.key==='ArrowLeft')setCam(cam-120);});
addEventListener('resize',draw);
const bs=document.getElementById('beats');
for(const b of BEATS){const t=document.createElement('button');t.textContent=b[1];
  t.onclick=()=>setCam(b[0]*PX);bs.appendChild(t);}
const stepEls=STEPS.map((s,n)=>{const e=document.createElement('div');e.className='step';e.textContent=n+1;
  e.style.left=(s[0]*PX)+'px';e.style.top=((s[1]-TOP)*PX)+'px';world.appendChild(e);return e;});
const moving=[];
function el(cls,parent){const e=document.createElement('div');e.className=cls;(parent||world).appendChild(e);return e;}
// drone
const DW=72, DH=32, EX=36, EY=24, ROT=[[12,3],[60,3]], BW=24, BH=2.4;
const dr=el('drone'); const dc=el('cone',dr);
{const i=document.createElement('img');i.src='drone13.png';i.width=DW*PX;i.height=DH*PX;i.alt='';dr.appendChild(i);
 ROT.forEach((r,n)=>{const b=document.createElement('img');b.className='blade';b.src='drone13_blade.png';b.alt='';
   b.style.width=(BW*PX)+'px';b.style.height=(BH*PX)+'px';b.style.left=((r[0]-BW/2)*PX)+'px';b.style.top=((r[1]-BH/2)*PX)+'px';
   b.style.animationDelay=(-0.05*n)+'s';dr.appendChild(b);});
 dr.style.top=((DY-TOP)*PX)+'px';moving.push(dr);}
// cradle and its two ropes
const go=el('mv');{const i=document.createElement('img');i.src='gondola15.png';i.width=GOW*PX;i.height=GOH*PX;i.alt='';go.appendChild(i);
 go.style.left=(GON[0]*PX)+'px';moving.push(go);}
const ropes=SHEAVES.map(x=>{const r=el('rope');r.style.left=(x*PX-1)+'px';r.style.top=((SHY-TOP)*PX)+'px';moving.push(r);return r;});
// wires
const arcs=WIRES.map(w=>{const a=el('arc');a.style.left=(w[0]*PX)+'px';moving.push(a);return a;});
// wind
for(let i=0;i<9;i++){const g=el('gust');g.style.left=((WIND[1]+40)*PX)+'px';g.style.top=((170+i*19-TOP)*PX)+'px';
  g.style.width=(80+((i*37)%70))+'px';g.style.animationDelay=(-(i*0.37)%1.1)+'s';moving.push(g);}
function tick(ms){
  const t=ms/1000;
  { const span=DRONE[1]-DRONE[0], period=2*span/DSPEED, ph=(t%period)/period;
    const x=DRONE[0]+span*(ph<0.5?ph*2:2-ph*2), cx=x+EX;
    let yb=BOTTOM; for(const s of SURF){ if(cx>=s[0]&&cx<=s[1]&&s[2]<yb) yb=s[2]; }
    const h=Math.max(0,yb-DY-EY), half=14+66*h/(440-DY-EY);
    dr.style.left=(x*PX)+'px';
    dc.style.left=((EX-half)*PX)+'px'; dc.style.top=(EY*PX)+'px';
    dc.style.width=(2*half*PX)+'px'; dc.style.height=(h*PX)+'px';
    const a=100*(half-6)/(2*half), b=100*(half+6)/(2*half);
    dc.style.clipPath='polygon('+a+'% 0,'+b+'% 0,100% 100%,0 100%)'; }
  { const P=10, u=t%P; let f;               // 3 s low, 2.4 s up, 2.2 s high, 2.4 s down
    if(u<3)f=0; else if(u<5.4)f=(u-3)/2.4; else if(u<7.6)f=1; else f=1-(u-7.6)/2.4;
    const floor=GON[1]+(GON[2]-GON[1])*f, top=floor-GOF;
    go.style.top=((top-TOP)*PX)+'px';
    ropes.forEach(r=>r.style.height=Math.max(0,(top-SHY)*PX)+'px'); }
  WIRES.forEach((w,i)=>{ const u=(((t-w[1])%(WOFF+WON))+WOFF+WON)%(WOFF+WON), a=arcs[i];
    const on=u>=WOFF, tell=!on&&u>WOFF-0.4;
    a.className='arc'+(on?' on':tell?' tell':'');
    const h=on?(440-346):5;
    a.style.top=((346-TOP)*PX)+'px'; a.style.height=(h*PX)+'px';
    a.style.transform=on?'skewX('+(Math.sin(ms/23+i)*9)+'deg)':(tell&&Math.floor(ms/60)%2?'scale(.4)':'none'); });
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
for(const [c,l] of [['cfar',[far]],['cmid',[mid]],['cplay',[document.getElementById('play')]],
                    ['cmv',moving],['cst',stepEls.concat([stepsEl])]])
  document.getElementById(c).onchange=e=>l.forEach(n=>n.style.display=e.target.checked?'':'none');
document.getElementById('play').addEventListener('load',draw);
draw();
</script></body></html>
"""


def main():
    for n in ("drone13.png", "drone13_blade.png"):
        shutil.copyfile(os.path.join(g13.OUT, n), os.path.join(OUT, n))
    keep = {name for _, name, _, _, _ in gp.PROPS}
    for n in os.listdir(OUT):                            # props from earlier drafts that no longer exist
        if n.endswith("15.png") and not n.startswith(("bg15", "level15")) and n not in keep:
            os.remove(os.path.join(OUT, n))
    far = make_far()
    mid = make_mid()
    props = make_props()
    play = make_play(props)
    make_preview(far, mid, play, props)
    html = HTML
    for k, v in (("__LEVEL__", LEVEL_W), ("__VH__", VIEW_H), ("__PX__", PX), ("__TOP__", TOP), ("__BOTTOM__", BOTTOM),
                 ("__DY__", DRONE_Y), ("__DSPEED__", DRONE_SPEED), ("__BEATS__", BEATS), ("__DRONE__", DRONE),
                 ("__SURF__", surfaces()), ("__STEPS__", STEPS), ("__WIRES__", WIRES), ("__WOFF__", WIRE_OFF),
                 ("__WON__", WIRE_ON), ("__GON__", GONDOLA), ("__GOF__", gp.GO_FLOOR), ("__GOW__", gp.GO_W),
                 ("__GOH__", gp.GO_H), ("__SHEAVES__", SHEAVES), ("__SHY__", ROPE_Y), ("__WIND__", WIND)):
        html = html.replace(k, json.dumps(v))
    with open(os.path.join(OUT, "level15_preview.html"), "w", encoding="utf-8") as f:
        f.write(html)
    for n in sorted(os.listdir(OUT)):
        print(n, os.path.getsize(os.path.join(OUT, n)) // 1024, "KB")


if __name__ == "__main__":
    main()
