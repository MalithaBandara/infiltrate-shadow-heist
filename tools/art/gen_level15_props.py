"""Level 15 props, each drawn from a real object at 50 units to the metre, in the chapter 1
silhouette style (pure black; detail in the outline and in real see-through gaps, like truck.png).

Imported by gen_level15_rooftops.py. Sizes are world units; (0, 0) is the top-left of each box.
"""
import math

from realdraw import (CUT, K, arc, disc, ladder, line, mast, oval, poly, railing, rect, ring, rot, rrect,  # noqa: F401
                      smooth, truss)

DOOR = (15, 23, 33, 255)        # the one non-black tone: door leaves and sign faces, so they read
RED = (150, 46, 42, 255)


# ---- packaged rooftop air conditioner (a 10-ton rooftop unit on timber sleepers) ----------
AC_W, AC_H, AC_TOP = 116, 56, 48          # the flat top is 48 above the roof: one jump


def draw_ac(d, s, im):
    rect(d, s, 10, 8, 108, 50)                                  # cabinet
    rect(d, s, 8, 6.4, 110, 9)                                  # roof cap, slight overhang
    poly(d, s, [(10, 12), (1.5, 22), (1.5, 37), (10, 37)])      # outdoor-air rain hood
    rect(d, s, 4, 49, 112, 52)                                  # base rail
    for x in (12, 52, 92):                                      # sleepers: daylight between them
        rect(d, s, x, 52, x + 12, 56)
    poly(d, s, smooth([(70, 6.6), (72.5, 2.6), (82, 1.0), (91.5, 2.6), (94, 6.6)], 6))   # condenser fan guard
    rect(d, s, 80.6, 0, 83.4, 2)
    rect(d, s, 108, 18, 113, 30)                                # flue hood
    poly(d, s, [(108, 16), (115, 18.5), (108, 19.5)])
    rect(d, s, 108, 35, 112.5, 45)                              # disconnect switch
    line(d, s, [(110.3, 45), (110.3, 56)], 1.0)                 # conduit down to the roof
    line(d, s, [(10, 45), (5, 45), (5, 56)], 1.1)               # condensate drain
    for y in range(15, 45, 3):                                  # condenser coil louvres
        line(d, s, [(64, y), (103, y)], 0.22, CUT)
    line(d, s, [(58, 11), (58, 48)], 0.22, CUT)                 # access panel seam
    line(d, s, [(30, 11), (30, 48)], 0.22, CUT)
    rrect(d, s, 42, 28, 48, 29.4, 0.5, CUT)                     # panel handle
    for x in (14, 104):                                         # lifting lugs
        rect(d, s, x, 4.4, x + 3, 6.6)


# ---- wooden rooftop water tank (the New York kind: cedar staves, steel hoops) -------------
TANK_W, TANK_H = 164, 232


def draw_tank(d, s, im):
    poly(d, s, [(6, 38), (75, 8), (144, 38), (144, 40.5), (6, 40.5)])        # conical roof, eave
    rect(d, s, 72.5, 1, 77.5, 10)                                            # vent finial
    poly(d, s, [(69, 3), (75, 0), (81, 3)])
    poly(d, s, [(96, 21), (96, 15), (106, 15), (108, 26)])                   # roof hatch
    poly(d, s, [(13, 40), (137, 40), (139, 128), (11, 128)])                 # staves: wider at the base
    for y in (46, 57, 68, 78, 88, 97, 105, 112, 118, 123):                   # hoop lugs, closer low down
        rect(d, s, 9.2, y, 140.8, y + 1.5)
    rect(d, s, 2, 128, 148, 133.5)                                           # grillage beams
    for x in (10, 42, 75, 108, 140):
        rect(d, s, x - 3.5, 133.5, x + 3.5, 139)
    for xa, xb in ((22, 13), (128, 137)):                                    # dunnage legs
        line(d, s, [(xa, 139), (xb, 229)], 3.4)
        rect(d, s, xb - 7, 229, xb + 7, 232)
    for y, xl, xr in ((170, 19, 131), (200, 16, 134)):                       # girts
        line(d, s, [(xl, y), (xr, y)], 1.6)
    for (xa, ya, xb, yb) in ((21, 141, 131, 170), (129, 141, 19, 170), (19, 171, 134, 200),
                             (131, 171, 16, 200), (16, 201, 137, 229), (134, 201, 13, 229)):
        line(d, s, [(xa, ya), (xb, yb)], 0.9)                                # tie rods
    rect(d, s, 70.5, 133, 79.5, 232)                                         # riser pipe, lagged
    rect(d, s, 68, 196, 82, 203)
    line(d, s, [(82, 199.5), (88, 199.5)], 1.4)                              # valve wheel stem
    ring(d, s, 90, 199.5, 3.4, 1.0)
    ladder(d, s, 148, 30, 232, 8, 6.2, 1.0)                                  # access ladder
    for y in (44, 62, 80, 98, 116):                                          # safety cage hoops
        arc(d, s, 156, y, 7.4, 270, 90, 0.9)
        line(d, s, [(148, y - 7.4), (156, y - 7.4)], 0.9)
    line(d, s, [(163.2, 44), (163.2, 116)], 0.8)
    line(d, s, [(11, 50), (7, 54), (7, 128)], 1.3)                           # overflow pipe


