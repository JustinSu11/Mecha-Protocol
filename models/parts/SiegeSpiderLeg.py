"""Trench Crawler: a siege spider leg whose hooked blade is a stepped hood and greave of thick slab armor, with a huge shock absorber between them.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The other two Siege spider legs use the small pieces of this one. Everything is built low and clean into
`keep` nodes, so that the far model is the whole model."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK, V  # noqa: F401
from parts.SiegeLauncher import pin

GRADE = "Siege"
PLAIN = 9800
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {
    f"{color}.{node.title()}": [(f"keep{node}", (color,))]
    for node in ("thigh", "shin", "foot")
    for color in ("Primary", "Secondary", "Accent", "Hardware", "Detail")
}

MOUNT, HIP, KNEE, ANKLE, TIP = V(-15, 0, 0), V(-12.8, 0, 0), V(-1, 0, 6.6), V(12, 0, -13.2), V(13.9, 0, -19.85)
SIDE = V(0, 1, 0)


# ---------------------------------------------------------------- shapes that the Siege spider legs share


def rivet(k, at, out, r=0.36, ch="Accent"):
    """The huge domed rivet of the grade, with five sides: there are hundreds of them on a leg."""
    at, n = Vector(at), Vector(out).normalized()
    k.turned(ch, at - n * 0.08, at + n * r * 0.95, [(0, r * 1.05), (1, r * 0.55)], 5)


class Axis:
    """A straight line in the side view. u runs along it, n to its upper or outer side, y sideways."""

    def __init__(self, a, b):
        self.a = V(a[0], 0, a[1])
        way = V(b[0], 0, b[1]) - self.a
        self.long, self.d = way.length, way.normalized()
        self.n = V(-self.d.z, 0, self.d.x)
        if self.n.x + self.n.z < 0:
            self.n = -self.n

    def __call__(self, u, n=0.0, y=0.0):
        return self.a + self.d * u + self.n * n + SIDE * y


def along_line(line, t):
    f = min(max(t, 0), 1) * (len(line) - 1)
    i = min(int(f), len(line) - 2)
    return V(line[i][0], 0, line[i][1]).lerp(V(line[i + 1][0], 0, line[i + 1][1]), f - i)


class Blade:
    """A curved blade given by its outer and inner edge in the side view. t runs from the top down, k from inside (0) out (1)."""

    def __init__(self, outer, inner):
        self.o, self.i = outer, inner

    def __call__(self, t, k=0.5, y=0.0, off=0.0):
        a, b = along_line(self.o, t), along_line(self.i, t)
        return b.lerp(a, k) + (a - b).normalized() * off + SIDE * y

    def out(self, t):
        return (along_line(self.o, t) - along_line(self.i, t)).normalized()

    def down(self, t):
        return (self(min(t + 0.02, 1)) - self(max(t - 0.02, 0))).normalized()


def prism(k, ch, at, a, b, c=0.3):
    """A plate between y = a and b with a chamfer on both faces. `at` is its outline in the side view, as points."""
    mid = sum(at, V(0, 0, 0)) / len(at)
    a, b = min(a, b), max(a, b)

    def ring_at(y, d):
        return [p + (mid - p).normalized() * d + SIDE * y for p in at]

    k.loft(ch, FLAT, [ring_at(a, c), ring_at(a + c, 0), ring_at(b - c, 0), ring_at(b, c)])


def segment(k, ch, B, t0, t1, ya, yb, n=4, k0=0.0, k1=1.0, c=0.55, lift=0.0):
    """A thick piece of a blade between y = ya and yb, with cut edges all along."""
    ya, yb = min(ya, yb), max(ya, yb)
    rings = []
    for j in range(n + 1):
        t = t0 + (t1 - t0) * j / n
        p, q = B(t, k0), B(t, k1, 0, lift * j / n)
        d = (q - p).normalized()
        rings.append(
            [p + d * c + SIDE * ya, q - d * c + SIDE * ya, q + SIDE * (ya + c), q + SIDE * (yb - c), q - d * c + SIDE * yb, p + d * c + SIDE * yb, p + SIDE * (yb - c), p + SIDE * (ya + c)]
        )
    k.loft(ch, FLAT, rings)


def flank(k, ch, B, t0, t1, k0, k1, y0, y1, n=2, c=0.25, rivets=0.46, rch="Accent"):
    """A slab of the second layer of armor on a flank, from y0 out to y1, with a huge rivet in each corner."""
    s = 1 if y1 > y0 else -1
    ts = [t0 + (t1 - t0) * j / n for j in range(n + 1)]
    outline = [B(t, k1) for t in ts] + [B(t, k0) for t in reversed(ts)]
    prism(k, ch, outline, y0, y1, c)
    if rivets:
        dt = (t1 - t0) * 0.14
        for t, q in ((t0 + dt, 0.78), (t1 - dt, 0.78), (t0 + dt, 0.22), (t1 - dt, 0.22))[: 4 if t1 - t0 > 0.36 else 2]:
            rivet(k, B(t, k0 + (k1 - k0) * q, y1 - s * 0.05), SIDE * s, rivets, rch)


def keyblock(k, ch, at, right, out, w=1.5, h=1.3, d=0.55, stud="Detail"):
    """The keyed block of the grade: a dovetail that locks two plates, with one rivet. `right` crosses the joint."""
    out = Vector(out).normalized()
    right = Vector(right)
    right = (right - out * right.dot(out)).normalized()
    pts = [(-0.5, -0.5), (-0.17, -0.3), (0.17, -0.3), (0.5, -0.5), (0.5, 0.5), (0.17, 0.3), (-0.17, 0.3), (-0.5, 0.5)]
    k.slab(ch, face(Vector(at), right, out.cross(right), out), [(x * w, y * h) for x, y in pts], d, 0.1)
    rivet(k, Vector(at) + out * (d - 0.05), out, h * 0.24, stud)


def block(k, ch, at, x, y, z, hx, hy, hz, c=0.3):
    """A box with cut edges: centre, three axes and half sizes."""
    x, y, z = Vector(x).normalized(), Vector(y).normalized(), Vector(z).normalized()
    loops = [
        [Vector(at) + x * (a * s) + y * (b * s) + z * h for a, b in box(-hx, -hy, hx, hy, c)]
        for h, s in ((-hz, 1 - c / max(hx, hy)), (-hz + c, 1), (hz - c, 1), (hz, 1 - c / max(hx, hy)))
    ]
    k.loft(ch, FLAT, loops)


def lathe(k, ch, a, b, prof, sides=12):
    k.turned(ch, a, b, prof, sides)


def band(k, ch, at, way, r, w=0.7, sides=12):
    at, way = Vector(at), Vector(way).normalized()
    lathe(k, ch, at - way * w / 2, at + way * w / 2, [(0, r - 0.16), (0.2, r), (0.8, r), (1, r - 0.16)], sides)


def drum(k, at, half, r, cap="Secondary", n=4):
    """A joint drum across the leg: dark body, an oxblood band, and on both ends a stepped iron cover with huge rivets."""
    at = Vector(at)
    lathe(k, "Hardware", at - SIDE * half, at + SIDE * half, [(0, r * 0.88), (0.08, r), (0.92, r), (1, r * 0.88)], 14)
    band(k, "Accent", at, SIDE, r + 0.25, 0.9, 14)
    for s in (1, -1):
        band(k, "Primary", at + SIDE * s * half * 0.6, SIDE, r + 0.3, half * 0.34, 12)
        e, o = at + SIDE * (s * half), SIDE * s
        lathe(k, cap, e - o * 0.1, e + o * 0.45, [(0, r * 0.86), (0.6, r * 0.86), (1, r * 0.74)], 8)
        lathe(k, "Primary", e + o * 0.4, e + o * 0.8, [(0, r * 0.45), (1, r * 0.36)], 8)
        rivet(k, e + o * 0.72, o, r * 0.2, "Detail")
        for i in range(n):
            a = TAU * i / n + 0.4
            rivet(k, e + o * 0.42 + V(math.cos(a), 0, math.sin(a)) * r * 0.62, o, min(0.42, r * 0.16), "Accent")


def absorber(k, a, b, R=1.0, turns=4, spring="Accent", sides=10, tail=None):
    """A shock absorber of the grade: fat sleeve, bright rod, a heavy coil spring between two seats, an eye at each end.

    With no turns the caller adds its own spring rings. With `tail`, the eye at b is that thin and has no rivets, so it can sit under a plate."""
    a, b = Vector(a), Vector(b)
    d = b - a
    long = d.length
    d.normalize()
    lathe(k, "Primary", a + d * long * 0.04, a + d * long * 0.45, [(0, R * 0.6), (0.15, R * 0.75), (1, R * 0.75)], sides)
    lathe(k, "Detail", a + d * long * 0.4, b - d * long * 0.04, [(0, R * 0.48), (1, R * 0.48)], 8)
    if turns:
        coil(k, spring, a + d * long * 0.2, b - d * long * 0.2, R * 0.96, turns, R * 0.24, 4, 7)
    for t in (0.17, 0.83):
        band(k, "Secondary", a + d * long * t, d, R * 1.32, max(0.55, R * 0.45), sides)
    u = SIDE
    for e in (a, b):
        r = R * 0.72 if tail is None or e is a else tail
        end = R * 0.55 if r == R * 0.72 else r * 0.76
        lathe(k, "Hardware", e - u * R * 0.95, e + u * R * 0.95, [(0, end), (0.2, r), (0.8, r), (1, end)], 8)
        if R > 1 and r == R * 0.72:
            for s in (1, -1):
                rivet(k, e + u * s * R * 0.9, u * s, R * 0.34, "Detail")


def lugplate(k, ch, a, b, y, w=0.8, t=0.5):
    """Two cheeks that carry an eye at b from a piece of metal at a."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    w_ = d.cross(SIDE).normalized() * w
    for s in (1, -1):
        prism(k, ch, [a - w_, b - w_ * 0.8 + d * 0.6, b + w_ * 0.8 + d * 0.6, a + w_], s * y - t / 2, s * y + t / 2, 0.12)


