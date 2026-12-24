"""Siege Tower: a four-legged mech's leg with a thigh of two heavy cylinders, a slab block over the knee on two bare rams, and one
enormous stepped tower of iron over the ankle point.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5).

The other two Siege four-legged legs use the small pieces of this one."""

from kit.kit import inset
from kit.remake import face
from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}
PLAIN = 9500

HIP, KNEE, ANKLE, TIP = V(-20, 0, 0), V(-2.14, 0, 7.88), V(13.1, 0, -13.2), V(14.9, 0, -21.5)
HUB = V(-17.19, 0, 0)  # where the thigh turns on its mount
YY = V(0, 1, 0)


def old(x, z, y=0.0):
    """A point of today's side view, in the numbers of the old kit."""
    return V(x * 43 / 60 - 17.19, y * 43 / 60, z * 43 / 60)


# ---------------------------------------------------------------- small pieces


class Path:
    """A run in the leg's side view, straight or bent: t along it, h out of it (away from the mech), y across."""

    def __init__(self, *pts):
        self.p = [Vector(p) for p in pts]
        self.s = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self.length = self.s[-1]

    def seg(self, t):
        i = 0
        while i < len(self.p) - 2 and t > self.s[i + 1]:
            i += 1
        return i

    def u(self, t):
        i = self.seg(t)
        d = (self.p[i + 1] - self.p[i]).normalized()
        # at a bend the cut goes half way
        for j, k in ((i, i - 1), (i + 1, i + 1)):
            if 0 < j < len(self.p) - 1 and abs(t - self.s[j]) < 0.05:
                d = (d + (self.p[k + 1] - self.p[k]).normalized()).normalized()
        return d

    def n(self, t):
        u = self.u(t)
        return V(-u.z, 0, u.x)

    def __call__(self, t, h=0.0, y=0.0):
        i = self.seg(t)
        d = (self.p[i + 1] - self.p[i]).normalized()
        return self.p[i] + d * (t - self.s[i]) + self.n(t) * h + YY * y

    def side(self, t, h, w, s):
        """A frame on the flank at y = s * w, x along the run, y out of it."""
        return frame(self(t, h, s * w), -self.u(t) * s, self.n(t))

    def top(self, t, h, y=0.0):
        """A frame on the outer face, x along the run, y across."""
        return frame(self(t, h, y), self.u(t), YY)

    def under(self, t, h, y=0.0):
        return frame(self(t, h, y), YY, self.u(t))


def out_(f):
    return (f.to_3x3() @ V(0, 0, 1)).normalized()


def rivet(q, at, way, r=0.45, ch="Accent"):
    """The huge domed rivet of the grade."""
    at, n = Vector(at), Vector(way).normalized()
    spun(q, ch, at - n * 0.08, at + n * r * 0.9, [(0, r), (1, r * 0.55)], 5)


