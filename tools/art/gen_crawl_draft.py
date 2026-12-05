"""Draft crawl loop for the player (chapter 2 portholes).

  python tools/art/gen_crawl_draft.py

A cut-out puppet made from the player's own frames, so every outline is his: head, jacket and
thigh come from idle/0001, the arm and the shin with its boot from push/0001. Each piece is cut
round a joint-to-joint line, then turned about its joint into a hands-and-knees gait (diagonal
pairs; a planted hand or knee stays where it is on the ground while the body passes over it).
Only the flat hand is drawn, because no frame of his shows one.

Writes into art/chapter2/crawl_draft/:
  0001.png .. 0036.png   256x160 frames, 30 fps, loops (1.2 s per cycle)
  crawl_preview.gif      the loop at 2x on a plain background, travelling at its real speed
  crawl_sheet.png        every 4th frame beside the idle and crouch frames, same scale
Nothing here is loaded by the game.
"""
import glob
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRAMES = os.path.join(ROOT, "art", "frames", "player")
OUT = os.path.join(ROOT, "art", "chapter2", "crawl_draft")
os.makedirs(OUT, exist_ok=True)

FW, FH = 256, 160
GROUND = 155.0
N = 36                      # frames per cycle at 30 fps
K = 2                       # frames are assembled at 2x and reduced
DUTY = 0.62                 # share of the cycle a hand or knee is planted
SPEED = 60.0                # px per second
STRIDE = SPEED * (N / 30) * DUTY
HALF = STRIDE / 2
HIP_X = 104.0
PAD = 11.5                  # knee centre above the ground
WRIST = 6.5                 # wrist centre above the ground
ARM_STRETCH = 1.15          # the push frame shows the arm a little foreshortened


def frame(clip, i=0):
    return Image.open(sorted(glob.glob(os.path.join(FRAMES, clip, "*.png")))[i]).convert("RGBA")


IDLE, PUSH = frame("idle"), frame("push")
_a = np.asarray(IDLE)
FILL = tuple(int(v) for v in np.median(_a[:, :, :3][_a[:, :, 3] > 200], axis=0))
FILLA = FILL + (255,)

# joints, in the source frames' own pixels
I_HIP, I_SHOULDER, I_NECK, I_KNEE = (69, 130), (68, 62), (70, 46), (68, 192)
I_NECK_ROOT = (70, 57)
P_SHOULDER, P_ELBOW, P_WRIST = (106, 119), (136, 134), (162, 146)
P_KNEE, P_ANKLE = (106, 196), (104, 240)

THIGH = math.dist(I_HIP, I_KNEE)
TORSO = math.dist(I_HIP, I_SHOULDER)
UPPER = math.dist(P_SHOULDER, P_ELBOW) * ARM_STRETCH
FORE = math.dist(P_ELBOW, P_WRIST) * ARM_STRETCH
REACH = (UPPER + FORE) * 0.988              # planted arm: almost straight


def cut(src, shapes, solid=None):
    """src with its alpha kept only inside the union of shapes (capsules or polygons);
    `also` is intersected. Transparent pixels get the body colour so resampling has no halo."""
    s = 4
    m = Image.new("L", (src.width * s, src.height * s), 0)
    d = ImageDraw.Draw(m)
    for sh in shapes:
        if sh[0] == "cap":
            _, a, b, ra, rb = sh
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            nx, ny = -math.sin(ang), math.cos(ang)
            d.polygon([((a[0] + nx * ra) * s, (a[1] + ny * ra) * s), ((b[0] + nx * rb) * s, (b[1] + ny * rb) * s),
                       ((b[0] - nx * rb) * s, (b[1] - ny * rb) * s), ((a[0] - nx * ra) * s, (a[1] - ny * ra) * s)], fill=255)
            for (x, y), r in ((a, ra), (b, rb)):
                d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)
        else:
            d.polygon([(x * s, y * s) for x, y in sh[1]], fill=255)
    m = m.resize(src.size, Image.LANCZOS)
    arr = np.asarray(src).copy()
    alpha = (arr[:, :, 3].astype(np.float32) * np.asarray(m) / 255.0)
    arr[:, :, 3] = alpha.astype(np.uint8)
    arr[alpha < 128, :3] = FILL
    if solid:                                   # close the sliver of daylight between arm and jacket
        x0, y0, x1, y1 = solid
        arr[y0:y1, x0:x1, 3] = np.maximum(arr[y0:y1, x0:x1, 3], np.asarray(m)[y0:y1, x0:x1])
    return Image.fromarray(arr)


