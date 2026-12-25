"""Singularity: a spider leg that is one black ribbon with gold edges, wound around a shaft of violet light that falls into a small black hole.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). It uses the small pieces of ForbiddenSpiderLeg. The shapes that every mech carries are built low and clean into
`keep` nodes; the `trim` nodes hold what only shows close up."""

from kit.remake import *  # noqa: F403
from parts.ForbiddenSpiderLeg import (ANKLE, HIP, KNEE, MESHES, OUT, RISE, SHIN, SHINE, SIDE, TIP, V, WAY, Plate, bar, blend, bolt, bow, hexed,
    hoop_, hose, husk, lathe, line, lug_, make, panel, plate, ram, rear, ridge, ring_line, sheet, sized, skin, strip, talon, tint, tinted)

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#322e48",  # black violet steel
    Secondary="#43367a",  # night violet, the second layer
    Accent="#d6b06a",  # gold
    Gold="#d6b06a",
    Hardware="#0d0d12",
    Detail="#8480a0",
    Glow="#f3eaff",
)
GLOW = "#f3eaff"
PLAIN = 10400
SHADES = {"Glow": tinted(GLOW)}
DEEP, NIGHT, VIOLET, LILAC, HOT = (hexed(c) for c in ("#1d0f38", "#3a1a86", "#7a3cf0", "#bd98ff", "#f3eaff"))


def sky(at):
    """Violet clouds."""
    n = 0.45 + 0.9 * noise.noise(V(at) * 0.6) + 0.4 * noise.noise(V(at) * 1.6)
    return blend([DEEP, NIGHT, VIOLET, VIOLET, VIOLET, LILAC], n)


# ---------------------------------------------------------------- the ribbon

FROM, LONG, TURNS, START = -3.6, 24.6, 1.42, 0.25


def axis(s, f=0.0, y=0.0):
    """A point `s` studs down the shin from the knee, `f` in front of the bone."""
    return KNEE + SHIN * s + OUT * f + SIDE * y


class Ribbon:
    """`spot(t, v, h)` is a point on it: t from its upper end (0) to its lower one (1), v across it from -1 to 1, h over it."""

    TOP, RISE = 0.05, OUT * 13 - SHIN * 30 - SIDE * 13

    def turn(self, t):
        a = START + max(t, self.TOP) * TAU * TURNS
        return a, OUT * math.cos(a) + SIDE * math.sin(a)

    def wide(self, t):
        body = 3.2 * math.sin(math.pi * min(max(t * 0.9 + 0.075, 0.12), 1)) ** 0.62
        return body * min(1.0, max(0.02, (t + 0.088) / 0.1)) ** 0.75

    def middle(self, t):
        k = max(t, self.TOP)
        a = START + k * TAU * TURNS
        at = axis(FROM + k * LONG, 0.8 + math.cos(a) * (5.0 - 2.0 * k), math.sin(a) * (4.75 - 2.0 * k))
        return at + self.RISE * (self.TOP - t) if t < self.TOP else at  # the upper end stands up straight like a blade

    def spot(self, t, v, h=0.0):
        _, out = self.turn(t)
        return self.middle(t) + SHIN * v * self.wide(t) + out * h

    def way(self, t):
        return self.turn(t)[1]


RIBBON = Ribbon()