def pane(q, ch, f, pts, th=0.4, c=0.14, z=0.0):
    """A slab with cut edges, drawn on a face."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    rings = [[(p.x, p.y, z - 0.05) for p in e], [(p.x, p.y, z + th - c) for p in e], [(p.x, p.y, z + th) for p in t]]
    q.loft(ch, f, rings)


def rect(w, h, cut=0.5, x=0.0, y=0.0):
    a, b, c, d = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    return [(a + cut, b), (c - cut, b), (c, b + cut), (c, d - cut), (c - cut, d), (a + cut, d), (a, d - cut), (a, b + cut)]


def step_(w, h, s=0.5, x=0.0, y=0.0):
    """A slab outline with a stepped notch in two corners."""
    a, b, c, d = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    return [(a + s, b), (c, b), (c, d - s), (c - s, d - s), (c - s, d), (a, d), (a, b + s), (a + s, b + s)]


def beam(q, ch, a, b, w, d=None, up=YY):
    """A strut with cut corners from a to b: half width w across, half depth d."""
    a, b = Vector(a), Vector(b)
    d = d or w
    f = along(a, b, up)
    L = (b - a).length
    c = min(w, d) * 0.3
    o = [(-d + c, -w), (d - c, -w), (d, -w + c), (d, w - c), (d - c, w), (-d + c, w), (-d, w - c), (-d, -w + c)]
    q.loft(ch, f, [[(x, y, z) for x, y in o] for z in (0, L)])


def shell_(q, ch, ax, sts, c=1.0, end=0.4):
    """An armor block along the run with cut corners and cut ends. sts: (t, half width, low, high)."""
    rings = []
    full = [(sts[0][0], *sts[0][1:], 1)] + [(sts[0][0] + end, *sts[0][1:], 0)]
    full += [(*s, 0) for s in sts[1:-1]]
    full += [(sts[-1][0] - end, *sts[-1][1:], 0), (*sts[-1], 1)]
    for t, w, lo, hi, k in full:
        w, lo, hi = w - k * end * 0.8, lo + k * end * 0.8, hi - k * end * 0.8
        sec = [(-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c), (-w, lo + c)]
        rings.append([ax(t, h, y) for y, h in sec])
    q.loft(ch, FLAT, rings)


def keyblock_(q, f, w, h, d=0.45, ch="Accent", bolt="Detail"):
    """A keyed block that locks a band: a dovetail with one rivet."""
    pts = [(-w, -h), (-w * 0.36, -h * 0.6), (w * 0.36, -h * 0.6), (w, -h), (w, h), (w * 0.36, h * 0.6), (-w * 0.36, h * 0.6), (-w, h)]
    q.slab(ch, f, pts, d, 0.1)
    rivet(q, f @ V(0, 0, d), out_(f), h * 0.42, bolt)


def layers(q, f, w, h, ch="Secondary", top="Primary", z=0.0, r=0.45, keys=0):
    """Slab armor in two stepped layers with huge rivets."""
    pane(q, ch, f, step_(w, h, min(w, h) * 0.2), 0.5, 0.16, z)
    pane(q, top, f, rect(w * 0.56, h * 0.52, min(w, h) * 0.1), 0.34, 0.1, z + 0.5)
    n = out_(f)
    for x, y in ((-w / 2 + 0.7, h / 2 - 0.7), (w / 2 - 0.7, -h / 2 + 0.7)):
        rivet(q, f @ V(x, y, z + 0.5), n, r)
    rivet(q, f @ V(0, 0, z + 0.84), n, r, "Accent")


def tube(q, ch, a, b, r, n=8):
    spun(q, ch, a, b, [(0, r), (1, r)], n)


def collar(q, at, way, r, ch="Accent", long=0.9, n=8):
    n = min(n, 9)
    at, way = Vector(at), Vector(way).normalized()
    spun(q, ch, at - way * long / 2, at + way * long / 2, [(0, r * 0.9), (0.2, r), (0.8, r), (1, r * 0.9)], n)


def absorber_(q, a, b, r=0.8, spring="Accent", body="Secondary"):
    """A heavy shock absorber: fat sleeve, bright rod, three spring rings and an eye on each end."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.5)
    spun(q, body, a, m, [(0, r), (1, r)], 10)
    collar(q, a.lerp(b, 0.12), u, r * 1.3, "Hardware", 0.8, 8)
    spun(q, "Detail", m, b, [(0, r * 0.55), (1, r * 0.55)], 8)
    for t in (0.52, 0.7):
        collar(q, a.lerp(b, t), u, r * 1.35, spring, 0.7, 8)
    collar(q, a.lerp(b, 0.89), u, r * 1.05, "Hardware", 0.8, 8)
    for e in (a, b):
        spun(q, "Hardware", e - YY * r * 1.2, e + YY * r * 1.2, [(0, r * 0.9), (1, r * 0.9)], 8)


def hose(q, pts, r=0.45, every=2.8, ch="Hardware"):
    path = pipe(q, ch, [Vector(p) for p in pts], r, 5, 1)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        collar(q, e + d * 0.4, d, r * 1.7, "Detail", 1.0, 6)
    gone = 0.0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.6:
            gone = 0.0
            collar(q, b, b - a, r * 1.55, "Secondary", 0.6, 6)