def mount(k):
    """The round black bearing on the mech, and the drum the thigh turns on."""
    lathe(k, "Hardware", MOUNT + V(0.3, 0, 0), MOUNT + V(1.7, 0, 0), [(0, 2.9), (0.15, 3.4), (0.65, 3.4), (1, 2.5)], 14)
    band(k, "Secondary", MOUNT + V(0.95, 0, 0), (1, 0, 0), 3.75, 0.7, 14)
    band(k, "Accent", MOUNT + V(0.25, 0, 0), (1, 0, 0), 1.75, 0.4, 14)
    lathe(k, "Primary", MOUNT, MOUNT + V(0.35, 0, 0), [(0, 1.15), (1, 1.35)], 8)
    for i in range(6):
        a = TAU * i / 6 + 0.4
        rivet(k, MOUNT + V(0.3, math.cos(a) * 2.3, math.sin(a) * 2.3), (-1, 0, 0), 0.32, "Detail")
    drum(k, HIP, 3.4, 1.84)


def fin_rib(k, ch, at, along_, up, length, high, w=0.7):
    """A buttress rib: a stepped wedge that stands on a plate."""
    at, x, y = Vector(at), Vector(along_).normalized(), Vector(up).normalized()
    f = face(at - x.cross(y) * w / 2, x, y, x.cross(y))
    k.slab(ch, f, [(0, -0.2), (length, -0.2), (length, high * 0.3), (length * 0.55, high * 0.55), (length * 0.3, high), (0, high)], w, 0.14)


