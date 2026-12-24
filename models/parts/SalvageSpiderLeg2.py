"""Forklift Crawler: a crab's hooked leg with a forklift's lifting mast on its knee and a broad chisel for a tip.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.SalvageSpiderLeg import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000


class Blade:
    """A segmented blade between an outer and an inner edge in the side view, ordered from its upper end down."""

    def __init__(self, outer, inner, half, keel=0.18, flat=0.72):
        self.o, self.i, self.half, self.keel, self.flat = outer, inner, half, keel, flat

    def at(self, t, k=1.0, y=0.0, off=0.0):
        o, i = along_line(self.o, t), along_line(self.i, t)
        a, b = P(o.x, o.y), P(i.x, i.y)
        return b.lerp(a, k) + (a - b).normalized() * off + YY * y

    def w(self, t):
        f = min(max(t, 0), 1) * (len(self.half) - 1)
        i = min(int(f), len(self.half) - 2)
        return self.half[i] + (self.half[i + 1] - self.half[i]) * (f - i)

    def out(self, t):
        return (self.at(t, 1.0, 0, 1.0) - self.at(t, 1.0)).normalized()

    def down(self, t):
        return (self.at(min(t + 0.06, 1), 0.5) - self.at(max(t - 0.06, 0), 0.5)).normalized()

    def shell(self, q, ch, seg, thick=1.2, n=4):
        """One overlapping segment of armor, flared toward its lower end. seg = (t0, t1, lift)."""
        t0, t1, lift = seg
        rings = []
        for j in range(n + 1):
            s = j / n
            t = t0 + (t1 - t0) * s
            w, f = self.w(t) * (0.9 if j == 0 else 1.0), self.flat
            sec = [(-w, -thick), (-w, -0.5), (-w * f, 0), (0, self.keel), (w * f, 0), (w, -0.5), (w, -thick)]
            rings.append([self.at(t, 1.0, y, lift + 0.4 * s + h) for y, h in sec])
        q.loft(ch, I4, rings)

    def face(self, seg, t, y, h=0.0):
        """A point h over the segment."""
        t0, t1, lift = seg
        w = self.w(t)
        flat = w * self.flat
        k = self.keel * (1 - abs(y) / flat) if abs(y) < flat else -0.5 * (abs(y) - flat) / max(w - flat, 0.1)
        return self.at(t, 1.0, y, lift + 0.4 * (t - t0) / (t1 - t0) + k + h)

    def patch(self, q, seg, a, b, y0, y1, ch, h):
        ys = sorted({y0, y1, (y0 + y1) / 2} | ({0.0} if y0 < 0 < y1 else set()))
        rings = []
        for t in (a, (a + b) / 2, b):
            rings.append([self.face(seg, t, y0, -0.25), *[self.face(seg, t, y, h) for y in ys], self.face(seg, t, y1, -0.25)])
        q.loft(ch, I4, rings)

    def steel(self, q, k, seg, a, b, y0, y1):
        """An old patch: a dark gasket, a bare steel plate and four new bolts."""
        self.patch(k, seg, a, b, y0, y1, "Hardware", 0.14)
        self.patch(k, seg, a + 0.012, b - 0.012, y0 + 0.25, y1 - 0.25, "Ivory", 0.34)
        for t in (a + 0.028, b - 0.028):
            for y in (y0 + 0.65, y1 - 0.65):
                hexb(q, self.face(seg, t, y, 0.42), self.out(t), 0.32)

    def louvre(self, q, k, seg, a, b, half, n=3):
        self.patch(k, seg, a, b, -half, half, "Ivory", 0.3)
        for i in range(n):
            t = a + (b - a) * (i + 0.5) / n
            bar(q, "Hardware", self.face(seg, t, -half + 0.45, 0.42), self.face(seg, t, half - 0.45, 0.42), 0.24, 0.16) if False else None
            self.patch(k, seg, t - (b - a) / n * 0.22, t + (b - a) / n * 0.22, -half + 0.4, half - 0.4, "Hardware", 0.5)

    def cap(self, k, seg, t, y, ch="Primary", r=0.7):
        at, n = self.face(seg, t, y, 0.05), self.out(t)
        cyl(k, "Hardware", at - n * 0.2, at + n * 0.45, r, 10)
        cyl(k, ch, at + n * 0.35, at + n * 0.8, r * 0.6, 8)

    def ribs(self, q, ch, seg, a, b, ys=(-1.3, 1.3)):
        for y in ys:
            m = (a + b) / 2
            for t0, t1 in ((a, m), (m, b)):
                bar(q, ch, self.face(seg, t0, y, 0.1), self.face(seg, t1, y, 0.1), 0.34, 0.28)

    def flank(self, q, ch, t0, t1, k0, k1, s, depth=0.6, stick=0.0, bolted=True):
        m = (t0 + t1) / 2
        pts = [self.at(t0, k0), self.at(m, k0 - 0.04), self.at(t1, k0), self.at(t1, k1), self.at(m, k1), self.at(t0, k1)]
        y = s * (self.w(m) - 0.35 + stick)
        plate(q, ch, [(p.x, p.z) for p in pts], y - s * depth, y, 0.2)
        for t in (t0 + 0.035, t1 - 0.035) if bolted else ():
            for kk in (k0 + 0.12, k1 - 0.12):
                p = self.at(t, kk)
                hexb(q, (p.x, y, p.z), (0, s, 0), 0.34)

    def slots(self, q, k, t0, t1, s, k0=0.35, k1=0.7):
        """A bare steel strip across a flank with a dark slot on each side of it."""
        m = (t0 + t1) / 2
        y = s * (self.w(m) - 0.3)
        a, b = self.at(t0 + 0.03, (k0 + k1) / 2, y), self.at(t1 - 0.03, (k0 + k1) / 2, y)
        bar(q, "Ivory", a, b, 0.3, 0.75)
        for c in (a.lerp(b, 0.16), a.lerp(b, 0.84)):
            hexb(q, c + YY * s * 0.25, (0, s, 0), 0.36)
        for kk in (k0 - 0.14, k1 + 0.14):
            bar(q, "Hardware", self.at(t0 + 0.05, kk, y), self.at(t1 - 0.05, kk, y), 0.3, 0.2)

    def spine(self, q, n=5):
        """The dark box frame just inside the armor, with ribs, cross tubes and bolted crossmembers."""
        for s in (-1, 1):
            for i in range(n):
                bar(q, "Hardware", self.at(i / n, 0.4, s * (self.w(i / n) - 1.3)), self.at((i + 1) / n, 0.4, s * (self.w((i + 1) / n) - 1.3)), 0.6, 0.65)
        for t in (0.12, 0.38, 0.62, 0.88):
            cyl(q, "Ivory", self.at(t, 0.38, -self.w(t) + 0.5), self.at(t, 0.38, self.w(t) - 0.5), 0.5, 8)
        for t in (0.25, 0.5, 0.75):
            w = self.w(t) - 0.8
            bar(q, "Hardware", self.at(t - 0.045, 0.55), self.at(t + 0.045, 0.55), w, 0.85)
            for s in (-1, 1):
                hexb(q, self.at(t, 0.55, s * w), (0, s, 0), 0.4)

    def bridge(self, q, t, y):
        """A bare steel adapter plate over a join."""
        for s in (-1, 1):
            a, b = self.at(t - 0.055, 1.0, s * y, 0.3), self.at(t + 0.06, 1.0, s * y, 0.55)
            bar(q, "Ivory", a, b, 0.7, 0.28)
            d = self.out(t)
            for c in (a.lerp(b, 0.18), a.lerp(b, 0.82)):
                hexb(q, c + d * 0.25, d, 0.38)

    def strap(self, q, t, h=0.7):
        w = self.w(t) + 0.12
        pts = [self.at(t, 1.0, -w * 0.7, h - 0.25), self.at(t, 1.0, 0, h), self.at(t, 1.0, w * 0.7, h - 0.25), self.at(t, 0.8, w), self.at(t, 0.15, w * 0.7), self.at(t, 0.15, -w * 0.7), self.at(t, 0.8, -w)]
        strap(q, pts, self.down(t), 0.45)
        buckle(q, self.at(t, 1.0, 1.0, h - 0.25), YY, self.out(t))

    def lashing(self, k, seg, t):
        """A ratchet strap that lies on the segment's own surface, with a flat buckle on it."""
        w = self.w(t)
        flat = w * self.flat
        pts = [self.face(seg, t, y, 0.26) for y in (-w, -flat, -flat / 2, 0, flat / 2, flat, w)]
        pts += [self.at(t, 0.82, w + 0.25), self.at(t, 0.15, w * 0.75), self.at(t, 0.15, -w * 0.75), self.at(t, 0.82, -w - 0.25)]
        strap(k, pts, self.down(t), 0.45)
        d = 0.7 / (self.at(1.0, 0.5) - self.at(0.0, 0.5)).length
        self.patch(k, seg, t - d, t + d, 0.15, 1.75, "Ivory", 0.55)
        self.patch(k, seg, t - d * 0.5, t + d * 0.5, 0.45, 1.45, "Hardware", 0.72)

    def number(self, k, t, s, text, h=2.6, ch="Secondary", kk=0.53, stick=0.0):
        mid = self.at(t, kk, s * (self.w(t) - 0.02 + stick))
        right = -self.down(t)
        if (YY * s).cross(right).z < 0:
            right = -right
        digits(k, mid, right, (YY * s).cross(right), text, h, ch)


