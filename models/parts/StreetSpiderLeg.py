"""Alley Crawler: a garage-built spider leg whose hooked blade is two cobalt side plates with twin white stripes, drilled holes and louvres, a coil-over inside the bend and a forked point.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The other two Street spider legs use the small pieces of this one. Everything is built low and clean into
`keep` nodes, so that the far model is the whole model."""

from kit.tier_street import *  # noqa: F403
from parts.StreetQuadLeg import MESHES, SIDE, Axis, anline, bolt, collar, coilover, drum, hole, lathe, louvres, pipe_, pipetip, plate, ram, rod, solid, strip, vband

GRADE = "Street"
PLAIN = 9800
PAINTS = dict(STREET, Detail="#5d636d", Accent="#c8ccd2")

MOUNT, HIP, KNEE, ANKLE, TIP = V(-15, 0, 0), V(-12.8, 0, 0), V(-1, 0, 6.6), V(12, 0, -13.2), V(14, 0, -20)
THIGH = Axis((-12.8, 0), (-1, 6.6))
POINT = Axis((12, -13.2), (14, -20))


def along_line(line, t):
    f = min(max(t, 0), 1) * (len(line) - 1)
    i = min(int(f), len(line) - 2)
    return Vector((line[i][0], 0, line[i][1])).lerp(Vector((line[i + 1][0], 0, line[i + 1][1])), f - i)


class Blade:
    """A curved blade given by its outer and inner edge in the side view. t runs from the knee down, k from inside (0) out (1)."""

    def __init__(self, outer, inner):
        self.o, self.i = outer, inner

    def __call__(self, t, k=0.5, y=0.0, off=0.0):
        a, b = along_line(self.o, t), along_line(self.i, t)
        return b.lerp(a, k) + (a - b).normalized() * off + SIDE * y

    def out(self, t):
        return (along_line(self.o, t) - along_line(self.i, t)).normalized()

    def down(self, t):
        return (self(t + 0.02) - self(t - 0.02)).normalized()

    def flank(self, t, k, y):
        """A plane on a flank at y, looking away from the middle. Its x runs down the blade."""
        s = 1 if y > 0 else -1
        return face(self(t, k, y), self.down(t), self.out(t), SIDE * s)


def segment(q, ch, B, t0, t1, ya, yb, lift=0.0, k0=0.0, k1=1.0, n=4, c=0.4):
    """A thick piece of the blade between y = ya and yb, with cut edges. Its lower end flares out, over the next one."""
    ya, yb = min(ya, yb), max(ya, yb)
    rings = []
    for j in range(n + 1):
        t = t0 + (t1 - t0) * j / n
        a, b = B(t, k0), B(t, k1, 0, lift * j / n)
        d = (b - a).normalized()
        rings.append(
            [a + d * c + SIDE * ya, b - d * c + SIDE * ya, b + SIDE * (ya + c), b + SIDE * (yb - c), b - d * c + SIDE * yb, a + d * c + SIDE * yb, a + SIDE * (yb - c), a + SIDE * (ya + c)]
        )
    solid(q, ch, rings)


def band(q, ch, B, t0, t1, k0, k1, y, h=0.18, n=4):
    """A thin stripe along a flank at y, between k0 and k1."""
    s = 1 if y > 0 else -1
    rings = []
    for j in range(n + 1):
        t = t0 + (t1 - t0) * j / n
        rings.append([B(t, k0, y - s * 0.06), B(t, k1, y - s * 0.06), B(t, k1, y + s * h), B(t, k0, y + s * h)])
    solid(q, ch, rings)


def edgeband(q, ch, B, t0, t1, y, w, piece, lift, h=0.3, n=4):
    """A stripe along the outer edge, lying on the `segment` that runs over piece = (top, bottom) with that lift."""
    knots = [piece[0] + (piece[1] - piece[0]) * j / n for j in range(n + 1)]
    outer = [B(t, 1, 0, lift * j / n) for j, t in enumerate(knots)]
    rings = []
    for t in [t0] + [t for t in knots if t0 < t < t1] + [t1]:
        j = next(j for j in range(n) if t <= knots[j + 1] + 1e-9)
        p = outer[j].lerp(outer[j + 1], (t - knots[j]) / (knots[j + 1] - knots[j]))
        out = B.out(t)
        rings.append([p + SIDE * (y + dy) + out * k for dy, k in ((-w / 2, -0.1), (w / 2, -0.1), (w / 2, h), (-w / 2, h))])
    solid(q, ch, rings)