# ---- rooftop cell site: lattice mast, panel antennas, microwave drums ---------------------
ANT_W, ANT_H = 84, 240


def draw_antenna(d, s, im):
    mast(d, s, 37, 47, 44, 232, 13, 1.7, 0.8, 30, 54)
    line(d, s, [(42, 46), (42, 8)], 2.2)                                     # top pole
    line(d, s, [(42, 8), (42, 0)], 0.6)                                      # lightning rod
    disc(d, s, 45.6, 9.5, 1.5)                                               # obstruction light
    for x0, tilt in ((27, -3), (51, 3)):                                     # two of the three sectors
        poly(d, s, rot([(x0, 12), (x0 + 6, 12), (x0 + 6, 52), (x0, 52)], x0 + 3, 32, tilt))
        for y in (18, 46):
            line(d, s, [(x0 + 3, y), (42, y)], 1.1)
        rect(d, s, x0 - 1, 57, x0 + 7, 68)                                   # remote radio unit
        line(d, s, smooth([(x0 + 3, 52), (x0 + 1, 55), (x0 + 3, 57)], 4), 0.6)
    rect(d, s, 39, 10, 45, 50)                                               # third sector, end-on
    # microwave drums: one aimed left, a smaller one aimed right
    rrect(d, s, 6, 82, 19, 110, 3)
    poly(d, s, [(19, 86), (26, 92), (26, 100), (19, 106)])
    rect(d, s, 26, 94, 38, 98)
    rrect(d, s, 62, 126, 71, 146, 2.4)
    poly(d, s, [(62, 129), (57, 133), (57, 139), (62, 143)])
    rect(d, s, 48, 134, 57, 137.6)
    line(d, s, [(44, 60), (44.5, 228)], 1.5)                                 # feeder cable run
    rect(d, s, 58, 198, 80, 236)                                             # equipment cabinet
    rect(d, s, 56, 196, 82, 199)
    line(d, s, [(62, 204), (76, 204)], 0.22, CUT)
    line(d, s, [(62, 207), (76, 207)], 0.22, CUT)
    rect(d, s, 20, 232, 82, 236)                                             # ballast frame
    rect(d, s, 14, 224, 30, 236)                                             # concrete ballast
    rect(d, s, 0, 236, 84, 240)


# ---- roof ventilators -----------------------------------------------------------------------
def draw_turbine(d, s, im):
    """Wind turbine ventilator, 28x46."""
    poly(d, s, [(5, 46), (9.5, 36), (18.5, 36), (23, 46)])                   # flashing
    rect(d, s, 10, 25, 18, 37)
    rect(d, s, 6.5, 23.5, 21.5, 26)
    oval(d, s, 14, 13, 13.4, 12)
    for k in range(-4, 5):                                                   # curved vanes
        x = 14 + k * 2.9
        pts = [(x + 2.2 * math.sin((y - 13) / 12 * 1.4), y) for y in range(3, 24, 2)]
        line(d, s, pts, 0.24, CUT)
    disc(d, s, 14, 1.6, 1.6)


def draw_mushroom(d, s, im):
    """Roof exhaust fan with its spun-aluminium hood, 54x38."""
    rect(d, s, 12, 27, 42, 38)                                               # curb
    rect(d, s, 8, 24, 46, 27.4)
    for x in (12, 20, 27, 34, 41):                                           # bird screen posts
        rect(d, s, x - 0.5, 20, x + 0.5, 24.4)
    poly(d, s, smooth([(2, 21), (4, 12), (14, 4.6), (27, 2), (40, 4.6), (50, 12), (52, 21)], 6))
    rect(d, s, 25.6, 0, 28.4, 2.6)
    line(d, s, [(46, 31), (54, 31), (54, 38)], 1.0)                          # conduit


def draw_gooseneck(d, s, im):
    """Plumbing vent with a return bend, 20x34."""
    line(d, s, smooth([(6, 34), (6, 10), (7.6, 5.4), (11, 3.6), (14.4, 5.4), (15.4, 10), (15.4, 13)], 6), 4.4)
    poly(d, s, [(1, 34), (3.4, 27), (8.6, 27), (11, 34)])


# ---- scaffold bridge: lattice beams, boards, guard rail ------------------------------------
BR_W, BR_H, BR_DECK = 260, 96, 54         # the boards' top is 54 below the box top