def segment(q, t, t0, t1, i, window=True, spike=False):
    """One plate of the ribbon. It is cut like an arrow and lies over the start of the next one."""
    rib = RIBBON
    span = t1 - t0
    arrow = 0.24 * span

    def at(f, v, h):
        return rib.spot(t0 + span * f + arrow * (1 - abs(v)), v * (0.93 + 0.1 * f), h + 0.42 * f - 0.05)

    fs = (0.0, 0.33, 0.67, 1.0)
    cut = ((-1.0, 0.0), (-0.74, 0.5), (0.0, 0.56), (0.74, 0.5), (1.0, 0.0), (0.72, -0.4), (0.0, -0.36), (-0.72, -0.4))
    q.loft("Primary", FLAT, [[tuple(at(f, v, h)) for v, h in cut] for f in fs])
    # Gold on both edges and along the arrow.
    for s in (1, -1):
        pts = [at(f, s * 0.98, 0.04) for f in fs]
        ridge(q, "Accent", pts, [(rib.way(t0 + span * f) + SHIN * s * 1.2).normalized() for f in fs], 0.17, 0.18, sink=0.16)
    vs = (-0.98, -0.72, 0.0, 0.72, 0.98)
    pts = [at(1.0, v, 0.04 if abs(v) > 0.9 else 0.5 if abs(v) > 0.5 else 0.56) for v in vs]
    ridge(q, "Accent", pts, [rib.way(t1)] * 5, 0.2, 0.18, sink=0.12)
    if window:
        # A window full of stars in a gold frame.
        shape = ((0.12, 0.0), (0.2, 0.5), (0.72, 0.5), (0.8, 0.0), (0.72, -0.5), (0.2, -0.5))
        edge = [at(f, v, 0.55) for f, v in shape]
        out = rib.way(t0 + span * 0.55)
        mid = at(0.46, 0, 0.68)
        half = [at(0.46 + (f - 0.46) * 0.5, v * 0.5, 0.67) for f, v in shape]
        with tint(sky):
            skin(q, "Glow", [[p + out * 0.1 for p in edge], half, [p.lerp(mid, 0.8) for p in half]], True)
        ridge(q, "Accent", edge, [out] * 6, 0.15, 0.26, True, sink=0.1)
        pane(t, lambda f, v: at(0.12 + 0.68 * f, v * 0.5 * min(1.0, f / 0.12, (1 - f) / 0.12), 0.84), out, i)
    # Close up: studs and small marks along the edges, and ribs on the inner face.
    for s in (1, -1):
        for k in range(9):
            f = 0.07 + 0.1 * k
            tt = t0 + span * f
            out = (rib.way(tt) + SHIN * s * 0.5).normalized()
            if k % 4 == 0:
                bolt(t, at(f, s * 0.86, 0.3), out, 0.14, "Accent")
            else:
                strip(t, "Accent", [at(f, s * 0.9, 0.24), at(f, s * (0.82 if k % 2 else 0.78), 0.4)], [out] * 2, 0.09, 0.08)
        for f in (0.15, 0.32, 0.5, 0.68, 0.85) if window else ():
            strip(t, "Detail", [at(f, s * 0.12, -0.37), at(f, s * 0.66, -0.39)], [-rib.way(t0 + span * f)] * 2, 0.1, 0.12)
            bolt(t, at(f, s * 0.74, -0.36), -rib.way(t0 + span * f), 0.13, "Accent")
    # The light runs along its inner face.
    with tint(LILAC):
        ridge(q, "Glow", [at(f, 0, -0.36) for f in (0.0, 0.5, 1.0)], [-rib.way(t0 + span * f) for f in (0.0, 0.5, 1.0)], 0.22, 0.14, sink=0.05)
    if spike:
        p, out = at(0.97, 0, 0.5), rib.way(t1)
        d = (at(1.0, 0, 0) - at(0.7, 0, 0)).normalized()
        talon(q, [p - d * 0.8, p + out * 0.75 + d * 0.3, p + out * 1.15 + d * 1.5], 0.42, "Accent", "Accent", 4, 1)


def pane(t, spot, out, seed, rows=9):
    """What a window shows close up: finer clouds, and stars."""
    out = V(out)
    grid = [[spot(k / rows, v) for v in (-0.97, -0.5, 0, 0.5, 0.97)] for k in range(rows + 1)]
    with tint(lambda p: blend([DEEP, NIGHT, NIGHT, VIOLET, VIOLET, LILAC], 0.42 + 0.9 * noise.noise(V(p) * 0.5) + 0.5 * noise.noise(V(p) * 1.5))):
        sheet(t, "Glow", grid)
    dice = random.Random(seed)
    with tint(HOT):
        for _ in range(34):
            p = spot(dice.uniform(0.12, 0.88), dice.uniform(-0.8, 0.8)) + out * 0.06
            if min((p - g).length for row in grid for g in row) > 0.25:  # or it would light up the glass too
                bolt(t, p, out, dice.choice((0.04, 0.05, 0.06, 0.1)), "Glow")


# ---------------------------------------------------------------- the light and the hole

HOLE = axis(10.4, 0.9)


