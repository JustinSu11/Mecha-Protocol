"""Open Hand: an arched spider leg of ivory and sage leaves over mint light, with two hands of leaves at the knee that cup a
floating pearl.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "God"
PLAIN = 10450
PAINTS = dict(
    Primary="#f0e9d4",  # ivory
    Secondary="#6f9577",  # sage
    Accent="#cda34e",  # gold
    Gold="#cda34e",
    Hardware="#17191c",
    Detail="#565d63",
    Glow="#4df0c0",
)
GLOW = "#4df0c0"
MESHES = meshes()

LEAF = ((0.0, 0.22), (0.16, 0.75), (0.42, 1.0), (0.74, 0.68), (1.0, 0.05))


class Blade:
    """A leaf or a feather: a thick blade with a ridge, from `base` to `tip`, that faces `normal` and bulges by `bend`."""

    def __init__(self, base, tip, wide, normal, bend=0.0, th=0.34, shape=LEAF):
        self.base, self.d = V(base), V(tip) - V(base)
        way = self.d.normalized()
        n = V(normal) - way * V(normal).dot(way)
        self.n, self.w = n.normalized(), way.cross(n).normalized()
        self.wide, self.bend, self.th, self.shape = wide, bend, th, shape

    def half(self, t):
        for (a, u), (b, v) in zip(self.shape, self.shape[1:]):
            if t <= b:
                return self.wide * (u + (v - u) * (t - a) / (b - a))
        return self.wide * self.shape[-1][1]

    def at(self, t, u=0.0, up=0.0):
        """`t` along, `u` across from -1 to 1, `up` out of the face."""
        return self.base + self.d * t + self.n * (self.bend * math.sin(math.pi * t) + up) + self.w * (u * self.half(t))

    def ring(self, t):
        th = self.th * (1.0 if t < 0.8 else 0.75)
        return [self.at(t, -1), self.at(t, -0.55, th * 0.9), self.at(t, 0, th * 1.35), self.at(t, 0.55, th * 0.9),
                self.at(t, 1), self.at(t, 0, -th * 0.9)]

    def body(self, q, ch, end=None, split=0.64):
        ts = [t for t, _ in self.shape]
        if not end:
            solid(q, ch, [self.ring(t) for t in ts])
            return
        solid(q, ch, [self.ring(t) for t in ts if t < split - 0.02] + [self.ring(split)])
        solid(q, end, [self.ring(split)] + [self.ring(t) for t in ts if t > split + 0.02])

    def rib(self, q, ch="Accent", t0=0.04, t1=0.7, r=0.19, back=True):
        """The midrib, on the face and on the back."""
        pipe(q, ch, [self.at(t, 0, self.th * 1.35 + r * 0.5) for t in (t0, (t0 + t1) / 2, t1)], r, 3, 1)
        if back:
            pipe(q, ch, [self.at(t, 0, -self.th * 0.9 - r * 0.5) for t in (t0, (t0 + t1) / 2, t1)], r, 3, 1)

    def veins(self, q, ch="Accent", spots=(0.2, 0.36, 0.52), r=0.1):
        for t in spots:
            for s in (-1, 1):
                for side, up in ((1, self.th * 1.25), (-1, -self.th * 0.8)):
                    pipe(q, ch, [self.at(t, 0, up + side * 0.1), self.at(t + 0.07, s * 0.45, up * 0.82 + side * 0.12),
                                 self.at(t + 0.16, s * 0.86, up * 0.3 + side * 0.1)], r, 5, 2)


class Leaf(Blade):
    """A leaf whose veins lie on the blade and end well inside its rim."""

    def veins(self, q, ch="Accent", spots=(0.2, 0.36, 0.52), r=0.1):
        for t in spots:
            for s in (-1, 1):
                for side, heights in ((1, (1.35, 1.06, 0.68)), (-1, (-0.9, -0.58, -0.31))):
                    pipe(q, ch, [self.at(t + f, s * u, self.th * h + side * 0.02)
                                 for f, u, h in zip((0.0, 0.06, 0.12), (0.0, 0.36, 0.64), heights)], r, 5, 2)


def rams(k, m, a, b, r):
    """A hydraulic ram with a gold gland at each end of its barrel. Fewer pieces than the Warlord's, for the far model."""
    a, b = V(a), V(b)
    d = b - a
    mid, u = a + d * 0.57, d.normalized()
    lathe(k, "Hardware", a, mid, [(0, r * 0.7), (0.05, r), (0.95, r), (1, r * 0.8)], 6)
    lathe(k, "Detail", mid - u * 0.15, b, [(0, r * 0.58), (1, r * 0.58)], 6)
    for p, s in ((a + d * 0.2, 1.3), (mid - u * 0.3, 1.36), (a + d * 0.39, 1.18)):
        lathe(k, "Accent", p - u * 0.28, p + u * 0.28, [(0, r * s), (1, r * s)], 6)
    for e in (a, b):
        lathe(k, "Hardware", e - SIDE * r * 1.25, e + SIDE * r * 1.25, [(0, r), (1, r)], 6)
        for s in (-1, 1):
            bolt(m, e + SIDE * s * r * 1.2, SIDE * s, r * 0.55, "Detail")