# head and neck only: the jacket collar stays behind, or it juts out under the chin like a muzzle
HEAD = cut(IDLE, [("poly", [(40, 0), (110, 0), (110, 44.6), (79.5, 44.6), (77.5, 48.5), (66, 48.5), (62.5, 44), (59, 38), (40, 38)])])
# the jacket without the hanging arm's bulge behind it, or the back turns into a hump
TORSO_P = cut(IDLE, [("poly", [(49, 66), (52, 56), (60, 50.5), (77, 50.5), (82, 57), (85.5, 66), (86, 80),
                               (85, 95), (83, 110), (81, 124), (81, 131), (51.5, 131), (52.5, 115),
                               (51, 98), (49, 80)]),
                     ("cap", I_HIP, I_HIP, 16.5, 16.5)], solid=(50, 70, 84, 128))
THIGH_P = cut(IDLE, [("cap", I_HIP, I_KNEE, 15.5, 12.5)])
SHIN_P = cut(PUSH, [("cap", P_KNEE, (105, 226), 13, 15), ("poly", [(84, 222), (128, 222), (128, 256), (84, 256)])])
UPPER_P = cut(PUSH, [("cap", P_SHOULDER, P_ELBOW, 10.5, 10.2)])
FORE_P = cut(PUSH, [("cap", P_ELBOW, P_WRIST, 10.5, 7.5)])


def matrix(theta, stretch=1.0, axis=None):
    c, s = math.cos(theta), math.sin(theta)
    m = np.array([[c, -s], [s, c]])
    if stretch != 1.0:
        u = np.array(axis, dtype=float)
        u /= np.linalg.norm(u)
        m = m @ (np.eye(2) + (stretch - 1.0) * np.outer(u, u))
    return m


def place(canvas, piece, anchor, target, m):
    """Draw piece so that its source point `anchor` lands on `target` (frame px), turned by m."""
    inv = np.linalg.inv(m * K)
    off = np.array(anchor, dtype=float) - inv @ (np.array(target, dtype=float) * K)
    layer = piece.transform(canvas.size, Image.AFFINE,
                            (inv[0, 0], inv[0, 1], off[0], inv[1, 0], inv[1, 1], off[1]), resample=Image.BICUBIC)
    canvas.alpha_composite(layer)


def aim(src_a, src_b, dst_a, dst_b):
    """Angle that turns the source direction a->b onto the frame direction a->b."""
    return (math.atan2(dst_b[1] - dst_a[1], dst_b[0] - dst_a[0])
            - math.atan2(src_b[1] - src_a[1], src_b[0] - src_a[0]))


def shin_rest_angle():
    """Turn of the shin piece that puts the boot's toe on the ground when the knee is planted."""
    a = np.asarray(SHIN_P)[:, :, 3]
    ys, xs = np.nonzero(a > 128)
    keep = ys > 236
    pts = np.stack([xs[keep] - P_KNEE[0], ys[keep] - P_KNEE[1]]).astype(float)
    best = None
    for deg in np.arange(80, 112, 0.25):
        low = (matrix(math.radians(deg)) @ pts)[1].max()
        if best is None or abs(low - PAD) < abs(best[1] - PAD):
            best = (deg, low)
    return math.radians(best[0])


SHIN_REST = shin_rest_angle()


def smooth(t):
    return t * t * (3 - 2 * t)