def draw_bridge(d, s, im):
    for x in (3, 54, 105, 155, 206, 257):                                    # standards
        line(d, s, [(x, 3), (x, BR_DECK + 4)], 1.5)
    for y in (5, 29):                                                        # guard rails
        line(d, s, [(0, y), (260, y)], 1.3)
    for x in (3, 54, 105, 155, 206, 257):                                    # couplers
        for y in (5, 29):
            rect(d, s, x - 1.5, y - 1.5, x + 1.5, y + 1.5)
    rect(d, s, 0, BR_DECK, 260, BR_DECK + 3.4)                               # boards
    for x in (86, 174):                                                      # lapped board ends
        rect(d, s, x, BR_DECK - 1.2, x + 12, BR_DECK)
    truss(d, s, 2, 258, BR_DECK + 5, BR_DECK + 40, 10, 2.2, 1.2, posts=True)  # 750 mm lattice beam
    for x in (0, 258):
        rect(d, s, x, BR_DECK + 3, x + 2, BR_H)


# ---- windsock ---------------------------------------------------------------------------------
WS_W, WS_H = 84, 130


def draw_windsock(d, s, im):
    poly(d, s, [(69.4, 18), (71.6, 18), (72.6, 128), (68.4, 128)])           # tapered mast
    rect(d, s, 62, 127, 79, 130)
    poly(d, s, [(64, 127), (68.4, 114), (72.6, 114), (77, 127)])             # hinged base
    line(d, s, [(70.5, 18), (70.5, 6)], 1.0)
    disc(d, s, 70.5, 5, 1.6)                                                 # obstruction light
    line(d, s, [(66, 8), (66, 32)], 1.4)                                     # mouth hoop, edge-on
    line(d, s, [(66, 20), (70.5, 20)], 1.2)
    top = smooth([(66, 8.4), (48, 9.6), (28, 12.4), (8, 17)], 6)
    bot = smooth([(7, 27), (28, 27.6), (48, 29.6), (66, 31.6)], 6)
    poly(d, s, top + [(5, 19), (8.4, 21.4), (4.6, 23.6), (8.2, 25)] + bot)   # sock, frayed tail
    for x in (54.4, 42.8, 31.2, 19.6):                                       # the five bands
        line(d, s, [(x, 8), (x - 1.2, 32)], 0.24, CUT)


# ---- tower crane (hammerhead with the cab in the tower head, as on older Potain cranes) ----
CR_W, CR_H, CR_DECK = 740, 316, 220       # the jib's top chord, 220 below the box top, is the walkway
CR_CAB = (92, 180, 116)                   # x0, x1 and underside of the cab, box coordinates