def jewel(q, m, at, way, r=0.5):
    """A gold setting with a drop of light in it."""
    at, way = V(at), V(way).normalized()
    lathe(q, "Accent", at - way * 0.3, at + way * 0.32, [(0, r), (0.6, r), (1, r * 0.75)], 8)
    lathe(q, "Glow", at + way * 0.2, at + way * 0.6, [(0, r * 0.6), (1, r * 0.2)], 6)
    u = way.orthogonal().normalized()
    for i in range(6):
        a = TAU * i / 6
        rivet_(m, at + (u * math.cos(a) + way.cross(u) * math.sin(a)) * r * 0.82 + way * 0.22, way, r * 0.16)


ARCH = Way([th(2.9, 0.4), th(8.0, 1.6), th(15.0, 1.8), th(21.4, 0.4)], [(1.6, 1.4)] * 4, CROWN)
FLOW = Way([P(3.4, 12.4), P(7.6, 5.8), P(10.6, -0.6), P(11.8, -7.4)], [(1.6, 1.2)] * 4, FRONT)


def stream(k, m, path, t0, t1, drop):
    """The mint light under the leaves: a ribbon on its bed, held by gold clips."""
    pts = [path.at(t0 + (t1 - t0) * i / 5) - path.up(t0 + (t1 - t0) * i / 5) * drop for i in range(6)]
    pipe(k, "Glow", pts, 0.95, 8, 2)
    for i in (1, 2, 4):
        d = (pts[i + 1] - pts[i - 1]).normalized()
        lathe(k, "Accent", pts[i] - d * 0.28, pts[i] + d * 0.28, [(0, 1.14), (1, 1.14)], 6)
        for s in (-1, 1):
            rivet_(m, pts[i] + SIDE * s * 1.1, SIDE * s, 0.24)


def segment(k, m, path, t0, t1, i):
    """One crab segment: an ivory leaf on the back, a sage leaf with an ivory one on it on each flank."""
    span = t1 - t0
    top = Leaf(path.at(t0) + path.up(t0) * 0.7, path.at(t1 + span * 0.25) + path.up(t1) * 2.15, 1.85, path.up((t0 + t1) / 2), 0.55, 0.36)
    top.body(k, "Primary", "Secondary", 0.66)
    top.rib(k, back=False)
    top.veins(m, "Secondary")
    for s in (-1, 1):
        base = path.at(t0 - 0.02) + SIDE * s * 1.45 + path.up(t0) * 0.45
        tip = path.at(t1 + span * 0.28) + SIDE * s * (2.3 + 0.12 * (i % 2)) - path.up(t1) * 0.75
        low = Leaf(base, tip, 1.75, SIDE * s + path.up(t0) * 0.1, 0.45, 0.32)
        low.body(k, "Secondary")
        low.rib(k, "Primary", 0.55, 0.9, 0.17, False)
        low.veins(m, "Primary", (0.55, 0.68))
        high = Leaf(base + SIDE * s * 0.62 + path.up(t0) * 0.45, base.lerp(tip, 0.72) + SIDE * s * 0.85 + path.up(t1) * 0.75, 1.05, SIDE * s, 0.35, 0.3)
        high.body(k, "Primary")
        high.rib(k if i % 2 == 0 else m, "Accent", 0.05, 0.75, 0.16, False)
        high.veins(m, "Secondary")
        jewel(m, m, base + SIDE * s * 1.15 + path.up(t0) * 0.1, SIDE * s, 0.52)