def limb_phase(phi, offset):
    """-> (x offset from its mid position, lift 0..1). Planted: slides back at body speed."""
    u = (phi - offset) % 1.0
    if u < DUTY:
        return HALF - STRIDE * (u / DUTY), 0.0
    s = (u - DUTY) / (1 - DUTY)
    return -HALF + STRIDE * smooth(s), math.sin(math.pi * s)


def two_bone(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]
    dist = math.hypot(dx, dy)
    d = max(1e-3, min(dist, l1 + l2 - 0.01))
    along = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - along * along))
    ux, uy = dx / dist, dy / dist
    return (a[0] + ux * along - uy * h * bend, a[1] + uy * along + ux * h * bend)


def hand(d, wrist, droop):
    """Flat hand, heel under the wrist, fingers forward; droop turns it down as it lifts."""
    ca, sa = math.cos(droop), math.sin(droop)
    loc = [(-5.5, 6.5), (-6, 0.5), (-3, -4.5), (3, -3.5), (8, 1.2), (15, 3.0), (22, 4.0), (23.6, 5.4), (22.6, 6.5)]
    pts = [(wrist[0] + x * ca - y * sa, wrist[1] + x * sa + y * ca) for x, y in loc]
    d.polygon([(x * K, y * K) for x, y in pts], fill=FILLA)


OFFSETS = (("near_arm", 0.0), ("far_leg", 0.08), ("far_arm", 0.5), ("near_leg", 0.58))