def draw_crane(d, s, im):
    by = CR_DECK
    # counter-jib: plate girder, guard rail on the far side, ballast slabs hung from its end
    rect(d, s, 0, by, 104, by + 7)
    railing(d, s, 2, 96, by, 52, 31, 1.0)
    for i in range(4):
        x = 5 + i * 15
        rect(d, s, x, by + 9, x + 12, by + 64)
        rect(d, s, x + 4.5, by + 6, x + 7.5, by + 10)
    rect(d, s, 66, by + 7, 96, by + 30)                                      # switchgear cabinet
    line(d, s, [(70, by + 12), (92, by + 12)], 0.22, CUT)
    line(d, s, [(70, by + 15), (92, by + 15)], 0.22, CUT)
    # slewing platform and ring, then the mast down to its cross base on the roof
    rect(d, s, 94, by, 170, by + 12)
    rect(d, s, 102, by + 12, 158, by + 19)
    for x in (106, 116, 126, 136, 146, 154):                                 # ring bolts
        rect(d, s, x - 0.8, by + 19, x + 0.8, by + 21)
    mast(d, s, 106, 154, by + 19, CR_H - 6, 3, 3.6, 1.4)
    ladder(d, s, 133, by + 22, CR_H - 6, 7, 5.5, 0.7)
    rect(d, s, 84, CR_H - 6, 176, CR_H)
    for xa, xb in ((108, 84), (152, 176)):
        line(d, s, [(xa, CR_H - 44), (xb, CR_H - 4)], 2.2)
    # jib: lattice girder that gets shallower to the tip; trolley, ropes and hook block below
    truss(d, s, 168, 640, by, by + 46, 20, 3.0, 1.3, bot1=by + 30)
    rect(d, s, 636, by - 9, 640, by + 30)                                    # end frame, buffer
    disc(d, s, 638, by - 11, 1.8)
    tx = 430
    tb = by + 46 - (46 - 30) * (tx - 168) / (640 - 168)
    rect(d, s, tx - 13, tb, tx + 13, tb + 6)
    for x in (tx - 9, tx + 9):
        disc(d, s, x, tb + 1, 2.6)
    for x in (tx - 4, tx + 4):
        line(d, s, [(x, tb + 6), (x * 0.4 + tx * 0.6, CR_H - 30)], 0.5)
    poly(d, s, [(tx - 5, CR_H - 30), (tx + 5, CR_H - 30), (tx + 3.4, CR_H - 18), (tx - 3.4, CR_H - 18)])
    disc(d, s, tx, CR_H - 25, 3.6)
    arc(d, s, tx, CR_H - 11, 5.4, 300, 200, 2.0)                             # hook
    line(d, s, [(tx, CR_H - 18), (tx, CR_H - 15.5)], 1.6)
    # tower head: an A-frame that the walkway passes through, open below the cab
    apex = (130, -44)
    for x in (106, 154):
        line(d, s, [(x, by), (x + (130 - x) * 0.9, -30)], 3.2)
    for ya, yb in ((60, 34), (34, 8), (8, -18)):
        fa, fb = (by - ya) / (by + 30), (by - yb) / (by + 30)
        la, ra = 106 + 21.6 * fa, 154 - 21.6 * fa
        lb, rb = 106 + 21.6 * fb, 154 - 21.6 * fb
        line(d, s, [(la, ya), (ra, ya)], 1.2)
        line(d, s, [(la, ya), (rb, yb)], 1.0)
        line(d, s, [(ra, ya), (lb, yb)], 1.0)
    for tx2 in (336, 560):                                                   # jib ties
        line(d, s, [apex, (tx2, by + 1)], 1.3)
        rect(d, s, tx2 - 3, by - 3, tx2 + 3, by + 1)
    line(d, s, [apex, (10, by + 1)], 1.3)                                    # counter-jib tie
    # operator cab, cantilevered ahead of the tower head with its floor over the walkway
    x0, x1, cb = CR_CAB
    poly(d, s, [(x0 + 4, cb - 50), (x1 - 12, cb - 50), (x1 - 2, cb - 42), (x1, cb - 14), (x1 - 8, cb),
                (x0 + 4, cb)])
    rect(d, s, x0, cb - 53, x1 - 8, cb - 49)                                 # roof
    rect(d, s, x0 + 14, cb - 59, x0 + 34, cb - 53)                           # air conditioner
    line(d, s, [(x1 - 22, cb - 53), (x1 - 22, cb - 62)], 0.7)                # radio aerial
    disc(d, s, x0 + 46, cb - 55.5, 2.2)                                      # beacon
    poly(d, s, [(x1 - 40, cb - 44), (x1 - 14, cb - 44), (x1 - 6, cb - 38), (x1 - 4.5, cb - 15),
                (x1 - 11, cb - 6), (x1 - 40, cb - 6)], CUT)                  # glazing
    line(d, s, [(x1 - 40, cb - 24), (x1 - 5, cb - 24)], 0.9)                 # transom
    poly(d, s, [(x1 - 37, cb - 6), (x1 - 36, cb - 30), (x1 - 30, cb - 31), (x1 - 27, cb - 6)])   # seat
    rrect(d, s, x1 - 37.6, cb - 37, x1 - 31, cb - 30, 1.4)
    line(d, s, [(x1 - 22, cb - 6), (x1 - 20, cb - 17)], 1.2)                 # joystick console
    rect(d, s, x1 - 24, cb - 18, x1 - 17, cb - 15.6)
    rect(d, s, x0 - 16, cb - 2.5, x0 + 6, cb)                                # access platform
    railing(d, s, x0 - 15, x0 + 3, cb - 2, 24, 18, 0.9)


# ---- stiff-leg derrick on the next roof: the hook the player swings from hangs off its boom --
DK_W, DK_H = 216, 216
DK_TIP = (15, 22)                         # boom tip, where the hoist line leaves
DK_MAST_X = 122


def draw_derrick(d, s, im):
    mx = DK_MAST_X
    mast(d, s, mx - 4, mx + 4, 30, DK_H - 6, 12, 1.6, 0.8)
    rect(d, s, mx - 6, 25, mx + 6, 31)                                       # mast head
    disc(d, s, mx, 24, 3.6)
    rect(d, s, mx - 12, DK_H - 6, mx + 12, DK_H)                             # foot
    foot = (mx - 3, DK_H - 16)
    # boom: a cigar of lattice, pinned at the mast foot
    ux, uy = DK_TIP[0] - foot[0], DK_TIP[1] - foot[1]
    ln = math.hypot(ux, uy)
    ux, uy = ux / ln, uy / ln
    nx, ny = -uy, ux
    n = 14
    up, lo = [], []
    for i in range(n + 1):
        t = i / n
        w = 4.6 * math.sin(math.pi * (0.12 + 0.76 * t)) ** 0.8
        cx, cy = foot[0] + ux * ln * t, foot[1] + uy * ln * t
        up.append((cx + nx * w, cy + ny * w))
        lo.append((cx - nx * w, cy - ny * w))
    line(d, s, up, 1.5)
    line(d, s, lo, 1.5)
    for i in range(n):
        line(d, s, [up[i], lo[i + 1]] if i % 2 == 0 else [lo[i], up[i + 1]], 0.8)
    disc(d, s, DK_TIP[0], DK_TIP[1], 3.2)
    disc(d, s, foot[0], foot[1], 3.0)
    for dy in (-1.4, 1.4):                                                   # topping lift, two parts
        line(d, s, [(mx, 24 + dy), (DK_TIP[0] + 2, DK_TIP[1] + dy)], 0.5)
    line(d, s, [(mx + 2, 27), (DK_W - 14, DK_H - 5)], 2.8)                   # stiff leg
    rect(d, s, mx, DK_H - 5, DK_W - 4, DK_H)                                 # sill
    for x in (DK_W - 44, DK_W - 24):                                         # kentledge blocks
        rect(d, s, x, DK_H - 20, x + 17, DK_H - 5)
    disc(d, s, mx + 16, DK_H - 14, 6.4)                                      # hand winch
    line(d, s, [(mx + 16, DK_H - 14), (mx + 27, DK_H - 24)], 1.3)
    disc(d, s, mx + 27, DK_H - 24, 1.6)
    rect(d, s, mx + 8, DK_H - 8, mx + 26, DK_H - 5)
    line(d, s, [(mx + 14, DK_H - 19), (mx + 1, 26)], 0.5)                    # hoist line up the mast