BLADE = Blade(
    [(3.4, 7.0), (8.2, 0.8), (11.6, -5.2), (13.7, -11.6)],
    [(0.8, 5.0), (4.4, -0.8), (7.6, -6.6), (10.0, -12.4)],
    [3.2, 3.6, 3.4, 2.8],
)
SEGS = ((0.02, 0.37, 0.0), (0.34, 0.70, 0.05), (0.67, 1.0, -0.05))


def mast_x(z):
    return 1.7 - (z - 1.8) * 0.07


def cross_(q, ch, z, hx, hz, half):
    x = mast_x(z)
    plate(q, ch, [(x - hx, z - hz + 0.3), (x - hx + 0.3, z - hz), (x + hx - 0.3, z - hz), (x + hx, z - hz + 0.3), (x + hx, z + hz), (x - hx, z + hz)], -half, half, 0.2)


def mast(q, k):
    """Two orange rails with crossheads, a lift ram and two chains between them."""
    foot_, top = P(mast_x(1.8), 1.8), P(mast_x(19.1), 19.1)
    for s in (-1, 1):
        o = YY * s * 2.7
        bar(q, "Primary", foot_ + o, top + o, 0.85, 1.24)
        # two steel collars and a shoe on top: the rail stays one long orange bar
        for z in (10.7, 15.5):
            bar(k, "Ivory", P(mast_x(z - 0.45), z - 0.45, s * 2.7), P(mast_x(z + 0.45), z + 0.45, s * 2.7), 1.05, 1.45)
            hexb(q, (mast_x(z), s * 3.75, z), (0, s, 0), 0.5)
        for z in (6.0, 10.7, 15.5):
            bar(k, "Hardware", P(mast_x(z - 1.1) , z - 1.1, s * 3.55), P(mast_x(z + 1.1), z + 1.1, s * 3.55), 0.16, 0.4) if z != 10.7 else None
        bar(k, "Ivory", P(mast_x(19.0), 19.0, s * 2.7), P(mast_x(19.6), 19.6, s * 2.7), 1.0, 1.35)
    for z, ch, half in ((8.4, "Accent", 4.0), (13.0, "Secondary", 3.9), (18.0, "Accent", 4.0)):
        cross_(q, ch, z, 1.55, 0.85, half)
        for s in (-1, 1):
            for dx in (0.0,):
                hexb(q, (mast_x(z) + dx, s * half, z), (0, s, 0), 0.38)
            hexb(q, (mast_x(z) + 1.55, s * 2.7, z), (1, 0, 0), 0.4)
            hexb(q, (mast_x(z) - 1.55, s * 2.7, z), (-1, 0, 0), 0.4)
    a, b = P(mast_x(3.2), 3.2), P(mast_x(17.0), 17.0)
    ram(q, a, b, 0.85, "Secondary")
    bands(k, a, b, 0.85, (0.28, 0.82))
    # the lift chain runs over a wheel at the top
    cyl(q, "Ivory", P(mast_x(17.0) + 1.0, 17.0, -1.9), P(mast_x(17.0) + 1.0, 17.0, 1.9), 0.9, 12)
    for s in (-1, 1):
        for i in range(10):
            z = 16.2 - i * 0.95
            x = mast_x(z) + 1.75
            bar(k, "Hardware", P(x, z + 0.55, s * 1.45), P(x, z - 0.35, s * 1.45), 0.42 if i % 2 else 0.25, 0.3)