def thigh(k, m):
    mount(k, m, "Primary")
    beam(k, m, th(2.0), th(19.7), 0.95, 1.0)
    stream(k, m, ARCH, 0.02, 0.9, 0.55)
    for i, t in enumerate((0.04, 0.25, 0.46, 0.67)):
        segment(k, m, ARCH, t, t + 0.2, i)
    a, b = th(3.6, -2.7), th(17.2, -3.6)
    for s in (-1, 1):
        rams(k, m, a + SIDE * s * 1.3, b + SIDE * s * 1.3, 0.6)
        hose(k, m, [th(2.6, -0.8, s * 2.1), th(7.0, -1.3, s * 2.0), th(12.0, -0.9, s * 1.7), th(16.0, -1.3, s * 1.9), th(19.0, -0.6, s * 1.6)], 0.28)
    for p, q_ in ((th(3.6), a), (th(17.2), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Accent", q_ - SIDE * 2.2, q_ + SIDE * 2.2, 0.34, 6)
    for t in (7.4, 12.6):  # small leaves that hang inside the bend
        for s in (-1, 1):
            leaf = Leaf(th(t, -0.6, s * 0.95), th(t + 2.6, -3.2, s * 1.0), 0.8, SIDE * s, 0.2, 0.3)
            leaf.body(k, "Secondary")
            leaf.rib(m, r=0.14, back=False)


PEARL = V((1.4, 0, 18.15))


def hand(k, m, s):
    """An open hand of leaves on one side of the knee: a cupped palm, four long fingers that curve in over the pearl, and a thumb
    that stands off toward the front."""
    palm = Leaf(KNEE + V((-0.3, s * 3.3, -2.2)), KNEE + V((0.1, s * 3.55, 2.05)), 2.5, SIDE * s, 0.55, 0.45,
                 ((0.0, 0.45), (0.2, 0.82), (0.55, 1.0), (0.82, 0.96), (1.0, 0.7)))
    palm.body(k, "Primary")
    jewel(k, m, KNEE + V((-0.1, s * 4.5, -0.1)), SIDE * s, 0.95)
    fingers = (  # root, knuckle and tip, in the side view from the knee, with y out from the middle
        ((1.55, 3.5, 1.2), (3.7, 3.55, 3.5), (3.4, 2.0, 5.6), 0.8),
        ((0.8, 3.7, 2.2), (2.2, 3.75, 4.8), (1.8, 1.9, 6.45), 0.85),
        ((-1.0, 3.7, 2.2), (-2.4, 3.75, 4.7), (-2.0, 1.9, 6.4), 0.85),
        ((-1.8, 3.5, 1.3), (-4.1, 3.55, 3.4), (-3.9, 2.1, 5.5), 0.75),
        ((2.0, 3.4, -0.5), (4.4, 3.8, -0.1), (5.9, 3.0, 1.9), 0.85),
    )
    for i, (r, mid, end, wide) in enumerate(fingers):
        root, mid, end = (KNEE + V((x, s * y, z)) for x, y, z in (r, mid, end))
        first = Leaf(root, mid + (mid - root) * 0.1, wide, SIDE * s, 0.15, 0.42, ((0.0, 0.8), (0.25, 0.92), (0.6, 0.82), (0.85, 0.86), (1.0, 0.5)))
        first.body(k, "Primary")
        first.rib(k, "Accent", 0.15, 0.8, 0.16, False)
        tip = Leaf(mid, end, wide * 0.95, SIDE * s, 0.35, 0.36, ((0.0, 0.6), (0.25, 0.98), (0.55, 0.82), (0.82, 0.46), (1.0, 0.06)))
        tip.body(k, "Secondary")
        tip.rib(k, "Accent", 0.1, 0.75, 0.15, False)
        tip.veins(m, "Primary", (0.2, 0.42))
        n = (mid - root).normalized()
        for at, w in ((root + n * 0.55, wide * 0.95), (mid, wide * 0.9)):
            lathe(k, "Accent", at - n * 0.25, at + n * 0.25, [(0, w), (1, w)], 6)
        rivet_(m, mid + SIDE * s * wide * 0.95, SIDE * s, 0.22)
    lip_ = [palm.at(t, u, 0.2) for t, u in ((0.1, -0.95), (0.5, -1.0), (0.82, -0.9))]
    pipe(k, "Accent", lip_, 0.18, 4, 1)
    pipe(k, "Accent", [palm.at(t, u, 0.2) for t, u in ((0.1, 0.95), (0.5, 1.0), (0.82, 0.9))], 0.18, 4, 1)
    for t, u in ((0.18, 0.0), (0.82, -0.45), (0.82, 0.45), (0.45, -0.7), (0.45, 0.7)):
        rivet_(m, palm.at(t, u, 0.6), SIDE * s, 0.24)


def pearl(k, m):
    lathe(k, "Glow", PEARL - V((0, 0, 1.55)), PEARL + V((0, 0, 1.55)), [(0, 0.3), (0.12, 1.05), (0.3, 1.45), (0.5, 1.58), (0.7, 1.45), (0.88, 1.05), (1, 0.3)], 14)
    for i in range(4):  # a cage of four gold leaf ribs around it, which meet over its crown: a cross from above
        a = TAU * (i + 0.5) / 4
        out, across_ = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        rings = []
        for deg, wide in ((-66, 0.2), (-22, 0.52), (26, 0.52), (84, 0.18)):
            e = math.radians(deg)
            way = out * math.cos(e) + V((0, 0, math.sin(e)))
            at = PEARL + out * 1.56 * math.cos(e) + V((0, 0, 1.56 * math.sin(e)))
            rings.append([at + across_ * wide, at + way * 0.36, at - across_ * wide, at - way * 0.12])
        solid(k, "Accent", rings)
    top = PEARL + V((0, 0, 1.6))  # the crown: a gold collar with a bright bud in it
    lathe(k, "Accent", top - V((0, 0, 0.1)), top + V((0, 0, 0.45)), [(0, 0.82), (0.6, 0.72), (1, 0.55)], 6)
    lathe(k, "Glow", top + V((0, 0, 0.3)), top + V((0, 0, 0.95)), [(0, 0.45), (0.6, 0.32), (1, 0.06)], 5)
    lathe(k, "Accent", V((1.4, 0, 15.9)), V((1.4, 0, 16.7)), [(0, 0.5), (1, 1.1)], 10)
    lathe(k, "Glow", V((1.4, 0, 14.6)), V((1.4, 0, 16.1)), [(0, 0.55), (1, 0.3)], 8)


def shin(k, m):
    drum(k, m, KNEE, 2.6, 3.1, "Secondary")
    hand(k, m, 1)
    hand(k, m, -1)
    pearl(k, m)
    beam(k, m, sh(1.0), sh(21.6), 0.8, 0.9)
    stream(k, m, FLOW, 0.1, 0.98, 0.5)
    for i, t in enumerate((0.13, 0.33, 0.53, 0.73)):
        segment(k, m, FLOW, t, t + 0.19, i)
    for s_t, t in ((5.6, 0.23), (10.4, 0.45), (15.0, 0.66), (19.6, 0.88)):
        p, q_ = FLOW.at(t) - FLOW.up(t) * 0.6, sh(s_t)
        beam(k, m, q_, p, 0.4, 0.45)
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        rams(k, m, a + SIDE * s * 1.2, b + SIDE * s * 1.2, 0.52)
        hose(k, m, [sh(1.2, -0.6, s * 2.3), sh(6.0, -0.9, s * 1.9), sh(12.0, -0.4, s * 1.7), sh(18.0, -0.9, s * 1.5), sh(21.4, -0.2, s * 1.1)], 0.26)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.45, 0.6)
        rod(k, "Accent", q_ - SIDE * 1.9, q_ + SIDE * 1.9, 0.3, 6)


def foot(k, m):
    """A closed bud around one sharp point."""
    drum(k, m, ANKLE, 1.95, 2.3, "Primary")
    u = (TIP - ANKLE).normalized()
    pts = horn(k, "Hardware", [ANKLE, ANKLE.lerp(TIP, 0.5) + V((0.2, 0, 0)), TIP], (1.2, 0.85, 0.05), 6, 4)
    for t, r in ((0.2, 1.55), (0.78, 0.78)):
        band(k, pts, t, r, "Accent", 0.6, 8)
    front = Leaf(ANKLE + V((1.0, 0, -0.3)), ANKLE.lerp(TIP, 0.9) + V((0.45, 0, 0)), 1.25, V((1, 0, 0.2)), 0.8, 0.36)
    front.body(k, "Primary", "Secondary", 0.66)
    front.rib(k, back=False)
    front.veins(m, "Secondary")
    for s in (-1, 1):
        low = Leaf(ANKLE + V((0, s * 1.5, -0.2)), ANKLE.lerp(TIP, 0.82) + SIDE * s * 0.35, 1.5, SIDE * s, 0.75, 0.32)
        low.body(k, "Secondary")
        low.rib(k, "Primary", 0.5, 0.85, 0.16, False)
        low.veins(m, "Primary", (0.5, 0.64))
        high = Leaf(ANKLE + V((0.35, s * 2.2, -0.9)), ANKLE.lerp(TIP, 0.56) + V((0.2, s * 1.5, 0)), 0.85, SIDE * s, 0.4, 0.3)
        high.body(k, "Primary")
        high.rib(k, r=0.15, back=False)
        jewel(k, m, ANKLE + SIDE * s * 2.6, SIDE * s, 0.7)
    lathe(k, "Glow", ANKLE.lerp(TIP, 0.84), ANKLE.lerp(TIP, 0.89), [(0, 0.62), (1, 0.5)], 8)


def build():
    b = make("GodArchSpiderLeg2", PAINTS, thigh, shin, foot)
    b.shine = dict(Primary=(0.15, 0.3), Secondary=(0.25, 0.3), Accent=(0.85, 0.28), Gold=(0.85, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    return b