# ---- derelict billboard over the glass roof: two live cables hang where lamps were ---------
SG_W, SG_H = 560, 290


def draw_billboard(d, s, im, wires=(196, 404)):
    for x in (0, 546):                                                       # lattice columns
        mast(d, s, x + 1.5, x + 12.5, 4, SG_H - 4, 12, 2.2, 0.9)
        rect(d, s, x - 4, SG_H - 4, x + 18, SG_H)
    truss(d, s, 14, 546, 112, 132, 22, 2.4, 1.1, posts=True)                 # girder under the face
    rect(d, s, 16, 0, 544, 112)                                              # the face: sheet panels
    cols, rows = 11, 2
    pw, ph = 528 / cols, 56
    for c, r in ((2, 0), (6, 1), (7, 1), (9, 0)):                            # panels blown out
        x0, y0 = 16 + c * pw, r * ph
        rect(d, s, x0 + 1.2, y0 + 1.6, x0 + pw - 1.2, y0 + ph - 1.2, CUT)
        line(d, s, [(x0 + pw / 2, y0), (x0 + pw / 2, y0 + ph)], 1.3)         # the frame behind
        line(d, s, [(x0, y0 + ph), (x0 + pw, y0)], 0.9)
    poly(d, s, [(16 + 4 * pw + 1.2, 1.6), (16 + 5 * pw - 1.2, 1.6), (16 + 5 * pw - 1.2, 22),
                (16 + 4 * pw + 12, 34), (16 + 4 * pw + 1.2, 18)], CUT)       # one sheet torn, hanging
    rect(d, s, 12, -1, 548, 2.6)
    rect(d, s, 6, 134, 554, 137)                                             # catwalk
    for x in (100, 300, 500):                                                # the lamps that are left
        line(d, s, [(x, 137), (x, 146)], 1.1)
        poly(d, s, [(x - 9, 146), (x + 9, 146), (x + 6, 152), (x - 6, 152)])
    for x in wires:                                                          # where two were torn off
        line(d, s, [(x, 137), (x, 143)], 1.1)
        pts = [(x + 4.4 * math.sin(k * 0.85), 143 + k * 47 / 12) for k in range(13)]
        line(d, s, pts, 1.5)
        for a in (-0.55, 0.0, 0.55):
            line(d, s, [pts[-1], (pts[-1][0] + 5 * math.sin(a), pts[-1][1] + 6 * math.cos(a))], 0.6)


# ---- glass roof ---------------------------------------------------------------------------------
def draw_pane(d, s, im):
    rect(d, s, 0, 0, 64, 6, (120, 170, 205, 96))
    line(d, s, [(0, 0.6), (64, 0.6)], 0.9, (190, 220, 240, 210))
    line(d, s, [(8, 5), (30, 1)], 0.6, (200, 228, 245, 90))
    line(d, s, [(36, 5), (50, 1)], 0.6, (200, 228, 245, 70))
    rect(d, s, 0, 0, 1.6, 6)                                                 # glazing bars
    rect(d, s, 62.4, 0, 64, 6)


def draw_beam(d, s, im):
    rect(d, s, 0, 0, 40, 4.4)                                                # rolled steel joist, end-on
    rect(d, s, 16.5, 4, 23.5, 36)
    rect(d, s, 0, 35.6, 40, 40)
    for x in (4, 36):                                                        # glazing bar seats
        rect(d, s, x - 1.5, -1.6, x + 1.5, 0.4)


# ---- window cleaners' cradle and the pedestal crane it hangs from (a building maintenance unit)
GO_W, GO_H, GO_FLOOR = 190, 64, 52        # the cradle's deck is 52 below the top of its box


