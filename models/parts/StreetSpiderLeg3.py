"""Hubcap Crawler: a garage-built spider leg with two big drilled chrome wheel discs on its knee, one slim straight cobalt blade between them and a single needle point.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20)."""

from parts.StreetSpiderLeg import *  # noqa: F403

GRADE = "Street"

HUB = V(-1.0, 0, 8.4)


def thigh(q):
    mount(q)
    thigh_bone(q, 1.05)
    knee_stub(q, 2.0, 2.2)
    A = THIGH
    # one slim cover with a sharp ridge, narrow enough to run in between the two discs
    stations = ((1.0, 1.2, 2.0), (2.6, 1.8, 3.1), (6.0, 2.0, 3.8), (11.4, 1.3, 2.4))
    solid(q, "Primary", [[A(u, n, y) for y, n in ((-w, -0.4), (-w, h - 1.6), (-0.55, h), (0.55, h), (w, h - 1.6), (w, -0.4))] for u, w, h in stations])
    for s in (1, -1):
        # the twin stripe on both slopes of the ridge
        for k0, k1 in ((0.12, 0.38), (0.56, 0.82)):
            rings = []
            for u, w, h in stations[1:]:
                a, b = A(u, h, s * 0.55), A(u, h - 1.6, s * w)
                out = (A(u, h + w - 0.55, s * (0.55 + 1.6)) - A(u, h, s * 0.55)).normalized()
                rings.append([a.lerp(b, k0) - out * 0.08, a.lerp(b, k1) - out * 0.08, a.lerp(b, k1) + out * 0.2, a.lerp(b, k0) + out * 0.2])
            solid(q, "Secondary", rings)
        for u, w in ((2.8, 1.82), (4.4, 1.9), (6.0, 2.0), (7.6, 1.84)):
            hole(q, face(A(u, 0.7, s * w), A.d, A.n, SIDE * s), 0, 0, -0.02, 0.56)
    for u in (1.8, 8.8):
        collar(q, A(u, 0.9), A.d, 2.25, 0.8, "Accent", 10)
    for s in (1, -1):
        anline(q, [A(0.8, -0.6, s * 2.2), A(3.4, -1.3, s * 2.4), A(6.4, -0.9, s * 2.2), A(8.6, -0.1, s * 1.5)], 0.28)


def disc(q, s):
    """A wheel disc: a chrome rim with a dark groove, a cobalt face with drilled holes and a white twin stripe, a bolted hub."""
    o = SIDE * s
    at = lambda y: HUB + o * y
    lathe(q, "Accent", at(2.3), at(4.2), [(0, 5.9), (0.2, 6.9), (0.82, 6.9), (1, 6.4), (1, 5.4), (0.62, 5.1)], 20)
    lathe(q, "Hardware", at(3.0), at(3.4), [(0, 7.04), (1, 7.04)], 20)
    lathe(q, "Hardware", at(2.35), at(3.2), [(0, 5.5), (1, 5.5)], 20)  # the dark floor behind the face
    lathe(q, "Primary", at(3.15), at(3.75), [(0, 5.15), (0.6, 5.15), (1, 4.8)], 20)
    # the inner face, seen past the other disc: a cobalt centre, a dark spacer ring and bolts
    lathe(q, "Primary", at(2.0), at(2.34), [(0, 5.7), (1, 6.0)], 20)
    for i in range(8):  # black bolts round the white rim, as outside
        a = TAU * i / 8 + TAU / 16
        bolt(q, at(2.52) + V(math.cos(a), 0, math.sin(a)) * 6.42, -o, 0.42, "Hardware")
    for deg in (205, 240, 275, 310, 345):
        a = math.radians(deg)
        hole(q, face(at(2.0) + V(math.cos(a), 0, math.sin(a)) * 4.75, V(-1, 0, 0), V(0, 0, 1), -o), 0, 0, 0, 0.55)
    lathe(q, "Hardware", at(1.75), at(2.05), [(0, 2.9), (1, 3.1)], 14)
    for i in range(6):
        a = TAU * i / 6 + 0.2
        out = V(math.cos(a), 0, math.sin(a))
        bolt(q, at(2.02) + out * 3.95, -o, 0.55)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        out = V(math.cos(a), 0, math.sin(a))
        bolt(q, at(4.16) + out * 6.0, o, 0.42)
        if i not in (2, 6):  # no hole where the stripe runs
            hole(q, face(at(3.75) + out * 3.65, V(1, 0, 0), V(0, 0, 1), o), 0, 0, 0, 0.7)
    for k in (-0.55, 0.55):  # the twin stripe across the disc, leaning like the blade
        d, n = V(0.45, 0, -0.89).normalized(), V(0.89, 0, 0.45).normalized()
        for u0, u1 in ((-4.6, -2.0), (2.0, 4.6)):
            solid(q, "Secondary", [[at(y) + d * u + n * (k + j) for u, j in ((u0, -0.34), (u1, -0.34), (u1, 0.34), (u0, 0.34))] for y in (3.7, 4.14)])
    lathe(q, "Hardware", at(3.7), at(4.3), [(0, 2.5), (1, 2.3)], 14)
    lathe(q, "Accent", at(4.2), at(4.9), [(0, 2.05), (0.6, 2.0), (1, 1.5)], 14)
    lathe(q, "Primary", at(4.85), at(5.35), [(0, 1.0), (1, 0.75)], 10)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        bolt(q, at(4.88) + V(math.cos(a), 0, math.sin(a)) * 1.4, o, 0.28)