def disc(q, at, half, r, cap="Secondary", bolts=5, sides=12):
    """A joint across the leg: a grooved black drum, an iron keyed ring and an oxblood hub on both sides."""
    at = Vector(at)
    spun(q, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.88), (0.08, r), (0.27, r), (0.3, r * 0.82), (0.7, r * 0.82), (0.73, r), (0.92, r), (1, r * 0.88)], sides)
    for s in (-1, 1):
        e = at + YY * s * half
        spun(q, cap, e - YY * s * 0.1, e + YY * s * 0.5, [(0, r * 0.86), (0.6, r * 0.86), (1, r * 0.72)], sides)
        spun(q, "Primary", e + YY * s * 0.45, e + YY * s * 0.95, [(0, r * 0.5), (1, r * 0.42)], 10)
        spun(q, "Accent", e + YY * s * 0.9, e + YY * s * 1.3, [(0, r * 0.24), (1, r * 0.17)], 6)
        for i in range(bolts):
            a = TAU * i / bolts + 0.3
            rivet(q, e + V(math.cos(a) * r * 0.66, s * 0.48, math.sin(a) * r * 0.66), YY * s, min(0.42, r * 0.15))


def mount(q):
    """The round black bearing on the mech with its iron flange, and the drum the thigh turns on."""
    X = V(1, 0, 0)
    spun(q, "Hardware", HIP + X * 0.3, HIP + X * 2.2, [(0, 3.3), (0.15, 3.9), (0.6, 3.9), (1, 3.0)], 16)
    spun(q, "Secondary", HIP + X * 0.9, HIP + X * 1.6, [(0, 4.2), (0.2, 4.4), (0.8, 4.4), (1, 4.2)], 16)
    for i in range(6):
        a = TAU * i / 6 + 0.4
        rivet(q, HIP + V(1.58, math.cos(a) * 3.75, math.sin(a) * 3.75), X, 0.38)
        rivet(q, HIP + V(0.92, math.cos(a) * 3.75, math.sin(a) * 3.75), -X, 0.38)
    spun(q, "Detail", HIP + X * 0.15, HIP + X * 0.4, [(0, 1.5), (1, 1.8)], 14)
    spun(q, "Accent", HIP, HIP + X * 0.3, [(0, 0.7), (1, 0.7)], 8)
    spun(q, "Secondary", HIP + X * 0.1, HIP + X * 0.45, [(0, 3.0), (1, 3.0)], 12)
    disc(q, HUB, 3.2, 2.7)


def bolts2(q, pts, way, r=0.4, ch="Accent"):
    for p in pts:
        rivet(q, p, way, r, ch)


def spike_foot(q, plate="Secondary"):
    """The ankle drum and one iron spike under a stepped collar, with a slab greave on the outer face and both flanks."""
    disc(q, ANKLE, 2.9, 2.45, "Secondary", 4, 12)
    ax = Path(ANKLE, TIP)
    L = ax.length
    spun(q, "Hardware", ax(0.6), ax(L), [(0, 1.7), (0.2, 1.7), (0.23, 2.2), (0.33, 2.2), (0.36, 1.6), (0.6, 1.45), (1, 0.1)], 10)
    collar(q, ax(2.4), ax.u(0), 2.5, "Accent", 0.6, 12)
    collar(q, ax(5.6), ax.u(0), 1.9, "Detail", 0.55, 10)
    shell_(q, "Primary", ax, [(0.8, 2.3, 0.9, 2.9), (2.8, 2.6, 0.9, 3.4), (4.4, 1.6, 0.6, 2.3), (5.2, 0.9, 0.5, 1.7)], 0.5, 0.3)
    f = ax.top(2.6, 3.34)
    pane(q, plate, f, [(-1.7, -1.7), (0.3, -1.4), (1.7, -0.5), (1.7, 0.5), (0.3, 1.4), (-1.7, 1.7)], 0.45, 0.14)
    bolts2(q, [f @ V(-1.2, -0.8, 0.45), f @ V(-1.2, 0.8, 0.45), f @ V(1.0, 0, 0.45)], out_(f), 0.45)
    for s in (-1, 1):
        f = ax.side(2.7, 1.9, 2.4, s)
        u = 1 if s < 0 else -1
        pts = [(u * x, y) for x, y in ((-1.8, -1.2), (0.2, -1.4), (1.8, -0.2), (0.6, 1.2), (-1.8, 1.3))]
        pane(q, plate, f, pts if u > 0 else pts[::-1], 0.45, 0.14)
        bolts2(q, [f @ V(-u * 1.2, 0, 0.45), f @ V(u * 0.5, -0.1, 0.45)], YY * s, 0.42)


