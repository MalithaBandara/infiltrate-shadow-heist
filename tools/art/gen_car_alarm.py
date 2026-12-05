"""Chapter 2 noise lure: an abandoned car whose alarm goes off when a stone breaks a window.

  python tools/art/gen_car_alarm.py

Writes into art/chapter2/level13/:
  car13.png               body, pure black, windows cut out          (237x72 units)
  car13_glass.png         both window panes, intact                  (same box, overlay)
  car13_glass_broken.png  rear pane smashed, front pane intact       (same box, overlay)
  car13_lights.png        head and tail lamps lit, for the alarm     (same box, overlay)
  stone13.png             the stone                                  (10x8 units)
  car13_alarm.gif         the whole beat, for review
Nothing here is loaded by the game.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_level13_draft import Image, ImageDraw, ImageFilter, OUT, prop  # noqa: E402
from realdraw import arc, disc, line, poly, rect, ring, rrect, smooth  # noqa: E402

K = (0, 0, 0, 255)
CUT = (0, 0, 0, 0)
# A Mercedes-Benz W124 saloon at 50 units to the metre, from its published dimensions:
# 4740 long, 1431 high, wheelbase 2800, front overhang 805, rear overhang 1135, 195/65 R15 tyres.
CAR_W, CAR_H = 237, 72
GLASS = (150, 184, 212, 120)
AMBER = (255, 176, 56, 255)
BELT = 26.5                                                  # bottom of the side glass
WHEELS = (57, 197)                                           # rear and front axle
WHEEL_Y, TYRE_R, RIM_R = 56.1, 15.9, 9.6

# rear door glass (the one the stone hits) and front door glass
WIN_REAR = [(107.5, BELT), (107.5, 5.0), (98, 4.5), (83, 5.3), (77.5, 7.6), (72, 13.5), (68, 20.5), (66, BELT)]
WIN_FRONT = [(113, BELT), (113, 5.2), (122, 4.7), (134, 5.6), (136.6, 7.4), (161, BELT)]
HIT = (91, 16)                                               # impact point, car units
TAIL = (3.2, 34.6, 9.6, 41.6)
HEAD = (227.4, 38.6, 234.3, 44.8)


def car_outline():
    """Clockwise from the rear valance. The three boxes, the bumpers and the rake of the two
    screens follow the real car; curves run through measured points."""
    return ([(12, 61.2), (5, 59.6), (1.4, 57), (0.6, 55), (0.6, 48.2), (1.6, 46.5), (3.3, 46), (3.1, 35.5)]
            + smooth([(3.1, 35.5), (3.4, 30), (5.2, 27), (9.5, 26.1)], 6)
            + [(44, 24.3)]
            + smooth([(44, 24.3), (49.5, 22.4), (58, 13.6), (65.5, 6.6), (72, 3.3), (80, 1.8)], 6)
            + smooth([(80, 1.8), (104, 0.5), (124, 1.0), (133.5, 2.3), (138, 4.6)], 6)
            + [(164, 25)]
            + smooth([(164, 25), (167, 25.9), (190, 28.3), (214, 31.2), (228, 33.8), (233, 35.7), (234.6, 38.2)], 6)
            + [(234.6, 46), (236, 46.4), (236.9, 48), (236.9, 55), (236, 57.2), (231, 58.8), (225, 61.2),
               (216, 61.6), (178, 62.5), (38, 62.5)])


def draw_car(d, s, im):
    """Saloon, facing right, pure black like truck.png: the detail is in the outline and in what
    shows through the glass. Thin cut lines mark the shut lines; none of them closes a loop."""
    def cut_line(pts, w=0.22):
        line(d, s, pts, w, CUT)

    poly(d, s, car_outline())
    rect(d, s, 3, 58.6, 11, 60.4)                                          # tail pipe
    line(d, s, [(23.5, 26), (20.2, 3.5)], 0.4)                             # aerial on the rear wing
    disc(d, s, 23.6, 25.6, 0.9)
    # glass openings, then the cabin seen through them
    poly(d, s, WIN_REAR, CUT)
    poly(d, s, WIN_FRONT, CUT)
    rect(d, s, 76.6, 5, 77.9, BELT)                                        # rear quarter-light bar
    for x0 in (82, 114.5):                                                 # seat backs and head restraints
        poly(d, s, [(x0 - 0.5, BELT), (x0 - 1.4, 19), (x0 + 5.4, 18.2), (x0 + 8.2, BELT)])
        for px in (x0 + 0.6, x0 + 3.4):
            rect(d, s, px, 16.4, px + 0.5, 19)
        rrect(d, s, x0 - 2.2, 10.8, x0 + 4.6, 17.2, 1.6)
    poly(d, s, [(148.5, BELT), (151.5, 23.2), (159, 23.8), (161, BELT)])   # dash top
    line(d, s, smooth([(141.6, 19.4), (143.8, 18.6), (147.6, 21.4), (150.2, 26.4)], 6), 1.3)                          # steering wheel, edge-on
    line(d, s, [(146, 22), (152, 25)], 1.0)
    rrect(d, s, 136.6, 6.8, 141.2, 9.4, 0.8)                               # interior mirror
    poly(d, s, [(152.6, 21.8), (162.6, 21.2), (164.2, 24.6), (163, 28.4), (154.2, 28.8), (152, 25.4)])  # door mirror
    # wheels: the tyre sits in its arch as one mass; a hairline marks the arch lip, the rim is
    # the 15-hole alloy, drawn as holes so the disc stays joined to the tyre
    for cx in WHEELS:
        disc(d, s, cx, WHEEL_Y, TYRE_R)
        arc(d, s, cx, WHEEL_Y, 18.9, 197, 343, 0.3, CUT)
        for q in range(4):
            arc(d, s, cx, WHEEL_Y, RIM_R + 0.5, q * 90 + 8, q * 90 + 82, 0.26, CUT)
        for i in range(15):
            a = math.radians(i * 24)
            disc(d, s, cx + math.cos(a) * 7.3, WHEEL_Y + math.sin(a) * 7.3, 0.6, CUT)
        ring(d, s, cx, WHEEL_Y, 2.6, 0.22, CUT)
    # shut lines and trim
    cut_line([(167, 28.4), (167.8, 46), (168.2, 61.2)])                    # front door, leading edge
    cut_line([(110.2, 28.2), (110.2, 61.4)])                               # between the doors
    cut_line(smooth([(67.4, 28.2), (69, 36), (74, 42.5), (79.4, 47.5), (80.6, 54), (80.6, 61.4)], 6))
    cut_line([(84.5, 50.4), (106, 50.4)], 0.2)                             # lower cladding
    cut_line([(114.5, 50.4), (164, 50.4)], 0.2)
    cut_line([(44.6, 25.6), (43.6, 29.6)], 0.2)                            # boot lid
    cut_line([(170, 27.8), (224, 34.4)], 0.2)                             # bonnet to wing
    for hx in (81.6, 118.6):                                               # door handles
        rrect(d, s, hx, 30.3, hx + 8, 31.7, 0.6, CUT)
    cut_line([(34.5, 37), (34.5, 31), (41.5, 31), (41.5, 37)], 0.2)        # fuel flap, three sides
    cut_line([(1.4, 51), (12, 51)], 0.3)                                  # bumper rubbing strips
    cut_line([(226, 51.2), (236.4, 51.2)], 0.3)


def glass_layer(broken):
    def fn(d, s, im):
        poly(d, s, WIN_FRONT, GLASS)
        poly(d, s, [(118, 5), (125, 4.8), (119, BELT), (113, BELT), (113, 14)], (205, 225, 240, 120))
        if not broken:
            poly(d, s, WIN_REAR, GLASS)
            poly(d, s, [(88, 5.1), (96, 4.6), (86, BELT), (78, BELT)], (205, 225, 240, 120))
        else:                                     # teeth of glass left in the frame
            for tri in ([(107.5, 5), (99, 4.6), (104, 10)], [(83, 5.3), (77.5, 7.6), (82, 11)],
                        [(107.5, 19), (107.5, BELT), (100, BELT)], [(66, BELT), (76, BELT), (70, 21)],
                        [(86, BELT), (93, BELT), (89.5, 22.5)], [(72, 13.5), (68, 20.5), (74, 18)],
                        [(107.5, 9), (107.5, 14), (104, 12)]):
                poly(d, s, tri, GLASS)
    return fn


def draw_lights(d, s, im):
    rrect(d, s, *TAIL, 0.8, AMBER)
    rrect(d, s, *HEAD, 0.8, AMBER)


def draw_stone(d, s, im):
    poly(d, s, [(0.6, 4.6), (2.2, 1.2), (5.6, 0.3), (8.8, 2.0), (9.6, 5.0), (7.4, 7.4), (3.0, 7.7)])


def main():
    car, _ = prop("car13.png", CAR_W, CAR_H, 1024, 256, draw_car)
    prop("car13_glass.png", CAR_W, CAR_H, 1024, 256, glass_layer(False))
    prop("car13_glass_broken.png", CAR_W, CAR_H, 1024, 256, glass_layer(True))
    prop("car13_lights.png", CAR_W, CAR_H, 1024, 256, draw_lights)
    prop("stone13.png", 10, 8, 64, 64, draw_stone)

    # ---- review animation, drawn directly at k px per unit
    k = 4
    cw, ch = 372, 136
    cx0, ground = 108, 118                         # car's left edge and the road, canvas units
    cy0 = ground - CAR_H + 0.5

    def layer(fn):
        im = Image.new("RGBA", (CAR_W * k, CAR_H * k), (0, 0, 0, 0))
        fn(ImageDraw.Draw(im), k, im)
        return im

    body, g_ok, g_broken, lights = layer(draw_car), layer(glass_layer(False)), layer(glass_layer(True)), \
        layer(draw_lights)
    stone = Image.new("RGBA", (10 * k, 8 * k), (0, 0, 0, 0))
    draw_stone(ImageDraw.Draw(stone), k, stone)

    sky = Image.new("RGBA", (cw * k, ch * k), (0, 0, 0, 255))
    sd = ImageDraw.Draw(sky)
    for y in range(ch * k):
        t = y / (ch * k)
        sd.line([(0, y), (cw * k, y)], fill=(int(22 + 40 * t), int(38 + 52 * t), int(62 + 58 * t), 255))
    sd.rectangle([0, ground * k, cw * k, ch * k], fill=(5, 8, 12, 255))

    rnd = random.Random(7)
    hx, hy = cx0 + HIT[0], cy0 + HIT[1]
    shards = []
    for _ in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        shards.append(dict(x=hx + rnd.uniform(-10, 12), y=hy + rnd.uniform(-5, 5),
                           vx=rnd.uniform(-1.3, 0.9), vy=rnd.uniform(-2.2, 0.6), r=rnd.uniform(1.4, 3.2),
                           a=a, va=rnd.uniform(-0.5, 0.5)))
    FLY, TOTAL = 11, 78
    sx0, sy0 = 14.0, 82.0
    frames = []
    for f in range(TOTAL):
        fr = sky.copy()
        d = ImageDraw.Draw(fr, "RGBA")
        hit = f >= FLY
        alarm_on = hit and ((f - FLY) // 6) % 2 == 0
        # lamp glow behind the car while the alarm is lit
        if alarm_on:
            glow = Image.new("RGBA", fr.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            for (x0, y0, x1, y1) in (TAIL, HEAD):
                mx, my = cx0 + (x0 + x1) / 2, cy0 + (y0 + y1) / 2
                gd.ellipse([(mx - 20) * k, (my - 14) * k, (mx + 20) * k, (my + 14) * k], fill=(255, 170, 50, 110))
            fr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9 * k / 2)))
            d = ImageDraw.Draw(fr, "RGBA")
        fr.alpha_composite(g_broken if hit else g_ok, (cx0 * k, int(cy0 * k)))
        fr.alpha_composite(body, (cx0 * k, int(cy0 * k)))
        if alarm_on:
            fr.alpha_composite(lights, (cx0 * k, int(cy0 * k)))
        d = ImageDraw.Draw(fr, "RGBA")
        # the stone: thrown in on an arc, then drops off the door
        if not hit:
            t = f / FLY
            x = sx0 + (hx - sx0) * t
            y = sy0 + (hy - sy0) * t - 26 * 4 * t * (1 - t)
            ang = -f * 40
        else:
            t = f - FLY
            x = hx - 1.4 * t
            y = min(ground - 4, hy + 0.5 * 0.55 * t * t)
            ang = -FLY * 40 + (t * 25 if y < ground - 4 else 0)
        st = stone.rotate(ang, expand=True, resample=Image.BICUBIC)
        fr.alpha_composite(st, (int(x * k - st.width / 2), int(y * k - st.height / 2)))
        # impact: one bright frame of cracks, then shards falling
        if f in (FLY, FLY + 1):
            for i in range(9):
                a = i * 2 * math.pi / 9 + 0.3
                ln = 9 + 5 * (i % 3)
                d.line([(hx * k, hy * k), ((hx + math.cos(a) * ln) * k, (hy + math.sin(a) * ln * 0.7) * k)],
                       fill=(235, 244, 252, 255), width=k // 2)
        if hit:
            t = f - FLY
            for sh in shards:
                x = sh["x"] + sh["vx"] * t
                y = sh["y"] + sh["vy"] * t + 0.5 * 0.42 * t * t
                if y > ground - 0.5:
                    y = ground - 0.5
                a = sh["a"] + sh["va"] * min(t, 2 * (ground - sh["y"]))
                pts = [((x + math.cos(a + j * 2.1) * sh["r"]) * k, (y + math.sin(a + j * 2.1) * sh["r"]) * k)
                       for j in range(3)]
                d.polygon(pts, fill=(196, 220, 238, 235 if y < ground - 0.5 else 150))
        # the alarm, drawn as sound: arcs pulsing off the roof
        if hit and f > FLY + 2:
            ph = ((f - FLY) % 12) / 12
            ax, ay = cx0 + 104, cy0 + 2
            for i in range(3):
                r = 10 + (i + ph) * 11
                al = int(230 * (1 - (i + ph) / 3))
                d.arc([(ax - r) * k, (ay - r) * k, (ax + r) * k, (ay + r) * k], 205, 335,
                      fill=(255, 196, 96, al), width=k)
        frames.append(fr.convert("RGB").resize((cw * 3, ch * 3), Image.LANCZOS)
                      .convert("P", palette=Image.ADAPTIVE, colors=255))
    frames[0].save(os.path.join(OUT, "car13_alarm.gif"), save_all=True, append_images=frames[1:],
                   duration=[40] * (TOTAL - 1) + [900], loop=0)
    for n in (0, 8, FLY, FLY + 5, FLY + 14, FLY + 20):
        frames[n].convert("RGB").save(os.path.join(os.environ.get("CHECK_DIR", OUT), "car_f%02d.png" % n)) \
            if os.environ.get("CHECK_DIR") else None
    for n in sorted(os.listdir(OUT)):
        if n.startswith(("car13", "stone13")):
            print(n, os.path.getsize(os.path.join(OUT, n)) // 1024, "KB")


if __name__ == "__main__":
    main()
