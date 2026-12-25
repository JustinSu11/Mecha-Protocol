"""Picket Crawler: a riot vehicle's crawler leg, a tall straight picket blade of hinged white shields over twin rams.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. x is out, y is sideways across the leg's side view, z is up."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9500
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))


def P(x, z, y=0.0):
    return Vector((x, y, z))


HIP, KNEE, ANKLE = P(-12.8, 0), P(-1.0, 6.6), P(12.0, -13.2)
WAY = (KNEE - HIP).normalized()
RISE = Vector((-WAY.z, 0, WAY.x))


def on(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone, how far to the side."""
    return HIP + WAY * t + RISE * h + YY * y


def cyl(q, ch, a, b, r, sides=8, ends=0.12):
    if r < 1.1:  # small ones: plain ends, or the grade's triangles run out
        spun(q, ch, a, b, [(0, r), (1, r * 0.94)], min(sides, 8))
    else:
        spun(q, ch, a, b, [(0, r * 0.8), (ends, r), (1 - ends, r), (1, r * 0.8)], sides)


def hexb(q, at, n, r=0.36, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.12, at + n * r * 0.95, [(0, r), (1, r * 0.8)], 6)


def beam(q, ch, a, b, w, d=None, w1=None, d1=None):
    """A strut with cut edges from a to b: w across (y), d in the side view."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    n = u.cross(YY).normalized()
    d = d or w
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.28
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + YY * y + n * h for y, h in o])
    q.loft(ch, I4, rings)


def side(q, ch, pts, y0, y1, c=0.18):
    """A plate seen from the side: points (x, z) from y0 to y1, chamfered on the y1 face."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    d = 1 if y1 > y0 else -1
    q.loft(ch, I4, [[(p.x, y0, p.y) for p in e], [(p.x, y1 - d * c, p.y) for p in e], [(p.x, y1, p.y) for p in t]])


