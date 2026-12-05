"""Level 13 "The Quarantine Line": new props for the escort features, the level layout and the
scrolling demo. Entry point for the level 13 draft art:

  python tools/art/gen_level13_layout.py

gen_level13_draft.py holds the background, midground and the first set of props.
Nothing here is loaded by the game.
"""
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from gen_level13_draft import *  # noqa: E402,F401,F403


def draw_building(kind):
    """A single-storey building drawn as a cutaway: porch roof on the left (the copy's shelter),
    a card door, the interior, and an exit on the right. kind 'a' = gatehouse (open exit),
    kind 'b' = checkpoint office (jammed shutter with a crawl gap)."""
    porch, over = 100, 40
    w = 420 if kind == "a" else 560
    total = porch + w + over

    def fn(d, s, im):
        x0, x1 = porch, porch + w
        R(d, s, x0 + 10, 24, x1 - 10, 160, fill=(25, 37, 53, 255))          # back wall
        R(d, s, x0 + 10, 112, x1 - 10, 160, fill=(19, 29, 42, 255))         # wainscot
        L(d, s, [(x0 + 10, 112), (x1 - 10, 112)], (36, 52, 70, 255), 0.8)
        lamps = [x0 + w * 0.3, x0 + w * 0.72]
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for lx in lamps:
            od.polygon([((lx - 8) * s, 48 * s), ((lx + 8) * s, 48 * s), ((lx + 80) * s, 160 * s),
                        ((lx - 80) * s, 160 * s)], fill=(255, 214, 150, 34))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(4 * s)))
        for lx in lamps:
            L(d, s, [(lx, 24), (lx, 42)], INK, 0.8)
            P(d, s, [(lx - 9, 48), (lx - 4, 42), (lx + 4, 42), (lx + 9, 48)])
            R(d, s, lx - 6, 48, lx + 6, 50, fill=(255, 232, 190, 255))
        for i in range(3):                                                    # lockers
            lx = x0 + 34 + i * 26
            R(d, s, lx, 70, lx + 24, 160, fill=(9, 14, 21, 255), outline=EDGE, width=int(0.6 * s))
            L(d, s, [(lx + 6, 80), (lx + 18, 80)], EDGE, 0.6)
            L(d, s, [(lx + 6, 85), (lx + 18, 85)], EDGE, 0.6)
        if kind == "a":
            R(d, s, x0 + 170, 60, x0 + 240, 100, fill=(40, 46, 44, 255), outline=EDGE, width=int(0.6 * s))
            for k in range(5):
                R(d, s, x0 + 176 + k * 12, 66 + (k % 2) * 10, x0 + 184 + k * 12, 76 + (k % 2) * 10,
                  fill=(120, 112, 80, 255))
            R(d, s, x0 + 270, 126, x0 + 350, 132)                             # table
            R(d, s, x0 + 274, 132, x0 + 278, 160)
            R(d, s, x0 + 342, 132, x0 + 346, 160)
            R(d, s, x0 + 290, 112, x0 + 306, 126)
        else:
            dx = x0 + 190                                                     # desk + monitors
            R(d, s, dx, 122, dx + 110, 128)
            R(d, s, dx + 4, 128, dx + 8, 160)
            R(d, s, dx + 102, 128, dx + 106, 160)
            for mx in (dx + 50, dx + 80):
                R(d, s, mx, 98, mx + 24, 116, fill=(96, 150, 190, 255), outline=INK, width=int(1 * s))
                R(d, s, mx + 10, 116, mx + 14, 122)
            d.ellipse([(dx + 14) * s, 100 * s, (dx + 32) * s, 118 * s], fill=INK)   # asleep at the desk
            P(d, s, [(dx + 2, 122), (dx + 8, 112), (dx + 40, 112), (dx + 46, 122)])
            R(d, s, dx + 4, 122, dx + 16, 160)
            R(d, s, x0 + 440, 84, x0 + 456, 108, fill=(9, 14, 21, 255), outline=EDGE, width=int(0.6 * s))
            R(d, s, x0 + 445, 90, x0 + 451, 96, fill=(214, 150, 50, 255))
        # shell
        R(d, s, 0, 10, total, 24)
        L(d, s, [(0, 10.5), (total, 10.5)], EDGE, 1)
        for x in range(6, porch, 9):
            L(d, s, [(x, 24), (x, 28)], INK, 1.2)
        R(d, s, 4, 24, 9, 160)
        R(d, s, x0 + 60, 0, x0 + 96, 10)
        R(d, s, x0 + 200, 3, x0 + 216, 10)
        R(d, s, x0, 24, x0 + 10, 48)
        R(d, s, x0 + 1, 48, x0 + 9, 160, fill=(74, 26, 26, 255))              # card door
        L(d, s, [(x0 + 5, 48), (x0 + 5, 160)], (110, 40, 40, 255), 0.6)
        R(d, s, x0 - 9, 88, x0 - 2, 104)                                       # card reader, outside
        R(d, s, x0 - 7, 91, x0 - 4, 94, fill=(230, 60, 50, 255))
        R(d, s, x0 + 12, 88, x0 + 19, 104, fill=(9, 14, 21, 255), outline=EDGE, width=int(0.5 * s))
        R(d, s, x0 + 14, 91, x0 + 17, 94, fill=(230, 60, 50, 255))             # and inside
        if kind == "a":
            R(d, s, x1 - 10, 24, x1, 48)
        else:
            R(d, s, x1 - 10, 24, x1, 104, fill=(13, 19, 27, 255))             # jammed shutter
            for y in range(30, 104, 8):
                L(d, s, [(x1 - 10, y), (x1, y)], EDGE, 0.5)
            R(d, s, x1 - 11, 102, x1 + 1, 105)
    return total, fn