def clamps(q, path, r, gap=2.6):
    """V-bands all along a polished pipe, so that it is never bare for more than `gap` studs."""
    long = sum((b - a).length for a, b in zip(path, path[1:]))
    n = max(1, round(long / gap))
    for i in range(n):
        left = long * (i + 0.5) / n
        for a, b in zip(path, path[1:]):
            if left <= (b - a).length:
                collar(q, a.lerp(b, left / (b - a).length), b - a, r + 0.22, 0.55, "Detail" if i % 2 else "Hardware", 6)
                break
            left -= (b - a).length


def mount(q):
    """The round black bearing on the mech, and the drum the thigh turns on."""
    lathe(q, "Hardware", MOUNT + V(0.2, 0, 0), MOUNT + V(1.7, 0, 0), [(0, 2.9), (0.15, 3.35), (0.6, 3.35), (1, 2.4)], 14)
    lathe(q, "Accent", MOUNT + V(0.55, 0, 0), MOUNT + V(1.05, 0, 0), [(0, 3.45), (0.5, 3.7), (1, 3.45)], 14)
    lathe(q, "Accent", MOUNT, MOUNT + V(0.4, 0, 0), [(0, 2.0), (1, 2.3)], 14)
    lathe(q, "Primary", MOUNT - V(0.25, 0, 0), MOUNT + V(0.1, 0, 0), [(0, 1.1), (1, 1.3)], 14)
    for i in range(4):
        a = TAU * i / 4 + 0.7
        bolt(q, MOUNT + V(0.05, math.cos(a) * 1.75, math.sin(a) * 1.75), (-1, 0, 0), 0.3)
    drum(q, HIP, 3.5, 2.25, band=None)
    lathe(q, "Accent", HIP - SIDE * 0.45, HIP + SIDE * 0.45, [(0, 2.39), (1, 2.39)], 12)  # stays behind the bearing's face


def knee(q, half=4.7, r=2.7):
    drum(q, KNEE, half, r, "Primary", 4, band=True)
    for s in (1, -1):  # cobalt bands with flush bolts round the dark body
        collar(q, KNEE + SIDE * s * half * 0.56, SIDE, r + 0.2, 1.1, "Primary", 12)
        for a in (0.9, 2.0, 3.1, 4.2):
            out = V(math.cos(a), 0, math.sin(a))
            bolt(q, KNEE + SIDE * s * half * 0.56 + out * (r + 0.16), out, 0.34)


def knee_stub(q, half=3.2, r=2.2):
    lathe(q, "Hardware", KNEE - SIDE * half, KNEE + SIDE * half, [(0, r * 0.85), (0.1, r), (0.9, r), (1, r * 0.85)], 12)


def ankle_drum(q, half=2.9, r=2.0):
    drum(q, ANKLE, half, r, "Primary", 4, band=True)


def thigh_bone(q, rams=1.45, spring_ch="Secondary"):
    """A square bone from hip to knee with two coil-overs under it, on a bracket below the hip."""
    A = THIGH
    solid(q, "Hardware", [[A(u, n, y) for y, n in box(-1.0, -0.9, 1.0, 0.9, 0.3)] for u in (0.8, 13.0)])
    a, c = A(1.6, -2.6), A(11.0, -2.2)
    for u in (1.6, 11.0):
        solid(q, "Detail", [[A(u + du, n, y) for n, y in ((-0.2, -0.8), (-0.2, 0.8), (-2.7, 0.8), (-2.7, -0.8))] for du in (-0.55, 0.55)])
        rod(q, "Accent", A(u, -2.55 if u < 5 else -2.2, -2.3), A(u, -2.55 if u < 5 else -2.2, 2.3), 0.4, 6)
    for s in (1, -1):
        coilover(q, a + SIDE * s * rams, c + SIDE * s * rams, 0.75, 5, spring_ch, 8)


def fork(q, ch="Primary", line="Secondary", spread=1.75):
    """Two prongs side by side: cobalt covers with a white line over polished points with heat tint."""
    ankle_drum(q)
    A = POINT
    for s in (1, -1):
        y = s * spread
        ring_ = ((0.4, -0.9), (0.2, 1.5), (2.4, 1.9), (4.6, 0.9), (4.4, -0.7), (2.0, -1.4))
        solid(q, ch, [[A(u, n, y + dy) for u, n in ring_] for dy in (-0.62, 0.62)])
        solid(q, line, [[A(u, n, y + s * dy) for u, n in ((1.2, 0.3), (1.3, 0.9), (4.0, 0.55), (3.9, 0.05))] for dy in (0.55, 0.82)])
        for u, n in ((1.3, -0.6), (3.2, -0.5)):
            bolt(q, A(u, n, y + s * 0.62), SIDE * s, 0.3)
        lathe(q, "Hardware", A(3.9, 0, y), A(4.9, 0, y), [(0, 0.95), (1, 0.85)], 8)
        lathe(q, "Accent", A(4.3, 0, y), A(4.75, 0, y), [(0, 1.0), (0.5, 1.1), (1, 1.0)], 8)
        lathe(q, "Copper", A(4.8, 0, y), A(5.4, 0, y), [(0, 0.95), (1, 0.86)], 8)
        lathe(q, "Accent", A(5.35, 0, y), A(A.long, 0, y * 0.82), [(0, 0.66), (0.4, 0.5), (1, 0.05)], 8)
    rod(q, "Detail", A(2.8, -0.2, -spread), A(2.8, -0.2, spread), 0.55, 8)
    collar(q, A(2.8, -0.2), SIDE, 0.85, 0.7, "Accent", 8)