class Blade:
    """A curved member seen from the side: its middle line, its half depth there and its half width. `out` picks its outer face."""

    def __init__(self, line, deep, wide, out):
        self.P = [p if isinstance(p, Vector) else P(*p) for p in line]
        self.deep, self.wide, self.out = deep, wide, Vector(out)
        self.len = [0.0]
        for a, b in zip(self.P, self.P[1:]):
            self.len.append(self.len[-1] + (b - a).length)

    def _at(self, u):
        """u from 0 to 1 along the length: (index, share) of the piece of the line."""
        s = max(0.0, min(1.0, u)) * self.len[-1]
        i = 0
        while i < len(self.P) - 2 and self.len[i + 1] < s:
            i += 1
        return i, (s - self.len[i]) / (self.len[i + 1] - self.len[i])

    def mid(self, u):
        i, f = self._at(u)
        return self.P[i].lerp(self.P[i + 1], f)

    def d(self, u):
        i, f = self._at(u)
        return self.deep[i] + (self.deep[i + 1] - self.deep[i]) * f

    def w(self, u):
        i, f = self._at(u)
        return self.wide[i] + (self.wide[i + 1] - self.wide[i]) * f

    def way(self, u):
        return (self.mid(min(u + 0.04, 1)) - self.mid(max(u - 0.04, 0))).normalized()

    def n(self, u):
        t = self.way(u)
        n = Vector((-t.z, 0, t.x))
        return n if n.dot(self.out) > 0 else -n

    def at(self, u, k=1.0, y=0.0, h=0.0):
        """k: -1 the inner face, 1 the outer face. h: further out in studs."""
        return self.mid(u) + self.n(u) * (self.d(u) * k + h) + YY * y

    def core(self, q, ch, u0=0.0, u1=1.0, wide=0.6, deep=0.8, steps=6):
        rings = []
        for j in range(steps + 1):
            u = u0 + (u1 - u0) * j / steps
            w, d = self.w(u) * wide, self.d(u) * deep
            c = min(w, d) * 0.3
            o = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
            rings.append([self.mid(u) + YY * y + self.n(u) * h for y, h in o])
        q.loft(ch, I4, rings)

    def shield(self, q, ch, u0, u1, grow=1.0, lift=0.0, t=0.8, keel=0.3, steps=3, flare=0.3, k=1.0, tip=1.0):
        """One plate over a face, a little higher at its lower end. k = -1 puts it on the inner face.
        tip: how much of its section is left at u0; a small number ends it in a point."""
        rings = []
        for j in range(steps + 1):
            s = j / steps
            u = u0 + (u1 - u0) * s
            f = tip if j == 0 else 1.0
            w = self.w(u) * grow * f
            c = min(0.45, w * 0.4)
            sec = [(-w, -t * f), (-w, -c), (-w + c, 0), (0, keel * f), (w - c, 0), (w, -c), (w, -t * f)]
            rings.append([self.at(u, k, y, (h + lift + flare * s) * k) for y, h in sec])
        q.loft(ch, I4, rings)

    def top(self, u0, u1, u, y, grow=1.0, lift=0.0, keel=0.3, flare=0.3, k=1.0, h=0.0):
        """A point on the face of the shield that `shield` draws with the same numbers."""
        s = (u - u0) / (u1 - u0)
        w = self.w(u) * grow
        flat = w - min(0.45, w * 0.4)
        ridge = keel * max(0.0, 1 - abs(y) / flat) if flat > 0 else 0
        return self.at(u, k, y, (lift + flare * s + ridge + h) * k)

    def bolt(self, q, u0, u1, u, y, r=0.36, **how):
        k = how.get("k", 1.0)
        hexb(q, self.top(u0, u1, u, y, **how), self.n(u) * k, r)

    def flank(self, q, ch, u0, u1, k0, k1, s, y0, y1, c=0.18, steps=3):
        """A plate on a side of the member, between the depths k0 and k1, from the width y0 to y1 (shares of the half width)."""
        us = [u0 + (u1 - u0) * j / steps for j in range(steps + 1)]
        outer = [self.at(u, k1) for u in us]
        inner = [self.at(u, k0) for u in reversed(us)]
        ym = self.w((u0 + u1) / 2)
        side(q, ch, [(p.x, p.z) for p in outer + inner], s * ym * y0, s * ym * y1, c)

    def on_flank(self, u0, u1, u, k, s, y1, h=0.0):
        return self.at(u, k, s * (self.w((u0 + u1) / 2) * y1 + h))


def stripe(q, at, right, up, w, h, n):
    """A black and yellow warning edge."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()

    def quad(ch, pts, lo, hi):
        q.loft(ch, I4, [[at + r * x + u * y + out * z for x, y in pts] for z in (lo, hi)])

    quad("Accent", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -0.5, 0.16)
    s = w / n
    for i in range(n):
        x = -w / 2 + s * i + s * 0.04
        quad("Primary", [(x, -h / 2 + 0.16), (x + s * 0.46, -h / 2 + 0.16), (x + s * 0.92, h / 2 - 0.16), (x + s * 0.46, h / 2 - 0.16)], 0.05, 0.33)


def band_on(q, blade, u, h, w, n, k=1.0, lift=0.0):
    """A warning edge lying across a face of the member."""
    nn, t = blade.n(u) * k, blade.way(u)
    r = t.cross(nn).normalized()
    up = nn.cross(r).normalized()
    stripe(q, blade.at(u, k, 0, lift * k), r, up, w, h, n)


def mesh(q, at, right, up, w, h, lift=0.55, nx=4, ny=3):
    """A steel mesh guard in a tube frame on four legs."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()

    def T(x, y, z=lift):
        return at + r * x + u * y + out * z

    a, b = w / 2, h / 2
    for p0, p1 in (((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b))):
        d = (T(*p1) - T(*p0)).normalized() * 0.25
        pipe(q, "Hardware", [T(*p0) - d, T(*p1) + d], 0.3, 6, 1)
    for i in range(1, nx):
        x = -a + i * w / nx
        pipe(q, "Detail", [T(x, -b), T(x, b)], 0.17, 4, 1)
    for i in range(1, ny):
        y = -b + i * h / ny
        pipe(q, "Detail", [T(-a, y, lift + 0.1), T(a, y, lift + 0.1)], 0.17, 4, 1)
    for x in (-a, a):
        for y in (-b, b):
            cyl(q, "Detail", T(x, y, -0.3), T(x, y, lift + 0.42), 0.44, 6)