def pulley(k):
    """The lift sheave on top of the mast: a bolted steel seat, two cheeks and a wheel on its pin."""
    x = mast_x(18.0)
    plate(k, "Ivory", [(x - 1.25, 18.75), (x + 1.25, 18.75), (x + 1.25, 19.15), (x - 1.25, 19.15)], -1.5, 1.5, 0.15)
    for dx in (-0.85, 0.85):
        for y in (-1.15, 1.15):
            hexb(k, (x + dx, y, 19.13), (0, 0, 1), 0.3)
    cyl(k, "Hardware", P(x, 19.35, -0.5), P(x, 19.35, 0.5), 0.63, 14)
    for s in (-1, 1):
        plate(k, "Primary", [(x - 0.55, 19.1), (x + 0.55, 19.1), (x + 0.35, 19.65), (x - 0.35, 19.65)], s * 0.55, s * 0.9, 0.1)
        hexb(k, (x, s * 0.9, 19.38), (0, s, 0), 0.32)


def thigh(q, k):
    mount(q)
    bar(q, "Hardware", on(0.4, 0.2), on(12.6, 0.2), 1.6, 1.2)
    for s in (-1, 1):
        # a tall humped slab on each flank
        pts = [(0.8, -0.5), (1.3, 2.4), (4.2, 4.8), (7.8, 4.7), (11.2, 2.8), (12.4, 0.0), (8.6, -1.1), (3.0, -1.1)]
        plate(q, "Accent", [(on(t, h).x, on(t, h).z) for t, h in pts], s * 1.9, s * 3.2, 0.25)
        for t, h in ((2.0, 0.0), (2.2, 2.1), (11.0, 0.2), (10.6, 2.4), (6.0, -0.5)):
            hexb(q, on(t, h, s * 3.2), (0, s, 0), 0.38)
        # a cream cap along the hump, bolted
        cap_ = [(2.6, 3.7), (4.2, 5.25), (7.8, 5.15), (10.0, 3.9), (9.2, 3.0), (7.4, 3.9), (4.6, 4.0), (3.6, 3.0)]
        plate(q, "Secondary", [(on(t, h).x, on(t, h).z) for t, h in cap_], s * 2.3, s * 3.55, 0.18)
        for t, h in ((3.7, 3.9), (5.2, 4.55), (7.2, 4.5), (8.9, 3.9)):
            hexb(q, on(t, h, s * 3.55), (0, s, 0), 0.34)
        # steel adapter with a number on a dark recess, vent slots behind it
        pl = [(3.3, -0.3), (3.6, 2.6), (7.6, 2.8), (7.9, 0.0)]
        plate(k, "Hardware", [(on(t, h).x, on(t, h).z) for t, h in pl], s * 3.0, s * 3.4, 0.08)
        right = WAY if s < 0 else -WAY
        digits(k, on(5.6, 1.25, s * 3.45), right, RISE, "12", 2.2, "Secondary")
        for t, h in ((3.8, -0.05), (7.4, 0.15), (3.95, 2.35), (7.3, 2.5)):
            hexb(q, on(t, h, s * 3.4), (0, s, 0), 0.3)
        for i, t in enumerate((8.7, 9.6, 10.5)):
            bar(k, "Hardware", on(t - 0.2, -0.1, s * 3.25), on(t + 0.15, 1.9 - i * 0.2, s * 3.25), 0.18, 0.2)
        ram(q, on(1.6, -2.1, s * 1.25), on(11.2, -2.3, s * 1.25), 0.68, "Primary")
        bands(k, on(1.6, -2.1, s * 1.25), on(11.2, -2.3, s * 1.25), 0.68)
        cable(q, k, [on(1.2, -1.0, s * 2.8), on(4.5, -2.6, s * 3.0), on(8.5, -2.2, s * 2.9), on(11.0, -0.8, s * 2.4)], 0.32)
    for t in (1.7, 11.0):
        bar(q, "Ivory", on(t, -0.6), on(t, -2.3), 2.1, 0.55)
    # between the slabs: a battery box with a ribbed lid, a filler cap and a strap over the hump
    bar(q, "Primary", on(4.0, 3.0), on(8.2, 3.0), 1.75, 1.3)
    for t in (4.6, 5.5, 6.4):
        bar(q, "Hardware", on(t - 0.22, 4.4), on(t + 0.22, 4.4), 1.5, 0.3)
    cyl(q, "Hardware", on(7.5, 4.1), on(7.5, 4.85), 0.75, 10)
    cyl(q, "Ivory", on(7.5, 4.75), on(7.5, 5.15), 0.45, 8)
    bar(q, "Ivory", on(1.9, 1.3), on(3.9, 2.9), 1.5, 0.4)
    bar(q, "Secondary", on(8.5, 2.4), on(11.0, 1.4), 1.8, 0.7)
    for t, h in ((9.3, 2.8), (10.3, 2.4)):
        bar(q, "Hardware", on(t - 0.16, h), on(t + 0.16, h - 0.08), 1.9, 0.35)
    w = 3.65
    loop = [(-w, 0.0), (-w, 4.6), (-1.8, 5.0), (0, 4.85), (1.8, 5.0), (w, 4.6), (w, 0.0)]
    k.bent("Gold", [on(8.6 if abs(a) > 2 else 8.6, b if abs(a) > 2 else b, a) for a, b in loop], [0.55] * 7, 0.22, WAY, 0.04)
    buckle(q, on(8.6, 4.95, -0.8), YY, RISE)