def draw_gondola(d, s, im):
    rect(d, s, 0, GO_FLOOR, 190, GO_FLOOR + 3.6)                             # deck
    rect(d, s, 0, GO_FLOOR - 7, 190, GO_FLOOR)                               # toe board
    for x in (0, 187):                                                       # stirrups
        rect(d, s, x, 0, x + 3, GO_FLOOR + 3)
    for y in (13, 31):                                                       # hand and knee rails
        line(d, s, [(0, y), (190, y)], 1.5)
    for x in (48, 95, 142):
        line(d, s, [(x, 13), (x, GO_FLOOR)], 1.2)
    for x in (4, 172):                                                       # traction hoists
        rrect(d, s, x, 16, x + 14, 31, 2)
        disc(d, s, x + 7, 12, 3.4)
    rect(d, s, 86, 20, 100, 31)                                              # control box
    line(d, s, [(93, 31), (93, 38)], 0.8)
    for x in (20, 170):                                                      # castors
        line(d, s, [(x, GO_FLOOR + 3), (x, GO_FLOOR + 8)], 1.3)
        disc(d, s, x, GO_FLOOR + 9, 2.8)
    for x in (-1.5, 188.5):                                                  # wall rollers, end-on
        disc(d, s, x + 1.5, 40, 2.6)


BMU_W, BMU_H = 360, 176
BMU_SHEAVES = (18, 192)                   # where the two ropes leave the spreader, box coordinates
BMU_ROPE_Y = 54


def draw_bmu(d, s, im):
    cx = 262                                                                 # pedestal centre
    rect(d, s, cx - 22, BMU_H - 4, cx + 22, BMU_H)                           # base flange
    for sg in (-1, 1):
        poly(d, s, [(cx + sg * 20, BMU_H - 4), (cx + sg * 10, BMU_H - 4), (cx + sg * 10, BMU_H - 20)])
    poly(d, s, [(cx - 12, BMU_H - 4), (cx - 9, 66), (cx + 9, 66), (cx + 12, BMU_H - 4)])   # pedestal
    rect(d, s, cx - 14, 60, cx + 14, 66)                                     # slew ring
    rrect(d, s, cx - 26, 28, cx + 42, 60, 3)                                 # machinery house
    for y in (34, 37, 40):
        line(d, s, [(cx + 8, y), (cx + 36, y)], 0.22, CUT)
    for i in range(3):                                                       # counterweights
        rect(d, s, cx + 44 + i * 11, 34, cx + 53 + i * 11, 59)
    rect(d, s, cx + 40, 58, cx + 78, 61)
    disc(d, s, cx + 6, 25.6, 2.4)                                            # beacon
    rect(d, s, cx + 4.6, 26, cx + 7.4, 29)
    # two-stage box jib, luffed by a ram
    poly(d, s, [(cx - 20, 30), (cx - 20, 44), (136, 41), (136, 31)])
    poly(d, s, [(140, 32.4), (140, 40), (98, 39), (98, 33)])
    rect(d, s, 134, 30, 141, 42)                                             # stage collar
    line(d, s, [(cx - 22, 57), (192, 44)], 3.6)                              # ram barrel
    line(d, s, [(192, 44), (168, 41)], 1.6)                                  # rod
    disc(d, s, cx - 22, 57, 2.6)
    # jib head, turning bearing and the spreader the cradle hangs from
    rect(d, s, 96, 31, 112, 41)
    rect(d, s, 101, 41, 109, 49)
    rect(d, s, 14, 49, 196, 54)
    poly(d, s, [(60, 49), (105, 43), (150, 49)])
    for x in BMU_SHEAVES:
        disc(d, s, x, BMU_ROPE_Y, 4.2)


# ---- cable mast ---------------------------------------------------------------------------------
ZM_W, ZM_H, ZM_EYE = 44, 150, 54          # the cable is made off 54 below the top of the box


def draw_zipmast(d, s, im):
    rect(d, s, 19.5, 6, 24.5, ZM_H - 3)                                      # tube mast
    rect(d, s, 12, ZM_H - 3, 32, ZM_H)
    for x in (14, 30):
        rect(d, s, x - 0.9, ZM_H - 5, x + 0.9, ZM_H - 3)                     # holding-down bolts
    poly(d, s, [(18.5, 6), (22, 2), (25.5, 6)])
    line(d, s, [(22, 30), (1.5, ZM_H - 2)], 1.0)                             # back stay
    rect(d, s, 0, ZM_H - 3, 6, ZM_H)
    rect(d, s, 24, ZM_EYE - 3, 30, ZM_EYE + 3)                               # anchor lug
    ring(d, s, 32, ZM_EYE, 2.6, 1.1)
    rect(d, s, 34, ZM_EYE - 1.2, 44, ZM_EYE + 1.2)                           # turnbuckle
    for y in (24, 44, 64):
        rect(d, s, 18.5, y, 25.5, y + 1.4)                                   # band clamps


# ---- helicopter: a Eurocopter EC135, the usual air ambulance -------------------------------
HE_W, HE_H = 592, 176
HE_HUB = 330


