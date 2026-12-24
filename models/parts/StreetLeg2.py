"""Coilover: a street-garage leg with an open tube frame between two cobalt blocks, one huge white coil spring for a shin and a split hoof.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_street import *  # noqa: F403
from parts.StreetLeg import (
    ANKLE, HIP, KNEE, MESHES, V, SX, beam, bolt, bolts, clamp, coilover, cyl, drum, exhaust, holes, hose, louvre, make, on, plane,
    plate, side, socket, sole, strip, tubed, twin,
)  # fmt: skip

GRADE = "Street"
PLAIN = 9500
I4 = Matrix.Identity(4)


def block(q, ch, rows, c=0.8):
    """A thick cover all around: rows of (z, back y, front y, half width), from the top down."""
    rings = []
    for z, y0, y1, w in rows:
        rings.append([(x, y, z) for x, y in ((-w, y0), (w, y0), (w, y1 - c), (w - c, y1), (-w + c, y1), (-w, y1 - c))])
    q.loft(ch, I4, rings)


def ram(q, a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    tubed(q, "Hardware", a, a + d * 0.6, r, 10)
    tubed(q, "Accent", a + d * 0.55, b, r * 0.62, 8)
    for t in (0.04, 0.3, 0.56):
        tubed(q, "Detail", a + d * t, a + d * (t + 0.06), r * 1.35, 10)
    for e in (a, b):
        tubed(q, "Detail", e - SX * r * 1.2, e + SX * r * 1.2, r * 0.95, 6)


def thigh(q):
    socket(q)
    drum(q, HIP, 4.6, 3.0)
    # upper block: louvred cheeks and the twin stripe
    front = [(5.0, 22.7), (5.2, 17.0)]
    block(q, "Primary", [(22.9, 0.2, 4.4, 3.9), (22.0, 0.0, 5.0, 4.6), (18.0, 0.0, 5.2, 4.8), (17.0, 0.4, 4.6, 4.2)])
    twin(q, [(5.0, 22.0), (5.2, 18.0)])
    for s in (-1, 1):
        louvre(q, face((s * 2.9, 5.13, 20.0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 2.2, 3.2, 3)
        for z in (21.6, 18.5):
            bolt(q, (s * 4.75, 1.4, z), (s, 0, 0), 0.34)
        for z in (20.5, 18.9):
            side(q, "Secondary", [(1.6, z), (4.6, z + 0.2), (4.8, z - 0.6), (1.7, z - 0.8)], s * 4.5, s * 5.0, 0.1)
    # lower block: drilled
    block(q, "Primary", [(10.2, 0.6, 4.6, 3.8), (9.2, 0.4, 5.6, 4.5), (5.6, 0.6, 6.2, 4.6), (4.2, 1.2, 5.4, 3.6)])
    low = [(5.6, 9.2), (6.2, 5.6)]
    twin(q, low)
    for s in (-1, 1):
        holes(q, plane(low, 0.5, x=s * 2.9), ((0, 1.1), (0, -0.2), (0, -1.5)), 0.46)
        side(q, "Secondary", [(1.2, 8.6), (4.4, 8.8), (4.6, 8.0), (1.3, 7.8)], s * 4.45, s * 4.8, 0.1)
        side(q, "Secondary", [(1.4, 7.0), (4.8, 7.2), (5.0, 6.4), (1.5, 6.2)], s * 4.45, s * 4.8, 0.1)
    # a bolted hatch on the back of the lower block
    f = face((0, 0.45, 7.4), (-1, 0, 0), (0, 0, 1), (0, -1, 0))
    q.slab("Secondary", f, box(-3.0, -1.9, 3.0, 1.9, 0.6), 0.26, 0.08)
    for x in (-2.3, 2.3):
        bolt(q, f @ V(x, 0, 0.26), (0, -1, 0), 0.38, "Detail")
    # the white band in the middle of the frame, on a dark clamp
    block(q, "Secondary", [(14.6, 1.0, 4.6, 4.0), (14.0, 0.8, 5.0, 4.5), (12.4, 1.0, 5.1, 4.5), (11.8, 1.3, 4.7, 4.0)], 0.6)
    for s in (-1, 1):
        for x in (1.4, 3.4):
            bolt(q, (s * x, 5.02, 13.2), (0, 1, 0), 0.34)
    # a brake-style slot plate on the band
    q.slab("Hardware", face((0, 5.0, 13.2), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-0.9, -0.85, 0.9, 0.85, 0.25), 0.24, 0.06)
    for z in (12.75, 13.65):
        tubed(q, "Accent", (-0.6, 5.25, z), (0.6, 5.25, z), 0.2, 6)
    # the frame: polished tubes in front with V-bands, two rams behind
    for s in (-1, 1):
        a, b = V(s * 3.2, 2.6, 21.6), V(s * 2.9, 4.0, 5.2)
        tubed(q, "Accent", a, b, 0.75, 10)
        for k in (0.33, 0.66):
            clamp(q, a.lerp(b, k), b - a, 0.75, "Detail", 0.7)
        ram(q, (s * 3.2, -2.9, 17.6), (s * 2.6, -0.4, 4.4), 0.85)
        beam(q, "Hardware", (s * 3.2, -2.9, 17.6), (s * 3.2, -0.4, 18.6), 0.55, 0.7)
        beam(q, "Hardware", (s * 2.6, -0.6, 4.4), (s * 2.6, 2.0, 4.6), 0.55, 0.7)
    # inside: the bone, cross braces and a coil-over
    beam(q, "Hardware", (0, -1.5, 18.0), (0, 2.2, 3.0), 1.3, 1.2)
    for z, y in ((16.0, -0.9), (10.8, 0.4), (5.2, 1.8)):
        cyl(q, "Detail", (-3.2, y + 0.4, z), (3.2, y + 0.4, z), 0.6, 10)
    coilover(q, (0, 2.6, 17.2), (0, 3.4, 10.2), 1.2)
    hose(q, [(-1.6, -0.2, 17.0), (-1.9, -1.6, 13.0), (-1.7, -0.8, 8.0), (-1.4, 1.0, 5.0)])
    hose(q, [(1.6, -0.2, 17.0), (1.9, -1.6, 13.0), (1.7, -0.8, 8.0), (1.4, 1.0, 5.0)])


TOP, END = V(0, 1.4, -1.8), V(0, -2.0, -17.2)
AXIS = (END - TOP).normalized()
FWD = V(0, 1, 0) - AXIS * AXIS.y
FWD.normalize()


def cup(q, rows):
    """A spring seat: rows of (share of the way down, radius)."""
    d = END - TOP
    spun(q, "Primary", TOP + d * rows[0][0], TOP + d * rows[-1][0], [((t - rows[0][0]) / (rows[-1][0] - rows[0][0]), r) for t, r in rows], 16)


def around(angle, t, r):
    return TOP + (END - TOP) * t + (FWD * math.cos(angle) + SX * math.sin(angle)) * r


def slope(angle, t=0.155):
    """A frame that lies on the upper cup: u is round it, v is up its slope, and it looks out."""
    lo, hi = around(angle, 0.23, 5.07), around(angle, 0.08, 4.1)
    up = (hi - lo).normalized()
    u = (around(angle + 0.1, t, 4.6) - around(angle - 0.1, t, 4.6)).normalized()
    n = u.cross(up).normalized()
    p = lo.lerp(hi, (0.23 - t) / 0.15)
    if n.dot(p - TOP - (END - TOP) * t) < 0:
        n = -n
    return face(p + n * 0.12, tuple(n.cross(-up)), tuple(up), tuple(n))


def stripe_on(q, rows, angle, wide=0.55, ch="Secondary"):
    """A stripe down the face of a cup."""
    rings = []
    for t, r in rows:
        h = wide / 2 / r
        rings.append([tuple(around(angle + a, t, r + k)) for a, k in ((-h, -0.15), (-h, 0.2), (h, 0.2), (h, -0.15))])
    q.loft(ch, I4, rings)


def shin(q):
    drum(q, KNEE, 4.25, 3.0)
    # knee cover on two arms
    knee = [(5.4, 2.8), (6.8, 1.4), (6.4, -0.6), (5.2, -1.6)]
    plate(q, "Primary", knee, [2.2, 3.1, 3.0, 2.0], 1.2)
    twin(q, knee, gap=0.4, w=0.5)
    bolts(q, knee, (0.3, 0.75), (-2.2, 2.2))
    for s in (-1, 1):
        beam(q, "Hardware", (s * 1.9, 3.0, 0.8), (s * 1.9, 5.6, 0.8), 0.6, 1.0)
    # upper cup
    up = [(0.0, 2.6), (0.05, 3.9), (0.25, 5.2), (0.32, 5.2), (0.33, 4.4)]
    cup(q, up)
    for s in (-1, 1):
        stripe_on(q, up[1:3], s * 0.17)
        louvre(q, slope(s * 1.05), 2.2, 2.5, 3)
        # round the sides and the back: two seams and drilled holes
        for a in (1.75, 2.75):
            stripe_on(q, up[1:3], s * a, 0.34, "Hardware")
        holes(q, slope(s * 2.25, 0.17), ((0, 0.8), (0, -0.7)), 0.46)
    # a white rim round the lower edge
    tubed(q, "Secondary", around(0, 0.29, 0), around(0, 0.34, 0), 5.42, 16)
    for i in range(8):
        a = TAU * i / 8 + 0.31
        n = around(a, 0, 1) - TOP
        bolt(q, around(a, 0.255, 5.2), n, 0.36)
    # the huge spring, its red adjuster and the damper inside
    line = []
    for i in range(4 * 14 + 1):
        k = i / (4 * 14)
        a = k * 4.0 * TAU
        line.append(TOP + (END - TOP) * (0.34 + k * 0.42) + (FWD * math.cos(a) + SX * math.sin(a)) * 3.85)
    pipe(q, "Ivory", line, 0.46, 6, 1)
    d = END - TOP
    tubed(q, "Hardware", TOP + d * 0.3, TOP + d * 0.6, 2.4, 12)
    tubed(q, "Hardware", TOP + d * 0.58, TOP + d * 0.8, 2.1, 10)
    spun(q, "Red", TOP + d * 0.315, TOP + d * 0.37, [(0, 3.0), (0.3, 3.4), (0.7, 3.4), (1, 3.0)], 14)
    for t in (0.43, 0.5):
        spun(q, "Detail", TOP + d * t, TOP + d * (t + 0.035), [(0, 2.55), (1, 2.55)], 12)
    # lower cup
    low = [(0.76, 4.6), (0.79, 5.1), (0.9, 5.1), (1.0, 3.0)]
    cup(q, low)
    tubed(q, "Hardware", TOP + d * 0.745, TOP + d * 0.775, 4.95, 16)
    for s in (-1, 1):
        stripe_on(q, low[1:], s * 0.17)
        holes(q, face(around(s * 1.0, 0.845, 5.0), tuple(AXIS.cross(around(s * 1.0, 0, 1) - TOP).normalized()), tuple(-AXIS), tuple(around(s * 1.0, 0, 1) - TOP)), ((-0.9, 0), (0.6, 0)), 0.46)
    for i in range(10):
        a = TAU * i / 10 + 0.31
        n = around(a, 0, 1) - TOP
        bolt(q, around(a, 0.815, 5.1), n, 0.36)
    # behind: a remote reservoir and two polished pipes past the spring
    cyl(q, "Accent", (-2.0, -5.0, -3.6), (2.0, -5.0, -3.6), 1.15, 12)
    for x in (-1.2, 1.2):
        tubed(q, "Red" if x < 0 else "Foam", (x - 0.4, -5.0, -3.6), (x + 0.4, -5.0, -3.6), 1.35, 10)
        beam(q, "Hardware", (x, -5.0, -3.6), (x, -1.5, -3.2), 0.4, 0.55)
    hose(q, [(2.0, -5.0, -3.6), (3.8, -4.4, -5.6), (4.6, -2.6, -10.0), (3.4, -4.0, -13.6)])
    for s in (-1, 1):
        exhaust(q, [(s * 1.0, -4.2, -4.0), (s * 1.0, -6.0, -6.4), (s * 1.1, -6.4, -9.4), (s * 1.1, -6.3, -11.0)], 0.7, 2.6)


def foot(q):
    drum(q, ANKLE, 3.0, 1.85)
    spun(q, "Hardware", (0, -2.2, -19.6), (0, -0.6, -23.8), [(0, 2.2), (0.4, 2.8), (1, 3.9)], 14)
    sole(q, [(-3.8, -6.8), (3.8, -6.8), (5.2, -4.6), (5.2, 4.4), (3.6, 6.6), (-3.6, 6.6), (-5.2, 4.4), (-5.2, -4.6)], 5.2)
    # the split hoof: two toes, each with a stripe and a chrome tip
    toe = [(1.6, -19.2), (4.4, -20.8), (6.2, -23.7)]
    for s in (-1, 1):
        plate(q, "Primary", toe, [1.6, 2.2, 2.45], 2.0, x=s * 2.7)
        strip(q, "Secondary", toe, s * 2.7 - 0.45, s * 2.7 + 0.45)
        bolts(q, toe, (0.25, 0.8), (s * 4.2,))
        cyl(q, "Accent", (s * 0.8, 6.3, -23.9), (s * 4.7, 6.3, -23.9), 0.5, 8)
        side(q, "Primary", [(-4.0, -23.8), (-3.6, -21.4), (0.8, -20.8), (3.4, -23.8)], s * 3.0, s * 4.6)
        side(q, "Secondary", [(-2.8, -23.2), (-2.5, -22.2), (0.8, -21.9), (1.9, -23.2)], s * 4.5, s * 4.85, 0.1)
        for y in (-3.3, 2.3):
            bolt(q, (s * 4.6, y, -23.4), (s, 0, 0), 0.34)
        coilover_small(q, (s * 4.0, -2.6, -18.6), (s * 4.0, 2.4, -21.6))
    heel = [(-3.4, -19.8), (-5.5, -21.6), (-6.6, -23.7)]
    plate(q, "Primary", heel, [2.4, 3.3, 3.9], 1.4, -1)
    twin(q, heel, -1, gap=0.5, w=0.6)
    bolts(q, heel, (0.3, 0.82), (-2.3, 2.3), -1)


def coilover_small(q, a, b):
    a, b = Vector(a), Vector(b)
    tubed(q, "Hardware", a, a.lerp(b, 0.6), 0.45, 8)
    tubed(q, "Accent", a.lerp(b, 0.55), b, 0.3, 8)
    coil(q, "Ivory", a.lerp(b, 0.22), a.lerp(b, 0.78), 0.62, 3, 0.2, 4, 8)
    for e in (a, b):
        tubed(q, "Detail", e - SX * 0.6, e + SX * 0.6, 0.45, 6)


def build():
    return make("StreetLeg2", (thigh, shin, foot))
