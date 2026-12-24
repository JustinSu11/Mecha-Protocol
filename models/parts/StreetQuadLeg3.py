"""Front Steps: a garage-built four-legged mech leg whose blade is five square blocks that step out toward the foot, cobalt and
white in turn, each with a chrome nose bar, and a long coil-over down each flank, down to a two-pronged point.

The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270). The finish follows side pipes (https://www.stainlessheaders.com/sidepipes) and the
coil springs of the approved Street parts.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from functools import partial

from kit.tier_street import *  # noqa: F403
from parts.StreetQuadLeg import (
    CUFF, DOWN, KNEE, MESHES, PAINTS, PLAIN, POINT, SIDE, THIGH, TAU, V, ankle_drum, anline, bolt, coilover, collar, cuff, drilled, hole,
    inner_ram, knee_drum, knee_stub, lathe, louvres, make, plate, rod, solid, steel_point, strip, stripes, thigh_base, vband,
)  # fmt: skip
from parts.StreetQuadLeg2 import SHIN
# Square-ended bars: they look the same at this size and keep the far model cheap.
louvres = partial(louvres, square=True)
strip = partial(strip, square=True)
stripes = partial(stripes, square=True)

GRADE = "Street"

# Each step: where it starts below the knee, its half width, its back face and its front face.
STEPS = [(-9.6 + 6.7 * i, 3.9 + 0.32 * i, 3.3 - 0.32 * i - 1.05 - 0.34 * i, 3.3 - 0.32 * i + 1.8 + 0.6 * i) for i in range(5)]
LONG = 6.3


def block(q, ch, s0, s1, w, lo, hi, c=0.55, bevel=True):
    """A square block along the blade with cut edges on all sides."""
    A = SHIN

    def ring_(s, g):
        a, b, d = w - g, lo + g, hi - g
        return [A(s, n, y) for y, n in ((-a, b + c), (-a, d - c), (-a + c, d), (a - c, d), (a, d - c), (a, b + c), (a - c, b), (-a + c, b))]

    solid(q, ch, [ring_(s0, 0.3), ring_(s0 + 0.3, 0), ring_(s1 - 0.3, 0), ring_(s1, 0.3)] if bevel else [ring_(s0, 0), ring_(s1, 0)])


def slot(q, ch, f, y, w, h, z, t):
    """A flat bar with square ends on the plane f: the cheapest slat."""
    plate(q, ch, f @ Matrix.Translation((0, 0, z)), w, h, t, outline=box(-w / 2, -h / 2, w / 2, h / 2))


def shin(q):
    A = SHIN
    knee_drum(q, "Primary", 4.5)
    # The black spine that all the steps sit on.
    solid(q, "Hardware", [[A(s, n, y) for y, n in ((-w, b), (-w, 2.6), (w, 2.6), (w, b))] for s, w, b in ((-8.6, 1.9, 1.2), (-1.0, 3.0, -0.2), (23.0, 3.4, -0.2))])

    for i, (s0, w, lo, hi) in enumerate(STEPS):
        blue = i % 2 == 0
        ch, other = ("Primary", "Secondary") if blue else ("Secondary", "Primary")
        s1 = s0 + LONG
        block(q, ch, s0 + 0.5, s1, w, lo, hi)
        # The nose bar: black rubber under a chrome tread, bolted.
        block(q, "Hardware", s0 - 0.25, s0 + 0.6, w + 0.2, lo - 0.1, hi + 0.2, 0.5, bevel=False)
        block(q, "Accent", s0 + 0.35, s0 + 1.35, w + 0.42, hi - 1.3, hi + 0.4, 0.4)
        for y in (-w + 1.2, w - 1.2):
            bolt(q, A(s0 + 0.85, hi + 0.4, y), A.n, 0.38, "Hardware")

        mid = s0 + 3.85
        # Front: the twin stripe.
        f = A.front(mid, hi)
        stripes(q, f, 4.3, 0.0, 0.7, 0.46, other)
        # beside the stripe: a vent on the cobalt steps, two drilled holes on the white ones
        wide = w - 1.75
        for x in (-1, 1):
            g = A.front(mid, hi, x * (1.18 + wide / 2))
            if blue:
                plate(q, "Primary", g, wide, 4.1, 0.26)
                for y in (-1.15, 0.0, 1.15):
                    slot(q, "Hardware", g, y + 0.08, wide - 0.55, 0.62, 0.26, 0.1)
                    slot(q, "Primary", g, y + 0.36, wide - 0.45, 0.34, 0.26, 0.34)
            else:
                plate(q, "Accent", g, wide, 4.1, 0.24)
                for y in (-0.85, 0.85):
                    hole(q, g, 0, y, 0.24, 0.5)
            for y in (-1.66, 1.66) if not blue else ():
                bolt(q, g @ V(x * (wide / 2 - 0.45), y, 0.24), A.n, 0.28, "Hardware")
        # Flanks: vents on the cobalt steps, drilled covers on the white ones.
        for s in (1, -1):
            high = hi - lo - 1.3
            g = A.flank(mid, (lo + hi) / 2, s * w)
            if blue:
                louvres(q, g, 4.5, high, 2 if i < 3 else 3, "Primary")
            else:
                drilled(q, g, 4.5, high, [(x, -0.4) for x in (-1.0, 1.0)], 0.52, "Primary", 0.3)
                strip(q, "Secondary", g, 0, high / 2 - 0.75, 3.9, 0.45, 0.3, 0.14)
        # Back: a dark grille.
        g = A.back(mid, lo)
        plate(q, "Detail", g, w * 1.4, 3.8, 0.24)
        for x in (-w * 0.36, w * 0.36):
            strip(q, "Hardware", g, x, 0, w * 0.34, 3.0, 0.24, 0.12)

    # The back of the spine, where it tapers out behind the upper steps: a vented cover, side plates and ribs.
    top, low = A(-7.6, 0.99), A(-1.6, -0.09)
    down = (low - top).normalized()
    out = down.cross(SIDE)
    if out.dot(A.n) > 0:
        out = -out
    g = face((top + low) / 2, SIDE, -down, out)
    louvres(q, g, 3.6, 5.2, 3, "Primary")
    for y in (-2.9, 2.9):
        strip(q, "Detail", g, 0, y, 4.3, 0.55, 0.0, 0.5)
    for s in (1, -1):
        near, away = A(-7.4, 1.8, s * 2.08), A(-2.6, 1.0, s * 2.77)
        along_ = (away - near).normalized()
        out = SIDE * s
        out = (out - along_ * out.dot(along_)).normalized()
        g = face((near + away) / 2, along_, out.cross(along_) * s, out)
        plate(q, "Accent", g, 4.6, 1.5, 0.26)
        strip(q, "Hardware", g, 0, 0, 3.4, 0.45, 0.26, 0.12)

    for u in (5.2, 10.0):  # ribbed clamps on the bare back of the spine
        g = A.back(u, -0.2)
        plate(q, "Detail", g, 5.2, 2.6, 0.36)
        for x in (-1.5, 1.5):
            strip(q, "Accent", g, x, 0, 0.8, 1.9, 0.36, 0.16)

    # The top of the first step: a filler cap between two bolts.
    s0, w, lo, hi = STEPS[0]
    lathe(q, "Accent", A(s0 - 0.9, 3.6), A(s0 - 0.1, 3.6), [(0, 1.05), (0.7, 1.2), (1, 1.0)], 10)
    lathe(q, "Red", A(s0 - 1.3, 3.6), A(s0 - 0.8, 3.6), [(0, 0.5), (1, 0.75)], 8)
    for y in (-2.3, 2.3):
        bolt(q, A(s0 - 0.25, 3.6, y), -A.d, 0.55)

    # A long coil-over down each flank, on black lugs, and a braided hose behind it.
    for s in (1, -1):
        a, b = A(-4.6, 4.3, s * (STEPS[0][1] + 1.25)), A(15.6, 3.3, s * (STEPS[3][1] + 1.15))
        coilover(q, a, b, 0.95, 6, "Accent", 8)
        for s_, n, y0, y1 in ((-4.6, 4.3, STEPS[0][1] - 0.2, STEPS[0][1] + 1.0), (15.6, 3.3, STEPS[3][1] - 0.2, STEPS[3][1] + 0.9)):
            solid(q, "Hardware", [[A(s_ + d, n + e, s * y) for d, e in ((-0.6, -0.6), (-0.6, 0.6), (0.6, 0.6), (0.6, -0.6))] for y in (y0, y1)])

    # The ankle end: a white sleeve under the last step, and the collar.
    lathe(q, "Secondary", CUFF - DOWN * 1.3, CUFF, [(0, 3.1), (1, 3.1)], 14)  # on the collar's own line, inside it
    cuff(q, 3.5, 2.3)
    inner_ram(q)
    s0, w, lo, hi = STEPS[3]
    for s in (1, -1):  # the bracket the coil-over ends on, up from the back of the step
        solid(q, "Detail", [[A(u, n, s * y) for u, n in ((14.6, -2.5), (17.2, -2.5), (17.6, lo + 0.3), (14.0, lo + 0.3))] for y in (0.9, 1.35)])


# The round thigh pod: how far along the thigh, and its radius there.
POD = ((1.3, 1.2), (2.13, 2.2), (4.08, 3.1), (7.14, 3.6), (11.03, 3.4), (13.81, 2.55), (15.2, 1.5))


def pod(u):
    for (a, r), (b, t) in zip(POD, POD[1:]):
        if u <= b or b == POD[-1][0]:
            return r + (t - r) * (u - a) / (b - a)


def skin(q, ch, at, A, u0, u1, deg, lift=0.0):
    """A cover bent round the top of the pod and following its swell, `deg` degrees to each side."""
    us = [u0, *[u for u, _ in POD if u0 < u < u1], u1]
    angles = [math.radians(-deg + 2 * deg * k / 3) for k in range(4)]
    rings = []
    for u in us:
        r = pod(u) + lift
        ways = [A.n * math.cos(a) + SIDE * math.sin(a) for a in angles]
        rings.append([at(u) + w * (r + 0.28) for w in ways] + [at(u) + w * (r - 0.3) for w in reversed(ways)])
    solid(q, ch, rings)


def thigh(q):
    """One round pod with a white band around it."""
    thigh_base(q)
    A = THIGH  # its n points up
    mid = 1.55
    at = lambda u: A(u, mid)
    lathe(q, "Primary", at(1.3), at(15.2), [((u - 1.3) / 13.9, r) for u, r in POD], 14)
    lathe(q, "Secondary", at(5.4), at(7.8), [(0, 3.75), (0.2, 3.95), (0.8, 4.0), (1, 3.85)], 14)
    lathe(q, "Hardware", at(4.9), at(5.4), [(0, 3.6), (1, 3.75)], 14)
    vband(q, at(11.6), A.d, 3.3, 0.9, SIDE, 14)
    lathe(q, "Accent", at(0.7), at(1.8), [(0, 1.5), (0.5, 1.9), (1, 1.7)], 14)
    for i in range(4):  # dimples round the white band
        a = TAU * i / 4 + TAU / 8
        out = A.n * math.cos(a) + SIDE * math.sin(a)
        hole(q, face(at(6.6) + out * 3.86, A.d, out.cross(A.d), out), 0, 0, 0.0, 0.45)
    skin(q, "Accent", at, A, 8.3, 10.9, 30)  # a hatch on top of the pod
    skin(q, "Hardware", at, A, 9.2, 10.0, 18, 0.2)
    skin(q, "Secondary", at, A, 2.5, 4.7, 34)  # and one near the hip
    # the round ends: a seam, a chrome rim and bolts
    for u, ch in ((2.0, "Hardware"), (13.0, "Accent")):
        lathe(q, ch, at(u - 0.3), at(u + 0.3), [(0, pod(u - 0.3) + 0.16), (1, pod(u + 0.3) + 0.16)], 14)
    for u in (2.9, 13.7):
        for k in range(5):
            a = TAU * k / 5 + 0.5
            if u < 5 and abs(math.sin(a)) > 0.8:  # the flanks near the hip belong to the stripes
                continue
            out = A.n * math.cos(a) + SIDE * math.sin(a)
            bolt(q, at(u) + out * (pod(u) - 0.04), out, 0.32)
    for s in (1, -1):
        g = face(at(9.7) + SIDE * s * 3.35, A.d, A.n, SIDE * s)
        louvres(q, g, 2.8, 2.8, 2, "Primary")
        for mid_ in (-15, 15):  # a full pair of stripes bent along the round end
            rings = []
            for u in (2.3, 3.2, 4.1, 4.9):
                ways = [A.n * math.cos(a) + SIDE * s * math.sin(a) for a in (math.radians(90 + mid_ - 6.5), math.radians(90 + mid_ + 6.5))]
                rings.append([at(u) + w * (pod(u) + 0.2) for w in ways] + [at(u) + w * (pod(u) - 0.3) for w in reversed(ways)])
            solid(q, "Secondary", rings)
        anline(q, [A(0.4, -1.3, s * 1.9), A(3.6, -2.2, s * 2.5), A(9.0, -2.1, s * 2.8), A(13.8, -0.6, s * 2.4)], 0.28)
    knee_stub(q)


def foot(q):
    """Two prongs side by side, pinned across, each with its own cobalt blade."""
    ankle_drum(q, 2.8)
    A = POINT
    lathe(q, "Hardware", A(0.6), A(2.0), [(0, 1.0), (1, 1.0)], 8)
    rod(q, "Accent", A(2.6, 0, -2.3), A(2.6, 0, 2.3), 0.65, 8)
    # The yoke: a wide black block that holds both shafts, with a grey cover plate on its back.
    solid(q, "Hardware", [[A(u, n, y) for y, n in ((-w, -0.7), (-w, 0.7), (-w + 0.3, 1.0), (w - 0.3, 1.0), (w, 0.7), (w, -0.7), (w - 0.3, -1.05), (-w + 0.3, -1.05))] for u, w in ((1.2, 2.2), (2.0, 2.2), (4.4, 1.94))])
    solid(q, "Detail", [[A(u, n, y) for y, n in ((-w, -1.0), (-w, -1.25), (w, -1.25), (w, -1.0))] for u, w in ((1.7, 1.4), (4.0, 1.15))])
    for s in (1, -1):
        rod(q, "Hardware", A(2.6, 0.45, s * 2.3), A(2.6, 0.45, s * 2.72), 0.34, 8)
        line = lambda u: A(u, 0.0, s * (1.45 - 0.11 * max(u - 2.0, 0)))
        rod(q, "Detail", line(1.4), line(5.0), 0.9, 8)
        collar(q, line(4.6), A.d, 1.1, 0.7, "Accent", 8)
        lathe(q, "Copper", line(4.9), line(5.7), [(0, 0.85), (1, 0.72)], 8)
        lathe(q, "Accent", line(5.65), line(A.long - 0.1), [(0, 0.72), (0.4, 0.55), (1, 0.06)], 8)
        solid(q, "Primary", [[A(u, n, s * (y - 0.11 * max(u - 2.0, 0))) for u, n in ((0.4, 0.5), (1.0, 2.3), (4.4, 1.7), (5.8, 0.5), (3.2, -0.6))] for y in (2.0, 2.6)])
        solid(q, "Secondary", [[A(u, n, s * (y - 0.11 * max(u - 2.0, 0))) for u, n in ((1.4, 1.2), (1.4, 1.85), (4.2, 1.45), (4.2, 0.9))] for y in (2.55, 2.8)])


def build():
    return make("StreetQuadLeg3", thigh, shin, foot)