# ---------------------------------------------------------------- this leg


T = Path(HUB, KNEE)


def thigh(q):
    """Two big cylinders drive the knee, between two heavy crossblocks."""
    mount(q)
    beam(q, "Hardware", T(1.5), T(16.6), 1.3, 1.25)
    for y in (-2.15, 2.15):
        a, b = T(2.6, 2.9, y), T(14.0, 2.75, y)
        m = a.lerp(b, 0.62)
        spun(q, "Secondary", a, m, [(0, 1.75), (1, 1.75)], 12)
        for t, ch, r in ((0.2, "Primary", 2.02), (0.45, "Accent", 1.92), (0.62, "Primary", 2.1)):
            collar(q, a.lerp(b, t), b - a, r, ch, 0.9, 12)
        spun(q, "Detail", m, b, [(0, 1.05), (1, 1.05)], 10)
        collar(q, a.lerp(b, 0.82), b - a, 1.4, "Hardware", 1.1, 10)
    # the crossblocks, stepped, with a key block on each flank
    for t, w in ((2.3, 4.4), (14.0, 4.5)):
        shell_(q, "Primary", T, [(t - 1.35, w - 0.4, -1.3, 4.3), (t + 1.35, w - 0.4, -1.3, 4.3)], 0.9, 0.3)
        shell_(q, "Secondary", T, [(t - 0.75, w, -0.8, 4.75), (t + 0.75, w, -0.8, 4.75)], 1.1, 0.25)
        for s in (-1, 1):
            keyblock_(q, T.side(t, 1.7, w - 0.05, s), 0.72, 1.2, 0.45)
            bolts2(q, [T(t, 4.75, s * 2.1)], T.n(t), 0.55)
        f = T.top(t, 4.75)
        pane(q, "Primary", f, rect(1.0, 2.2, 0.25), 0.3, 0.1)
    # the armor between the blocks on each flank, under the cylinders
    for s in (-1, 1):
        shell = [(-3.8, -1.6), (3.2, -1.6), (4.4, -0.4), (4.4, 1.1), (-4.4, 1.1), (-4.4, -0.6)]
        f = T.side(8.2, -0.1, 1.5, s)
        u = 1 if s < 0 else -1
        pts = [(u * x, y) for x, y in shell]
        pane(q, "Primary", f, pts if u > 0 else pts[::-1], 1.0, 0.2)
        pane(q, "Secondary", f, rect(3.6, 1.9, 0.4, -u * 1.9, -0.3), 0.42, 0.12, 1.0)
        pane(q, "Secondary", f, rect(3.0, 1.9, 0.4, u * 2.1, -0.3), 0.42, 0.12, 1.0)
        for x in (-3.0, -0.8, 1.2, 3.0):
            rivet(q, f @ V(u * x, -0.3, 1.42), YY * s, 0.45)
        rivet(q, f @ V(u * 0.15, 0.45, 1.0), YY * s, 0.4, "Detail")
    # the underside: a belly slab, buttress ribs, two shock absorbers and a hose
    for t in (6.0, 10.6):
        f = T.under(t, -1.25)
        pane(q, "Secondary", f, rect(3.0, 2.8, 0.6), 0.4, 0.12)
        bolts2(q, [f @ V(-0.9, 0, 0.4), f @ V(0.9, 0, 0.4)], out_(f), 0.45)
    for t in (2.3, 14.0):
        beam(q, "Primary", T(t, -0.8), T(t, -3.5), 2.0, 0.75)
    for s in (-1, 1):
        absorber_(q, T(2.3, -3.3, s * 2.5), T(14.0, -3.3, s * 2.5), 0.85)
    hose(q, [T(3.0, -1.0, 0.0), T(5.5, -2.9, 0.0), T(9.0, -2.6, 0.0), T(13.0, -2.6, 0.0)], 0.5)