BLADE3 = Blade(
    [(1.8, 9.8), (5.4, 5.2), (8.8, -0.8), (11.6, -6.8), (13.4, -12.4)],
    [(-0.6, 7.4), (2.2, 3.2), (5.2, -2.6), (8.2, -8.0), (10.8, -12.2)],
)


def shin(q):
    B = BLADE3
    for s in (1, -1):
        disc(q, s)
    # the knee: a black drum between the discs, with chrome bands, and spacers that hold the discs apart
    lathe(q, "Hardware", KNEE - SIDE * 2.4, KNEE + SIDE * 2.4, [(0, 2.5), (0.08, 2.8), (0.92, 2.8), (1, 2.5)], 12)
    for s in (1, -1):
        collar(q, KNEE + SIDE * s * 1.3, SIDE, 3.0, 0.8, "Accent", 12)
    for a in (0.7, 1.7, 2.8):
        p = HUB + V(math.cos(a), 0, math.sin(a)) * 5.0
        rod(q, "Detail", p - SIDE * 2.4, p + SIDE * 2.4, 0.55, 8)
        collar(q, p, SIDE, 0.95, 0.9, "Accent", 8)
        rod(q, "Hardware", p, HUB.lerp(p, 0.3), 0.55, 6)
    # the slim blade: two thin plates over a dark core, in three laps
    solid(q, "Hardware", [[B(t, k, y) for k, y in ((0.2, -0.75), (0.8, -0.75), (0.8, 0.75), (0.2, 0.75))] for t in (0.05, 0.35, 0.65, 0.95)])
    for s in (1, -1):
        for i, (t0, t1, y1) in enumerate(((0.06, 0.4, 2.15), (0.35, 0.71, 2.0), (0.66, 1.0, 1.85))):
            segment(q, "Primary", B, t0, t1, s * 0.6, s * y1, 0.5 if i < 2 else 0.0, 0.0, 1.0, 3, 0.35)
            band(q, "Secondary", B, t0 + 0.06, t1 - 0.02, 0.52, 0.68, s * y1, 0.18, 3)
            band(q, "Secondary", B, t0 + 0.06, t1 - 0.02, 0.76, 0.9, s * y1, 0.18, 3)
            if i:
                for t in (t0 + 0.1, (t0 + t1) / 2, t1 - 0.07):
                    hole(q, B.flank(t, 0.26, s * y1), 0, 0, 0, 0.5)
            # the two lower covers have a hole at the top, so their top bolt is left out
            for t in ((t1 - 0.04,) if i else (t0 + 0.08, t1 - 0.04)):
                bolt(q, B(t, 0.42, s * y1), SIDE * s, 0.32)
            if not i:
                hole(q, B.flank(0.27, 0.26, s * y1), 0, 0, 0, 0.5)
        # polished pipe along the outer edge, ending in heat tint
        path = [B(0.2, 1.0, s * 0.9, 0.75), B(0.45, 1.0, s * 0.95, 0.95), B(0.66, 1.0, s * 0.95, 1.0), B(0.8, 1.0, s * 0.95, 0.9)]
        clamps(q, pipe_(q, path, 0.55, every=0, sides=6), 0.55)
        pipetip(q, path[-1], B.down(0.82), 2.4, 0.58, 8)
        for t in (0.34, 0.7):
            solid(q, "Detail", [[B(t + dt, 1.0, s * y, h) for y, h in ((0.55, -0.2), (1.35, -0.2), (1.35, 1.2), (0.55, 1.2))] for dt in (-0.02, 0.02)])
        anline(q, [KNEE + V(-0.6, s * 1.9, -2.4), V(1.6, s * 2.3, 0.4), B(0.5, -0.05, s * 1.9), B(0.75, -0.06, s * 1.9), B(0.93, 0.2, s * 1.7)], 0.3)
    # a white vented spine cap where the blade leaves the discs
    band_ = [(t, B.out(t)) for t in (0.24, 0.33)]
    solid(q, "Secondary", [[B(t, 1.0, y, h) for y, h in ((-1.3, -0.2), (-1.1, 0.4), (1.1, 0.4), (1.3, -0.2))] for t, _ in band_])
    # the coil-over across the inside of the bend
    a, c = V(-0.4, 0, 1.6), V(7.6, 0, -10.6)
    coilover(q, a, c, 1.1)
    for p, to in ((a, V(-1.0, 0, 5.0)), (c, B(0.88, 0.25))):
        d = (to - p).normalized()
        w = d.cross(SIDE).normalized() * 0.65
        for y in (1.0, -1.0):
            solid(q, "Detail", [[e + SIDE * (y + dy) + w * k for e, k in ((p - d * 0.6, -1), (p - d * 0.6, 1), (to, 1), (to, -1))] for dy in (-0.25, 0.25)])
    # the yoke that carries the ankle
    for s in (1, -1):
        solid(q, "Detail", [[V(x, s * y, z) for x, z in ((10.6, -10.4), (13.2, -10.6), (13.0, -13.0), (11.0, -13.0))] for y in (1.5, 2.4)])
    rod(q, "Accent", B(0.96, 0.5, -2.0), B(0.96, 0.5, 2.0), 0.55, 8)  # its ends stay inside the yoke plates


