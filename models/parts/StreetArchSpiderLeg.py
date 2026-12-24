"""Side Pipes: a garage-built arched spider leg, a long louvred cobalt hood arching over a high knee, polished exhaust pipes
under it and a crab-plated shin with a twin white stripe, down to one chrome point.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The other two Street arched legs use the small pieces of this one. Everything is built low and clean into `keep` nodes, so that
the far model is the whole model."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
PLAIN = 9800
PAINTS = dict(STREET, Detail="#5d636d", Accent="#c8ccd2")
MESHES = {
    f"{mesh}.{node.title()}": [(f"keep{node}", colors)]
    for node in ("thigh", "shin", "foot")
    for mesh, colors in (
        ("Primary", ("Primary",)),
        ("Secondary", ("Secondary", "Ivory")),
        ("Accent", ("Accent", "Copper", "Red", "Foam", "Gold")),
        ("Detail", ("Detail", "Hardware", "Rock", "Void")),
    )
}

SIDE = V(0, 1, 0)


def P(x, z, y=0.0):
    """A point in the side view of the leg."""
    return V(x, y, z)


HIP, KNEE, ANKLE, TIP = P(-15, 0), P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.95)


def spline(points, u):
    """A smooth line through (x, z) points: u goes from 0 at the first to 1 at the last."""
    n = len(points) - 1
    i = min(n - 1, max(0, int(u * n)))
    t = u * n - i
    p0, p1, p2, p3 = (V(*points[min(n, max(0, k))], 0) for k in (i - 1, i, i + 1, i + 2))
    m1, m2 = (p2 - p0) / 2, (p3 - p1) / 2
    t2, t3 = t * t, t * t * t
    r = p1 * (2 * t3 - 3 * t2 + 1) + m1 * (t3 - 2 * t2 + t) + p2 * (3 * t2 - 2 * t3) + m2 * (t3 - t2)
    return V(r.x, 0, r.y)


class Arc:
    """A curved segment of the leg: its outer and inner edge in the side view, and how far it reaches to each side."""

    def __init__(self, outer, inner, wide):
        self.o, self.i, self.wide = outer, inner, wide

    def w(self, u):
        n = len(self.wide) - 1
        i = min(n - 1, max(0, int(u * n)))
        return self.wide[i] + (self.wide[i + 1] - self.wide[i]) * (u * n - i)

    def at(self, u, k, y=0.0):
        """u along the segment, k from the inner edge (0) to the outer one (1)."""
        return spline(self.i, u).lerp(spline(self.o, u), k) + SIDE * y

    def way(self, u):
        return (self.at(min(1, u + 0.02), 0.5) - self.at(max(0, u - 0.02), 0.5)).normalized()

    def up(self, u):
        """Out of the outer face."""
        d = self.way(u)
        n = V(-d.z, 0, d.x)
        return n if n.dot(self.at(u, 1) - self.at(u, 0)) > 0 else -n

    def flank(self, u, k, s, lift=0.0):
        """A plane on a side of the segment: its x runs along it."""
        return face(self.at(u, k, s * (self.w(u) + lift)), self.way(u), self.up(u), SIDE * s)

    def top(self, u, lift=0.0):
        """A plane on the outer face: its y runs along the segment."""
        return face(self.at(u, 1) + self.up(u) * lift, SIDE, self.way(u), self.up(u))

    def cover(self, q, ch, u0, u1, k0=0.0, k1=1.0, grow=0.0, flare=0.0, seg=5, cut=0.55, wide=None):
        """A thick armor shell along the segment with cut edges. `flare` lifts its far end over the next one."""
        rings = []
        us = [u0] + [u0 + (u1 - u0) * i / seg for i in range(1, seg)] + [u1]
        for i, u in enumerate(us):
            f = i / seg
            w = (wide or self.w(u)) + grow + flare * f * 0.3
            a, b = self.at(u, k0), self.at(u, k1) + self.up(u) * (flare * f)
            d = (b - a).normalized()
            c = min(cut, w * 0.4, (b - a).length * 0.3)
            if i in (0, seg):
                w, a, b = w - 0.14, a + d * 0.14, b - d * 0.14
            rings.append([a + SIDE * (-w + c), a + SIDE * (w - c), a + d * c + SIDE * w, b - d * c + SIDE * w, b + SIDE * (-c + w), b - SIDE * (w - c), b - d * c - SIDE * w, a + d * c - SIDE * w])
        solid(q, ch, rings)

    def band(self, q, ch, u0, u1, y0, y1, lift=0.0, t=0.2, seg=5):
        """A flat strip lying on the outer face, such as a stripe."""
        rings = []
        for i in range(seg + 1):
            u = u0 + (u1 - u0) * i / seg
            a, n = self.at(u, 1) + self.up(u) * lift, self.up(u)
            rings.append([a + SIDE * y0 - n * 0.1, a + SIDE * y1 - n * 0.1, a + SIDE * y1 + n * t, a + SIDE * y0 + n * t])
        solid(q, ch, rings)

    def rib(self, q, ch, u0, u1, k0, k1, s, t=0.25, lift=0.0, seg=3):
        """A strip on a flank, from k0 to k1."""
        rings = []
        for i in range(seg + 1):
            u = u0 + (u1 - u0) * i / seg
            y = s * (self.w(u) + lift)
            rings.append([self.at(u, k0, y - s * 0.12), self.at(u, k1, y - s * 0.12), self.at(u, k1, y + s * t), self.at(u, k0, y + s * t)])
        solid(q, ch, rings)


def lathe(q, ch, a, b, prof, sides=14):
    q.turned(ch, a, b, prof, sides)


def rod(q, ch, a, b, r, sides=8):
    q.turned(ch, a, b, [(0, r), (1, r)], sides)


def solid(q, ch, rings):
    q.loft(ch, FLAT, [[tuple(p) for p in ring_] for ring_ in rings])


def bolt(q, at, way, r=0.34, ch="Accent"):
    """A flush bolt: a chrome pyramid with a flat top."""
    at, way = Vector(at), Vector(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    bm = q.mesh[ch]
    low, top = ([bm.verts.new(at + way * h + (u * x + v * y) * r * k) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for h, k in ((-0.08, 1.1), (0.3, 0.72)))
    for i in range(4):
        bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
    bm.faces.new(top)


def plate(q, ch, f, w, h, t=0.3, cut=0.4, outline=None):
    """A plate that lies on something: cut corners, sloped edges, no face underneath. f looks outwards."""
    o = outline or box(-w / 2, -h / 2, w / 2, h / 2, min(cut, w * 0.3, h * 0.3))
    bm = q.mesh[ch]
    low = [bm.verts.new(f @ V(x, y, -0.04)) for x, y in o]
    top = [bm.verts.new(f @ V(x * (1 - 0.2 / w), y * (1 - 0.2 / h), t)) for x, y in o]
    for i in range(len(o)):
        j = (i + 1) % len(o)
        bm.faces.new((low[i], low[j], top[j], top[i]))
    bm.faces.new(top)


def strip(q, ch, f, x, y, w, h, z, t=0.16):
    """A raised flat bar on the plane f, such as a stripe or a dark slot."""
    plate(q, ch, f @ Matrix.Translation((x, y, z)), w, h, t, min(w, h) * 0.2)


def stripes(q, f, length, z=0.3, w=0.62, gap=0.42, ch="Secondary", along_x=False):
    """The twin racing stripe along the y of f, or along its x."""
    for s in (1, -1):
        at = s * (gap + w) / 2
        strip(q, ch, f, 0 if along_x else at, at if along_x else 0, length if along_x else w, w if along_x else length, z, 0.18)


def louvres(q, f, w, h, n, ch="Primary", z=0.0):
    """A vented cover with dark-mouthed louvres along the x of f, and four flush bolts."""
    f = f @ Matrix.Translation((0, 0, z))
    plate(q, ch, f, w, h, 0.3, 0.5)
    step = (h - 0.7) / n
    x = w / 2 - 0.75
    for i in range(n):
        y = -h / 2 + 0.35 + step * (i + 0.5)
        strip(q, "Hardware", f, 0, y - step * 0.17, x * 2, step * 0.46, 0.27, 0.1)
        m = f @ Matrix.Translation((0, y + step * 0.2, 0.34)) @ Matrix.Rotation(math.radians(24), 4, "X")
        q.slab(ch, m, box(-x - 0.1, -step * 0.18, x + 0.1, step * 0.2), 0.16, 0.0)
    for i in (-1, 1):
        bolt(q, f @ V(i * (w / 2 - 0.4), i * (h / 2 - 0.4), 0.28), f.to_3x3() @ V(0, 0, 1), 0.3)


def hole(q, f, x, y, z, r=0.42):
    """A drilled hole: a chrome dimple ring with a dark floor."""
    n = f.to_3x3() @ V(0, 0, 1)
    at = f @ V(x, y, z)
    q.turned("Accent", at - n * 0.08, at + n * 0.14, [(0, r * 1.4), (1, r * 1.12)], 6)
    q.turned("Hardware", at + n * 0.06, at + n * 0.2, [(0, r * 0.84), (1, r * 0.78)], 6)


def drilled(q, f, w, h, spots, r=0.42, ch="Primary", t=0.32, z=0.0, outline=None):
    f = f @ Matrix.Translation((0, 0, z))
    plate(q, ch, f, w, h, t, min(w, h) * 0.2, outline)
    for x, y in spots:
        hole(q, f, x, y, t, r)


def vband(q, c, axis, r, w=0.7, at=(1, 0, 0), sides=12, ch="Accent"):
    """A V-band clamp: a chrome band with a dark groove and its T-bolt."""
    c, a = Vector(c), Vector(axis).normalized()
    q.turned(ch, c - a * w / 2, c + a * w / 2, [(0, r - 0.1), (0.25, r + 0.22), (0.75, r + 0.22), (1, r - 0.1)], sides)
    q.turned("Hardware", c - a * w * 0.1, c + a * w * 0.1, [(0, r + 0.26), (1, r + 0.26)], sides)
    u = Vector(at)
    u = (u - a * u.dot(a)).normalized()
    o, t = c + u * (r + 0.3), a.cross(u)
    rod(q, "Hardware", o - t * 0.7, o + t * 0.7, 0.22, 4)
    for s in (1, -1):
        rod(q, "Accent", o + t * s * 0.5, o + t * s * 0.82, 0.34, 4)


def collar(q, c, axis, r, w=0.6, ch="Detail", sides=6):
    c, a = Vector(c), Vector(axis).normalized()
    q.turned(ch, c - a * w / 2, c + a * w / 2, [(0, r - 0.1), (0.5, r), (1, r - 0.1)], sides)


def pipe_(q, pts, r, ch="Accent", sides=8, every=3.0, clamp_ch="Detail", smooth=3):
    """A polished pipe, clamped every few studs."""
    path = pipe(q, ch, [Vector(p) for p in pts], r, 6, 2)
    gone, n = every * 0.5, 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if every and gone >= every and (path[-1] - b).length > 1.0:
            gone, n = 0.0, n + 1
            collar(q, b, b - a, r + 0.2, 0.55, clamp_ch if n % 2 else "Hardware", 6)
    return path


def pipetip(q, a, d, long, r, sides=8):
    """The end of a polished pipe: chrome, straw and violet heat tint, a rolled lip and a dark mouth."""
    a, d = Vector(a), Vector(d).normalized()
    at = lambda k: a + d * long * k
    for k0, k1, ch in ((0, 0.45, "Accent"), (0.45, 0.68, "Copper"), (0.68, 0.82, "Foam"), (0.82, 1, "Accent")):
        q.turned(ch, at(k0), at(k1), [(0, r), (1, r)], sides)
    e = at(1)
    q.turned("Accent", e - d * 0.1, e + d * 0.35, [(0, r), (0.4, r + 0.16), (1, r)], sides)
    rod(q, "Hardware", e + d * 0.2, e + d * 0.42, r * 0.7, 6)


def coilover(q, a, b, R=0.9, turns=None, spring_ch="Secondary", sides=8):
    """A coil-over damper: dark body, chrome rod, a white spring between a red and a chrome seat, and an eye at both ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    long = (b - a).length
    rod(q, "Hardware", a, a + d * long * 0.55, R * 0.62, sides)
    rod(q, "Accent", a + d * long * 0.5, b, R * 0.38, 8)
    coil(q, spring_ch, a + d * long * 0.16, b - d * long * 0.16, R * 0.95, turns or max(4, round(long / (R * 1.6))), R * 0.24, 3, 7)
    for e, ch in ((a + d * long * 0.12, "Red"), (b - d * long * 0.12, "Accent")):
        q.turned(ch, e - d * 0.25, e + d * 0.25, [(0, R), (0.3, R * 1.3), (0.7, R * 1.3), (1, R)], sides)
    u = d.cross(SIDE).normalized().cross(d).normalized()
    for e in (a, b):
        rod(q, "Detail", e - u * R * 0.8, e + u * R * 0.8, R * 0.62, 8)
        rod(q, "Accent", e - u * R, e + u * R, R * 0.28, 6)


