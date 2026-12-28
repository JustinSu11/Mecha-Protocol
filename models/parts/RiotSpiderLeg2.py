"""Truncheon: a riot vehicle's crawler leg whose blade is a giant black baton with white guard rings and shell shields.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. x is out, y is sideways across the leg's side view, z is up."""

from kit.tier_riot import *  # noqa: F403
from parts.RiotSpiderLeg import (
    ANKLE, CH, HIP, I4, KNEE, MESHES, P, RISE, WAY, YY, beam, bone, cyl, hexb, hinge, hub, mesh, mount, node_build, on, point, rams_thigh, shin_rams, side,
    thigh_core,
)  # fmt: skip

GRADE = "Riot"
PLAIN = 9500


class Club:
    """A round member along a straight axis, with a radius that changes on the way. Angle 0 is its outer face, 90 is +y."""

    def __init__(self, a, b, prof, out=(1, 0, 0.5)):
        self.a, self.b, self.prof = Vector(a), Vector(b), prof
        self.u = (self.b - self.a).normalized()
        o = Vector(out)
        self.n = (o - self.u * o.dot(self.u)).normalized()

    def r(self, t):
        for (t0, r0), (t1, r1) in zip(self.prof, self.prof[1:]):
            if t <= t1:
                return r0 + (r1 - r0) * max(0.0, t - t0) / (t1 - t0)
        return self.prof[-1][1]

    def mid(self, t):
        return self.a.lerp(self.b, t)

    def way(self, deg):
        a = math.radians(deg)
        return self.n * math.cos(a) + YY * math.sin(a)

    def at(self, t, deg, h=0.0):
        return self.mid(t) + self.way(deg) * (self.r(t) + h)

    def body(self, q, ch, sides=12):
        spun(q, ch, self.a, self.b, self.prof, sides)

    def ring(self, q, ch, t0, t1, h, sides=12, c=0.25):
        """A collar round the club, `h` proud of it."""
        a, b = self.mid(t0), self.mid(t1)
        r0, r1 = self.r(t0), self.r(t1)
        e = c / max((b - a).length, 0.01)
        spun(q, ch, a, b, [(0, r0 + h - c), (e, r0 + h), (1 - e, r1 + h), (1, r1 + h - c)], sides)

    def bolts(self, q, t, h, n=6, turn=15, r=0.34):
        for i in range(n):
            deg = turn + 360 * i / n
            hexb(q, self.at(t, deg, h), self.way(deg), r)

    def hazard(self, q, t0, t1, h, n=10):
        """A black and yellow ring: yellow all round, with slanted black bars on it."""
        self.ring(q, "Accent", t0, t1, h, 16, 0.15)
        for i in range(n):
            d = 360 / n * i
            w = 360 / n * 0.46
            rings = []
            for t, skew in ((t0 + (t1 - t0) * 0.06, 0), (t1 - (t1 - t0) * 0.06, w * 0.9)):
                rings.append([self.at(t, d + skew + dd, h + hh) for dd, hh in ((0, -0.35), (w, -0.35), (w, 0.22), (0, 0.22))])
            q.loft("Primary", I4, rings)

    def shell(self, q, ch, t0, t1, deg0, deg1, lo=-0.2, hi=0.55, steps=4):
        """A thick curved shield over a part of the round."""
        rings = []
        for t in (t0, (t0 + t1) / 2, t1):
            degs = [deg0 + (deg1 - deg0) * i / steps for i in range(steps + 1)]
            outer = [self.at(t, d, hi - (0.22 if i in (0, steps) else 0)) for i, d in enumerate(degs)]
            rings.append(outer + [self.at(t, d, lo) for d in reversed(degs)])
        q.loft(ch, I4, rings)


BATON = Club(P(-5.0, 18.7), P(11.55, -11.3), [(0, 0.8), (0.035, 1.35), (0.3, 1.5), (0.42, 2.05), (0.74, 2.85), (0.94, 2.75), (1, 2.0)])


def thigh(q):
    mount(q)
    thigh_core(q)
    d = Club(on(1.9, 0.6), on(11.0, 0.6), [(0, 2.3), (0.06, 2.65), (0.45, 2.85), (0.92, 2.6), (1, 2.2)], RISE)
    d.body(q, "Primary", 14)
    for t0, t1 in ((0.015, 0.115), (0.45, 0.55), (0.87, 0.985)):
        d.ring(q, "Secondary", t0, t1, 0.34, 14)
        d.bolts(q, (t0 + t1) / 2, 0.34, 3)
    # two white shields on top, a warning edge between hoops, grip ribs under them
    for t0, t1 in ((0.135, 0.42), (0.575, 0.845)):
        d.shell(q, "Primary", t0, t1, -62, 62, -0.2, 0.62)
        d.shell(q, "Secondary", t0 + 0.05, t1 - 0.05, -30, 30, 0.4, 0.92, 2)
        for deg in (-46, 46):
            for t in (t0 + 0.04, t1 - 0.04):
                hexb(q, d.at(t, deg, 0.6), d.way(deg), 0.34)
        for t in (t1 - 0.1,):
            a, b = d.at(t, -18, 1.02), d.at(t, 18, 1.02)
            beam(q, "Hardware", a, b, 0.3, 0.22)
        for s in (-1, 1):
            d.shell(q, "Accent", t0 + 0.02, t1 - 0.02, s * 74, s * 104, -0.15, 0.4, 2)
            hexb(q, d.at((t0 + t1) / 2, s * 89, 0.4), d.way(s * 89), 0.36)
        for deg in (145, 215):
            d.shell(q, "Hardware", t0, t1, deg - 9, deg + 9, -0.15, 0.42, 1)
    hinge(q, d.at(0.5, 0, 0.62), YY, 2.6, 0.45)
    rams_thigh(q, 1.25)