def ball(q, ch, c, r, sides=12, rows=7):
    rings = [[tuple(V(c) + V(math.sin(b) * math.cos(TAU * i / sides), math.sin(b) * math.sin(TAU * i / sides), math.cos(b)) * r) for i in range(sides)] for b in (math.pi * (k + 0.35) / (rows - 0.3) for k in range(rows))]
    q.loft(ch, FLAT, rings)


def circle(q, ch, c, normal, r0, r1, high, sides=20, tone=None):
    """A flat ring around a point, with sharp inner and outer edges."""
    c, normal = V(c), V(normal).normalized()
    u = normal.orthogonal().normalized()
    v = normal.cross(u)
    rings = []
    for i in range(sides):
        o = u * math.cos(TAU * i / sides) + v * math.sin(TAU * i / sides)
        rings.append([tuple(c + o * r + normal * h) for r, h in ((r0, 0), ((r0 + r1) / 2, high), (r1, 0), ((r0 + r1) / 2, -high))])
    q.loft(ch, FLAT, rings, False)


def hole(q, t):
    """The singularity: a black ball in two bright rings, a tilted disc of light that falls into it, and a gold hoop that holds it."""
    ball(q, "Hardware", HOLE, 1.85)
    with tint(HOT):
        circle(q, "Glow", HOLE, SIDE, 1.88, 2.16, 0.16, 18)
    with tint(VIOLET):
        circle(q, "Glow", HOLE, SIDE, 2.16, 2.56, 0.12, 18)
    tilt = (SHIN + SIDE * 0.32 + OUT * 0.15).normalized()
    with tint(lambda p: blend([HOT, LILAC, VIOLET, NIGHT], ((p - HOLE).length - 1.9) / 1.35)):
        circle(q, "Glow", HOLE, tilt, 1.9, 3.15, 0.14, 18)
        for k in range(3):  # bands in the disc, close up
            u = tilt.orthogonal().normalized()
            v = tilt.cross(u)
            for j in range(4):
                a0 = TAU * (j / 4 + k * 0.09)
                pts = [HOLE + (u * math.cos(a0 + w * 0.16) + v * math.sin(a0 + w * 0.16)) * (3.25 + 0.12 * k - w * 0.11) + tilt * (0.18 + 0.1 * k) for w in range(11)]
                strip(t, "Glow", pts, [tilt] * 11, 0.07, 0.05, ends=0.2)
                strip(t, "Glow", [p - tilt * 2 * (0.18 + 0.1 * k) for p in pts], [-tilt] * 11, 0.07, 0.05, ends=0.2)
    # The hoop, with marks on it.
    circle(q, "Gold", HOLE, SIDE, 2.72, 3.08, 0.26, 18)
    for i in range(16):
        w = TAU * (i + 0.5) / 16
        o = OUT * math.cos(w) + SHIN * math.sin(w)
        bar(q if i % 4 == 2 else t, "Gold", HOLE + o * 2.85 + SIDE * 0.0, HOLE + o * (3.35 if i % 2 else 3.5), 0.12, 0.12, True)


def shaft(q, t):
    """The light: a column that gets thin toward the hole from both sides, with bright strands around it."""
    for s0, s1, r0, r1 in ((2.2, 8.7, 1.2, 0.4), (21.4, 12.1, 0.95, 0.4)):
        at = lambda k, s0=s0, s1=s1: axis(s0 + (s1 - s0) * k, 0.9)
        n = 6
        with tint(sky):
            pipe(q, "Glow", [at(k / n) for k in range(n + 1)], lambda k, r0=r0, r1=r1: r1 + (r0 - r1) * (1 - k) ** 1.4, 7, 1)
        for j in range(5):
            fat = j < 2
            m = 14 if fat else 26
            pts = []
            for k in range(m + 1):
                u = k / m
                a = TAU * (j / 2 + 1.5 * u) if fat else TAU * (j / 3 - 2.2 * u)
                r = (r1 + (r0 - r1) * (1 - u) ** 1.4) * (1.1 if fat else 1.22) + 0.05
                pts.append(at(u) + (OUT * math.cos(a) + SIDE * math.sin(a)) * r)
            with tint(HOT if fat else LILAC):
                pipe(q if fat else t, "Glow", pts, lambda u, fat=fat: (0.13 if fat else 0.09) * (1 - 0.4 * u), 3 if fat else 5, 1)