def anline(q, pts, r=0.3):
    """A braided hose with a red fitting on one end and a violet one on the other."""
    path = pipe(q, "Hardware", [Vector(p) for p in pts], r, 4, 2)
    gone = 1.6
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= 3.6 and (path[-1] - b).length > 1.4:
            gone = 0.0
            collar(q, b, b - a, r + 0.18, 0.45, "Accent", 5)
    for e, f, c in ((path[0], path[1], "Red"), (path[-1], path[-2], "Foam")):
        d = (f - e).normalized()
        q.turned(c, e - d * 0.2, e + d * 0.7, [(0, r * 1.6), (0.2, r * 1.9), (0.8, r * 1.9), (1, r * 1.5)], 6)
        rod(q, "Accent", e + d * 0.65, e + d * 1.05, r * 1.35, 5)


def drum(q, at, half, r, cap="Primary", bolts=4):
    """A joint drum across the leg: dark body with two chrome lips, a cobalt cover, a chrome hub and flush bolts on both ends."""
    at = Vector(at)
    lathe(q, "Hardware", at - SIDE * half, at + SIDE * half, [(0, r * 0.86), (0.1, r), (0.9, r), (1, r * 0.86)], 12)
    collar(q, at, SIDE, r + 0.08, 0.9, "Accent", 10)
    for s in (1, -1):
        e, o = at + SIDE * (s * half), SIDE * s
        lathe(q, "Accent", e - o * 0.1, e + o * 0.3, [(0, r * 0.82), (1, r * 0.76)], 12)
        lathe(q, cap, e + o * 0.26, e + o * 0.68, [(0, r * 0.66), (0.6, r * 0.64), (1, r * 0.52)], 12)
        lathe(q, "Accent", e + o * 0.62, e + o * 0.95, [(0, r * 0.3), (1, r * 0.2)], 6)
        for i in range(bolts):
            a = TAU * i / bolts + 0.5
            bolt(q, e + (o * 0.64) + V(math.cos(a), 0, math.sin(a)) * r * 0.43, o, r * 0.1, "Accent")