# ---------------------------------------------------------------- this leg


BLADE = Blade(
    [(-1.4, 11.8), (1.8, 12.4), (5.6, 9.0), (9.4, 3.0), (12.4, -3.8), (14.0, -10.8)],
    [(-1.8, 8.0), (0.2, 6.4), (2.4, 3.2), (4.8, -1.4), (7.4, -6.2), (10.4, -11.4)],
)


def thigh(q):
    mount(q)
    thigh_bone(q)
    knee_stub(q)
    A = THIGH
    for s in (1, -1):
        # two slabs side by side, each of two plates that lap
        for u0, ring_, y0, y1 in (
            (0, ((1.2, -0.5), (1.2, 2.2), (3.4, 3.7), (7.2, 3.9), (7.2, -0.5)), 1.3, 3.55),
            (1, ((6.7, -0.4), (6.7, 3.4), (9.6, 3.2), (12.2, 1.6), (11.6, -0.4)), 1.4, 3.3),
        ):
            solid(q, "Primary", [[A(u, n, s * y) for u, n in ring_] for y in (y0, y1)])
        for n0 in (1.55, 2.45):
            strip_ = ((2.2, n0), (2.2, n0 + 0.55), (7.0, n0 + 0.55), (7.0, n0))
            solid(q, "Secondary", [[A(u, n, s * y) for u, n in strip_] for y in (3.5, 3.73)])
        for u in (2.6, 4.4, 6.2):
            hole(q, face(A(u, 0.55, s * 3.55), A.d, A.n, SIDE * s), 0, 0, 0.0, 0.46)
        louvres(q, face(A(9.3, 1.3, s * 3.28), A.d, A.n, SIDE * s), 3.6, 2.6, 3, "Primary")
        # a white cap along the top of the slab
        solid(q, "Secondary", [[A(u, n, s * y) for u, n in ((3.6, 3.7), (6.6, 3.8), (6.6, 4.25), (3.6, 4.0))] for y in (1.9, 2.9)])
        anline(q, [A(1.0, -0.6, s * 2.5), A(4.0, -1.5, s * 2.9), A(8.6, -1.3, s * 2.9), A(12.0, -0.4, s * 2.4)], 0.28)
    # polished pipes in the gap on top
    for y in (-0.55, 0.55):
        clamps(q, pipe_(q, [A(1.0, 1.4, y), A(3.4, 2.4, y), A(8.0, 2.5, y), A(11.6, 1.5, y)], 0.45, every=0, sides=6), 0.45)
    for u in (4.0, 8.4):
        rod(q, "Detail", A(u, 1.6, -1.5), A(u, 1.6, 1.5), 0.4, 6)