def shin(q, k):
    drum(q, KNEE, 4.1, 2.45, "Primary")
    mast(q, k)
    pulley(k)
    b = BLADE
    bar(q, "Hardware", KNEE, P(3.0, 4.6), 2.2, 1.3)
    bar(q, "Hardware", KNEE, P(11.9, -12.9), 1.2, 0.95)
    for t in (0.24, 0.47, 0.68, 0.86):
        a, c = KNEE.lerp(P(11.9, -12.9), t - 0.025), KNEE.lerp(P(11.9, -12.9), t + 0.025)
        bar(q, "Primary" if t in (0.47, 0.86) else "Ivory", a, c, 1.55, 1.25)
        for s in (-1, 1):
            hexb(q, (a + c) / 2 + YY * s * 1.5, (0, s, 0), 0.38)
    b.spine(q)
    top, mid, low = SEGS
    b.shell(q, "Secondary", top)
    b.shell(q, "Accent", mid)
    b.shell(q, "Secondary", low)
    for t in (0.355, 0.685):
        b.bridge(q, t, 2.0)
    # upper cream plate: two pressed ribs, a steel patch and a teal filler cap
    b.ribs(q, "Secondary", top, 0.06, 0.31, (-2.0, -0.9))
    b.steel(q, k, top, 0.11, 0.26, 0.2, 2.9)
    b.cap(k, top, 0.085, 1.6, "Accent", 0.65)
    # middle teal plate: a vent, a latched seam and a second patch
    b.louvre(q, k, mid, 0.42, 0.52, 1.55)
    b.patch(k, mid, 0.545, 0.568, -3.0, 3.0, "Hardware", 0.2)
    for y in (-1.7, 1.7):
        bar(k, "Ivory", b.face(mid, 0.53, y, 0.34), b.face(mid, 0.59, y, 0.34), 0.4, 0.2)
    b.cap(k, mid, 0.615, 0.0, "Primary", 0.7)
    # lower cream plate: a strap, a teal wear strip and a drain plug
    b.lashing(k, low, 0.775)
    b.ribs(q, "Accent", low, 0.82, 0.97, (-1.1, 1.1))
    for s in (-1, 1):
        b.flank(q, "Primary", 0.05, 0.3, 0.14, 0.82, s)
        b.flank(q, "Secondary", 0.37, 0.65, 0.12, 0.86, s, 0.65, 0.25)
        b.flank(q, "Accent", 0.71, 0.97, 0.1, 0.82, s)
        b.slots(q, k, 0.07, 0.28, s, 0.35, 0.62)
        b.number(k, 0.51, s, "74", 2.5, "Hardware", 0.5, 0.25)
        b.slots(q, k, 0.74, 0.94, s, 0.32, 0.6)
        for t in (0.335, 0.685):
            for kk in (0.3, 0.55):
                bar(q, "Ivory", b.at(t - 0.02, kk, s * (b.w(t) - 0.55)), b.at(t + 0.02, kk, s * (b.w(t) - 0.55)), 0.25, 0.45)
        ram(q, P(0.1, 3.9, s * 1.6), P(7.3, -8.6, s * 1.6), 0.68, "Primary")
        bands(k, P(0.1, 3.9, s * 1.6), P(7.3, -8.6, s * 1.6), 0.68)
        cable(q, k, [P(-0.8, 4.4, s * 3.0), P(2.0, -0.8, s * 3.3), P(6.4, -7.0, s * 3.0), P(10.2, -11.6, s * 2.4)], 0.32)
    for x, z, bx, bz in ((0.1, 3.9, 1.8, 5.4), (7.3, -8.6, 9.0, -7.6)):
        bar(q, "Ivory", P(x - 0.2, z - 0.1), P(bx, bz), 1.1, 0.75)