def spine(k, a, b, hx=0.95, hy=0.85):
    """The dark square bone between two joints."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    block(k, "Hardware", (a + b) / 2, d.cross(SIDE), SIDE, d, hx, hy, (b - a).length / 2, 0.3)


def joint_thigh(k, A):
    """The bone of the short thigh, two absorbers under it on a bracket, and the stub that goes into the knee."""
    spine(k, A(0.5), A(A.long - 0.5), 1.0, 1.0)
    for u in (2.2, 10.2):
        block(k, "Primary", A(u, -1.7), A.d, SIDE, A.n, 0.7, 1.8, 1.0, 0.25)
    for s in (1, -1):
        absorber(k, A(2.2, -2.4, s * 1.45), A(10.2, -2.3, s * 1.45), 0.72, 4, "Accent", 8)
    for u in (2.2, 10.2):
        pin(k, "Hardware", A(u, -2.35, -2.5), A(u, -2.35, 2.5), 0.34, 8, 0.08)
    lathe(k, "Hardware", KNEE - SIDE * 3.3, KNEE + SIDE * 3.3, [(0, 2.0), (1, 2.0)], 12)


# ---------------------------------------------------------------- this leg

HOOD = Blade([(-5.2, 17.2), (-0.6, 17.0), (3.8, 13.4), (7.2, 8.0)], [(-4.4, 13.6), (-1.4, 10.6), (0.9, 7.8), (3.0, 4.0)])
GREAVE = Blade([(8.4, 1.6), (10.6, -2.4), (12.6, -6.8), (13.5, -11.0)], [(5.2, -0.8), (6.8, -4.4), (8.6, -8.2), (10.0, -11.8)])


def thigh(k):
    mount(k)
    A = Axis((-12.8, 0), (-1, 6.6))
    joint_thigh(k, A)
    # the great cylinder on top that drives the knee: sleeve, hoops, rod and the two saddles it stands on
    n = 3.2
    lathe(k, "Secondary", A(0.9, n), A(7.6, n), [(0, 1.5), (0.06, 2.05), (0.94, 2.05), (1, 1.7)], 10)
    for u in (1.7, 4.3, 6.9):
        band(k, "Primary" if u != 4.3 else "Accent", A(u, n), A.d, 2.42, 0.85, 10)
    for u in (1.7, 6.9):
        for a in (-2.1, -0.7, 0.7, 2.1):
            out = A.n * math.cos(a) + SIDE * math.sin(a)
            rivet(k, A(u, n) + out * 2.34, out, 0.36)
    lathe(k, "Hardware", A(7.5, n), A(9.0, n), [(0, 1.35), (0.7, 1.35), (1, 1.1)], 10)
    lathe(k, "Detail", A(8.8, n), A(11.6, n), [(0, 0.75), (1, 0.75)], 8)
    band(k, "Accent", A(10.0, n), A.d, 1.05, 0.55, 8)
    band(k, "Primary", A(11.7, n), A.d, 1.35, 1.0, 10)
    for u in (2.8, 6.0):
        block(k, "Primary", A(u, 1.45), A.d, SIDE, A.n, 0.65, 1.7, 0.85, 0.25)
    block(k, "Primary", A(11.5, 1.6), A.d, SIDE, A.n, 0.6, 0.95, 1.3, 0.2)
    for s in (1, -1):
        # a thick slab on each flank, a second stepped layer on it, keyed blocks and rivets
        prism(k, "Primary", [A(u, m) for u, m in ((1.0, -0.9), (1.0, 2.0), (3.4, 3.3), (9.2, 3.1), (12.0, 1.0), (10.8, -0.9))], s * 1.9, s * 3.0, 0.3)
        prism(k, "Secondary", [A(u, m) for u, m in ((1.9, -0.3), (1.9, 1.7), (3.8, 2.6), (6.2, 2.5), (6.2, -0.3))], s * 2.95, s * 3.8, 0.25)
        prism(k, "Secondary", [A(u, m) for u, m in ((6.9, -0.3), (6.9, 2.4), (8.8, 2.3), (10.7, 0.9), (9.9, -0.3))], s * 2.95, s * 3.6, 0.25)
        keyblock(k, "Accent", A(6.55, 0.9, s * 3.55), A.d, SIDE * s, 1.8, 1.6, 0.55)
        for u, m, y in ((2.7, 0.2, 3.75), (2.7, 1.55, 3.75), (5.3, 0.2, 3.75), (5.3, 1.9, 3.75), (8.1, 1.7, 3.55), (8.9, 0.2, 3.55)):
            rivet(k, A(u, m, s * y), SIDE * s, 0.38)


def shin(k):
    drum(k, KNEE, 4.7, 2.8)
    spine(k, KNEE, ANKLE)
    for t in (0.36, 0.55, 0.74):  # keyed clamps, so the bone is never bare
        d = (ANKLE - KNEE).normalized()
        block(k, "Secondary" if t != 0.55 else "Accent", KNEE.lerp(ANKLE, t), d.cross(SIDE), SIDE, d, 1.25, 1.25, 0.5, 0.3)
    # ---- the hood over the knee: two lapped plates on each side of a dark gap
    for s in (1, -1):
        segment(k, "Primary", HOOD, 0.0, 0.56, s * 0.55, s * 3.5, 4)
        segment(k, "Primary", HOOD, 0.5, 1.0, s * 0.55, s * 3.2, 4)
        flank(k, "Secondary", HOOD, 0.06, 0.44, 0.22, 0.86, s * 3.4, s * 4.3, 3)
        flank(k, "Secondary", HOOD, 0.62, 0.95, 0.22, 0.86, s * 3.1, s * 3.95, 2, rivets=0.38)
        keyblock(k, "Accent", HOOD(0.53, 0.55, s * 3.45), HOOD.down(0.53), SIDE * s, 2.2, 1.9, 0.7)
        # a second layer along the ridge, stepped, with its rivets
        for t0, t1 in ((0.08, 0.4), (0.62, 0.92)):
            segment(k, "Secondary", HOOD, t0, t1, s * 1.0, s * 2.8, 3, 0.86, 1.2, 0.3)
            for t in (t0 + 0.07, t1 - 0.07):
                rivet(k, HOOD(t, 1.2, s * 1.9, -0.05), HOOD.out(t), 0.45)
    # keyed straps across both halves of the ridge
    for t in (0.015, 0.51, 0.985):
        d = HOOD.down(t)
        block(k, "Accent", HOOD(t, 1.0, 0, 0.1), SIDE, d, HOOD.out(t), 3.7, 0.55, 0.45, 0.2)
        for y in (-2.6, 0, 2.6):
            rivet(k, HOOD(t, 1.0, y, 0.5), HOOD.out(t), 0.38, "Detail")
    for t in (0.2, 0.75):
        pin(k, "Hardware", HOOD(t, 0.6, -1.2), HOOD(t, 0.6, 1.2), 0.75, 8, 0.1)
    # ribs across the underside of the hood, each with two rivets
    for t in (0.1, 0.3, 0.7):
        block(k, "Secondary", HOOD(t, 0.0, 0, -0.05), SIDE, HOOD.down(t), HOOD.out(t), 3.0, 0.55, 0.4, 0.2)
        for y in (-2.2, 2.2):
            rivet(k, HOOD(t, 0.0, y, -0.4), -HOOD.out(t), 0.4)
    # an end plate on the top of the hood
    d = HOOD.down(0.02)
    block(k, "Secondary", HOOD(0.0, 0.42) - d * 0.1, SIDE, HOOD.out(0.02), d, 2.9, 1.1, 0.4, 0.25)
    for y in (-2.0, 2.0):
        rivet(k, HOOD(0.0, 0.42, y) - d * 0.45, -d, 0.44)
    # arms that carry the hood on the knee
    for t in (0.34, 0.74):
        spine(k, KNEE, HOOD(t, 0.3), 0.8, 0.9)
    # ---- the great shock absorber between hood and greave
    a, b = V(5.0, 0, 5.6), V(10.4, 0, -3.0)
    absorber(k, a, b, 2.2, 0, "Accent", 10, tail=1.0)
    for t in (0.23, 0.295, 0.36):  # three whole rings above the collar, where a coil would be cut by it
        band(k, "Accent", a.lerp(b, t), b - a, 2.62, 0.5, 10)
    spine(k, HOOD(0.9, 0.45), a, 0.9, 0.9)
    spine(k, b, GREAVE(0.25, 0.3), 1.0, 1.0)
    # ---- the greave: thick under-armor, stepped slabs, narrowing to the ankle
    for s in (1, -1):
        segment(k, "Primary", GREAVE, 0.0, 0.54, s * 0.6, s * 3.3, 3)
        segment(k, "Primary", GREAVE, 0.48, 1.0, s * 0.6, s * 2.8, 3)
        flank(k, "Secondary", GREAVE, 0.05, 0.43, 0.2, 0.84, s * 3.2, s * 4.1, 2)
        flank(k, "Secondary", GREAVE, 0.6, 0.93, 0.2, 0.84, s * 2.7, s * 3.55, 2, rivets=0.36)
        keyblock(k, "Accent", GREAVE(0.51, 0.55, s * 3.0), GREAVE.down(0.51), SIDE * s, 1.9, 1.7, 0.65)
    for t0, t1, w in ((0.06, 0.42, 2.3), (0.6, 0.93, 1.8)):
        segment(k, "Secondary", GREAVE, t0, t1, -w, w, 2, 0.86, 1.22, 0.35)
        for t in (t0 + 0.08, t1 - 0.08):
            for y in (-w * 0.55, w * 0.55):
                rivet(k, GREAVE(t, 1.22, y, -0.05), GREAVE.out(t), 0.42)
    for t in (0.02, 0.51, 0.98):
        block(k, "Accent", GREAVE(t, 0.98, 0, 0.0), SIDE, GREAVE.down(t), GREAVE.out(t), 3.45 - t * 0.6, 0.5, 0.42, 0.2)
        for y in (-2.0, 2.0):
            rivet(k, GREAVE(t, 0.98, y, 0.38), GREAVE.out(t), 0.36, "Detail")
    # the side that faces the bend: stepped plates with a gap between them, a red band across the middle
    for t, w, half in ((0.19, 2.75, 1.45), (0.69, 2.35, 1.45)):
        d, out = GREAVE.down(t), GREAVE.out(t)
        block(k, "Secondary", GREAVE(t, 0.0, 0, -0.1), SIDE, d, out, w, half, 0.4, 0.25)
        for y in (-w + 0.65, w - 0.65):
            for e in (-half + 0.55, half - 0.55):
                rivet(k, GREAVE(t, 0.0, y, -0.45) + d * e, -out, 0.4)
    d, out = GREAVE.down(0.44), GREAVE.out(0.44)
    block(k, "Accent", GREAVE(0.44, 0.0, 0, -0.15), SIDE, d, out, 3.2, 0.55, 0.45, 0.2)
    for y in (-2.0, 0.0, 2.0):
        rivet(k, GREAVE(0.44, 0.0, y, -0.55), -out, 0.38, "Detail")
    # a stepped collar on the top end, which the great absorber sits in
    d, out = GREAVE.down(0.0), GREAVE.out(0.0)
    block(k, "Secondary", GREAVE(0.0, 0.45) - d * 0.2, SIDE, out, d, 3.05, 1.6, 0.4, 0.3)
    block(k, "Primary", GREAVE(0.0, 0.45) - d * 0.75, SIDE, out, d, 2.65, 1.2, 0.35, 0.25)
    for y in (-2.0, 2.0):
        for e in (-0.6, 0.6):
            rivet(k, GREAVE(0.0, 0.45, y) - d * 1.05 + out * e, -d, 0.36)
    # ---- the absorber inside the bend, on cheeks under the knee and low on the bone
    a, b = V(-1.7, 0, 2.2), V(7.3, 0, -10.6)
    absorber(k, a, b, 1.15, 6, "Accent", 10)
    lugplate(k, "Primary", KNEE + V(0.2, 0, -1.0), a, 1.35, 0.85, 0.55)
    lugplate(k, "Primary", V(10.0, 0, -10.2), b, 1.35, 0.85, 0.55)
    # the yoke that carries the ankle
    for s in (1, -1):
        prism(k, "Primary", [V(x, 0, z) for x, z in ((9.6, -9.6), (13.2, -10.2), (13.4, -13.2), (10.6, -13.4))], s * 1.0, s * 2.7, 0.25)
        rivet(k, V(11.7, s * 2.65, -11.0), SIDE * s, 0.45)


def foot(k):
    drum(k, ANKLE, 3.1, 1.9, n=5)
    A = Axis((12, -13.2), (13.9, -19.85))
    # a square stake with two keyed collars and one point
    block(k, "Hardware", A(2.4), A.n, SIDE, A.d, 1.05, 1.2, 1.6, 0.35)
    for u, w in ((1.9, 1.65), (3.6, 1.4)):
        block(k, "Secondary", A(u), A.n, SIDE, A.d, w, w, 0.5, 0.4)
        for s in (1, -1):
            rivet(k, A(u, 0, s * (w - 0.05)), SIDE * s, 0.38)
    lathe(k, "Primary", A(4.0), A(A.long), [(0, 1.25), (0.3, 1.05), (1, 0.08)], 8)
    band(k, "Accent", A(4.4), A.d, 1.45, 0.6, 8)
    # the toe plate outside, in two layers
    prism(k, "Primary", [A(u, m) for u, m in ((0.6, 0.6), (0.4, 1.6), (2.6, 1.8), (5.0, 0.8), (4.8, 0.3))], -1.9, 1.9, 0.35)
    prism(k, "Secondary", [A(u, m) for u, m in ((0.9, 1.5), (1.0, 2.2), (2.5, 2.3), (3.9, 1.4), (3.4, 1.1))], -1.3, 1.3, 0.25)
    for s in (1, -1):
        rivet(k, A(1.7, 1.1, s * 1.85), SIDE * s, 0.42)


def make(name, build_thigh, build_shin, build_foot):
    b = Remake(name, (30, 12, 40), PAINTS, MESHES)
    b.main.bevel = 0
    b.shine.update(LOOK)
    build_thigh(b.node("keepthigh", soft=0))
    build_shin(b.node("keepshin", soft=0))
    build_foot(b.node("keepfoot", soft=0))
    return b


def build():
    return make("SiegeSpiderLeg", thigh, shin, foot)