def draw_pipe(d, s, im):
    d.rounded_rectangle([0, 0, 220 * s, 64 * s], radius=10 * s, fill=INK)
    R(d, s, 8, 6, 212, 62, fill=(21, 31, 44, 255))
    for x in (0, 106, 212):
        R(d, s, x, 0, x + 8, 64)
    L(d, s, [(4, 1), (216, 1)], EDGE, 1)


def draw_canopy(d, s, im):
    R(d, s, 0, 0, 190, 10)
    L(d, s, [(0, 0.5), (190, 0.5)], EDGE, 1)
    for x in range(4, 190, 9):
        L(d, s, [(x, 10), (x, 14)], INK, 1.2)
    R(d, s, 10, 10, 15, 120)
    R(d, s, 175, 10, 180, 120)
    R(d, s, 56, 94, 134, 98)
    R(d, s, 60, 98, 63, 120)
    R(d, s, 127, 98, 130, 120)


DRONE_W, DRONE_H = 72, 32      # world units
DRONE_EYE = (36, 24.4)         # camera ball centre, where the cone starts
DRONE_ROTORS = [(12, 3), (60, 3)]   # rotor centres in the body's box
BLADE_W, BLADE_H = 24, 2.4


def draw_drone(d, s, im):
    """Body only, side view, facing right, pure black like truck.png/barrel.png. The blades are
    a separate sprite (draw_blade) so the game can spin them."""
    K = (0, 0, 0, 255)

    def E(cx, cy, rx, ry, fill=K):
        d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=fill)

    for cx, _ in DRONE_ROTORS:                       # mast and motor pod under each rotor
        R(d, s, cx - 0.6, 3, cx + 0.6, 8, fill=K)
        d.rounded_rectangle([(cx - 3.2) * s, 7 * s, (cx + 3.2) * s, 12 * s], radius=1.3 * s, fill=K)
    P(d, s, [(9, 9), (63, 9), (63, 11.6), (50, 13.5), (22, 13.5), (9, 11.6)], fill=K)   # arms
    d.rounded_rectangle([21 * s, 9 * s, 51 * s, 20 * s], radius=4.5 * s, fill=K)        # body
    E(36, 9.4, 7, 2.4)                               # dome
    # camera: a dome (half a sphere) set straight into the underside of the body
    d.pieslice([(36 - 4.8) * s, (19.6 - 4.8) * s, (36 + 4.8) * s, (19.6 + 4.8) * s], 0, 180, fill=K)
    # legs splayed either side of the camera, a foot each
    L(d, s, [(26, 19.5), (22, 29.6)], K, 1.1)
    L(d, s, [(46, 19.5), (50, 29.6)], K, 1.1)
    L(d, s, [(18.5, 29.8), (25, 29.8)], K, 1.3)
    L(d, s, [(47, 29.8), (53.5, 29.8)], K, 1.3)


