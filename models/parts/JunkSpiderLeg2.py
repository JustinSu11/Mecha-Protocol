"""Exhaust Crawler: a crab's hooked leg made of three bent exhaust pipes lashed together, with an old muffler for a thigh.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.JunkSpiderLeg import *  # noqa: F403
from parts.JunkSpiderLeg import ANKLE, COLS, HIP, I4, KNEE, MESHES, PAINTS, RISE, WAY, YY, P, on

GRADE = "Junk"
PLAIN = 9000


class Pipe:
    """A bent exhaust pipe, measured in studs from its mouth."""

    def __init__(self, points):
        self.path = curve([Vector(p) for p in points], 2)
        self.steps = [(b - a).length for a, b in zip(self.path, self.path[1:])]
        self.long = sum(self.steps)

    def at(self, s):
        for a, b, d in zip(self.path, self.path[1:], self.steps):
            if s <= d:
                break
            s -= d
        return a.lerp(b, s / d), (b - a).normalized()

    def round(self, s, angle, r):
        c, u = self.at(s)
        side = (YY - u * u.dot(YY)).normalized()
        up = side.cross(u).normalized()
        if up.x + up.z * 0.5 < 0:
            up = -up
        return c + up * math.cos(angle) * r + side * math.sin(angle) * r


def band(q, pipe_, s, r, wide, ch, sides=10):
    c, u = pipe_.at(s)
    cyl(q, ch, c - u * wide, c + u * wide, r, sides)


def flange(q, pipe_, s, r, ch="Hardware"):
    band(q, pipe_, s, r * 1.34, 0.34, ch)
    for a in (0.0, 1.9, -1.9, 3.14):
        c, u = pipe_.at(s)
        p = pipe_.round(s, a, r * 1.15)
        hexb(q, p - u * 0.34, -u, 0.34)


def shield(q, k, pipe_, s0, s1, a0, a1, r, ch, seed, holes=()):
    """A torn heat shield bent half around a pipe, held by two bands."""

    def f(u, v):
        return pipe_.round(s0 + (s1 - s0) * u, a0 + (a1 - a0) * v, r + 0.3)

    torn(q, ch, f, 5, 4, 0.28, holes=holes, jag=0.3, seed=seed)
    for u in (0.16, 0.84):
        for v in (0.2, 0.8):
            p = f(u, v)
            hexb(q, p, p - pipe_.at(s0 + (s1 - s0) * u)[0], 0.38)


PIPES = []
for y, top, ch in ((-2.8, 14.8, "Secondary"), (0.0, 18.2, "Primary"), (2.8, 12.8, "Secondary")):
    line = [Vector((x, y * k_, z)) for x, z, k_ in ((-3.8, top, 1), (1.6, top * 0.55 + 2.6, 1), (7.4, 1.4, 0.95), (11.3, -10.2, 0.55))]
    PIPES.append((Pipe(line), y, ch))
R = 1.65


def pipes(q, k):
    for n, (p, y, ch) in enumerate(PIPES):
        path = p.path
        pipe(k, ch, path, lambda t: R if t < 0.82 else R - 1.6 * (t - 0.82), 9, 1)
        # the open mouth: a thick burnt lip round a dark bore
        c, u = p.at(0)
        spun(k, "Hardware", c + u * 1.3, c - u * 0.5, [(0, R * 0.95), (0.25, R * 1.28), (1, R * 1.22), (1, R * 0.82), (0.45, R * 0.72), (0.45, 0.05)], 10)
        band(q, p, 1.8, R * 1.12, 0.25, "Detail")
        # something on every stretch of pipe: flanges, sleeves, welded joints and wire
        s, i = 3.9, n
        while s < p.long - 1.5:
            kind = i % 4
            if kind == 0:
                flange(q, p, s, R)
                if i < 4:
                    weld(q, [p.round(s + 0.55, a, R) for a in (-2.0, -0.7, 0.7, 2.0)], 0.17)
            elif kind == 1:
                band(q, p, s, R * 1.14, 0.75, "Hardware")
                band(q, p, s, R * 1.24, 0.22, "Detail")
            elif kind == 2:
                c, u = p.at(s)
                coil(q, "Detail", c - u * 0.9, c + u * 0.9, R + 0.14, 3, 0.18, 3, 8)
            else:
                band(q, p, s, R * 1.16, 0.6, "Detail" if n != 1 else "Secondary")
                for a in (0.5, -0.5, 1.6, -1.6):
                    at = p.round(s, a, R * 1.16)
                    hexb(q, at, at - p.at(s)[0], 0.36)
            s += 2.95
            i += 1
    # torn heat shields and welded patches, each on its own pipe
    lo, mid, hi = PIPES[0][0], PIPES[1][0], PIPES[2][0]
    shield(q, k, lo, lo.long * 0.36, lo.long * 0.62, -2.6, -0.2, R, "Secondary", 3, holes=[(0.5, 0.5, 0.15)])
    shield(q, k, hi, hi.long * 0.55, hi.long * 0.82, 0.2, 2.6, R, "Secondary", 4, holes=[(0.6, 0.4, 0.14)])
    shield(q, k, mid, mid.long * 0.20, mid.long * 0.38, -1.3, 1.2, R, "Red", 5)
    shield(q, k, mid, mid.long * 0.62, mid.long * 0.82, -1.1, 1.3, R, "Primary", 6, holes=[(0.45, 0.55, 0.14)])
    shield(q, k, hi, hi.long * 0.15, hi.long * 0.36, 0.3, 2.5, R, "Secondary", 7)
    for p_, side, spots in ((lo, -1, ((0.24, "Primary", 41), (0.82, "Accent", 42))), (hi, 1, ((0.34, "Primary", 43), (0.72, "Accent", 44)))):
        for at, ch, seed in spots:
            def skin(u, v, p_=p_, side=side, at=at):
                return p_.round(p_.long * at - 1.6 + 3.2 * u, side * (1.0 + 1.2 * v), R + 0.12)

            patch_on(q, k, skin, ch, 0.5, 0.5, 0.95, 0.9, YY * side, seed, 0.2)
    shield(q, k, lo, lo.long * 0.72, lo.long * 0.9, -2.4, -0.3, R, "Detail", 8)


def clamps(q, k):
    """Two crooked plate clamps that hold the three pipes to each other."""
    mid = PIPES[1][0]
    for s, ch, tilt in ((mid.long * 0.29, "Accent", 0.7), (mid.long * 0.72, "Accent", -0.6)):
        c, u = mid.at(s)
        out = u.cross(YY).normalized()
        if out.x < 0:
            out = -out
        for off in (R + 0.3, -R - 0.3):
            a = c + out * off - u * tilt - YY * 4.7
            b = c + out * off + u * tilt + YY * 4.7
            bar(q, ch if off > 0 else "Hardware", a, b, 0.75, 0.3)
        for y in (-4.1, -1.4, 1.4, 4.1):
            a = c + u * tilt * y / 4.7 + YY * y
            cyl(q, "Hardware", a - out * (R + 0.5), a + out * (R + 0.5), 0.28, 6)
            for d in (1, -1):
                hexb(q, a + out * d * (R + 0.6), out * d, 0.42)


def thigh(q, k):
    mount(q, k)
    bar(q, "Hardware", on(0.5, 0), on(12.4, 0), 1.4, 1.0)
    # the muffler: a flat can with a fat seam at both ends and one in the middle
    def can(t, grow=0.0):
        w, h = 3.1 + grow, 2.55 + grow
        return [on(t, 0.7 + z * h, y * w) for y, z in ((-1, -0.45), (-0.55, -1), (0.55, -1), (1, -0.45), (1, 0.45), (0.55, 1), (-0.55, 1), (-1, 0.45))]

    q.loft("Primary", I4, [can(2.4, -0.5), can(3.0), can(9.6), can(10.2, -0.5)])
    for t, ch in ((3.1, "Detail"), (6.7, "Hardware"), (9.5, "Detail")):
        q.loft(ch, I4, [can(t - 0.32, 0.3), can(t + 0.32, 0.3)])
        for y in (-1.3, 1.3):
            hexb(q, on(t, 3.6, y), RISE, 0.4)
    # torn shields and patches so no side of the can is bare
    for s in (-1, 1):
        def flank(u, v, s=s):
            return on(3.5 + 2.7 * u, -0.5 + 2.4 * v, s * 3.35)

        def rear(u, v, s=s):
            return on(7.1 + 2.0 * u, -0.45 + 2.3 * v, s * 3.35)

        sheet(q, k, flank, "Accent" if s < 0 else "Secondary", 4, 4, 11 + s, jag=0.25)
        patch_on(q, k, flank, "Detail", 0.5, 0.45, 0.45, 0.45, YY * s, 14 + s)
        sheet(q, k, rear, "Secondary" if s < 0 else "Accent", 3, 4, 17 + s, jag=0.3)
        for i in range(3):
            bar(q, "Hardware", on(7.5 + i * 0.6, 0.0, s * 3.62), on(7.8 + i * 0.6, 1.3, s * 3.62), 0.1, 0.17)

    def top(u, v):
        s = 2 * u - 1
        return on(3.5 + 2.8 * v, 3.55 - 0.7 * s * s, s * 3.0)

    sheet(q, k, top, "Secondary", 5, 4, 21, holes=[(0.6, 0.55, 0.15)], bolts=((0.14, 0.16),))
    hexb(q, top(0.86, 0.84) + facing(top, 0.86, 0.84, RISE) * 0.1, out_of(top, 0.86, 0.84), 0.4)
    patch_on(q, k, top, "Accent", 0.32, 0.45, 0.4, 0.55, RISE, 22)
    # a cut-off inlet stub on top of the back half, lashed down
    a, b = on(7.0, 3.6, 0.6), on(10.8, 3.3, -0.4)
    u = (b - a).normalized()
    cyl(k, "Secondary", a, b, 0.95, 9)
    cyl(k, "Hardware", b - u * 0.2, b + u * 0.7, 1.25, 10)
    for f in (0.2, 0.6):
        c = a.lerp(b, f)
        cyl(q, "Detail", c - u * 0.3, c + u * 0.3, 1.18, 8)
    # under the can: two rams and a cable
    for s, ch in ((-1, "Accent"), (1, "Secondary")):
        ram(q, k, on(1.4, -2.3, s * 1.4), on(11.0, -2.4, s * 1.4), 0.68, ch)
        rod(q, q, [on(0.8, -1.0, s * 3.0), on(4.0, -2.4, s * 3.3), on(8.0, -2.3, s * 3.2), on(10.8, -0.8, s * 2.8)], 0.34, "Red", "Hardware")
    for t in (1.4, 11.0):
        bar(k, "Detail", on(t, -0.4), on(t, -2.6), 2.2, 0.45)


def shin(q, k):
    drum(q, k, KNEE, 4.3, 2.3, "Accent")
    mid = PIPES[1][0]
    # the plates that hold the pipes on the knee
    for s in (-1, 1):
        for f in (0.3, 0.56):
            c = mid.at(mid.long * f)[0]
            a, b = KNEE + YY * s * 1.9, c + YY * s * 1.9
            bar(k, "Hardware", a, b, 0.55, 0.85)
            hexb(q, a.lerp(b, 0.5) + YY * s * 0.6, (0, s, 0), 0.45)
    pipes(q, k)
    clamps(q, k)
    # the bone below, a ram and cables across the inside of the bend
    bar(q, "Hardware", KNEE, P(11.6, -12.6), 1.0, 0.8)
    for t in (0.35, 0.55, 0.75, 0.92):
        c = KNEE.lerp(P(11.6, -12.6), t)
        bar(q, "Detail" if t != 0.55 else "Accent", c - YY * 2.6, c + YY * 2.6, 0.4, 0.34)
    for s in (-1, 1):
        ram(q, k, P(0.1, 3.9, s * 1.7), P(7.3, -8.4, s * 1.7), 0.68, "Accent" if s < 0 else "Primary")
    rod(q, q, [P(-0.6, 4.8, -3.0), P(1.6, -0.8, -3.6), P(6.4, -6.8, -3.4), P(10.2, -11.4, -2.4)], 0.36, "Red", "Detail")
    rod(q, q, [P(-0.6, 4.8, 3.0), P(2.4, -0.8, 3.6), P(7.2, -6.6, 3.4), P(10.4, -11.4, 2.4)], 0.36, "Hardware", "Detail")
    for x, z, bx, bz in ((0.1, 3.9, 2.2, 5.4), (7.3, -8.4, 9.2, -6.8)):
        bar(k, "Detail", P(x - 0.2, z - 0.1), P(bx, bz), 2.1, 0.55)


def foot(q, k):
    """A stake with three ribs, as of a pile driver."""
    drum(q, k, ANKLE, 3.0, 2.1, "Primary", False)
    tip = P(13.9, -19.95)
    d = (tip - ANKLE).normalized()
    long = (tip - ANKLE).length
    spun(k, "Hardware", ANKLE, tip, [(0.05, 1.8), (0.62, 1.75), (0.72, 1.35), (1.0, 0.1)], 10)
    for i, ch in enumerate(("Accent", "Detail")):
        c = ANKLE + d * (2.6 + i * 1.5)
        r = 2.15 - i * 0.28
        spun(k, ch, c, c + d * 0.75, [(0, r * 0.8), (0.3, r), (1, r * 0.82)], 10)
        for a in (0.3, 2.2, 4.1):
            n = Vector((math.cos(a) * d.z, math.sin(a), -math.cos(a) * d.x)).normalized()
            hexb(q, c + d * 0.35 + n * r * 0.93, n, 0.36)
    # a torn shoe over the outer face, welded on
    out = Horn([P(12.3, -11.8), P(13.5, -14.2), P(13.9, -16.2)], [(2.3, 0.8), (1.9, 0.6), (1.0, 0.4)], (1, 0, 0.2))
    sheet(q, k, out.roof(0.0, 0.95), "Primary", 5, 4, 31, bolts=((0.2, 0.2), (0.8, 0.2)))
    patch_on(q, k, out.roof(0.0, 0.95), "Accent", 0.5, 0.5, 0.55, 0.4, Vector((1, 0, 0.2)), 32)
    ram(q, k, P(9.9, -11.4, 0), P(11.2, -16.4, 0), 0.6, "Accent")
    for s in (-1, 1):
        cyl(q, "Detail", P(12.0, -14.0, s * 1.8), P(13.2, -18.2, s * 0.5), 0.32, 6)


def build():
    b = Remake("JunkSpiderLeg2", (30, 12, 40), PAINTS, MESHES)
    junk_look(b)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    return b
