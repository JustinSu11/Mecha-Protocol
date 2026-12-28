"""Trebuchet: a siege mech's leg with a tall slab keep for a thigh, a beak over the knee, and a stack of iron weights slung behind the shin on two curved arms, on two long toes.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from parts.SiegeLeg import *  # noqa: F403
from parts.SiegeLeg import CH, KNEE, MESHES, XA, V  # noqa: F401

GRADE = "Siege"
PAINTS = dict(PAINT)  # noqa: F405
PLAIN = 9500


BOX = [(0.4, 22.8), (5.4, 22.8), (6.3, 18.0), (6.2, 10.2), (5.4, 8.8), (0.0, 8.8), (-0.7, 13.0), (-0.2, 17.6), (0.8, 19.8)]


def thigh(q):
    mount(q)
    drum(q, HIP, 5.3, 2.4)
    # the keep: one tall dark box with thick slabs hung on it
    side(q, "Primary", BOX, 0, 4.7, 0.35)
    side(q, "Primary", BOX, 0, -4.7, 0.35)
    # front: two stepped slabs with keyed blocks across the gap
    front_ = [(5.8, 22.6), (6.9, 18.4), (6.8, 9.6)]
    for top, low in ((22.4, 16.4), (14.9, 9.4)):
        line, w = cut(front_, [4.5, 4.9, 4.7], top, low)
        armor(q, "Secondary", line, w, 0.9, c=0.55)
        for z in (top - 1.0, low + 1.0):
            y, n = at(front_, z)
            for x in (-3.4, -1.15, 1.15, 3.4):
                rivet(q, V(x, y, z), n, 0.44)
    for x in (-2.3, 2.3):
        keyblock(q, on(front_, 15.65, -0.35, x), 2.1, 3.0, 0.8)
    # the second layer: three buttress ribs on the upper slab
    for x in (-2.3, 0, 2.3):
        line, w = cut(front_, [0.55, 0.55, 0.55], 21.7, 17.4)
        armor(q, "Primary", line, w, 0.5, c=0.22, lift=0.45, cx=x)
    # and a stepped plate with a keyed block on the lower one
    line, w = cut(front_, [3.2, 3.2, 3.2], 13.9, 10.0)
    armor(q, "Primary", line, w, 0.6, c=0.35, lift=0.42)
    line, w = cut(front_, [1.2, 1.2, 1.2], 13.3, 10.6)
    armor(q, "Secondary", line, w, 0.4, c=0.25, lift=0.72)
    for x in (-2.25, 2.25):
        for z in (13.0, 10.9):
            y, n = at(front_, z)
            rivet(q, V(x, y, z) + n * 0.42, n, 0.46)
    y, n = at(front_, 11.95)
    rivet(q, V(0, y, 11.95) + n * 0.72, n, 0.55)
    for s in (-1, 1):
        collar(q, s * 4.7, HIP, 3.0, 0.65)
        # flank: two slabs, the upper one notched around the hip, and a buttress between them
        side(q, "Secondary", [(1.9, 22.0), (5.0, 22.0), (5.6, 18.0), (5.6, 16.0), (0.4, 16.0), (0.6, 17.4), (2.0, 19.2)], s * 4.6, s * 5.55, 0.3)
        side(q, "Secondary", [(0.2, 14.4), (5.6, 14.4), (5.4, 9.8), (0.6, 9.8)], s * 4.6, s * 5.55, 0.3)
        for y in (1.6, 4.3):
            keyblock(q, face((s * 5.1, y, 15.2), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 1.8, 2.6, 0.55)
        for y, z in ((2.6, 20.9), (4.5, 20.9), (4.7, 17.3), (1.6, 17.0), (1.2, 13.2), (4.6, 13.2), (1.5, 10.9), (4.5, 10.9)):
            rivet(q, (s * 5.55, y, z), (s, 0, 0), 0.42)
        scar(q, face((s * 5.55, 2.9, 12.0), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 2.0, 0.6 * s)
        rivet(q, (s * 4.7, 0.2, 11.2), (s, 0, 0), 0.4)
    # the band below: a lighter block with its own rivets
    side(q, "Hardware", [(0.4, 9.0), (5.4, 9.0), (5.2, 7.8), (0.8, 7.8)], -4.4, 4.4, 0.2)
    side(q, "Secondary", [(-0.2, 8.1), (6.2, 8.1), (6.4, 5.8), (5.6, 4.8), (0.4, 4.8), (-0.2, 5.6)], -5.2, 5.2, 0.5)
    q.slab("Accent", face((0, 6.25, 7.2), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-4.2, -0.28, 4.2, 0.28, 0.1), 0.4, 0.08)
    for x in (-3.6, -1.2, 1.2, 3.6):
        rivet(q, (x, 6.3, 6.1), (0, 1, 0), 0.4)
    for s in (-1, 1):
        for y in (1.2, 4.6):
            rivet(q, (s * 5.2, y, 6.6), (s, 0, 0), 0.44)
    # the thigh bone into the knee
    bar(q, "Hardware", (0, 1.6, 5.4), (0, 2.6, 1.0), 2.2, 1.8, 2.0, 1.5)
    bar(q, "Primary", (0, 2.0, 3.9), (0, 2.25, 2.8), 2.6, 2.15)
    # behind: a ribbed back with two shock absorbers on brackets
    for z in (16.0, 13.4, 10.8):
        bar(q, "Hardware", (-3.9, -0.75, z), (3.9, -0.75, z), 0.45, 0.7)
    armor(q, "Secondary", [(-0.9, 15.4), (-1.3, 13.4), (-0.9, 11.2)], [1.7, 2.0, 1.7], 0.7, -1)
    for z in (14.3, 12.3):
        rivet(q, (0, -1.25, z), (0, -1, 0), 0.45)
    armor(q, "Primary", [(-2.9, 22.6), (-4.6, 21.0), (-4.6, 18.6), (-3.4, 17.4)], [2.2, 2.9, 2.9, 2.2], 1.2, -1)
    panel(q, face((0, -4.6, 19.8), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 4.0, 2.0, "Secondary", 0.4, 0.34)
    for s in (-1, 1):
        absorber(q, (s * 2.45, -4.4, 17.6), (s * 2.45, -2.6, 6.6), 0.85, 3.5)
        hose(q, [(s * 3.9, -0.6, 18.6), (s * 4.3, -2.0, 14.0), (s * 4.2, -1.6, 10.0), (s * 3.8, -0.1, 7.0)], 0.34, (0.3, 0.65))
    bar(q, "Primary", (-3.6, -4.2, 17.8), (3.6, -4.2, 17.8), 0.65, 0.65)
    bar(q, "Hardware", (0, -4.0, 17.8), (0, -1.8, 17.8), 1.4, 0.8)
    bar(q, "Primary", (-3.4, -2.6, 6.4), (3.4, -2.6, 6.4), 0.65, 0.65)
    bar(q, "Hardware", (0, -2.4, 6.4), (0, 0.8, 6.4), 1.35, 0.7)


BEAK = [(4.8, 5.0), (6.55, 2.8), (7.35, -0.6), (6.75, -4.8)]
BEAKW = [2.9, 3.7, 2.8, 0.8]
WEDGE = [(4.0, -2.6), (5.8, -5.4), (5.0, -10.2), (3.0, -14.0), (1.2, -16.6)]
WEDGEW = [2.6, 3.9, 3.7, 2.9, 2.0]


def shin(q):
    drum(q, KNEE, 3.6, 2.75)
    guard(q, KNEE, 2.75, 2.7, -0.4, 1.1)
    # the beak over the knee: two stepped plates
    armor(q, "Secondary", BEAK, BEAKW, 1.1, c=0.6)
    armor(q, "Primary", [(6.2, 3.3), (7.35, 0.2), (7.1, -2.0)], [2.3, 2.2, 1.2], 0.6, lift=0.2, c=0.3)
    for z, x in ((2.6, 2.95), (-0.6, 2.3)):
        y, n = at(BEAK, z)
        for s in (-1, 1):
            rivet(q, V(s * x, y, z), n, 0.38)
    for z in (1.8, -0.4):
        y, n = at([(6.4, 3.3), (7.55, 0.2), (7.3, -2.0)], z)
        rivet(q, V(0, y, z), n, 0.45)
    for s in (-1, 1):
        bar(q, "Hardware", (s * 2.0, 3.0, 2.6), (s * 2.0, 6.0, 2.8), 0.8, 1.0)
    bar(q, "Hardware", (0, 2.6, 0.0), (0, -2.5, -17.6), 2.0, 1.4, 1.7, 1.2)
    side(q, "Hardware", [(2.0, -2.4), (4.6, -5.6), (3.8, -10.4), (0.8, -15.8), (-1.8, -13), (0.2, -4)], -2.0, 2.0, 0.3)
    # the shin wedge: three stepped pieces with a keel down the middle
    # a thick dark backing behind the plates, so that the gaps show machinery and never sky
    line, w = cut(WEDGE, WEDGEW, -3.1, -16.2)
    armor(q, "Hardware", line, [v - 0.7 for v in w], 2.6, lift=-0.75, c=0.3)
    for top, low in ((-2.6, -7.2), (-8.1, -12.2), (-13.1, -16.6)):
        line, w = cut(WEDGE, WEDGEW, top, low)
        armor(q, "Secondary", line, w, 1.5, c=0.8)
        line, w = cut(WEDGE, WEDGEW, top - 0.5, low + 0.5)
        armor(q, "Primary", line, [0.85] * len(w), 0.55, lift=0.3, c=0.25)
        zz = (top + low) / 2
        y, n = at(WEDGE, zz)
        x = cut(WEDGE, WEDGEW, zz, zz - 0.1)[1][0]
        rivet(q, V(0, y, zz) + n * 0.3, n, 0.45)
        for s in (-1, 1):
            rivet(q, V(s * (x - 1.3), y, zz), n, 0.4)
    for z in (-7.65, -12.65):
        for x in (-1.75, 1.75):
            keyblock(q, on(WEDGE, z, -0.15, x), 1.4, 1.9, 0.6)
    for s in (-1, 1):
        side(q, "Primary", [(-0.8, -3.6), (3.6, -5.8), (3.0, -9.2), (0.4, -14.0), (-1.8, -12.2), (-1.2, -6.0)], s * 1.9, s * 3.3, 0.35)
        side(q, "Accent", [(-1.2, -7.0), (2.8, -6.5), (2.5, -7.3), (-1.3, -7.8)], s * 3.2, s * 3.55, 0.1)
        for y, z in ((1.4, -9.0), (-0.4, -11.4)):
            rivet(q, (s * 3.3, y, z), (s, 0, 0), 0.4)
    # the two curved arms that carry the weight
    for s in (-1, 1):
        pts = [(s * 3.3, 1.6, 0.2), (s * 3.5, -2.8, -2.8), (s * 3.5, -4.6, -6.4), (s * 3.4, -4.9, -10.0)]
        for a, b in zip(pts, pts[1:]):
            bar(q, "Primary", a, b, 0.6, 0.95)
        for p in pts[1:3]:
            cyl(q, "Secondary", V(*p) - XA * 0.85, V(*p) + XA * 0.85, 1.15, 8)
            rivet(q, V(*p) + XA * s * 0.85, XA * s, 0.45)
        hose(q, [(s * 2.3, 0.8, -1.8), (s * 2.6, -2.0, -6.0), (s * 2.5, -2.6, -10.2)], 0.36, (0.45,))
    # the counterweight: a stack of iron weights, strapped and keyed
    side(q, "Hardware", [(-6.4, -9.3), (-2.6, -9.3), (-2.6, -16.0), (-6.4, -16.0)], -3.4, 3.4, 0.2)
    for i, (z0, z1, w, y0) in enumerate(((-9.0, -11.2, 4.1, -7.1), (-11.5, -13.7, 4.7, -7.1), (-14.0, -16.2, 4.4, -7.1))):
        side_ = [(y0 + 0.6, z0), (-2.2, z0), (-2.2, z1), (y0 + 0.6, z1), (y0, z1 + 0.6), (y0, z0 - 0.6)]
        side(q, "Primary" if i == 1 else "Secondary", side_, 0, w, 0.4)
        side(q, "Primary" if i == 1 else "Secondary", side_, 0, -w, 0.4)
        for s in (-1, 1):
            for y in (y0 + 1.5, -3.4):
                rivet(q, (s * w, y, (z0 + z1) / 2), (s, 0, 0), 0.42)
            rivet(q, (s * (w - 0.85), y0, (z0 + z1) / 2), (0, -1, 0), 0.42)
    for x in (-1.7, 1.7):
        q.slab("Accent", face((x, -7.0, -12.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)), box(-0.45, -3.35, 0.45, 3.35, 0.15), 0.3, 0.08)
        keyblock(q, face((x, -7.25, -12.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 1.4, 2.2, 0.3)
    cyl(q, "Detail", (-4.2, -4.8, -9.3), (4.2, -4.8, -9.3), 0.7, 8)
    bar(q, "Hardware", (0, -3.4, -10.2), (0, -0.4, -10.2), 1.8, 0.9)
    bar(q, "Hardware", (0, -3.4, -14.6), (0, -1.6, -14.6), 1.8, 0.9)


def foot(q):
    drum(q, ANKLE, 2.45, 1.85)
    guard(q, ANKLE, 1.85, 1.7, -0.2, 0.95)
    bar(q, "Hardware", (0, -2.4, -19.0), (0, -1.4, -23.2), 2.2, 1.7, 3.0, 2.4)
    side(q, "Primary", [(-4.0, -23.4), (1.4, -23.4), (2.2, -22.2), (0.6, -20.8), (-3.2, -20.8), (-4.4, -22.2)], -3.2, 3.2, 0.35)
    toe = [(0.2, -19.6), (3.6, -21.4), (7.8, -23.6)]
    for s in (-1, 1):
        x = s * 2.9
        side(q, "Hardware", [(-0.6, -24.5), (7.4, -24.5), (8.0, -24.3), (6.6, -23.6), (-0.6, -23.0)], x - 2.0, x + 2.0, 0.3)
        for y in (0.4, 3.2, 6.0):  # treads
            side(q, "Hardware", [(y - 0.9, -25), (y + 0.9, -25), (y + 1.1, -24.35), (y - 1.1, -24.35)], x - 1.8, x + 1.8, 0.2)
        armor(q, "Secondary", toe, [2.2, 2.4, 1.5], 1.5, c=0.6, cx=x)
        armor(q, "Primary", [(1.2, -20.13), (3.6, -21.4), (6.0, -22.65)], [1.3, 1.45, 1.1], 0.6, lift=0.35, cx=x)
        for z in (-20.9, -22.1):
            y, n = at(toe, z)
            rivet(q, V(x, y, z) + n * 0.35, n, 0.42)
        y, n = at(toe, -23.0)
        for dx in (-1.1, 1.1):
            rivet(q, V(x + dx, y, -23.0), n, 0.36)
        side(q, "Primary", [(-3.4, -23.4), (-2.2, -21.4), (1.8, -21.2), (4.2, -23.8), (1.0, -24.2)], s * 3.0, s * 5.1, 0.3)
        for y, z in ((-1.8, -22.6), (0.8, -22.2)):
            rivet(q, (s * 5.1, y, z), (s, 0, 0), 0.42)
    # the heel: a spade with its own sole
    heel = [(-2.8, -19.8), (-5.2, -21.6), (-7.2, -23.4)]
    armor(q, "Secondary", heel, [2.6, 2.6, 1.8], 1.2, -1, c=0.6)
    side(q, "Hardware", [(-7.9, -24.4), (-6.8, -25), (-2.0, -25), (-2.0, -22.6), (-5.4, -23.0)], -2.8, 2.8, 0.3)
    for z in (-21.3, -22.8):
        y, n = at(heel, z, -1)
        for x in (-1.4, 1.4):
            rivet(q, V(x, y, z), n, 0.38)


def build():
    return assemble("SiegeLeg2", thigh, shin, foot)