def draw_heli(d, s, im):
    hub = HE_HUB
    body = [(74, 68), (120, 66.5), (180, 64.5), (240, 62), (262, 57), (275, 50), (295, 44.5), (320, 42.6),
            (350, 42.6), (372, 46), (390, 55), (402, 60), (430, 62), (455, 66), (478, 74.5), (500, 88),
            (515, 104), (521, 118), (517, 131), (505, 142.5), (480, 149.5), (440, 152), (380, 152), (332, 150),
            (302, 142), (277, 125), (259, 105), (248, 89), (238, 80), (180, 76.5), (120, 75), (74, 74)]
    poly(d, s, smooth(body, 6, closed=True))
    # fenestron: shrouded tail rotor, fin above, bumper below
    poly(d, s, [(60, 44), (36, 40), (14, 6), (30, 3), (66, 40), (76, 66), (76, 76), (62, 100), (40, 106),
                (16, 96), (8, 74), (14, 52)])
    disc(d, s, 42, 72, 22, CUT)
    for k in range(10):                                                      # blades
        a = math.radians(k * 36 + 8)
        line(d, s, [(42, 72), (42 + math.cos(a) * 22, 72 + math.sin(a) * 22)], 1.1)
    rect(d, s, 42, 69.6, 70, 74.4)                                           # drive shaft fairing
    disc(d, s, 42, 72, 5.2)
    poly(d, s, [(30, 102), (22, 122), (28, 123.5), (44, 104)])               # tail bumper
    rect(d, s, 108, 68.4, 152, 71.4)                                         # tailplane, edge-on
    poly(d, s, [(112, 50), (138, 50), (146, 90), (120, 90)])                 # its endplate
    poly(d, s, [(264, 55), (257, 41), (266, 38.6), (279, 50)])               # engine exhaust
    poly(d, s, [(284, 50), (278, 38), (286, 36), (298, 46)])
    # rotor head: mast, hub, swashplate links, four blades (two seen end-on), drooping at rest
    rect(d, s, hub - 4, 24, hub + 4, 44)
    rrect(d, s, hub - 13, 16.5, hub + 13, 25, 3)
    rect(d, s, hub - 7, 28, hub + 7, 31)
    disc(d, s, hub, 14.6, 4.4)
    for sg in (-1, 1):
        line(d, s, [(hub + sg * 9, 25), (hub + sg * 6, 30)], 0.9)
        pts = [(hub + sg * (12 + 244 * t), 20.4 + 17 * t * t) for t in [k / 14 for k in range(15)]]
        up = [(x, y - 1.3 + 0.6 * i / 14) for i, (x, y) in enumerate(pts)]
        lo = [(x, y + 1.3 - 0.6 * i / 14) for i, (x, y) in enumerate(pts)]
        poly(d, s, up + lo[::-1])
    line(d, s, [(hub - 24, 21.4), (hub + 24, 21.4)], 3.0)                    # the other two, end-on
    # skid gear
    for xa, xb in ((352, 346), (452, 458)):
        line(d, s, smooth([(xa, 148), ((xa + xb) / 2, 160), (xb, 170)], 5), 2.8)
    line(d, s, smooth([(316, 171.4), (470, 171.4), (486, 169), (496, 161.5)], 6), 3.0)
    rect(d, s, 380, 166, 430, 168.4)                                         # boarding step
    line(d, s, [(385, 168), (385, 171)], 1.0)
    line(d, s, [(425, 168), (425, 171)], 1.0)
    # glazing: big cockpit door glass, chin bubble, two cabin windows
    poly(d, s, smooth([(459, 79), (473, 78.5), (492, 91), (505, 106), (505, 115), (497, 118), (461, 118),
                       (457, 112)], 5, closed=True), CUT)
    poly(d, s, smooth([(497, 126), (512, 123.5), (510, 134), (498, 139)], 4, closed=True), CUT)
    rrect(d, s, 419, 74, 449, 110, 5, CUT)
    rrect(d, s, 372, 75, 409, 107, 5, CUT)
    poly(d, s, [(460, 118), (462, 93), (471, 91.4), (475, 118)])             # pilot seat
    rrect(d, s, 460.6, 84, 468.4, 92.4, 2)
    poly(d, s, [(487, 118), (491, 105.5), (503, 107.5), (505, 118)])         # instrument console
    line(d, s, [(478, 118), (482, 108)], 1.1)                                # cyclic stick
    poly(d, s, [(376, 107), (378, 88), (388, 87), (392, 107)])               # cabin seat
    # wire cutters, aerials, pitot
    poly(d, s, [(462, 65), (470, 47), (473.4, 48.4), (468, 67)])
    poly(d, s, [(489, 147), (500, 162), (503, 160.6), (494, 145)])
    poly(d, s, [(398, 151), (403, 161), (409, 161), (407, 151)])
    line(d, s, [(200, 64), (196, 54)], 0.9)
    line(d, s, [(520, 112), (530, 112)], 0.9)
    # shut lines
    for pts in ([(414, 67.5), (414, 150)], [(454, 69), (454, 150)], [(336, 113), (412, 113)],
                [(366, 70), (366, 150)], [(300, 60), (300, 138)]):
        line(d, s, pts, 0.22, CUT)


# ---- stair bulkhead with the roof door ------------------------------------------------------------
RD_W, RD_H = 156, 156