def draw_blade(d, s, im):
    """One rotor, seen edge-on at full span. Spin it by scaling its width about the centre."""
    K = (0, 0, 0, 255)
    d.ellipse([0, 0.55 * s, 24 * s, 1.85 * s], fill=K)
    d.ellipse([10.6 * s, 0, 13.4 * s, 2.4 * s], fill=K)


def draw_speaker(d, s, im):
    R(d, s, 13, 16, 17, 70)
    P(d, s, [(2, 12), (14, 8), (14, 24), (2, 20)])
    P(d, s, [(14, 4), (30, 0), (30, 32), (14, 28)])
    R(d, s, 8, 66, 22, 70)


def draw_swbox(d, s, im):
    R(d, s, 5, 22, 9, 60)
    R(d, s, 0, 0, 14, 24, fill=(9, 14, 21, 255), outline=EDGE, width=int(0.6 * s))
    R(d, s, 4, 5, 10, 11, fill=(214, 150, 50, 255))


def make_props():
    p = {}
    p["road"] = prop("road13.png", 256, 40, 1024, 128, draw_road)
    p["boom_post"] = prop("boom_post13.png", 22, 60, 64, 256, draw_boom_post)
    p["boom_arm"] = prop("boom_arm13.png", 190, 10, 512, 32, draw_boom_arm)
    p["barrier"] = prop("barrier13.png", 70, 44, 256, 128, draw_barrier)
    p["mast"] = prop("mast13.png", 60, 280, 256, 1024, draw_mast)
    p["sign"] = prop("sign13.png", 44, 90, 128, 256, draw_sign)
    p["wash"] = prop("washframe13.png", 330, 200, 1024, 512, draw_wash)
    p["wall"] = prop("wall13.png", 128, 300, 512, 1024, draw_wall)
    wa, fa = draw_building("a")
    wb, fb = draw_building("b")
    p["bld_a"] = prop("gatehouse13.png", wa, 160, 2048, 512, fa)
    p["bld_b"] = prop("office13.png", wb, 160, 2048, 512, fb)
    p["pipe"] = prop("pipe13.png", 220, 64, 1024, 256, draw_pipe)
    p["canopy"] = prop("canopy13.png", 190, 120, 512, 512, draw_canopy)
    p["drone"] = prop("drone13.png", DRONE_W, DRONE_H, 512, 256, draw_drone)
    p["blade"] = prop("drone13_blade.png", BLADE_W, BLADE_H, 256, 32, draw_blade)
    p["speaker"] = prop("speaker13.png", 32, 70, 128, 256, draw_speaker)
    p["swbox"] = prop("swbox13.png", 14, 60, 64, 256, draw_swbox)
    return p


# ---------------------------------------------------------------- level layout
PX = 2                      # preview pixels per world unit
TOP = 124                   # world y at the top of a phone screen
GROUND = 440
LEVEL_W = 7200
VIEW_H = (480 - TOP) * PX   # 712
DRONE_Y = 152               # top of the drone, world y (kept on screen: >= 150)

BEATS = [(0, "1  Road in"), (1100, "2  Gatehouse"), (2900, "3  Drone yard"),
         (4100, "4  Checkpoint office"), (5300, "5  Wash tunnel"), (6250, "6  Inner wall")]