def cup(q, t, s, way, r):
    """What the light comes out of: a black cup with a gold lip and fins."""
    c, d = axis(s, 0.9), SHIN * way
    lathe(q, "Hardware", c - d * 1.0, c + d * 0.7, [(0, r * 0.7), (0.25, r * 1.1), (0.8, r * 1.25), (1, r * 1.25)], 10)
    husk(q, "Accent", c + d * 0.5, c + d * 0.95, [(0, r * 1.2), (0.3, r * 1.4), (1, r * 1.3), (1, r * 0.98), (0, r * 0.98)], 10)
    for i in range(12):
        w = TAU * i / 12
        o = OUT * math.cos(w) + SIDE * math.sin(w)
        bar(t, "Detail", c - d * 0.7 + o * r * 1.05, c + d * 0.4 + o * r * 1.28, 0.12, 0.12, True)


BACK = line([axis(1.4, -0.8), axis(4.6, -1.35), axis(7.6, -2.6), axis(10.4, -3.25), axis(13.2, -2.6), axis(16.2, -1.35), axis(21.6, -0.5)], 6)


def spine(q, t):
    """The bone: black links on a bow around the hole, with gold keys, and light between them. Hoops hold the column of light."""
    pipe(q, "Hardware", [BACK(k / 12)[0] for k in range(13)], 0.62, 4, 1)
    n = 9
    for i in range(n):
        u = (i + 0.5) / n
        c, d = BACK(u)
        m = d.cross(SIDE).normalized()
        w, h, x = 1.15 - 0.2 * u, 0.95, 0.92
        q.loft("Hardware", FLAT, [[tuple(c + d * a + SIDE * y * w * k + m * z * h * k) for y, z in box(-1, -1, 1, 1, 0.35)] for a, k in ((-x, 0.84), (x * 0.4, 1.0), (x, 0.9))])
        for s in (1, -1):
            f = face(c + SIDE * s * w * 0.97, d, m, SIDE * s)
            shape = [(-0.78, 0), (-0.3, -0.72), (0.8, -0.55), (0.5, 0), (0.8, 0.55), (-0.3, 0.72)]
            skin(q, "Accent", [[f @ V(a * 1.08, b * 1.12, 0.0) for a, b in shape], [f @ V(a, b, 0.14) for a, b in shape]], True)
            skin(q, "Primary", [[f @ V(a * 0.8, b * 0.78, 0.1) for a, b in shape], [f @ V(a * 0.72, b * 0.7, 0.3) for a, b in shape]], True)
            bolt(t, f @ V(-0.1, 0, 0.3), SIDE * s, 0.15, "Accent")
        bar(q, "Accent", c - m * h * 0.9 - d * 0.35, c - m * (h + 0.22) - d * 0.35, 0.5, 0.3, True) if i % 2 else None
        if i < n - 1:
            g, e = BACK((i + 1) / n)
            with tint(VIOLET):
                bar(q, "Glow", g - e * 0.3, g + e * 0.3, 0.74, 0.7)
    for s, r in ((4.6, 1.4), (16.4, 1.05)):  # a black and gold hoop around the light, on a foot on the spine
        c = axis(s, 0.9)
        hoop_(q, "Hardware", c, SHIN, r, r, 0.4, 0.4, 12)
        hoop_(q, "Accent", c, SHIN, r + 0.32, r + 0.32, 0.2, 0.24, 12)
        bar(q, "Hardware", axis(s, -1.3), axis(s, 0.75 - r), 0.55, 0.55)