S = Path(old(14.6, 21.8), old(23.8, 16.2), old(32.8, 2.0), old(41.8, -14.6))


def shin(q):
    """The slab block over the knee, the oxblood band, two bare rams and the enormous tower block over the ankle."""
    disc(q, KNEE, 4.3, 3.1)
    # ---- the block over the knee, two steps
    shell_(q, "Primary", S, [(0.0, 3.0, -1.9, 2.1), (7.7, 4.0, -2.9, 2.9), (10.9, 4.1, -2.9, 3.0)], 0.9)
    shell_(q, "Secondary", S, [(0.9, 3.35, 0.4, 2.55), (7.7, 4.45, 0.4, 3.4), (10.0, 4.55, 0.4, 3.5)], 0.8, 0.3)
    # two stepped plates across the whole roof, along its slope, riveted near both edges
    for t, h, w in ((3.6, 2.9, 6.6), (8.8, 3.45, 8.2)):
        f = frame(S(t, h), S(t + 1, h + (0.125 if t < 5 else 0.04)) - S(t, h), YY)
        pane(q, "Primary", f, rect(2.6, w, 0.6), 0.4, 0.12)
        pane(q, "Secondary", f, rect(1.3, w * 0.42, 0.3), 0.26, 0.08, 0.4)
        bolts2(q, [f @ V(x, y, 0.4) for x in (-0.55, 0.55) for y in (-w / 2 + 0.75, w / 2 - 0.75)], out_(f), 0.4)
    # a rib across the bend of the roof, between the middle plate and the lower one
    t = S.s[1]
    f = frame(S(t, 3.3), S.u(t), YY)
    pane(q, "Primary", f, rect(0.95, 7.6, 0.25), 0.45, 0.12)
    bolts2(q, [f @ V(0, y, 0.45) for y in (-2.9, -1.0, 1.0, 2.9)], out_(f), 0.36)
    # the end that faces the mech: a stepped plate with vent slots and four rivets
    f = face(S(0.0, 0.1), YY, S.n(0.0), -S.u(0.0))
    pane(q, "Secondary", f, step_(4.8, 3.2, 0.7), 0.4, 0.12)
    pane(q, "Primary", f, rect(3.0, 2.1, 0.35), 0.3, 0.1, 0.4)
    for y in (-0.5, 0.5):
        pane(q, "Hardware", f, rect(2.2, 0.45, 0.12, 0, y), 0.28, 0.08, 0.68)
    bolts2(q, [f @ V(x, y, 0.4) for x in (-1.85, 1.85) for y in (-1.05, 1.05)], out_(f), 0.4)
    f = S.top(6.0, 3.12)
    pane(q, "Primary", f, rect(2.2, 6.4, 0.6), 0.45, 0.14)
    for y in (-1.8, 1.8):
        pane(q, "Hardware", f, rect(1.3, 0.55, 0.15, 0, y), 0.3, 0.08, 0.45)
    bolts2(q, [f @ V(0, y, 0.45) for y in (-2.6, 0, 2.6)], out_(f), 0.45)
    for s in (-1, 1):
        f = S.side(7.4, -1.0, 3.8, s)
        layers(q, f, 4.6, 2.9, "Secondary", "Primary", 0.0, 0.42)
        keyblock_(q, S.side(3.2, -0.6, 3.35, s), 0.75, 0.95, 0.45)
    f = S.under(3.8, -2.35)
    pane(q, "Secondary", f, rect(3.8, 4.4, 0.7), 0.4, 0.12)
    for y in (-0.9, 0.9):
        beam(q, "Hardware", f @ V(-1.3, y * 1.2, 0.55), f @ V(1.3, y * 1.2, 0.55), 0.32, 0.25)
    bolts2(q, [f @ V(x, 0, 0.4) for x in (-1.2, 1.2)], out_(f), 0.45)
    # ---- the oxblood band with its keys
    shell_(q, "Accent", S, [(11.3, 4.55, -3.3, 3.6), (12.9, 4.55, -3.3, 3.6)], 1.0, 0.25)
    for s in (-1, 1):
        keyblock_(q, S.side(12.1, 0.2, 4.5, s), 0.6, 1.3, 0.4, "Primary", "Detail")
        bolts2(q, [S(12.1, 3.6, s * 2.2)], S.n(12.1), 0.45, "Detail")
    # its face toward the tower: a ribbed dark plate between the two rams and one on each side of the bone below them
    u = S.u(12.9)
    for y, h, w, v in ((0.0, 1.5, 1.4, 3.3), (-2.75, -2.15, 3.0, 1.9), (2.75, -2.15, 3.0, 1.9), (-2.6, 2.75, 2.8, 1.3), (2.6, 2.75, 2.8, 1.3)):
        f = face(S(12.86, h, y), YY, S.n(12.9), u)
        pane(q, "Primary", f, rect(w, v, 0.35), 0.35, 0.1)
        for e in (-1, 0, 1):
            if w < v:
                pane(q, "Hardware", f, box(-w / 2 + 0.25, e * 0.8 - 0.2, w / 2 - 0.25, e * 0.8 + 0.2), 0.28, 0.08, 0.35)
            else:
                pane(q, "Hardware", f, box(e * 0.7 - 0.2, -v / 2 + 0.3, e * 0.7 + 0.2, v / 2 - 0.3), 0.28, 0.08, 0.35)
    # ---- the two rams, bare rods in fat sleeves, held by a clamp bar
    for y in (-2.45, 2.45):
        a, b = S(12.6, 0.4, y), S(21.4, 0.6, y)
        tube(q, "Detail", a, b, 1.15, 10)
        spun(q, "Hardware", a.lerp(b, 0.5), b, [(0, 1.7), (1, 1.7)], 12)
        for t, ch, r, long in ((0.1, "Secondary", 1.55, 0.9), (0.34, "Hardware", 1.35, 0.6), (0.54, "Accent", 1.95, 0.8), (0.8, "Secondary", 1.9, 0.9)):
            collar(q, a.lerp(b, t), b - a, r, ch, long, 12)
    beam(q, "Primary", S(15.6, 0.45, -3.3), S(15.6, 0.45, 3.3), 0.75, 0.75, S.u(15.6))
    for s in (-1, 1):
        bolts2(q, [S(15.6, 0.45, s * 3.35)], YY * s, 0.55)
    beam(q, "Hardware", S(10.5, -1.4), S(22.0, -1.4), 1.1, 1.0)
    # ---- the tower: dark core, three stepped courses with a black joint between them
    shell_(q, "Hardware", S, [(21.4, 4.4, -3.2, 3.2), (31.6, 4.9, -3.6, 3.6)], 1.2, 0.2)
    shell_(q, "Primary", S, [(20.7, 5.0, -3.7, 3.7), (23.9, 5.2, -3.9, 3.9)], 1.2, 0.3)
    shell_(q, "Primary", S, [(24.3, 5.35, -4.0, 4.0), (28.6, 5.65, -4.2, 4.2)], 1.3, 0.3)
    shell_(q, "Secondary", S, [(29.0, 6.1, -4.5, 4.5), (32.3, 6.1, -4.5, 4.5)], 1.4, 0.45)
    shell_(q, "Hardware", S, [(32.0, 4.2, -3.0, 3.0), (33.6, 3.4, -2.4, 2.4)], 0.9, 0.25)
    # merlons on the lowest course, as on a siege tower
    for y in (-3.1, 0, 3.1):
        f = S.top(30.6, 4.5, y)
        pane(q, "Primary", f, rect(2.6, 2.1, 0.35), 0.7, 0.2)
        rivet(q, f @ V(0, 0, 0.7), out_(f), 0.55)
    # the outer face: a great slab with a stepped second layer
    f = S.top(25.2, 4.05)
    pane(q, "Secondary", f, step_(7.0, 7.6, 1.2), 0.65, 0.2)
    pane(q, "Primary", f, rect(4.6, 4.8, 0.9, -0.2), 0.45, 0.14, 0.65)
    keyblock_(q, f @ Matrix.Translation((-0.2, 0, 1.1)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 1.0, 1.25, 0.45)
    bolts2(q, [f @ V(x, y, 0.65) for x, y in ((-2.7, -3.0), (-2.7, 3.0), (2.6, -3.0), (2.6, 3.0))], out_(f), 0.55)
    bolts2(q, [f @ V(x, y, 1.1) for x, y in ((-1.7, -1.6), (-1.7, 1.6), (1.3, -1.6), (1.3, 1.6))], out_(f), 0.38, "Detail")
    # the flanks: stepped slabs, a band and buttress ribs
    for s in (-1, 1):
        f = S.side(26.4, 0.0, 5.45, s)
        layers(q, f, 4.0, 5.6, "Secondary", "Primary", 0.0, 0.55)
        keyblock_(q, S.side(22.2, -0.2, 5.05, s), 0.85, 1.35, 0.5)
        bolts2(q, [S(22.2, 2.2, s * 5.1)], YY * s, 0.45, "Detail")
        g = S.side(30.6, 0.0, 6.05, s)
        pane(q, "Accent", g, rect(2.3, 6.2, 0.5), 0.35, 0.12)
        bolts2(q, [g @ V(0, y, 0.35) for y in (-2.0, 0, 2.0)], YY * s, 0.5, "Detail")
    # the back of the tower, facing the mech: two slabs and three ribs
    for t, h, w in ((22.3, -3.8, 6.8), (26.4, -4.1, 7.4), (30.7, -4.5, 8.0)):
        f = S.under(t, h)
        pane(q, "Secondary" if t != 30.7 else "Primary", f, rect(w, 2.6, 0.6), 0.4, 0.12)
        bolts2(q, [f @ V(x, 0, 0.4) for x in (-w * 0.36, w * 0.36)], out_(f), 0.5)
    # ---- the bone on the inside of the bend with one shock absorber on each flank
    bone_ = Path(KNEE, ANKLE)
    beam(q, "Hardware", KNEE, ANKLE, 1.3, 1.1)
    for t in (6.0, 11.0, 16.0):
        collar(q, bone_(t), bone_.u(t), 1.95, "Secondary" if t != 11 else "Accent", 1.1, 10)
    for t, w in ((8.6, 3.0), (20.6, 2.8)):
        beam(q, "Primary", S(t + 2, -0.8), bone_(t), 0.85, 0.85)
        beam(q, "Primary", bone_(t, 0, -w), bone_(t, 0, w), 0.6, 0.6, bone_.u(t))
    for s in (-1, 1):
        absorber_(q, bone_(8.6, 0, s * 2.7), bone_(20.6, 0, s * 2.7), 0.75, "Accent", "Primary")
    hose(q, [KNEE + V(1.0, 3.6, -2.0), bone_(8, -2.6, 2.8), bone_(15, -2.4, 3.2), bone_(22, -1.2, 3.8)], 0.42)


def build():
    b = Remake("SiegeQuadLeg", (40, 18, 43), PAINTS, MESHES)
    b.main.bevel = 0
    look(b, **LOOK)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", spike_foot)):
        make(b.node("keep" + name, soft=0))
    return b