# drones: patrol between x0 and x1 (world units, left edge of the drone)
DRONES = [(1250, 2350), (2950, 3600), (3450, 4100), (4150, 5000)]
# roofs that cut a drone's cone: (x0, x1, top y)
ROOFS = [(1480, 2040, 290), (2190, 2410, 376), (3050, 3240, 320), (3420, 3610, 320),
         (3800, 3990, 320), (4250, 4950, 290), (5420, 5750, 260), (5760, 6090, 260)]
# the way through: (x, y, text) - numbered in order
STEPS = [
    (500, 300, "Walk the copy up the road. Nothing watches here."),
    (1556, 330, "Leave him under the porch. The card door stops him and the roof hides him from the drone."),
    (1448, 350, "Wait for the drone to pass, then climb the crate and the roof."),
    (2110, 290, "Drop behind the crates."),
    (2300, 352, "Crawl through the pipe: hidden from the drone and from the guard."),
    (2452, 318, "Take the access card from behind the guard."),
    (2432, 356, "Switch on the loudspeaker. The guard walks onto the hoist to check it."),
    (2590, 384, "Raise the hoist. He is off the road."),
    (1640, 318, "Go back and open the card door from inside. The copy walks through the gatehouse."),
    (3136, 300, "Under the shelter, press interact beside him: he stops."),
    (3515, 300, "When the drone turns away, release him and walk to the next roof."),
    (3895, 300, "Two drones overlap here: wait for both."),
    (4300, 318, "Park him under the porch."),
    (4218, 350, "Climb the crate and cross the roof between drone passes."),
    (4940, 360, "Crawl under the jammed shutter."),
    (4776, 330, "Switch the rover off from behind."),
    (4470, 336, "Take the card from the guard asleep at the desk."),
    (4390, 318, "Open the card door, then raise the shutter and the boom from the wall switch."),
    (5600, 320, "Hold him before the tunnel, shut the valve, then release him."),
    (6500, 330, "Ride the hoist over the wall together."),
]


def res(name):
    return Image.open(os.path.join(RES, name)).convert("RGBA")