def lens(q, t, c, out, r):
    """The end of a joint: violet light behind a gold wheel with a black hub."""
    c, out = V(c), V(out).normalized()
    u = V(0, 0, 1)
    v = out.cross(u)
    husk(q, "Accent", c - out * 0.1, c + out * 0.4, [(0, r), (0.75, r * 0.98), (1, r * 0.92), (0.6, r * 0.8), (0.2, r * 0.8)], 12)
    with tint(lambda p: blend([LILAC, VIOLET, NIGHT, DEEP], ((p - c).length / r - 0.35) / 0.42)):
        husk(q, "Glow", c - out * 0.1, c + out * 0.1, [(0, r * 0.84), (1, r * 0.84), (1, r * 0.4)], 12)
    husk(q, "Hardware", c, c + out * 0.62, [(0, r * 0.46), (0.7, r * 0.46), (1, r * 0.34)], 6, True)
    husk(q, "Accent", c + out * 0.55, c + out * 0.8, [(0, r * 0.2), (1, r * 0.16)], 6, True)
    for i in range(6):
        w = TAU * i / 6
        o = u * math.cos(w) + v * math.sin(w)
        bar(q, "Hardware", c + o * r * 0.36 + out * 0.2, c + o * r * 0.84 + out * 0.2, 0.3, 0.3)
        strip(t, "Accent", [c + o * r * k + out * 0.36 for k in (0.44, 0.6, 0.78)], [out] * 3, 0.12, 0.08)
        bolt(t, c + o * r * 0.32 + out * 0.6, out, 0.1, "Accent")
        for j in (-1, 0, 1):
            e = u * math.cos(w + TAU / 12 + j * 0.16) + v * math.sin(w + TAU / 12 + j * 0.16)
            bar(t, "Accent", c + e * r * 0.82 + out * 0.2, c + e * r * (0.66 if j == 0 else 0.72) + out * 0.2, 0.08, 0.1, True)
            bolt(t, c + e * r * 0.93 + out * 0.36, out, 0.08, "Detail")


def joint(q, t, c, r, half, sides=12):
    """A joint across the leg: a black drum with bands and gold lines, and a lens on both ends."""
    c = V(c)
    lathe(q, "Hardware", c - SIDE * half, c + SIDE * half, [(0, r * 0.9), (1, r * 0.9)], sides)
    for s in (1, -1):
        f = c + SIDE * s * half * 0.68
        husk(q, "Primary", f - SIDE * half * 0.26, f + SIDE * half * 0.26, [(0, r * 0.88), (0.12, r * 1.06), (0.88, r * 1.06), (1, r * 0.88)], sides)
        ring_line(q, "Accent", f, SIDE, r * 1.05, 0.3, 0.13, sides)
        lens(q, t, c + SIDE * s * half, SIDE * s, r * 0.96)
        for i in range(16):
            w = TAU * i / 16
            o = V(math.cos(w), 0, math.sin(w))
            strip(t, "Detail" if i % 4 else "Accent", [c + o * r * 0.87 + SIDE * s * half * k for k in (0.12, 0.38)], [o, o], 0.22, 0.24)
            for k in (-0.17, 0.17):
                bolt(t, f + o * r * 1.02 + SIDE * half * k, o, 0.1, "Accent")
    with tint(VIOLET):
        ring_line(q, "Glow", c, SIDE, r * 0.88, 0.5, 0.14, sides)


def shin(q, t):
    joint(q, t, KNEE, 2.6, 3.3)
    spine(q, t)
    cup(q, t, 2.3, 1, 1.25)
    cup(q, t, 21.0, -1, 1.0)
    shaft(q, t)
    hole(q, t)
    n = 11
    for i in range(n):
        t0, t1 = -0.085 + 1.03 * i / n, -0.085 + 1.03 * (i + 1.06) / n
        segment(q, t, t0, t1, i, 0 < i < n - 1, abs(math.sin(RIBBON.turn(t1)[0])) < 0.7 and 0 < i < n - 1)
    # What carries the ribbon: stays from the knee, the spine, the gold hoop and the cuff.
    for a, tt in ((KNEE + SIDE * 2.6 + V(0.6, 0, 1.2), 0.075), (axis(5.2, -1.4), 0.315), (HOLE + OUT * 2.8, 0.625), (axis(18.4, -0.2), 0.86)):
        b = RIBBON.spot(tt, 0, -0.3)
        d = (b - a).normalized()
        husk(q, "Hardware", a, b, [(0, 0.55), (1, 0.55)], 6)
        husk(q, "Accent", b - d * 0.55, b - d * 0.05, [(0, 0.62), (0.4, 0.95), (1, 0.95)], 6)
        husk(q, "Detail", a.lerp(b, 0.3) - d * 0.2, a.lerp(b, 0.3) + d * 0.2, [(0, 0.7), (1, 0.7)], 6, True)
    a, b = KNEE + V(-0.8, 0, -3.1), BACK(0.72)[0] - OUT * 1.75
    lug_(q, t, KNEE + V(-0.3, 0, -1.6), a, 0.6)
    lug_(q, t, BACK(0.74)[0], b, 0.6)
    for k in (1, -1):
        ram(q, t, a + SIDE * k * 1.55, b + SIDE * k * 1.55, 0.55, ring="Accent")
    for k in (1, -1):  # cables along the bone
        hose(t, t, [BACK(u)[0] + SIDE * k * 0.75 + OUT * 1.1 for u in (0.04, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95)], 0.22)
        hose(t, t, [BACK(u)[0] + SIDE * k * 0.45 - OUT * 1.15 for u in (0.12, 0.3, 0.5, 0.68)], 0.2)
    # A cuff over the ankle.
    c = ANKLE - SHIN * 2.5
    hoop_(q, "Primary", c, SHIN, 1.2, 1.25, 0.8, 0.55, 10)
    hoop_(q, "Accent", c, SHIN, 1.7, 1.75, 0.24, 0.2, 10)
    bar(q, "Hardware", c, ANKLE, 0.8, 0.8)


