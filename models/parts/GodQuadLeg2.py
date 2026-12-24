"""Daybreak: a four-legged mech's leg that is one great white and gold arc over a yellow light, from high over the knee down to
its point, with the golden rays of a rising sun that hang around it.

The arc of blocks follows the voussoirs of a stone arch, the leg follows the scorpion of the reference sheet (photo by Paisley
Scotland, CC BY) and the walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.ColossusQuadLeg2 import (
    ANKLE, FRONT, HIP, KNEE, RISE, SHIN, TIP, WAY, V, Xv, Yv, Zv, bar, bolt_, drum, inside, on, root, thigh_at, under_thigh,
)
from parts.GodQuadLeg import bands, beam, finish, point, shades

GRADE = "God"
PAINTS = dict(
    Primary="#f4efe2",  # dawn white
    Secondary="#c0303a",  # dawn red
    Accent="#e8a81e",  # gold
    Hardware="#171a22",
    Detail="#b4bac6",
    Glow="#ffe55c",  # pale bright yellow: light, not paint
)
GLOW = "#ffe55c"
PLAIN = 10300
MESHES = __import__("parts.ColossusQuadLeg2", fromlist=["MESHES"]).MESHES
SHADES = shades()


class Path:
    """A curve in the plane of the leg. `at(s, n, y)` is the spot s studs along it, n studs out from it and y to the side."""

    def __init__(self, points):
        self.points = [V((q.x, 0, q.z)) for q in points]
        self.marks = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.marks.append(self.marks[-1] + (b - a).length)
        self.long = self.marks[-1]

    def way(self, s):
        a, b = self.pos(s - 0.7), self.pos(s + 0.7)
        return (b - a).normalized()

    def pos(self, s):
        i = 0
        while i < len(self.points) - 2 and s > self.marks[i + 1]:
            i += 1
        a, b = self.points[i], self.points[i + 1]
        return a + (b - a) * ((s - self.marks[i]) / (self.marks[i + 1] - self.marks[i]))

    def out(self, s):
        t = self.way(s)
        return V((-t.z, 0, t.x))

    def at(self, s, n=0.0, y=0.0):
        return self.pos(s) + self.out(s) * n + Yv * y


def lengthwise(q, ch, path, s0, s1, shape, taper, step=1.6, ends=0.3):
    """A loft along the path. `shape` is [(n, y)] of the cross section, which `taper(s)` scales. Its two ends are chamfered."""
    count = max(int((s1 - s0) / step), 1)
    spots = [(s0, 0.9)] + [(s0 + ends + (s1 - s0 - 2 * ends) * i / count, 1.0) for i in range(count + 1)] + [(s1, 0.9)]
    q.loft(ch, FLAT, [[tuple(path.at(s, n * taper(s) * k, y * taper(s) * k)) for n, y in shape] for s, k in spots])


def lit_band(p, path, s0, s1, taper, n0, n1, half):
    lengthwise(p.far, "Glow", path, s0, s1, [(n0, -half * 0.6), (n0, half * 0.6), ((n0 + n1) / 2, half), (n1, half * 0.6), (n1, -half * 0.6), ((n0 + n1) / 2, -half)], taper, 2.2, 0.6)
    # Clamps around the light, so that no stretch of it is bare from below: a white one, then a dark one.
    count = int((s1 - s0) / 2.8)
    mid = (n0 + n1) / 2
    for i in range(count):
        s = s0 + (s1 - s0) * (i + 0.5) / count
        cage = [(n0 - 0.3, -half * 0.66), (n0 - 0.3, half * 0.66), (mid, half + 0.3), (n1 - 0.2, half * 0.7), (n1 - 0.2, -half * 0.7), (mid, -half - 0.3)]
        lengthwise(p.far, "Hardware" if i % 2 else "Accent", path, s - 0.35, s + 0.35, cage, taper, 1.0, 0.15)
        for y in (-0.3, 0.3):
            bolt_(p.trim, path.at(s, (n0 - 0.3) * taper(s), y * half * taper(s)), -path.out(s), 0.25)


def voussoir(p, path, s0, s1, taper, half=4.9, high=2.3):
    """One stone of the arc: white, with golden rims at both ends, a red field in a golden frame on its back and a sun on each flank."""
    k = p.far
    mid = (s0 + s1) / 2
    lengthwise(k, "Primary", path, s0, s1, [(-0.1, -half * 0.86), (-0.1, half * 0.86), (high * 0.55, half), (high, half * 0.62), (high, -half * 0.62), (high * 0.55, -half)], taper)
    w = taper(mid)
    for s in (s0 + 0.45, s1 - 0.45):
        f = taper(s)
        ring = [(high * 0.55, -half - 0.05), (high + 0.1, -half * 0.63), (high + 0.1, half * 0.63), (high * 0.55, half + 0.05), (-0.2, half * 0.88)]
        pipe(k, "Accent", [path.at(s, n * f, y * f) for n, y in ring], 0.34, 4, 1)
        pipe(k, "Accent", [path.at(s, n * f, y * f) for n, y in ((-0.2, -half * 0.88), ring[0])], 0.34, 4, 1)
    for ch, inset, wide, lift in (("Accent", 1.1, 0.5, 0.2), ("Secondary", 1.5, 0.36, 0.42)):
        lengthwise(k, ch, path, s0 + inset, s1 - inset, [(high / w * w - 0.2, -half * wide), (high - 0.2, half * wide), (high + lift / w, half * wide * 0.85), (high + lift / w, -half * wide * 0.85)], taper, 2.2, 0.2)
    # A golden diamond in the red field.
    a = path.at(mid, high * w + 0.3)
    d, out = path.way(mid), path.out(mid)
    reach = min((s1 - s0) / 2 - 1.6, 1.2)
    k.loft("Accent", FLAT, [[tuple(a + d * x * f + Yv * y * f + out * h) for x, y in ((reach, 0), (0, 1.0), (-reach, 0), (0, -1.0))] for h, f in ((0, 1.0), (0.5, 0.6))])
    for s in (-1, 1):
        c = path.at(mid, high * 0.45 * w, s * half * w * 0.93)
        spun(k, "Accent", c, c + Yv * s * 0.75, [(0, 1.0 * w), (0.55, 0.9 * w), (1, 0.45 * w)], 6)
        spun(p.trim, "Secondary", c + Yv * s * 0.6, c + Yv * s * 1.0, [(0, 0.34), (1, 0.18)], 6)
        for i in range(6):
            an = TAU * i / 6
            bolt_(p.trim, c + d * math.cos(an) * 1.35 * w + out * math.sin(an) * 1.0 * w + Yv * s * 0.1, Yv * s, 0.2)
        for t in (s0 + 1.1, s1 - 1.1):
            bolt_(p.trim, path.at(t, (high + 0.05) * w, s * half * w * 0.56), path.out(t), 0.28)


def rails(p, path, s0, s1, taper, y, n=-1.3):
    """A slim golden arc on each side of the light, with a white line on it."""
    k = p.far
    for s in (-1, 1):
        lengthwise(k, "Accent", path, s0, s1, [(n - 0.6, s * y - 0.4), (n - 0.6, s * y + 0.4), (n + 0.6, s * y + 0.4), (n + 0.6, s * y - 0.4)], lambda t: 0.45 + 0.55 * taper(t), 2.4)
        count = int((s1 - s0) / 3.0)
        for i in range(count):
            t = s0 + 1.4 + (s1 - s0 - 2.8) * i / max(count - 1, 1)
            f = 0.45 + 0.55 * taper(t)
            c = path.at(t, n * f, s * (y + 0.3) * f)
            spun(k, "Primary", c, c + Yv * s * 0.5 * f, [(0, 0.42), (1, 0.28)], 4)
            spun(p.trim, "Detail", c + Yv * s * 0.4 * f, c + Yv * s * 0.75 * f, [(0, 0.2), (1, 0.14)], 6)


def cross(p, path, s, taper, y, n=-1.3):
    """The axle that carries both rails and the light."""
    f = 0.45 + 0.55 * taper(s)
    a = path.at(s, n * f)
    bar(p, a - Yv * y * f, a + Yv * y * f, 0.5, "Detail")
    d = path.way(s)
    spun(p.far, "Hardware", a - d * 0.5, a + d * 0.5, [(0, 1.9 * taper(s)), (1, 1.9 * taper(s))], 6)


# The great arc: around the knee from the side of the mech, and on down the shin to the point.
RADIUS = 9.0
FIRST, LAST = math.radians(142), math.atan2(FRONT.z, FRONT.x)
ARC = Path([KNEE + V((math.cos(a), 0, math.sin(a))) * RADIUS for a in (FIRST + (LAST - FIRST) * i / 24 for i in range(25))]
           + [on(t, h) for t, h in ((4.0, 10.5), (8.0, 10.6), (12.0, 9.7), (16.0, 7.9), (20.0, 5.3), (23.6, 2.6))])


def thick(s):
    u = s / ARC.long
    for (a, x), (b, y) in (((0, 0.62), (0.2, 1.0)), ((0.2, 1.0), (0.55, 1.0)), ((0.55, 1.0), (1.0, 0.5))):
        if u <= b:
            return x + (y - x) * max(u - a, 0) / (b - a)
    return 0.5


def strut(p, t):
    """A rod from the bone up into the light of the arc, with a golden collar every few studs and a socket where it goes in."""
    foot_ = on(t, 0.0)
    way = on(t, 1.0) - foot_
    shin_way = on(t + 1.0, 0.0) - foot_
    # The spot of the arc straight out from the bone.
    s = min((ARC.long * i / 600 for i in range(300, 601)), key=lambda s: abs((ARC.pos(s) - foot_).dot(shin_way)))
    reach = (ARC.pos(s) - foot_).dot(way)
    face = reach - 2.6 * thick(s)  # the underside of the light and its clamps
    bar(p, foot_, foot_ + way * (reach - 1.0 * thick(s)), 0.7)
    for h, r, half in [(face, 1.25, 0.6)] + [(face * i / math.ceil(face / 3.0), 1.05, 0.42) for i in range(1, math.ceil(face / 3.0))]:
        c = foot_ + way * h
        spun(p.far, "Accent", c - way * half, c + way * half, [(0, r), (1, r)], 6)


def shin(p):
    drum(p, KNEE, 2.8, 6.3)
    bands(p, KNEE, 2.85, ((2.1, 0.9, "Secondary"), (4.3, 1.2, "Accent")))
    inside(p, plate="Primary", cap="Accent")
    k = p.far
    lit_band(p, ARC, 0.4, ARC.long - 0.4, thick, -2.5, 0.2, 3.3)
    count = 7
    step = (ARC.long - 0.6) / count
    for i in range(count):
        voussoir(p, ARC, 0.3 + step * i + 0.45, 0.3 + step * (i + 1) - 0.45, thick)
    rails(p, ARC, 0.6, ARC.long - 0.2, thick, 6.6)
    for i in (0, 2, 4, 6):
        cross(p, ARC, 0.3 + step * i + step / 2, thick, 6.6)
    # The rays of the sun: golden points that hang in the air over the gaps between the stones, each on a ray of light.
    for i in range(1, 5):
        s = 0.3 + step * i
        base, out = ARC.at(s), ARC.out(s)
        w = thick(s)
        most = (21.4 - base.z) / out.z if out.z > 0.2 else 9.0
        far = min(most, 8.8 if i < 3 else 10.6)
        near = min(3.7 * w, far - 3.0)
        beam(p, base + out * 0.0, base + out * near, 0.4)
        d = ARC.way(s)
        shape = [(near + 0.1, 0.5), (near + 0.9, 1.4), (far, 0.06)]
        k.loft("Accent", FLAT, [[tuple(base + out * n + d * x * wide + Yv * y * wide) for x, y in ((1, 0), (0, 0.6), (-1, 0), (0, -0.6))] for n, wide in shape])
        for side in (-1, 1):
            pipe(p.trim, "Primary", [base + out * n + Yv * side * wide * 0.6 for n, wide in ((near + 0.9, 1.45), (far - 0.6, 0.3))], 0.2, 4, 1)
    # The orb of the rising sun at the upper end of the arc.
    a, d = ARC.at(0.6, -0.8), ARC.way(0.6)
    spun(k, "Accent", a + d * 0.3, a - d * 0.9, [(0, 2.4), (0.6, 2.6), (1, 1.8)], 6)
    spun(k, "Glow", a - d * 0.8, a - d * 2.0, [(0, 1.5), (0.45, 1.6), (1, 0.4)], 8)
    for i in range(6):
        an = TAU * i / 6
        out = Yv * math.cos(an) + ARC.out(0.6) * math.sin(an)
        spun(k, "Accent", a + out * 2.2, a + out * 3.2 - d * 0.9, [(0, 0.45), (1, 0.06)], 4)
    # Spokes from the knee and struts from the bone that carry the arc.
    for s in (1.2, 7.4, 13.8, 20.0):
        e = ARC.at(s, -1.8)
        way = (e - KNEE).normalized()
        a = KNEE + way * 2.2
        spun(k, "Hardware", a, e, [(0, 0.85), (1, 0.75)], 6)
        for t in (0.35, 0.75):
            c = a.lerp(e, t)
            spun(k, "Accent", c - way * 0.45, c + way * 0.45, [(0, 1.15), (1, 1.15)], 6)
    for t in (7.0, 14.0, 20.0):
        strut(p, t)


def thigh(p):
    root(p)
    under_thigh(p)
    path = Path([thigh_at(t, h) for t, h in ((3.2, 1.4), (5.4, 2.5), (8.2, 3.2), (11.0, 3.3), (13.8, 2.9), (16.4, 1.9))])
    w = lambda s: 0.8 + 0.2 * math.sin(math.pi * min(max(s / path.long, 0), 1))
    lit_band(p, path, 0.2, path.long - 0.2, w, -2.4, 0.2, 2.7)
    step = path.long / 2
    for i in range(2):
        voussoir(p, path, step * i + 0.4, step * (i + 1) - 0.4, w, 4.3, 1.9)
    rails(p, path, 0.2, path.long - 0.2, w, 5.6)
    for s in (step * 0.5, step * 1.5):
        cross(p, path, s, w, 5.6)
        e = path.at(s, -2.0)
        spun(p.far, "Hardware", thigh_at((e - HIP).dot(WAY), 0.0), e, [(0, 0.8), (1, 0.7)], 6)
    # A small ray of the sun over the middle of the thigh.
    c, out = path.at(step, 0.0), path.out(step)
    beam(p, c, c + out * 2.4, 0.35)
    k = p.far
    d = path.way(step)
    k.loft("Accent", FLAT, [[tuple(c + out * n + d * x * wide + Yv * y * wide) for x, y in ((1, 0), (0, 0.6), (-1, 0), (0, -0.6))] for n, wide in ((2.5, 0.6), (3.2, 1.1), (5.6, 0.06))])


def foot(p):
    point(p)


def build():
    return finish("GodQuadLeg2", PAINTS, thigh, shin, foot)