def ram(q, a, b, r=0.62):
    """A chrome-rodded ram with a V-band on the barrel and an eye at both ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    m = a.lerp(b, 0.56)
    rod(q, "Detail", a, m, r, 8)
    rod(q, "Accent", m - d * 0.2, b, r * 0.62, 8)
    collar(q, m, d, r + 0.36, 0.7, "Accent", 8)
    collar(q, a.lerp(b, 0.22), d, r + 0.24, 1.0, "Hardware", 8)
    collar(q, a.lerp(b, 0.82), d, r + 0.1, 0.6, "Copper", 8)
    for e in (a, b):
        rod(q, "Hardware", e - SIDE * (r * 1.5), e + SIDE * (r * 1.5), r * 1.05, 8)
        rod(q, "Accent", e - SIDE * (r * 1.8), e + SIDE * (r * 1.8), r * 0.45, 4)




def drum(q, at, half, r, cap="Primary", bolts=4):
    """A joint across the leg: dark body with chrome lips, a painted cover, a chrome hub and flush bolts on both ends."""
    at = Vector(at)
    lathe(q, "Hardware", at - SIDE * half, at + SIDE * half, [(0, r * 0.86), (0.1, r), (0.9, r), (1, r * 0.86)], 12)
    collar(q, at, SIDE, r + 0.1, 0.8, "Accent", 12)
    for s in (1, -1):
        collar(q, at + SIDE * (s * half * 0.62), SIDE, r + 0.22, 0.55, "Detail", 8)
    for s in (1, -1):
        e, o = at + SIDE * (s * half), SIDE * s
        lathe(q, "Accent", e - o * 0.1, e + o * 0.3, [(0, r * 0.82), (1, r * 0.76)], 14)
        lathe(q, cap, e + o * 0.26, e + o * 0.62, [(0, r * 0.66), (0.6, r * 0.64), (1, r * 0.52)], 14)
        lathe(q, "Accent", e + o * 0.57, e + o * 0.88, [(0, r * 0.3), (1, r * 0.2)], 6)
        for i in range(bolts):
            a = TAU * i / bolts + 0.5
            bolt(q, e + (o * 0.58) + V(math.cos(a), 0, math.sin(a)) * r * 0.43, o, r * 0.11)


def hip(q):
    """The round black bearing on the mech: a flange with bolts on the face that looks back, then the drum the thigh turns on."""
    lathe(q, "Hardware", HIP, HIP + V(1.9, 0, 0), [(0, 2.8), (0.2, 3.3), (0.75, 3.3), (1, 2.5)], 14)
    lathe(q, "Accent", HIP + V(0.45, 0, 0), HIP + V(1.0, 0, 0), [(0, 3.4), (0.5, 3.6), (1, 3.4)], 14)
    lathe(q, "Accent", HIP + V(-0.2, 0, 0), HIP + V(0.3, 0, 0), [(0, 2.0), (1, 2.3)], 14)
    lathe(q, "Primary", HIP + V(-0.4, 0, 0), HIP + V(-0.05, 0, 0), [(0, 1.1), (1, 1.35)], 12)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        bolt(q, HIP + V(0.0, math.cos(a) * 2.6, math.sin(a) * 2.6), (-1, 0, 0), 0.34)
    drum(q, HIP + V(1.6, 0, 0), 3.2, 2.4)


def cheeks(q, at, to, s_y, w, t=0.45, ch="Detail"):
    """Two flat brackets from a joint to whatever hangs off it."""
    at, to = Vector(at), Vector(to)
    d = (to - at).normalized()
    n = d.cross(SIDE).normalized()
    for s in (1, -1):
        solid(q, ch, [[p + n * a + SIDE * (s * s_y + b) for a, b in ((-w, -t / 2), (w, -t / 2), (w, t / 2), (-w, t / 2))] for p in (at, to)])


def block(q, ch, a, b, w, y):
    """A square bone or bracket from a to b."""
    a, b = Vector(a), Vector(b)
    n = (b - a).normalized().cross(SIDE).normalized()
    c = min(w, y) * 0.3
    sec = [(-w + c, -y), (w - c, -y), (w, -y + c), (w, y - c), (w - c, y), (-w + c, y), (-w, y - c), (-w, -y + c)]
    solid(q, ch, [[p + n * i + SIDE * j for i, j in sec] for p in (a, b)])


def make(name, build_thigh, build_shin, build_foot):
    b = Remake(name, (30, 12, 40), PAINTS, MESHES)
    look3(b)
    build_thigh(b.node("keepthigh", soft=0))
    build_shin(b.node("keepshin", soft=0))
    build_foot(b.node("keepfoot", soft=0))
    return b


# ---------------------------------------------------------------- leg 1: a long hood over the knee, side pipes, a plated shin

HOOD = Arc(
    [(-12.6, 5.4), (-10.2, 11.2), (-5.4, 16.6), (0.6, 19.4), (4.0, 18.6)],
    [(-9.8, 3.4), (-6.6, 7.8), (-2.8, 12.4), (1.2, 15.6), (3.6, 16.6)],
    [2.2, 2.9, 3.0, 2.6, 1.5],
)
BLADE = Arc(
    [(3.4, 18.6), (8.2, 13.8), (11.9, 6.8), (14.2, -0.2), (14.3, -6.0)],
    [(1.6, 15.0), (4.4, 9.8), (7.2, 4.0), (9.4, -1.6), (10.4, -6.8)],
    [1.9, 2.9, 3.0, 2.7, 2.1],
)


def thigh(q):
    hip(q)
    A = HOOD
    block(q, "Hardware", HIP + V(1.5, 0, 0.6), KNEE, 1.0, 1.2)
    A.cover(q, "Hardware", 0.03, 0.97, 0.05, 0.6, -0.9, seg=8)  # the dark heart under the hood
    # three shells of the hood, each lifted over the next
    for u0, u1 in ((0.02, 0.34), (0.37, 0.68), (0.71, 1.0)):
        A.cover(q, "Primary", u0, u1, 0.42, 1.0, 0.0, 0.2, 4)
        for s in (1, -1):
            A.band(q, "Secondary", u0 + 0.02, u1 - 0.015, s * 0.32, s * 1.05, 0.22, 0.18, 4)
            A.rib(q, "Accent", u0 + 0.02, u1 - 0.02, 0.42, 0.5, s, 0.22, 0.02)
            for u in (u0 + 0.035, u1 - 0.04):
                bolt(q, A.at(u, 0.86, s * (A.w(u) + 0.02)), (0, s, 0), 0.3)
    for s in (1, -1):  # clamp ribs on the dark heart
        for u in (0.2, 0.46, 0.72):
            A.rib(q, "Detail", u - 0.022, u + 0.022, 0.08, 0.45, s, 0.28, -0.9, 1)
    # seams: a chrome clamp band round the hood with a latch
    for u in (0.355, 0.695):
        A.cover(q, "Accent", u - 0.022, u + 0.022, 0.32, 1.08, 0.3, 0.0, 1, 0.3)
        A.band(q, "Hardware", u - 0.012, u + 0.012, -0.7, 0.7, 0.5, 0.45, 1)
    for s in (1, -1):
        # louvres on the low shell, three drilled holes on the middle one, a white vented hatch near the knee
        for u in (0.1, 0.16, 0.22, 0.28):
            f = A.flank(u, 0.72, s, 0.06)
            strip(q, "Hardware", f @ Matrix.Rotation(math.radians(20), 4, "Z"), 0, 0, 0.5, 2.0, 0.0, 0.1)
            strip(q, "Primary", f @ Matrix.Rotation(math.radians(20), 4, "Z"), 0.38, 0, 0.3, 2.2, 0.0, 0.3)
        for u in (0.43, 0.52, 0.61):
            hole(q, A.flank(u, 0.72, s, 0.0), 0, 0, 0.0, 0.62)
        f = A.flank(0.82, 0.72, s, 0.02)
        plate(q, "Secondary", f, 3.6, 1.9, 0.28, 0.45)
        for x in (-0.9, 0.0, 0.9):
            strip(q, "Hardware", f, x, 0, 0.4, 1.2, 0.26, 0.1)
        for x in (-1.45, 1.45):
            bolt(q, f @ V(x, 0.55, 0.26), SIDE * s, 0.22)
        # the side pipe: from a header by the knee down the inside of the hood, V-bands and a heat-tinted tail at the hip
        y = s * 3.3
        path = [P(-0.2, 11.0, s * 1.6), P(-2.2, 10.0, y), P(-6.0, 6.6, s * 3.6), P(-9.0, 3.6, s * 3.7), P(-10.6, 1.8, s * 3.7)]
        pipe_(q, path, 0.78, every=2.9)
        collar(q, path[0], path[1] - path[0], 1.3, 0.8, "Copper", 8)
        pipetip(q, path[-1], path[-1] - path[-2], 2.4, 0.82)
        vband(q, path[2], path[3] - path[1], 0.86, 0.7, SIDE, 10)
        for i in (1, 3):  # straps that hold the pipe
            block(q, "Detail", path[i], A.at(0.5 if i == 1 else 0.2, 0.35, s * 1.8), 0.4, 0.3)
        anline(q, [P(-13.0, -1.6, s * 2.0), P(-9.0, 0.6, s * 2.4), P(-4.0, 5.6, s * 2.5), P(0.0, 9.6, s * 2.0)], 0.3)
    # a coil-over under the bone, from the hip to the knee
    coilover(q, P(-10.6, 0.2), P(-2.4, 7.8), 1.15, 5)
    block(q, "Detail", P(-12.6, 1.6), P(-10.4, 0.0), 0.6, 1.0)
    block(q, "Detail", P(-3.6, 9.8), P(-2.1, 7.6), 0.6, 1.0)
    # the thigh's end of the knee, hidden in the shin's drum
    lathe(q, "Hardware", KNEE - SIDE * 3.0, KNEE + SIDE * 3.0, [(0, 2.0), (1, 2.0)], 12)
    cheeks(q, KNEE, A.at(0.86, 0.3), 1.4, 1.2)


def shin(q):
    A = BLADE
    drum(q, KNEE, 4.1, 2.7, "Primary", 5)
    block(q, "Hardware", KNEE, A.at(0.16, 0.5), 1.6, 1.4)
    A.cover(q, "Hardware", 0.02, 0.98, 0.06, 0.66, -0.85, seg=8)
    for s in (1, -1):
        for u in (0.2, 0.5, 0.8):
            A.rib(q, "Detail", u - 0.018, u + 0.018, 0.08, 0.38, s, 0.28, -0.85, 1)
    cuts = ((0.0, 0.23), (0.255, 0.49), (0.515, 0.75), (0.775, 0.97))
    for n, (u0, u1) in enumerate(cuts):
        A.cover(q, "Secondary" if n == 2 else "Primary", u0, u1, 0.34, 1.0, 0.0, 0.3, 3)
        for s in (1, -1):
            A.band(q, "Primary" if n == 2 else "Secondary", u0 + 0.015, u1 - 0.012, s * 0.32, s * 1.05, 0.33, 0.18, 3)
            A.rib(q, "Accent", u0 + 0.012, u1 - 0.012, 0.34, 0.43, s, 0.22, 0.04)
            bolt(q, A.at(u0 + 0.03, 0.86, s * (A.w(u0 + 0.03) + 0.02)), (0, s, 0), 0.3)
    for u in (0.243, 0.503, 0.763):
        A.cover(q, "Accent", u - 0.018, u + 0.018, 0.22, 0.9, 0.2, 0.0, 1, 0.3)
    for s in (1, -1):
        for u in (0.075, 0.16):
            hole(q, A.flank(u, 0.68, s, 0.1), 0, 0, 0.0, 0.62)
        for u in (0.305, 0.37, 0.435):
            f = A.flank(u, 0.7, s, 0.1) @ Matrix.Rotation(math.radians(20), 4, "Z")
            strip(q, "Hardware", f, 0, 0, 0.55, 2.3, 0.0, 0.1)
            strip(q, "Accent", f, 0.4, 0, 0.26, 2.4, 0.0, 0.26)
        for u in (0.575, 0.665):
            hole(q, A.flank(u, 0.68, s, 0.1), 0, 0, 0.0, 0.66)
        f = A.flank(0.86, 0.68, s, 0.14)
        plate(q, "Secondary", f, 3.4, 1.9, 0.28, 0.45)
        for x in (-0.75, 0.15, 1.05):
            strip(q, "Hardware", f, x, 0, 0.4, 1.3, 0.26, 0.1)
        # braided hose along the inside
        anline(q, [P(1.0, 11.0, s * 2.2), P(3.4, 7.4, s * 3.0), P(6.4, 2.0, s * 3.3), P(8.8, -3.4, s * 3.0), P(10.0, -5.8, s * 2.2)], 0.32)
        for u in (0.42, 0.72):
            block(q, "Detail", A.at(u, 0.0, s * 2.9), A.at(u, 0.55, s * 2.0), 0.45, 0.35)
    # the coil-over across the inside of the bend
    a, c = P(0.9, 8.6), P(8.1, -3.0)
    coilover(q, a, c, 1.1, 6)
    cheeks(q, KNEE, a + V(-0.2, 0, -0.3), 1.0, 0.7)
    block(q, "Detail", c + V(-0.3, 0, -0.2), A.at(0.83, 0.3), 0.7, 1.0)


def foot(q):
    drum(q, ANKLE, 3.0, 2.1, "Primary", 4)
    a, b = ANKLE, TIP
    u = (b - a).normalized()
    at = lambda t: a.lerp(b, t)
    lathe(q, "Hardware", at(0.05), at(0.45), [(0, 1.5), (1, 1.2)], 10)
    for t, r, ch in ((0.16, 1.85, "Accent"), (0.23, 1.6, "Primary"), (0.4, 1.55, "Accent")):
        lathe(q, ch, at(t) - u * 0.4, at(t) + u * 0.4, [(0, r - 0.2), (0.3, r), (0.7, r), (1, r - 0.2)], 12)
    lathe(q, "Secondary", at(0.25), at(0.38), [(0, 1.45), (1, 1.4)], 12)
    lathe(q, "Detail", at(0.43), at(0.62), [(0, 1.3), (1, 0.98)], 10)
    lathe(q, "Copper", at(0.615), at(0.68), [(0, 1.05), (1, 0.94)], 10)
    lathe(q, "Foam", at(0.675), at(0.72), [(0, 0.98), (1, 0.9)], 10)
    lathe(q, "Accent", at(0.715), at(1.0), [(0, 0.95), (0.4, 0.66), (1, 0.05)], 10)
    n = V(-u.z, 0, u.x)
    if n.x < 0:
        n = -n
    ab = lambda d, h, y=0.0: a + u * d + n * h + SIDE * y
    for s in (1, -1):  # cobalt blades on the sides with a white line
        solid(q, "Primary", [[ab(d, h, s * y) for d, h in ((0.6, 1.0), (1.6, 2.2), (5.0, 1.7), (7.8, 0.4), (3.2, -1.5), (1.0, -1.3))] for y in (1.75, 2.4)])
        solid(q, "Secondary", [[ab(d, h, s * y) for d, h in ((2.0, 0.45), (2.0, 1.15), (5.2, 0.8), (5.2, 0.3))] for y in (2.35, 2.62)])
        for d, h in ((1.8, -0.55), (3.3, -0.65)):
            bolt(q, ab(d, h, s * 2.42), SIDE * s, 0.3)
    solid(q, "Primary", [[ab(d, h, y) for d, h in ((0.8, 1.6), (1.4, 2.5), (4.6, 1.95), (6.4, 0.95), (4.4, 1.0))] for y in (-0.9, 0.9)])
    for y in (-0.42, 0.42):
        solid(q, "Secondary", [[ab(d, h, y + dy) for d, h in ((1.6, 2.4), (1.6, 2.68), (4.5, 2.2), (4.5, 1.92))] for dy in (-0.22, 0.22)])


def build():
    return make("StreetArchSpiderLeg", thigh, shin, foot)