KEELED = ((0.0, 0.0, 1.0), (0.42, 0.52, 0.72), (0.76, 0.98, 0.16), (1.0, 0.92, -0.4))


def thigh(q, t):
    rear(q, t, "Accent")
    joint(q, t, HIP, 2.0, 3.4, 10)
    bar(q, "Hardware", HIP, KNEE, 1.05, 1.0)
    path = line([HIP + WAY * u + RISE * h for u, h in ((-0.4, 0.8), (3.4, 1.6), (7.4, 1.8), (11.8, 0.7))])
    sizes = [(1.9, 1.7), (2.8, 2.5), (2.8, 2.5), (1.9, 1.5)]
    # The light inside, with strands around it.
    with tint(sky):
        pipe(q, "Glow", [path(k / 6)[0] + RISE * 0.5 for k in range(7)], lambda k: 0.7 + 1.0 * math.sin(math.pi * k), 7, 1)
    for t0, t1 in ((0.04, 0.31), (0.36, 0.63), (0.68, 0.93)):
        # Bands that are wound around it at a slant, like the ribbon.
        s = Plate(path, sizes, t0, t1, lift=(0.35, 0.75), grow=(0.92, 1.12), peak=0.1, tuck=0.05, cut=KEELED, slant=0.2)
        plate(q, t, s, line_=None, lip=0.15)
        for k in (1, -1):
            shape = [(0.2, 0.2), (0.24, 0.56), (0.72, 0.62), (0.8, 0.4), (0.72, 0.16)]
            edge = [s.over(f, k * u, 0.02) for f, u in shape]
            mid = s.over(0.48, k * 0.4, 0.14)
            out = s.out(0.5, k * 0.4)
            with tint(sky):
                skin(q, "Glow", [[p + out * 0.1 for p in edge], [s.over(0.48 + (f - 0.48) * 0.5, k * (0.4 + (u - 0.4) * 0.5), 0.15) for f, u in shape]], True)
            ridge(q, "Accent", edge, [out] * 5, 0.15, 0.28, True, sink=0.1)

            def glass(f, v, s=s, k=k):
                g = 0.21 + 0.58 * f
                low = 0.2 - 0.04 * (g - 0.2) / 0.52 if g < 0.72 else 0.16 + (g - 0.72) * 3
                high = 0.2 + (g - 0.2) * 9 if g < 0.24 else 0.56 + (g - 0.24) / 8 if g < 0.72 else 0.62 - (g - 0.72) * 2.75
                return s.over(g, k * (low + (high - low) * (v + 1) / 2), 0.24)

            pane(t, glass, out, int(t0 * 100) + k, 7)
            panel(q, t, s, 0.16, 0.84, k * 0.7, k * 0.95, high=0.2, stud="Accent")
        ridge(q, "Accent", [s.over(f, 0, 0.0) for f in (0.0, 0.5, 1.0)], [s.out(f, 0) for f in (0.0, 0.5, 1.0)], 0.2, 0.24, sink=0.1)
    a, b = HIP + V(1.8, 0, -2.9), KNEE - WAY * 4.2 - RISE * 2.1
    lug_(q, t, HIP + V(1.0, 0, -0.8), a, 0.6)
    lug_(q, t, KNEE - WAY * 3.9, b, 0.6)
    for k in (1, -1):
        ram(q, t, a + SIDE * k * 1.3, b + SIDE * k * 1.3, 0.55, ring="Accent")
        hose(q, t, [HIP + V(0.9, k * 2.6, -1.7), HIP + V(4.2, k * 2.4, -0.9), HIP + V(7.6, k * 1.9, 1.6), KNEE - WAY * 2.6 + SIDE * k * 1.3], 0.3)
    for i in range(3):  # armor on the sides of the bone
        c = HIP + WAY * (3.3 + 2.35 * i)
        for k in (1, -1):
            f = face(c + SIDE * k * 1.05, WAY, RISE, SIDE * k)
            shape = [(-0.95, -0.85), (0.6, -0.85), (1.0, 0.0), (0.6, 0.85), (-0.95, 0.85), (-0.55, 0.0)]
            skin(q, "Accent", [[f @ V(a, b, -0.1) for a, b in shape], [f @ V(a, b, 0.2) for a, b in shape]], True)
            skin(q, "Primary", [[f @ V(a * 0.84, b * 0.82, 0.15) for a, b in shape], [f @ V(a * 0.76, b * 0.72, 0.38) for a, b in shape]], True)
            for a, b in ((-0.5, 0.4), (-0.5, -0.4), (0.5, 0.0)):
                bolt(t, f @ V(a, b, 0.38), SIDE * k, 0.13, "Accent")
        bar(q, "Detail", c - WAY * 0.4 - RISE * 1.0, c + WAY * 0.4 - RISE * 1.0, 0.8, 0.3, True)