def shin(q):
    hub(q, KNEE, 3.3, 2.2)
    bone(q)
    c = BATON
    c.body(q, "Primary", 14)
    # the tip of the baton and its grip: white and steel collars, a warning ring
    c.ring(q, "Secondary", 0.035, 0.075, 0.45)
    c.ring(q, "Detail", 0.105, 0.135, 0.4)
    c.ring(q, "Secondary", 0.165, 0.2, 0.45)
    c.hazard(q, 0.245, 0.31, 0.45, 8)
    for t in (0.055, 0.183):
        c.bolts(q, t, 0.45, 3, 60)
    c.ring(q, "Detail", 0.39, 0.425, 0.35)
    c.bolts(q, 0.408, 0.35, 2, 0)
    # the middle: a white shield with a mesh guard, grip ribs on the rest of the round
    c.shell(q, "Secondary", 0.445, 0.575, -70, 70, -0.2, 0.6)
    for deg in (-55, 55):
        for t in (0.465, 0.555):
            hexb(q, c.at(t, deg, 0.58), c.way(deg), 0.36)
    u = c.u
    mesh(q, c.at(0.51, 0, 0.5), u.cross(c.n), c.n.cross(u.cross(c.n)), 2.6, 3.6, 0.45, 3, 4)
    # the white guard ring, with a black seam and bolts
    c.ring(q, "Secondary", 0.595, 0.69, 0.55, 14)
    c.ring(q, "Hardware", 0.632, 0.653, 0.8, 14, 0.15)
    c.bolts(q, 0.613, 0.55, 4, 0)
    c.bolts(q, 0.672, 0.55, 4, 45)
    # the lower body: two shields, a warning ring near the point
    c.shell(q, "Primary", 0.715, 0.855, -58, 58, -0.2, 0.6)
    c.shell(q, "Accent", 0.74, 0.83, -22, 22, 0.45, 0.92, 2)
    for t in (0.76, 0.785, 0.81):
        beam(q, "Hardware", c.at(t, -14, 1.02), c.at(t, 14, 1.02), 0.16, 0.2)
    for deg in (-42, 42):
        for t in (0.735, 0.835):
            hexb(q, c.at(t, deg, 0.58), c.way(deg), 0.36)
    c.hazard(q, 0.875, 0.935, 0.45, 12)
    c.ring(q, "Detail", 0.962, 0.99, 0.4, 10)
    # white side plates with a black slot and four bolts
    for s in (-1, 1):
        for t0, t1 in ((0.445, 0.575), (0.715, 0.862)):
            c.shell(q, "Secondary", t0 + 0.008, t1 - 0.008, s * 68, s * 120, -0.15, 0.42, 2)
            c.shell(q, "Primary", t0 + 0.035, t1 - 0.035, s * 89, s * 99, 0.2, 0.86, 1)
            for t in (t0 + 0.022, t1 - 0.022):
                for deg in (77, 111):
                    hexb(q, c.at(t, s * deg, 0.34), c.way(s * deg), 0.34)
    for t0, t1 in ((0.445, 0.575), (0.715, 0.855)):
        for deg in (148, 212):
            c.shell(q, "Hardware", t0, t1, deg - 9, deg + 9, -0.15, 0.45, 1)
    for deg in (0, 90, 180, 270):
        c.shell(q, "Hardware", 0.33, 0.38, deg - 16, deg + 16, -0.15, 0.4, 1)
    # a side strap bar over the white ring, in clamps
    for s in (-1, 1):
        pts = [c.at(t, s * 68, h) for t, h in ((0.555, 0.45), (0.585, 1.35), (0.7, 1.35), (0.73, 0.45))]
        pipe(q, "Hardware", pts, 0.38, 6, 1)
        d = (pts[2] - pts[1]).normalized()
        for t in (0.18, 0.82):
            m = pts[1].lerp(pts[2], t)
            cyl(q, "Accent", m - d * 0.42, m + d * 0.42, 0.6)
    # brackets that hold the baton on the knee and the bone
    for u_, t in ((0.4, 0.04), (0.64, 0.42), (0.88, 0.82)):
        beam(q, "Hardware", KNEE.lerp(ANKLE, t), c.mid(u_), 0.9, 0.7)
    shin_rams(q)


def build():
    return node_build("RiotSpiderLeg2", thigh, shin, point)