def foot(q):
    ankle_drum(q, 2.6, 2.0)
    A = POINT
    # one black needle with two bands, polished to the very tip
    lathe(q, "Hardware", A(0.5), A(4.4), [(0, 1.7), (1, 1.15)], 10)
    for u, r in ((2.6, 1.55), (4.2, 1.35)):
        collar(q, A(u), A.d, r, 0.7, "Accent", 10)
    lathe(q, "Copper", A(4.5), A(5.1), [(0, 1.15), (1, 1.07)], 8)
    lathe(q, "Accent", A(5.05), A(A.long), [(0, 0.88), (0.4, 0.62), (1, 0.05)], 8)
    for s in (1, -1):  # two cobalt guards beside the needle, each with a white line
        ring_ = ((0.0, 0.4), (0.9, 2.1), (3.6, 1.5), (5.2, 0.3), (2.6, -1.2), (0.6, -1.1))
        solid(q, "Primary", [[A(u, n, s * y) for u, n in ring_] for y in (1.5, 2.25)])
        solid(q, "Secondary", [[A(u, n, s * y) for u, n in ((1.3, 0.35), (1.3, 0.95), (3.8, 0.7), (3.8, 0.2))] for y in (2.2, 2.45)])
        for u, n in ((1.0, -0.5), (2.6, -0.5)):
            bolt(q, A(u, n, s * 2.25), SIDE * s, 0.32)
    solid(q, "Primary", [[A(u, n, y) for u, n in ((1.0, 1.3), (1.2, 2.2), (3.6, 1.7), (3.4, 0.9))] for y in (-0.8, 0.8)])


def build():
    return make("StreetSpiderLeg3", thigh, shin, foot)