def shin(q):
    B = BLADE
    knee(q)
    # the dark spine between the two plates
    solid(q, "Hardware", [[p + SIDE * y + n * k for y, k in box(-0.9, -0.8, 0.9, 0.8, 0.25)] for p, n in ((KNEE, V(0.8, 0, 0.6)), (B(0.45, 0.35), B.out(0.45)), (B(0.95, 0.4), B.out(0.95)))])
    # cross pins that hold the plates, with a collar
    for t, k in ((0.17, 0.55), (0.42, 0.5), (0.65, 0.5), (0.88, 0.5)):
        rod(q, "Detail", B(t, k, -2.6), B(t, k, 2.6), 0.6, 8)
        collar(q, B(t, k), SIDE, 0.95, 0.9, "Accent", 8)
        solid(q, "Detail", [[B(t + dt, j, y) for j, y in ((0.3, -0.45), (0.3, 0.45), (0.68, 0.45), (0.68, -0.45))] for dt in (-0.018, 0.018)])
    for s in (1, -1):
        # three plates that lap like a crab's shell
        for i, (t0, t1, y0, y1) in enumerate(((0.0, 0.36, 2.05, 4.35), (0.31, 0.69, 2.15, 4.2), (0.64, 1.0, 2.25, 4.0))):
            segment(q, "Primary", B, t0, t1, s * y0, s * y1, 0.55 if i < 2 else 0.0, 0.0, 1.0, 4)
            y = s * y1
            a, b = t0 + (0.06 if i == 0 else 0.07), t1 - 0.02
            band(q, "Secondary", B, a, b, 0.62, 0.74, y)
            band(q, "Secondary", B, a, b, 0.81, 0.91, y)
            edgeband(q, "Secondary" if i == 1 else "Accent", B, t0 + 0.08, t1 - 0.04, s * (y0 + y1) / 2, 0.9, (t0, t1), 0.55 if i < 2 else 0.0)
            for t in (t0 + 0.09, t1 - 0.04):
                bolt(q, B(t, 0.5, y), SIDE * s, 0.34)
                bolt(q, B(t, 1.0, s * (y0 + 0.45), 0.02 + 0.5 * (t - t0) / (t1 - t0) * (i < 2)), B.out(t), 0.3)
        for t in (0.1, 0.18, 0.26):  # drilled
            hole(q, B.flank(t, 0.3, s * 4.35), 0, 0, 0, 0.6)
        louvres(q, B.flank(0.5, 0.27, s * 4.18), 5.2, 2.5, 3, "Primary")
        for t in (0.76, 0.85, 0.93):
            hole(q, B.flank(t, 0.3, s * 4.0), 0, 0, 0, 0.48)
        # polished pipes along the outer side of the gap, ending in heat tint
        path = [B(0.1, 0.8, s * 0.95), B(0.35, 0.86, s * 1.0), B(0.6, 0.86, s * 1.05), B(0.8, 0.84, s * 1.1)]
        clamps(q, pipe_(q, path, 0.55, every=0, sides=6), 0.55)
        pipetip(q, path[-1], B.down(0.82), 2.4, 0.58, 8)
        anline(q, [KNEE + V(0.2, s * 1.7, -1.6), B(0.3, -0.04, s * 1.6), B(0.58, -0.08, s * 1.7), B(0.9, 0.2, s * 1.4)], 0.3)
    # a bolted steel vent on the end of each upper cover, the face that looks back at the hull
    for s in (1, -1):
        a, b = B(0, 1.0), B(0, 0.0)
        up, back = (a - b).normalized(), -B.down(0.02)
        back = (back - up * back.dot(up)).normalized()
        f = face(b.lerp(a, 0.67) + SIDE * s * 3.2, up.cross(back), up, back)
        plate(q, "Accent", f, 2.1, 2.5, 0.3, 0.45)
        for v in (-0.6, 0.0, 0.6):  # whole slots over the width of the plate
            strip(q, "Hardware", f, 0, v, 1.45, 0.26, 0.27, 0.12)
        for x in (-0.68, 0.68):
            for v in (-0.98, 0.98):
                bolt(q, f @ V(x, v, 0.28), back, 0.24, "Detail")
    # the big coil-over across the inside of the bend, on a yoke under the knee and one low on the spine
    a, c = V(0.4, 0, 2.8), V(8.4, 0, -10.0)
    coilover(q, a, c, 1.15)
    for p, to in ((a, V(0.4, 0, 6.0)), (c, B(0.86, 0.3))):
        for y in (1.0, -1.0):
            d = (to - p).normalized()
            w = d.cross(SIDE).normalized() * 0.65
            solid(q, "Detail", [[e + SIDE * (y + dy) + w * k for e, k in ((p - d * 0.6, -1), (p - d * 0.6, 1), (to, 1), (to, -1))] for dy in (-0.25, 0.25)])
    # the yoke that carries the ankle
    for s in (1, -1):
        solid(q, "Detail", [[V(x, s * y, z) for x, z in ((10.4, -9.8), (13.6, -9.8), (13.2, -13.2), (10.9, -13.2))] for y in (1.85, 2.7)])
        bolt(q, V(11.9, s * 2.7, -10.8), SIDE * s, 0.36)
    rod(q, "Accent", B(0.97, 0.5, -3.6), B(0.97, 0.5, 3.6), 0.55, 8)


def foot(q):
    fork(q)


def make(name, build_thigh, build_shin, build_foot):
    b = Remake(name, (30, 12, 40), PAINTS, MESHES)
    look3(b)
    build_thigh(b.node("keepthigh", soft=0))
    build_shin(b.node("keepshin", soft=0))
    build_foot(b.node("keepfoot", soft=0))
    return b


def build():
    return make("StreetSpiderLeg", thigh, shin, foot)