def make_play(p):
    play = Image.new("RGBA", (LEVEL_W * PX, VIEW_H), (0, 0, 0, 0))
    light = Image.new("RGBA", play.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(light)

    def put(im, x, w, h, bottom=GROUND, flip=False):
        im = im.resize((int(w * PX), int(h * PX)), Image.LANCZOS)
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        play.alpha_composite(im, (int(x * PX), int((bottom - h - TOP) * PX)))

    def newp(key, x, bottom=GROUND, flip=False):
        im, (w, h) = p[key]
        put(im, x, w, h, bottom, flip)

    def cone(x, y, half, col=(255, 222, 170, 46)):
        ld.polygon([((x - 14) * PX, (y - TOP) * PX), ((x + 14) * PX, (y - TOP) * PX),
                    ((x + half) * PX, (GROUND - TOP) * PX), ((x - half) * PX, (GROUND - TOP) * PX)], fill=col)

    fence, fence2 = res("fence.png"), res("fence2.png")
    truck, barrel, crate = res("truck.png"), res("barrel.png"), res("crate.png")
    lift, nozzle = res("elevator.png"), res("steam_nozzle_down.png")
    lever_b, lever_t = res("lever_bottom.png"), res("lever_top.png")
    robot_b, robot_w = res("robot_body.png"), res("robot_wheel.png")
    frames = os.path.join(ROOT, "art", "frames")
    hero = Image.open(os.path.join(frames, "player", "idle", "0001.png")).convert("RGBA")
    crouch = Image.open(os.path.join(frames, "player", "crouch", "0001.png")).convert("RGBA")
    guard = Image.open(os.path.join(frames, "guard", "idle", "0001.png")).convert("RGBA")
    copy = Image.new("RGBA", hero.size, (0, 0, 0, 255))
    copy.putalpha(hero.getchannel("A"))

    def lever(x):
        put(lever_t, x + 18, 5, 40, bottom=GROUND - 12)
        put(lever_b, x, 40, 20)

    def held_copy(x):
        put(copy, x, 52, 96)
        d = ImageDraw.Draw(play)
        for k in (0, 9):
            d.rectangle([(x + 19 + k) * PX, (GROUND - 118 - TOP) * PX, (x + 23 + k) * PX,
                         (GROUND - 104 - TOP) * PX], fill=(255, 214, 150, 255))

    # 1 road in
    newp("sign", 300)
    put(barrel, 560, 34, 56)
    newp("sign", 860)
    put(hero, 150, 52, 96)
    put(copy, 80, 52, 96)
    # 2 gatehouse: fence line, card door, pipe, the guard with the card, loudspeaker on the hoist
    put(truck, 1090, 290, 145)
    put(fence, 1200, 204, 194)
    newp("bld_a", 1480)
    put(crate, 1418, 60, 60)
    held_copy(1508)
    put(crate, 2060, 60, 60)
    put(crate, 2122, 60, 60)
    put(crate, 2090, 60, 60, bottom=GROUND - 60)
    newp("pipe", 2190)
    put(crouch, 2280, 52, 56)
    newp("swbox", 2425)
    put(guard, 2470, 58, 96)
    lever(2570)
    put(lift, 2620, 190, 48)
    newp("speaker", 2770, bottom=GROUND - 8)
    put(fence2, 2830, 204, 194)
    # 3 drone yard: shelters and the stop command
    for cx in (3050, 3420, 3800):
        newp("canopy", cx)
    held_copy(3110)
    put(hero, 3170, 52, 96)
    for bx in (3300, 3680):
        newp("barrier", bx)
    newp("mast", 4040)
    cone(4070, GROUND - 258, 120)
    # 4 checkpoint office: card door, rover inside, jammed shutter, boom
    put(crate, 4188, 60, 60)
    newp("bld_b", 4250)
    put(robot_b, 4700, 56, 56, bottom=GROUND - 10)
    put(robot_w, 4704, 20, 20)
    put(robot_w, 4732, 20, 20)
    newp("boom_post", 5010)
    newp("boom_arm", 5026, bottom=GROUND - 44)
    put(barrel, 5230, 34, 56)
    # 5 wash tunnel
    newp("sign", 5350)
    for wx in (5420, 5760):
        newp("wash", wx)
        for nx in (60, 150, 240):
            put(nozzle, wx + nx, 48, 12, bottom=GROUND - 148)
    # 6 inner wall
    put(crate, 6300, 60, 60)
    lever(6370)
    put(lift, 6420, 190, 48)
    for i in range(2):
        newp("wall", 6620 + i * 128)
    newp("mast", 6540)
    cone(6570, GROUND - 258, 130)

    road, (rw, rh) = p["road"]
    r = road.resize((rw * PX, rh * PX), Image.LANCZOS)
    for x in range(0, LEVEL_W * PX, rw * PX):
        play.alpha_composite(r, (x, (GROUND - 4 - TOP) * PX))

    light = light.filter(ImageFilter.GaussianBlur(10))
    out = Image.alpha_composite(light, play)
    out.save(os.path.join(OUT, "level13_play.png"), optimize=True)
    return out


def tile_to(img, width, height):
    s = height / img.height
    t = img.resize((int(img.width * s), height), Image.LANCZOS)
    out = Image.new("RGBA", (width, height))
    for x in range(0, width, t.width):
        out.paste(t, (x, 0))
    return out


def cone_bottom(cx):
    for x0, x1, top in ROOFS:
        if x0 <= cx <= x1:
            return top
    return GROUND


def make_preview(far, mid, play, p):
    w = LEVEL_W * PX
    out = tile_to(far.convert("RGBA"), w, VIEW_H)
    out.alpha_composite(tile_to(mid, w, VIEW_H))
    out.alpha_composite(play)
    ov = Image.new("RGBA", out.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    dimg, (dw, dh) = p["drone"]
    dimg = dimg.resize((dw * PX, dh * PX), Image.LANCZOS)
    bimg = p["blade"][0].resize((int(BLADE_W * PX), int(BLADE_H * PX)), Image.LANCZOS)
    for i, (x0, x1) in enumerate(DRONES):
        x = x0 + (x1 - x0) * (0.3 + 0.13 * i)
        cx = x + DRONE_EYE[0]
        yb = cone_bottom(cx)
        half = 14 + 66 * (yb - DRONE_Y - 24) / (GROUND - DRONE_Y - 24)
        od.polygon([((cx - 6) * PX, (DRONE_Y + 24 - TOP) * PX), ((cx + 6) * PX, (DRONE_Y + 24 - TOP) * PX),
                    ((cx + half) * PX, (yb - TOP) * PX), ((cx - half) * PX, (yb - TOP) * PX)],
                   fill=(255, 90, 70, 60))
        ov.alpha_composite(dimg, (int(x * PX), (DRONE_Y - TOP) * PX))
        for rx, ry in DRONE_ROTORS:
            ov.alpha_composite(bimg, (int((x + rx - BLADE_W / 2) * PX), int((DRONE_Y - TOP + ry - BLADE_H / 2) * PX)))
    out.alpha_composite(ov)
    d = ImageDraw.Draw(out)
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
    out.convert("RGB").save(os.path.join(OUT, "level13_preview.png"), optimize=True)
    return out


HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Level 13 art preview</title>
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
  .drone{position:absolute}
  .drone img{position:absolute;left:0;top:0;max-width:none}
  .blade{position:absolute;max-width:none;animation:spin .14s linear infinite}
  @keyframes spin{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.12)}}
  .cone{position:absolute;background:rgba(255,90,70,.26)}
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
<div id="bar"><b>Level 13 - The Quarantine Line</b>
  <span id="beats"></span>
  <label><input type="checkbox" id="cfar" checked>Background</label>
  <label><input type="checkbox" id="cmid" checked>Midground</label>
  <label><input type="checkbox" id="cplay" checked>Foreground</label>
  <label><input type="checkbox" id="cdr" checked>Drones</label>
  <label><input type="checkbox" id="cst" checked>Solution</label>