def hinge(q, at, along=YY, w=2.0, r=0.45):
    at, a = Vector(at), Vector(along).normalized()
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        s = -w / 2 + w / 3 * i
        cyl(q, ch, at + a * (s + 0.04), at + a * (s + w / 3 - 0.04), r * (1.12 if i == 1 else 1))


def ram(q, a, b, r, marks=(0.22, 0.42, 0.82)):
    """A hydraulic ram with eyes, a yellow gland, a sleeve and dark clamps, so no stretch of it is bare."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.6)
    cyl(q, "Hardware", a, m, r, 10, 0.05)
    cyl(q, "Accent", m - u * 0.45, m + u * 0.35, r * 1.36, 10)
    cyl(q, "Detail", m, b, r * 0.64, 8, 0.02)
    for t, ch, rr, half in ((marks[0], "Detail", r * 1.28, 0.4), (marks[1], "Hardware", r * 1.3, 0.75), (marks[2], "Hardware", r * 1.0, 0.4)):
        p = a.lerp(b, t)
        cyl(q, ch, p - u * half, p + u * half, rr, 10)
    for e in (a, b):
        cyl(q, "Detail", e - YY * r * 1.45, e + YY * r * 1.45, r * 0.95, 8)


def hose(q, pts, r=0.34, every=2.8):
    path = pipe(q, "Hardware", [Vector(p) for p in pts], r, 6, 2)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.1, e + d * r * 2.6, r * 1.6)
    steps = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(steps)
    count = max(1, math.ceil(total / every) - 1)
    for i in range(count):
        left = total * (i + 1) / (count + 1)
        for a, b, d in zip(path, path[1:], steps):
            if left <= d:
                break
            left -= d
        at, u = a.lerp(b, left / d), (b - a).normalized()
        cyl(q, "Hardware", at - u * 0.4, at + u * 0.4, r * 1.7)


def hub(q, at, half, r, n=5, cap="Accent"):
    """A joint: a ribbed black drum, a white collar and a yellow cap with a ring of bolts on each side."""
    at = Vector(at)
    spun(q, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.82), (0.05, r), (0.28, r), (0.31, r * 0.82), (0.69, r * 0.82), (0.72, r), (0.95, r), (1, r * 0.82)], 14)
    cyl(q, "Detail", at - YY * half * 0.14, at + YY * half * 0.14, r * 1.06, 14)
    for s in (-1, 1):
        cyl(q, "Secondary", at + YY * s * (half - 0.15), at + YY * s * (half + 0.3), r * 0.84, 14)
        cyl(q, cap, at + YY * s * (half + 0.18), at + YY * s * (half + 0.66), r * 0.45, 12)
        hexb(q, at + YY * s * (half + 0.66), (0, s, 0), r * 0.22)
        for i in range(n):
            t = TAU * i / n + 0.3
            hexb(q, at + Vector((math.cos(t) * r * 0.65, s * (half + 0.3), math.sin(t) * r * 0.65)), (0, s, 0), 0.34)


def mount(q):
    """The round black bearing that joins the body, and the hip drum."""
    spun(q, "Hardware", P(-15, 0), P(-13.4, 0), [(0, 2.6), (0.18, 3.25), (0.78, 3.25), (1, 2.6)], 16)
    cyl(q, "Secondary", P(-13.6, 0), P(-12.9, 0), 2.95, 16)
    for i in range(8):
        t = TAU * i / 8 + 0.4
        hexb(q, Vector((-12.9, math.cos(t) * 2.4, math.sin(t) * 2.4)), (1, 0, 0), 0.34)
    hub(q, HIP, 3.4, 2.1)
    # the face of the bearing: a white ring, a black cap, a warning bar and bolts
    spun(q, "Secondary", P(-14.8, 0), P(-15.05, 0), [(0, 2.25), (1, 2.05)], 14)
    spun(q, "Hardware", P(-14.95, 0), P(-15.2, 0), [(0, 1.35), (1, 1.25)], 12)
    stripe(q, P(-15.2, 0), (0, -1, 0), (0, 0, 1), 2.0, 0.7, 2)
    for i in range(6):
        t = TAU * i / 6
        hexb(q, Vector((-15.05, math.cos(t) * 1.72, math.sin(t) * 1.72)), (-1, 0, 0), 0.32)


def rams_thigh(q, low=0.0):
    """Under the thigh: two rams on a bracket at each end, and two hoses. `low` lets them hang further under a thick thigh."""
    for s in (-1, 1):
        ram(q, on(1.7, -2.0 - low, s * 1.3), on(11.4, -2.3 - low, s * 1.3), 0.68)
        hose(q, [on(1.2, -0.9, s * 2.7), on(4.4, -2.6 - low, s * 3.0), on(8.2, -2.2 - low, s * 2.9), on(11.2, -0.6, s * 2.3)], 0.32)
    for t in (1.7, 11.4):
        beam(q, "Primary", on(t, 0.2), on(t, -2.9 - low), 2.2, 0.6)
        for s in (-1, 1):
            hexb(q, on(t, -2.0 - low, s * 2.2), (0, s, 0), 0.34)


def thigh_core(q, end=12.4):
    beam(q, "Hardware", on(0.6, 0.1), on(end, 0.1), 1.6, 1.1)
    for t in (3.2, 5.6, 8.0, 10.4):
        beam(q, "Detail", on(t - 0.32, 0.1), on(t + 0.32, 0.1), 2.0, 1.45)


def shin_rams(q, a_off=(-0.4, -2.3), b_at=0.66, b_off=(-1.7, -1.1), y=1.4):
    """The two rams that cross the inside of the bend, and their pins."""
    for s in (-1, 1):
        a = KNEE + P(a_off[0], a_off[1], s * y)
        b = KNEE.lerp(ANKLE, b_at) + P(b_off[0], b_off[1], s * y)
        ram(q, a, b, 0.62)
        hose(q, [KNEE + P(0.6, -1.2, s * 2.6), KNEE + P(1.4, -5.6, s * 2.8), KNEE + P(6.2, -13.4, s * 2.6), KNEE + P(11.0, -18.6, s * 2.0)], 0.32)
    for at in (KNEE + P(a_off[0], a_off[1]), KNEE.lerp(ANKLE, b_at) + P(b_off[0], b_off[1])):
        cyl(q, "Hardware", at - YY * 2.3, at + YY * 2.3, 0.5)
        beam(q, "Primary", at, KNEE.lerp(ANKLE, 0.02 if at.z > 0 else b_at + 0.05), 0.7, 0.55)
        for s in (-1, 1):
            cyl(q, "Accent", at + YY * s * 2.1, at + YY * s * 2.55, 0.75)


def bone(q):
    """The black bone of the shin, with ribs that carry a yellow band."""
    beam(q, "Hardware", KNEE, P(11.9, -12.9), 1.2, 0.95, 1.0, 0.85)
    for t in (0.2, 0.42, 0.64, 0.86):
        a, b = KNEE.lerp(ANKLE, t - 0.028), KNEE.lerp(ANKLE, t + 0.028)
        beam(q, "Detail", a, b, 1.5, 1.25)
        for s in (-1, 1):
            hexb(q, (a + b) / 2 + YY * s * 1.45, (0, s, 0), 0.36)


def point(q, wide=1.0, inner=True):
    """The one sharp tip: a black spike, a white guard on its outer face and yellow cheeks."""
    hub(q, ANKLE, 2.5, 1.95)
    rings = []
    # its outer face stays behind the guard
    for x, z, w, din, dout in ((12.0, -13.6, 1.9, 1.6, 1.3), (13.0, -16.0, 1.9, 1.4, 0.75), (13.6, -18.0, 1.2, 0.95, 0.55), (13.96, -20.0, 0.12, 0.1, 0.1)):
        sec = [(-w, -din * 0.4), (-w * 0.6, -din), (w * 0.6, -din), (w, -din * 0.4), (w, dout * 0.4), (w * 0.6, dout), (-w * 0.6, dout), (-w, dout * 0.4)]
        rings.append([P(x + a, z, y * wide) for y, a in sec])
    q.loft("Hardware", I4, rings)
    # the white guard: whole, from a straight edge under the ankle drum down to the yellow collar
    face = ((14.02, 14.55, -14.55, 2.15), (14.05, 14.8, -15.7, 2.3), (13.95, 14.55, -17.45, 1.9))
    rings = []
    for x0, x1, z, w in face:
        w *= wide
        sec = [(-w, x0), (w, x0), (w, x1 - 0.22), (w - 0.35, x1), (-w + 0.35, x1), (-w, x1 - 0.22)]
        rings.append([P(x, z, y) for y, x in sec])
    q.loft("Secondary", I4, rings)
    # the collar that closes it above the tip
    rings = []
    for x0, x1, z, w in ((12.9, 14.55, -17.3, 2.05), (13.05, 14.75, -17.65, 2.15), (13.2, 14.55, -18.15, 1.8)):
        w *= wide
        sec = [(-w, x0), (w, x0), (w, x1 - 0.25), (w - 0.3, x1), (-w + 0.3, x1), (-w, x1 - 0.25)]
        rings.append([P(x, z, y) for y, x in sec])
    q.loft("Accent", I4, rings)
    stripe(q, P(14.95, -15.75), YY, (0, 0, 1), 3.5 * wide, 1.25, 3)
    for y in (-1.4, 1.4):
        hexb(q, (14.55, y * wide, -14.85), (1, 0, 0), 0.32)
        hexb(q, (14.6, y * wide, -16.8), (1, 0, 0), 0.32)
    for s in (-1, 1):
        # ties the guard to the tip
        beam(q, "Hardware", P(12.9, -15.2, s * 0.9), P(14.2, -15.2, s * 0.9), 0.4, 0.5)
        side(q, "Accent", [(10.9, -13.9), (13.3, -13.7), (13.9, -16.0), (13.1, -17.5), (11.6, -15.6)], s * 1.7 * wide, s * 2.6 * wide)
        side(q, "Primary", [(11.8, -14.6), (13.0, -14.6), (13.3, -16.0), (12.5, -15.9)], s * 2.5 * wide, s * 2.85 * wide, 0.1)
        for x, z in ((11.5, -14.3), (12.9, -14.2), (13.2, -16.6)):
            hexb(q, (x, s * 2.6 * wide, z), (0, s, 0), 0.32)
        if inner:
            cyl(q, "Detail", P(11.5, -15.8, s * 1.0), P(12.9, -17.9, s * 0.6), 0.45)


def node_build(name, thigh, shin, foot):
    b = Remake(name, (30, 12, 40), COL, MESHES)
    look(b, **LOOK)
    for piece, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node("keep" + piece, soft=0))
    return b


# Design 1: the picket.


def thigh(q):
    mount(q)
    thigh_core(q)
    a = Blade([on(1.2, 0.9), on(6.4, 1.7), on(12.2, 1.0)], [1.3, 2.9, 1.5], [1.9, 2.9, 2.0], RISE)
    a.core(q, "Primary", 0.05, 0.95, 0.75, 0.75)
    for u0, u1, grow, lift in ((0.0, 0.5, 1.0, 0.0), (0.46, 1.0, 1.06, 0.15)):
        a.shield(q, "Secondary", u0, u1, grow, lift)
        for y in (-1.0, 1.0):
            w = a.w((u0 + u1) / 2) * grow * 0.66
            for u in (u0 + 0.07, u1 - 0.07):
                a.bolt(q, u0, u1, u, y * w, grow=grow, lift=lift)
    # a hatch with slots on the rear shield, a warning edge on the front one
    a.shield(q, "Primary", 0.13, 0.36, 0.52, 0.34, 0.5, keel=0.3, flare=0.12)
    for u in (0.19, 0.27):
        a.shield(q, "Detail", u, u + 0.045, 0.34, 0.62, 0.4, keel=0.3, steps=1, flare=0.0)
    hinge(q, a.top(0.0, 0.5, 0.485, 0, lift=0.0), w=3.0)
    band_on(q, a, 0.77, 1.5, 4.0, 4, lift=0.8)
    for s in (-1, 1):
        a.flank(q, "Secondary", 0.1, 0.44, -0.55, 0.55, s, 0.6, 1.0)
        a.flank(q, "Accent", 0.54, 0.9, -0.6, 0.4, s, 0.6, 1.02)
        a.flank(q, "Primary", 0.18, 0.36, -0.3, 0.25, s, 0.9, 1.14, 0.1, 1)
        for u, k in ((0.62, -0.25), (0.8, -0.2), (0.72, 0.1)):
            hexb(q, a.on_flank(0.54, 0.9, u, k, s, 1.02), (0, s, 0), 0.36)
        for u, k in ((0.14, 0.3), (0.4, 0.3), (0.14, -0.35), (0.4, -0.35)):
            hexb(q, a.on_flank(0.1, 0.44, u, k, s, 1.0), (0, s, 0), 0.34)
    rams_thigh(q)


BLADE = Blade([(-3.4, 19.35), (1.8, 8.4), (7.0, -2.4), (11.7, -12.2)], [0.2, 1.9, 2.55, 1.3], [0.3, 2.1, 2.7, 1.7], (1, 0, 0.5))


def shin(q):
    hub(q, KNEE, 3.3, 2.2)
    bone(q)
    b = BLADE
    b.core(q, "Primary", 0.02, 0.97, 0.62, 0.7, 8)
    # four pickets, each over the next, the top one ending in a point
    cuts = ((0.0, 0.27, 1.0, 0.0), (0.24, 0.5, 1.05, 0.12), (0.47, 0.75, 1.05, 0.12), (0.72, 0.98, 1.08, 0.05))
    for i, (u0, u1, grow, lift) in enumerate(cuts):
        b.shield(q, "Accent" if i == 0 else "Secondary", u0, u1, grow, lift, 0.75, 0.35, tip=0.12 if i == 0 else 1.0)
        if i:
            w = b.w((u0 + u1) / 2) * grow * 0.62
            for y in (-w, w):
                for u in (u0 + 0.045, u1 - 0.035):
                    b.bolt(q, u0, u1, u, y, grow=grow, lift=lift, keel=0.35)
    # the spike above: a collar with a white plate on each side
    b.shield(q, "Primary", 0.095, 0.135, 1.22, 0.2, 0.9, 0.35, 1, 0.0)
    band_on(q, b, 0.165, 1.0, 1.7, 2, lift=0.62)
    for s in (-1, 1):
        b.flank(q, "Secondary", 0.07, 0.2, -0.5, 0.45, s, 0.5, 1.12, 0.14, 2)
        beam(q, "Primary", b.on_flank(0.07, 0.2, 0.09, -0.1, s, 1.12, 0.05), b.on_flank(0.07, 0.2, 0.14, -0.05, s, 1.12, 0.05), 0.16, 0.3)
        hexb(q, b.on_flank(0.07, 0.2, 0.17, 0.0, s, 1.12), (0, s, 0), 0.32)
    for u in (0.245, 0.48, 0.73):
        hinge(q, b.at(u, 1.0, 0, 0.5), w=min(3.0, b.w(u) * 1.3), r=0.4)
    # the upper picket: a vision slot; the middle one: a mesh guard; the lower one: a warning edge
    b.shield(q, "Primary", 0.31, 0.43, 0.5, 0.5, 0.4, 0.35, 1, 0.08)
    b.shield(q, "Detail", 0.35, 0.39, 0.32, 0.72, 0.35, 0.35, 1, 0.0)
    u = 0.61
    mesh(q, b.at(u, 1.0, 0, 0.3), b.way(u).cross(b.n(u)), b.n(u).cross(b.way(u).cross(b.n(u))), 4.0, 4.6, 0.5, 4, 4)
    band_on(q, b, 0.86, 1.6, 3.8, 4, lift=0.8)
    for s in (-1, 1):
        # flanks: a white plate on a black one, with slots between them
        b.flank(q, "Secondary", 0.22, 0.42, -0.5, 0.62, s, 0.55, 0.95)
        b.flank(q, "Secondary", 0.47, 0.7, -0.72, 0.66, s, 0.55, 0.98)
        b.flank(q, "Primary", 0.73, 0.94, -0.8, 0.6, s, 0.55, 1.0)
        b.flank(q, "Accent", 0.755, 0.9, -0.45, 0.3, s, 0.9, 1.18, 0.1, 2)
        for u in (0.515, 0.575, 0.635):
            a0, a1 = b.on_flank(0.47, 0.7, u, -0.42, s, 0.98, 0.05), b.on_flank(0.47, 0.7, u + 0.012, 0.36, s, 0.98, 0.05)
            beam(q, "Primary", a0, a1, 0.16, 0.34)
        for u0, u1, y1, spots in (
            (0.22, 0.42, 0.95, ((0.25, 0.3), (0.39, 0.3), (0.38, -0.2))),
            (0.47, 0.7, 0.98, ((0.495, 0.4), (0.67, 0.4), (0.67, -0.45), (0.495, -0.45))),
            (0.73, 0.94, 1.18, ((0.78, -0.1), (0.875, -0.1))),
        ):
            for u, k in spots:
                hexb(q, b.on_flank(u0, u1, u, k, s, y1), (0, s, 0), 0.36)
    # a tube ram bar over the outer edge of the upper pickets, in clamps
    for s in (-1, 1):
        pts = [b.at(u, 1.0, s * b.w(u) * 0.95, h) for u, h in ((0.2, 0.3), (0.27, 1.25), (0.45, 1.3), (0.52, 0.35))]
        pipe(q, "Hardware", pts, 0.4, 8, 1)
        for p0, p1, t in ((pts[1], pts[2], 0.12), (pts[1], pts[2], 0.5), (pts[1], pts[2], 0.86)):
            d = (p1 - p0).normalized()
            m = p0.lerp(p1, t)
            cyl(q, "Accent" if t == 0.5 else "Detail", m - d * 0.45, m + d * 0.45, 0.62)
    # brackets that hold the blade on the knee and the bone
    for u, t in ((0.4, 0.06), (0.62, 0.45), (0.86, 0.82)):
        beam(q, "Hardware", KNEE.lerp(ANKLE, t), b.at(u, -0.3), 0.9, 0.7)
        for s in (-1, 1):
            hexb(q, KNEE.lerp(ANKLE, t).lerp(b.at(u, -0.3), 0.5) + YY * s * 0.9, (0, s, 0), 0.34)
    shin_rams(q)


def build():
    return node_build("RiotSpiderLeg", thigh, shin, point)