def foot(q, k):
    drum(q, ANKLE, 3.0, 2.15, "Accent")

    def ring_at(x, z, w, d):
        sec = [(-w, -d * 0.5), (-w * 0.85, -d), (w * 0.85, -d), (w, -d * 0.5), (w, d * 0.5), (w * 0.85, d), (-w * 0.85, d), (-w, d * 0.5)]
        return [P(x + a, z, y) for y, a in sec]

    # a broad chisel: it widens downward to one straight edge
    q.loft("Hardware", I4, [ring_at(*r) for r in ((12.0, -13.6, 1.7, 1.6), (12.8, -16.2, 2.3, 1.3), (13.5, -18.4, 2.9, 0.8), (14.0, -20.0, 3.0, 0.1))])
    q.loft("Primary", I4, [ring_at(*r) for r in ((13.6, -13.9, 1.6, 0.55), (13.9, -15.6, 2.3, 0.65), (14.45, -17.7, 2.8, 0.45))])
    # the inner face of the chisel: a bolted steel wear plate
    plate(q, "Ivory", [(10.6, -15.3), (11.25, -15.1), (12.35, -18.0), (11.75, -18.2)], -1.9, 1.9, 0.15)
    for y in (-1.3, 1.3):
        for x, z in ((10.85, -15.9), (11.85, -17.55)):
            hexb(q, (x, y, z), (-1, 0, -0.45), 0.32)
    plate(q, "Ivory", [(14.2, -15.2), (14.85, -15.2), (15.0, -16.4), (14.35, -16.4)], -2.0, 2.0, 0.15)
    for y in (-1.4, 0.0, 1.4):
        hexb(q, (14.9, y, -15.8), (1, 0, 0.2), 0.34)
    for s in (-1, 1):
        plate(q, "Secondary", [(11.0, -14.0), (13.0, -13.8), (14.0, -16.6), (13.4, -18.0), (11.8, -16.2)], s * 1.7, s * 2.7, 0.2)
        bolts(q, [(11.9, -14.6), (12.9, -14.8), (13.2, -16.8)], s * 2.7)
        cyl(q, "Ivory", P(13.3, -18.2, s * 1.9), P(13.3, -18.2, s * 3.1), 0.45, 8)
    cyl(q, "Ivory", P(12.6, -15.9, -2.9), P(12.6, -15.9, 2.9), 0.45, 8)
    ram(q, P(10.6, -12.6), P(11.9, -16.8), 0.55, "Primary")


def build():
    b = Remake("SalvageSpiderLeg2", (30, 12, 40), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    q = b.nodes[3][1]
    chips(q, 18, 7, "Secondary", 0.8)
    chips(q, 14, 18, "Primary", 0.8)
    return b