</div>
<div id="view">
  <div class="l" id="far" style="background-image:url(bg13_far.png)"></div>
  <div class="l" id="mid" style="background-image:url(bg13_mid.png)"></div>
  <div id="world"><img class="play" id="play" src="level13_play.png" alt="" draggable="false"></div>
  <div id="beat"></div>
</div>
<input id="scrub" type="range" min="0" max="1000" value="0" aria-label="Scroll the level">
<ol id="steps"></ol>
<p>Drag the picture, use the slider or the arrow keys. Background moves at 0.2x, midground at 0.5x,
foreground at 1x. The frame is what a phone shows: world y 124 to 480. Drones fly at 60 units a
second and a roof cuts their cone. The two amber bars over the copy mean he has been told to stop.</p>
<script>
const LEVEL=__LEVEL__, VH=__VH__, PX=__PX__, TOP=__TOP__, GROUND=__GROUND__, DY=__DY__;
const BEATS=__BEATS__, DRONES=__DRONES__, ROOFS=__ROOFS__, STEPS=__STEPS__;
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
const DW=72, DH=32, EX=36, EY=24, ROT=__ROT__, BW=24, BH=2.4;
const drones=DRONES.map(r=>{const e=document.createElement('div');e.className='drone';
  const c=document.createElement('div');c.className='cone';e.appendChild(c);
  const i=document.createElement('img');i.src='drone13.png';i.width=DW*PX;i.height=DH*PX;i.alt='';e.appendChild(i);
  ROT.forEach((r,n)=>{const b=document.createElement('img');b.className='blade';b.src='drone13_blade.png';b.alt='';
    b.style.width=(BW*PX)+'px';b.style.height=(BH*PX)+'px';b.style.left=((r[0]-BW/2)*PX)+'px';b.style.top=((r[1]-BH/2)*PX)+'px';
    b.style.animationDelay=(-0.05*n)+'s';e.appendChild(b);});
  e.style.top=((DY-TOP)*PX)+'px';world.appendChild(e);return {e,c,r};});