def foot(q, t):
    """The ribbon wound tight into one point: three blades that turn around the last of the light."""
    joint(q, t, ANKLE, 1.8, 2.8, 10)
    path = line([ANKLE + SHIN * 0.6, ANKLE + (TIP - ANKLE) * 0.42 + OUT * 0.35, TIP], 8)
    n = 9

    def ring_(u, k=1.0):
        c, d = path(u)
        m = d.cross(SIDE).normalized()
        r = (1.85 + 1.5 * u) * (1 - u) ** 0.8 + 0.04
        pts = []
        for i in range(6):
            a = TAU * i / 6 + u * TAU * 0.45
            pts.append(c + (SIDE * math.cos(a) * 0.95 + m * math.sin(a)) * r * k * (1.0 if i % 2 == 0 else 0.5))
        return pts

    us = [k / n for k in range(n + 1)]
    q.loft("Primary", FLAT, [[tuple(p) for p in ring_(u)] for u in us])
    for i in (0, 2, 4):
        pts = [ring_(u, 1.0)[i] for u in us]
        ridge(q, "Accent", pts, [(p - path(u)[0]).normalized() for p, u in zip(pts, us)], [0.22 * (1 - u) + 0.05 for u in us], 0.24, sink=0.14)
        pts = [ring_(u, 1.0)[i + 1] for u in us[:-2]]
        with tint(lambda p: blend([HOT, LILAC, VIOLET], (p - ANKLE).length / 7)):
            ridge(q, "Glow", pts, [(p - path(u)[0]).normalized() for p, u in zip(pts, us)], [0.26 * (1 - u) + 0.05 for u in us[:-2]], 0.2, sink=0.05)
        for u in (0.3, 0.42, 0.54, 0.66):  # gold barbs from the edge toward the light
            for j in (-1, 1):
                a, b, e = ring_(u)[i], ring_(u)[(i + j) % 6], ring_(min(u + 0.09, 1))[(i + j) % 6]
                n_ = ((a + b) / 2 - path(u)[0]).normalized()
                strip(t, "Accent", [a.lerp(b, 0.16) + n_ * 0.03, a.lerp(b, 0.4).lerp(e, 0.4) + n_ * 0.03], [n_] * 2, 0.1, 0.1)
    c, d = path(0.12)
    hoop_(q, "Hardware", c, d, 1.75, 1.75, 0.4, 0.34, 10)
    hoop_(q, "Accent", c, d, 2.0, 2.0, 0.22, 0.24, 10)


def build():
    return make("ForbiddenSpiderLeg3", PAINTS, SHINE, thigh, shin, foot)