def draw_roofdoor(d, s, im, cross=True):
    poly(d, s, [(6, 40), (150, 16), (150, 156), (6, 156)])                   # brick penthouse
    poly(d, s, [(0, 39.5), (156, 13.5), (156, 19), (0, 45)])                 # coping, overhanging
    line(d, s, smooth([(34, 36), (34, 22), (36, 18), (39.5, 17), (43, 19), (43.6, 23)], 5), 3.6)   # vent
    rect(d, s, 9, 44, 12.4, 150)                                             # downpipe
    line(d, s, [(10.7, 150), (4, 154)], 3.0)
    rect(d, s, 86, 150, 146, 156)                                            # concrete step
    rect(d, s, 93, 58, 137, 150, DOOR)                                       # steel door
    for x0, y0, x1, y1 in ((93, 58, 137, 59.6), (93, 58, 94.6, 150), (135.4, 58, 137, 150)):
        rect(d, s, x0, y0, x1, y1, (28, 40, 54, 255))                        # frame
    for y in range(68, 84, 3):
        line(d, s, [(100, y), (130, y)], 0.5, (28, 40, 54, 255))             # louvre
    rect(d, s, 95, 138, 135, 139, (28, 40, 54, 255))                         # kick plate
    rect(d, s, 126, 104, 132, 106, (40, 56, 74, 255))                        # lever handle
    line(d, s, [(100, 60), (118, 63)], 0.8, (28, 40, 54, 255))               # closer arm
    if cross:
        line(d, s, [(115, 28), (115, 33)], 1.4)
        rect(d, s, 101, 30, 129, 54, K)
        rect(d, s, 103, 32, 127, 52, DOOR)
        rect(d, s, 112, 34.5, 118, 49.5, RED)                                # a cross: no word to translate
        rect(d, s, 107.5, 39, 122.5, 45, RED)
    else:
        line(d, s, [(115, 40), (115, 47)], 1.0)                              # bulkhead lamp, dead
        rrect(d, s, 110.6, 46, 119.4, 54.6, 2.4)
    for y in (84, 100, 116):                                                 # louvred wall vent
        line(d, s, [(30, y), (66, y)], 0.24, CUT)


# ---- hospital roof sign: a lit box on a steel frame ---------------------------------------------
HS_W, HS_H = 84, 226


def draw_hsign(d, s, im):
    for x in (14, 62):
        rect(d, s, x, 60, x + 3.4, HS_H - 3)
        rect(d, s, x - 5, HS_H - 3, x + 8.4, HS_H)
    for y in (96, 142, 188):
        line(d, s, [(14, y), (65, y)], 1.3)
    for ya, yb in ((70, 96), (96, 142), (142, 188), (188, 222)):
        line(d, s, [(15.7, ya), (63.7, yb)], 0.8)
        line(d, s, [(63.7, ya), (15.7, yb)], 0.8)
    line(d, s, [(64, 84), (82, HS_H - 2)], 1.6)                              # raking stay
    rect(d, s, 76, HS_H - 3, 84, HS_H)
    rrect(d, s, 4, 0, 76, 72, 3)                                             # sign cabinet
    rect(d, s, 9, 5, 71, 67, DOOR)
    rect(d, s, 32, 14, 48, 58, RED)
    rect(d, s, 18, 28, 62, 44, RED)
    line(d, s, [(40, 72), (40, 96)], 1.0)                                    # supply conduit


PROPS = [
    # key, file, width, height, draw function
    ("ac", "acunit15.png", AC_W, AC_H, draw_ac),
    ("tank", "watertank15.png", TANK_W, TANK_H, draw_tank),
    ("antenna", "antenna15.png", ANT_W, ANT_H, draw_antenna),
    ("turbine", "vent_turbine15.png", 28, 46, draw_turbine),
    ("mushroom", "vent_fan15.png", 54, 38, draw_mushroom),
    ("gooseneck", "vent_pipe15.png", 20, 34, draw_gooseneck),
    ("bridge", "bridge15.png", BR_W, BR_H, draw_bridge),
    ("windsock", "windsock15.png", WS_W, WS_H, draw_windsock),
    ("crane", "crane15.png", CR_W, CR_H, draw_crane),
    ("derrick", "derrick15.png", DK_W, DK_H, draw_derrick),
    ("sign", "billboard15.png", SG_W, SG_H, draw_billboard),
    ("pane", "glasspane15.png", 64, 6, draw_pane),
    ("beam", "beam15.png", 40, 40, draw_beam),
    ("gondola", "gondola15.png", GO_W, GO_H, draw_gondola),
    ("bmu", "cradlecrane15.png", BMU_W, BMU_H, draw_bmu),
    ("zipmast", "cablemast15.png", ZM_W, ZM_H, draw_zipmast),
    ("heli", "helicopter15.png", HE_W, HE_H, draw_heli),
    ("exit", "roofdoor15.png", RD_W, RD_H, draw_roofdoor),
    ("stair", "stairhead15.png", RD_W, RD_H, lambda d, s, im: draw_roofdoor(d, s, im, cross=False)),
    ("hsign", "hospitalsign15.png", HS_W, HS_H, draw_hsign),
]