function tick(t){
  for(const d of drones){
    const span=d.r[1]-d.r[0], period=2*span/60, ph=(t/1000%period)/period;
    const x=d.r[0]+span*(ph<0.5?ph*2:2-ph*2), cx=x+EX;
    let yb=GROUND; for(const r of ROOFS){ if(cx>=r[0]&&cx<=r[1]) yb=r[2]; }
    const h=yb-DY-EY, half=14+66*h/(GROUND-DY-EY);
    d.e.style.left=(x*PX)+'px';
    d.c.style.left=((EX-half)*PX)+'px'; d.c.style.top=(EY*PX)+'px';
    d.c.style.width=(2*half*PX)+'px'; d.c.style.height=(h*PX)+'px';
    const a=100*(half-6)/(2*half), b=100*(half+6)/(2*half);
    d.c.style.clipPath='polygon('+a+'% 0,'+b+'% 0,100% 100%,0 100%)';
  }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
for(const [c,l] of [['cfar',[far]],['cmid',[mid]],['cplay',[document.getElementById('play')]],
                    ['cdr',drones.map(d=>d.e)],['cst',stepEls.concat([stepsEl])]])
  document.getElementById(c).onchange=e=>l.forEach(n=>n.style.display=e.target.checked?'':'none');
document.getElementById('play').addEventListener('load',draw);
draw();
</script></body></html>
"""


def main():
    far = make_far()
    mid = make_mid()
    props = make_props()
    play = make_play(props)
    make_preview(far, mid, play, props)
    html = HTML
    for k, v in (("__LEVEL__", LEVEL_W), ("__VH__", VIEW_H), ("__PX__", PX), ("__TOP__", TOP),
                 ("__GROUND__", GROUND), ("__DY__", DRONE_Y), ("__BEATS__", BEATS), ("__DRONES__", DRONES),
                 ("__ROOFS__", ROOFS), ("__ROT__", DRONE_ROTORS), ("__STEPS__", STEPS)):
        html = html.replace(k, json.dumps(v))
    with open(os.path.join(OUT, "level13_preview.html"), "w", encoding="utf-8") as f:
        f.write(html)
    k = 16
    big = Image.new("RGBA", (DRONE_W * k, DRONE_H * k), (0, 0, 0, 0))
    draw_drone(ImageDraw.Draw(big), k, big)
    blade = Image.new("RGBA", (BLADE_W * k, int(BLADE_H * k)), (0, 0, 0, 0))
    draw_blade(ImageDraw.Draw(blade), k, blade)
    frames = []
    for f in range(8):                               # edge-on spin: the span follows |cos|
        fr = Image.new("RGBA", big.size, (118, 148, 178, 255))
        fr.alpha_composite(big)
        for n, (rx, ry) in enumerate(DRONE_ROTORS):
            w = max(0.12, abs(math.cos(math.pi * (f + 3 * n) / 8)))
            b2 = blade.resize((max(2, int(blade.width * w)), blade.height), Image.LANCZOS)
            fr.alpha_composite(b2, (int(rx * k - b2.width / 2), int(ry * k - blade.height / 2)))
        frames.append(fr.convert("P", palette=Image.ADAPTIVE, colors=16))
    frames[0].save(os.path.join(OUT, "drone13_anim.gif"), save_all=True, append_images=frames[1:],
                   duration=30, loop=0)
    still = Image.new("RGBA", big.size, (0, 0, 0, 0))
    still.alpha_composite(big)
    for rx, ry in DRONE_ROTORS:
        still.alpha_composite(blade, (int(rx * k - blade.width / 2), int(ry * k - blade.height / 2)))
    still.save(os.path.join(OUT, "drone13_source.png"), optimize=True)
    for n in sorted(os.listdir(OUT)):
        print(n, os.path.getsize(os.path.join(OUT, n)) // 1024, "KB")


if __name__ == "__main__":
    main()