def draw_frame(phi):
    im = Image.new("RGBA", (FW * K, FH * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ph = {name: limb_phase(phi, off) for name, off in OFFSETS}

    # legs first: each hip sits where its own thigh puts it, the pelvis is their mean
    legs = {}
    for side in ("near", "far"):
        dx, lift = ph[side + "_leg"]
        knee = (HIP_X + 3 + dx, GROUND - PAD - 3.5 * lift)
        hip = (HIP_X, knee[1] - math.sqrt(THIGH ** 2 - (knee[0] - HIP_X) ** 2))
        legs[side] = (hip, knee, lift)
    hip_c = (HIP_X, (legs["near"][0][1] + legs["far"][0][1]) / 2)

    sh_x = HIP_X + TORSO * math.cos(math.radians(8))
    arms = {}
    for side in ("near", "far"):
        dx, lift = ph[side + "_arm"]
        wrist = (sh_x + 1 + dx, GROUND - WRIST - 4.5 * lift)
        sh = (sh_x, GROUND - WRIST - math.sqrt(REACH ** 2 - (1 + dx) ** 2))
        arms[side] = (sh, two_bone(sh, wrist, UPPER, FORE, 1), wrist, lift)
    sh_y = (arms["near"][0][1] + arms["far"][0][1]) / 2
    sh_c = (HIP_X + math.sqrt(TORSO ** 2 - (hip_c[1] - sh_y) ** 2), sh_y)

    def arm(side, shift):
        sh, elbow, wrist, lift = arms[side]
        sh, elbow, wrist = [(p[0] + shift, p[1]) for p in (sh, elbow, wrist)]
        ax = (P_ELBOW[0] - P_SHOULDER[0], P_ELBOW[1] - P_SHOULDER[1])
        place(im, UPPER_P, P_SHOULDER, sh, matrix(aim(P_SHOULDER, P_ELBOW, sh, elbow), ARM_STRETCH, ax))
        ax = (P_WRIST[0] - P_ELBOW[0], P_WRIST[1] - P_ELBOW[1])
        place(im, FORE_P, P_ELBOW, elbow, matrix(aim(P_ELBOW, P_WRIST, elbow, wrist), ARM_STRETCH, ax))
        hand(d, wrist, math.radians(28) * lift)

    def leg(side, shift):
        hip, knee, lift = legs[side]
        hip, knee = (hip[0] + shift, hip[1]), (knee[0] + shift, knee[1])
        place(im, THIGH_P, I_HIP, hip, matrix(aim(I_HIP, I_KNEE, hip, knee)))
        place(im, SHIN_P, P_KNEE, knee, matrix(SHIN_REST - math.radians(7) * lift))

    arm("far", 2.0)
    leg("far", 2.0)
    t = aim(I_HIP, I_SHOULDER, hip_c, sh_c)
    tm = matrix(t)
    place(im, TORSO_P, I_HIP, hip_c, tm)
    # the neck leaves the shoulders forward and up, and the head is held up so he looks ahead
    def carried(pt):
        return np.array(hip_c) + tm @ (np.array(pt, dtype=float) - np.array(I_HIP, dtype=float))
    root = carried(I_NECK_ROOT)
    nod = math.radians(1.5) * math.sin(4 * math.pi * phi + 1.0)
    hm = matrix(math.radians(26) + nod)
    pivot = carried((70, 50)) + np.array([6.5, -6.5])
    inside = pivot + hm @ np.array([1.0, -6.0])
    d.line([(root[0] * K, root[1] * K), (pivot[0] * K, pivot[1] * K), (inside[0] * K, inside[1] * K)],
           fill=FILLA, width=int(16 * K), joint="curve")
    d.ellipse([(root[0] - 8) * K, (root[1] - 8) * K, (root[0] + 8) * K, (root[1] + 8) * K], fill=FILLA)
    place(im, HEAD, I_NECK, pivot, hm)
    leg("near", 0.0)
    arm("near", 0.0)

    small = im.resize((FW, FH), Image.LANCZOS)
    arr = np.asarray(small).copy()
    arr[int(GROUND):, :, 3] = 0                 # hands, knees and toes press flat on the ground
    return Image.fromarray(arr)


def main():
    frames = [draw_frame(i / N) for i in range(N)]
    for i, f in enumerate(frames, 1):
        f.save(os.path.join(OUT, "%04d.png" % i), optimize=True)

    # preview: he travels at the speed the planted hands imply, so sliding would show
    speed = SPEED / 30
    cw, chh = 520, 182
    gif = []
    for i in range(N * 4):
        bg = Image.new("RGBA", (cw, chh), (118, 148, 178, 255))
        ImageDraw.Draw(bg).rectangle([0, GROUND + 13, cw, chh], fill=(6, 9, 13, 255))
        for x in range(0, cw, 40):
            ImageDraw.Draw(bg).line([(x, GROUND + 13), (x, GROUND + 18)], fill=(40, 54, 70, 255))
        bg.alpha_composite(frames[i % N], (int(round(-40 + speed * i)), 13))
        gif.append(bg.resize((cw * 2, chh * 2), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=48))
    gif[0].save(os.path.join(OUT, "crawl_preview.gif"), save_all=True, append_images=gif[1:], duration=33, loop=0)

    crouch = frame("crouch", -1)
    picks = frames[::4]
    sheet = Image.new("RGBA", (IDLE.width + crouch.width + 3 * FW + 40, 3 * 170 + 30), (118, 148, 178, 255))
    sheet.alpha_composite(IDLE, (10, sheet.height - 256 - 6))
    sheet.alpha_composite(crouch, (20 + IDLE.width, sheet.height - 256 - 6))
    for i, f in enumerate(picks):
        sheet.alpha_composite(f, (30 + IDLE.width + crouch.width + (i % 3) * FW, 10 + (i // 3) * 170))
    sheet.save(os.path.join(OUT, "crawl_sheet.png"))
    xs = [np.nonzero(np.asarray(f)[:, :, 3] > 40) for f in frames]
    print("x", min(x[1].min() for x in xs), max(x[1].max() for x in xs), "top", min(x[0].min() for x in xs),
          "stride", round(STRIDE, 1), "shin", round(math.degrees(SHIN_REST), 1),
          "thigh", round(THIGH), "torso", round(TORSO), "arm", round(UPPER + FORE))


if __name__ == "__main__":
    main()
