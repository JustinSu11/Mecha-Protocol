"""Riot Hook: a thin, high arched spider leg of hinged white shields on a black frame, with a long shield keel down to one point.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9800
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
PAINTS = COL
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))


def P(x, z, y=0.0):
    return Vector((x, y, z))


HIP, KNEE, ANKLE = P(-12.8, 0), P(1.5, 13.6), P(11.2, -6.5)
CLIMB = (KNEE - HIP).normalized()
CROWN = Vector((-CLIMB.z, 0, CLIMB.x))
DOWN = (ANKLE - KNEE).normalized()
FRONT = Vector((-DOWN.z, 0, DOWN.x))
LOW = Vector((1, 0, 0.45)).normalized()


def on(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone."""
    return HIP + CLIMB * t + CROWN * h + YY * y


def below(t, h=0.0, y=0.0):
    """A point along the shin: how far from the knee, how far outside the bone."""
    return KNEE + DOWN * t + FRONT * h + YY * y


def cyl(q, ch, a, b, r, sides=8, ends=0.14):
    """A short drum. Small ones go without the chamfers, which nobody can see."""
    prof = [(0, r * 0.78), (ends, r), (1 - ends, r), (1, r * 0.78)] if r >= 0.95 else [(0, r), (1, r)]
    spun(q, ch, a, b, prof, sides)


def hexb(q, at, n, r=0.34, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.1, at + n * r * 0.95, [(0, r), (1, r * 0.82)], 5)


def bar(q, ch, a, b, w, d, w1=None, d1=None):
    """A strut with cut edges: w across the leg, d in the side view."""
    a, b = Vector(a), Vector(b)
    n = (b - a).normalized().cross(YY).normalized()
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.3
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + YY * y + n * h for y, h in o])
    q.loft(ch, I4, rings)


def plate(q, ch, pts, y0, y1, c=0.16):
    """A plate seen from the side: an (x, z) outline from y0 to y1, chamfered on the y1 face."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    d = 1 if y1 > y0 else -1
    q.loft(ch, I4, [[(p.x, y0, p.y) for p in e], [(p.x, y1 - d * c, p.y) for p in e], [(p.x, y1, p.y) for p in t]])


class Blade:
    """A shield bent along a line in the side view. Stations are (x, z, half width, height above, height below)."""

    def __init__(self, stations, out, c=0.3):
        self.s = [(Vector((x, 0, z)), w, hi, lo) for x, z, w, hi, lo in stations]
        self.c = c
        out = Vector(out)
        self.n = []
        for i in range(len(self.s)):
            d = (self.s[min(i + 1, len(self.s) - 1)][0] - self.s[max(i - 1, 0)][0]).normalized()
            n = Vector((-d.z, 0, d.x))
            self.n.append(n if n.dot(out) > 0 else -n)

    def get(self, t):
        f = min(max(t, 0.0), 1.0) * (len(self.s) - 1)
        i = min(int(f), len(self.s) - 2)
        f -= i
        a, b = self.s[i], self.s[i + 1]
        p = a[0].lerp(b[0], f)
        n = self.n[i].lerp(self.n[i + 1], f).normalized()
        return p, n, (b[0] - a[0]).normalized(), a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f

    def at(self, t, h=0.0, y=0.0):
        """h above the top face at that share of the length."""
        p, n, _, _, hi, _ = self.get(t)
        return p + n * (hi + h) + YY * y

    def mid(self, t, k, y=0.0):
        """Between the lower edge (k=0) and the upper edge (k=1) of a flank."""
        p, n, _, _, hi, lo = self.get(t)
        return p + n * (lo + (hi - lo) * k) + YY * y

    def body(self, q, ch, t0=0.0, t1=1.0, wide=1.0, lift=0.0, thick=None, n=4, c=None):
        rings = []
        for j in range(n + 1):
            p, nn, _, w, hi, lo = self.get(t0 + (t1 - t0) * j / n)
            w *= wide
            top = hi + lift
            bot = lo if thick is None else top - thick
            cc = min(c or self.c, w * 0.5, (top - bot) * 0.6)
            sec = [(-w, bot), (-w, top - cc), (-w + cc, top), (w - cc, top), (w, top - cc), (w, bot)]
            rings.append([p + YY * y + nn * h for y, h in sec])
        q.loft(ch, I4, rings)

    def frame(self, t, h=0.0):
        """A frame on the top face: x across the leg, y along the blade, z out."""
        p, n, d, _, hi, _ = self.get(t)
        return face(p + n * (hi + h), YY, d, n)

    def flank(self, q, ch, t0, t1, k0, k1, s, stick=0.22, deep=0.5, n=2):
        ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        pts = [self.mid(t, k0) for t in ts] + [self.mid(t, k1) for t in reversed(ts)]
        y = s * (self.get((t0 + t1) / 2)[3] + stick)
        plate(q, ch, [(p.x, p.z) for p in pts], y - s * deep, y)
        return y

    def bolts(self, q, ts, ks, s, y, r=0.32):
        for t in ts:
            for k in ks:
                p = self.mid(t, k)
                hexb(q, (p.x, y, p.z), (0, s, 0), r)


def bearing(q, at, half, r, n=5, cap="Accent"):
    """A joint: a ribbed black drum, a white collar and a capped hub with a ring of bolts on each side."""
    at = Vector(at)
    spun(q, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.82), (0.06, r), (0.28, r), (0.31, r * 0.8), (0.69, r * 0.8), (0.72, r), (0.94, r), (1, r * 0.82)], 12)
    for s in (-1, 1):
        cyl(q, "Secondary", at + YY * s * (half - 0.15), at + YY * s * (half + 0.3), r * 0.8, 14)
        cyl(q, cap, at + YY * s * (half + 0.18), at + YY * s * (half + 0.66), r * 0.45, 14)
        hexb(q, at + YY * s * (half + 0.64), (0, s, 0), r * 0.23)
        for i in range(n):
            a = TAU * i / n + 0.3
            hexb(q, at + Vector((math.cos(a) * r * 0.62, s * (half + 0.28), math.sin(a) * r * 0.62)), (0, s, 0), 0.3)


def ram(q, a, b, r, at=(0.3, 0.8)):
    """A hydraulic ram with eyes, a gland, a guard sleeve with yellow rings on the barrel and a clamp on the rod."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.58)
    spun(q, "Hardware", a, m, [(0, r * 0.75), (0.07, r), (0.9, r), (1, r * 0.8)], 10)
    cyl(q, "Accent", m - u * 0.4, m + u * 0.3, r * 1.4, 10)
    spun(q, "Detail", m, b, [(0, r * 0.62), (1, r * 0.62)], 8)
    for e in (a, b):
        cyl(q, "Detail", e - YY * r * 1.4, e + YY * r * 1.4, r * 0.95, 8)
    p = a.lerp(b, at[0])
    cyl(q, "Secondary", p - u * 0.8, p + u * 0.8, r * 1.3, 10)
    for e in (-0.7, 0.7):
        cyl(q, "Primary", p + u * (e - 0.18), p + u * (e + 0.18), r * 1.45, 8)
    p = a.lerp(b, at[1])
    cyl(q, "Hardware", p - u * 0.35, p + u * 0.35, r * 1.15, 8)


def tube(q, pts, r=0.36, clamps=(), sides=5):
    """A tube ram bar with a bright clamp at each share in `clamps`."""
    path = pipe(q, "Hardware", [Vector(p) for p in pts], r, sides, 1)
    lengths = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(lengths)
    for i, share in enumerate((0.0, *clamps, 1.0)):
        left = share * total
        for a, b, d in zip(path, path[1:], lengths):
            if left <= d + 1e-6:
                break
            left -= d
        p, u = a.lerp(b, min(left / d, 1)), (b - a).normalized()
        end = i == 0 or i == len(clamps) + 1
        cyl(q, "Detail" if end or i % 2 else "Accent", p - u * 0.38, p + u * 0.38, r * 1.6, 7)


def banded(q, at, half, r):
    """A clamp band with bolts and two cooling ribs round the barrel of a joint."""
    at = Vector(at)
    cyl(q, "Accent", at - YY * 0.45, at + YY * 0.45, r * 0.95, 14)
    for s in (-1, 1):
        cyl(q, "Detail", at + YY * s * (half * 0.62 - 0.16), at + YY * s * (half * 0.62 + 0.16), r * 1.04, 14)
    for a in (0.5, 1.75, 3.0, 4.25, 5.5):
        n = Vector((math.cos(a), 0, math.sin(a)))
        hexb(q, at + n * r * 0.93, n, 0.3)


def guard(q, origin, along, w, h, s, lift=0.5, nx=3, ny=2):
    """A steel mesh guard over the machinery on a flank: tube frame, wires and four feet. `along` lies in the side view."""
    o, u = Vector(origin), Vector(along).normalized()
    v_ = Vector((-u.z, 0, u.x))
    n = YY * s

    def T(x, y, z=lift):
        return o + u * x + v_ * y + n * z

    a, b = w / 2, h / 2
    pipe(q, "Hardware", [T(x, y) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b), (-a, -b))], 0.34, 5, 1)
    for i in range(1, nx + 1):
        x = -a + i * w / (nx + 1)
        pipe(q, "Detail", [T(x, -b), T(x, b)], 0.16, 3, 1)
    for i in range(1, ny + 1):
        y = -b + i * h / (ny + 1)
        pipe(q, "Detail", [T(-a, y, lift + 0.1), T(a, y, lift + 0.1)], 0.16, 3, 1)
    for x in (-a, a):
        for y in (-b, b):
            cyl(q, "Accent", T(x, y, -0.25), T(x, y, lift + 0.36), 0.42, 6)
        cyl(q, "Hardware", o + u * x - n * abs(o.y), T(x, 0, 0), 0.34, 6)


def hazard(q, f, w, h, n):
    """Black and yellow warning edge on a frame."""
    def quad(ch, pts, lo, hi):
        q.loft(ch, f, [[(x, y, z) for x, y in pts] for z in (lo, hi)])

    quad("Accent", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -0.1, 0.18)
    s = w / n
    for i in range(n):
        x = -w / 2 + s * i + s * 0.08
        quad("Primary", [(x, -h / 2 + 0.03), (x + s * 0.45, -h / 2 + 0.03), (x + s * 0.85, h / 2 - 0.03), (x + s * 0.4, h / 2 - 0.03)], 0.12, 0.34)


def hazard_side(q, a, b, h, s, n):
    """A warning edge on a flank, from a to b."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    up = Vector((-u.z, 0, u.x))
    hazard(q, face((a + b) / 2, u, up, YY * s), (b - a).length, h, n)


def knuckles(q, at, w=2.4, r=0.45):
    at = Vector(at)
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        a = -w / 2 + w / 3 * i
        cyl(q, ch, at + YY * (a + 0.04), at + YY * (a + w / 3 - 0.04), r if i != 1 else r * 1.18, 8)


def window(q, b, t0, t1, wide=0.6):
    """A dark vision slot behind a steel grille."""
    b.body(q, "Primary", t0, t1, wide=wide, lift=0.32, thick=0.4, n=2, c=0.2)
    w = b.get((t0 + t1) / 2)[3] * wide
    d = (t1 - t0) * 0.1
    for k in (-0.55, 0.0, 0.55):
        pipe(q, "Detail", [b.at(t0 + d, 0.44, w * k), b.at((t0 + t1) / 2, 0.44, w * k), b.at(t1 - d, 0.44, w * k)], 0.13, 3, 1)
    for t in (t0 + (t1 - t0) * 0.34, t0 + (t1 - t0) * 0.66):
        pipe(q, "Detail", [b.at(t, 0.52, -w * 0.85), b.at(t, 0.52, w * 0.85)], 0.13, 4, 1)


def backing(q, b, ts):
    """Bolted cross straps on the inner face of a blade."""
    for i, t in enumerate(ts):
        p, n, d, w, _, lo = b.get(t)
        for u, ch, h in ((w * 0.95, "Accent" if i % 2 else "Detail", 0.3),):
            bar(q, ch, p + n * (lo - 0.42) - d * h, p + n * (lo - 0.42) + d * h, u, 0.24)
        hexb(q, p + n * (lo - 0.66), -n, 0.32)


def shield(q, b, t0, t1, hatch=None, stripe=None, bolts=4, hinge=True):
    """A hinged riot shield on a blade: dark backing, white plate, a dark vision panel with slits, bolts and a warning edge."""
    b.body(q, "Hardware", t0, t1, wide=1.0, lift=-0.35, thick=0.7, n=3)
    b.body(q, "Secondary", t0 + 0.012, t1 - 0.012, wide=1.12, lift=0.12, thick=0.6, n=3)
    span = t1 - t0
    if hatch:
        h0, h1 = t0 + span * hatch[0], t0 + span * hatch[1]
        window(q, b, h0, h1)
    if stripe is not None:
        t = t0 + span * stripe
        _, _, _, w, _, _ = b.get(t)
        hazard(q, b.frame(t, 0.14), w * 2.0, 0.95, 4)
    for i in range(bolts):
        t = t0 + span * (i + 0.5) / bolts
        _, n, _, w, _, _ = b.get(t)
        for s in (-1, 1):
            hexb(q, b.at(t, 0.12, s * w * 0.82), n, 0.3)
    if hinge:
        knuckles(q, b.at(t0, 0.15), min(2.4, b.get(t0)[3] * 1.3), 0.42)


THIGH = Blade([(*(on(t, h).x, on(t, h).z), w, hi, lo) for t, h, w, hi, lo in (
    (1.8, 1.2, 1.5, 1.3, -0.3), (5.6, 1.5, 2.4, 2.0, -0.5), (10.0, 1.5, 2.5, 2.3, -0.6), (14.2, 1.4, 2.3, 2.1, -0.6), (18.4, 1.0, 1.4, 1.2, -0.4))], CROWN)

KEEL_ = Blade([(3.4, 19.4, 0.45, 0.25, -0.2), (6.6, 10.8, 1.9, 1.15, -0.6), (9.8, 1.8, 2.3, 1.7, -0.9), (12.4, -7.6, 1.6, 1.1, -0.6)], LOW)


def thigh(q):
    b = THIGH
    bearing(q, HIP, 3.0, 2.2)
    banded(q, HIP, 3.0, 2.2)
    bar(q, "Hardware", on(0.4), on(18.6), 1.15, 0.95)
    # the keel of the thigh: dark core, two hinged shields with a gap that shows the machinery
    b.body(q, "Hardware", 0.03, 0.97, wide=0.72, lift=-0.7, n=5)
    shield(q, b, 0.04, 0.47, hatch=(0.34, 0.74), stripe=0.14, bolts=3)
    shield(q, b, 0.54, 0.97, hatch=(0.2, 0.56), stripe=0.78, bolts=3)
    for t in (0.485, 0.525):
        p, n, d, w, hi, lo = b.get(t)
        cyl(q, "Detail", b.at(t, -0.35, -w * 0.95), b.at(t, -0.35, w * 0.95), 0.38, 8)
    cyl(q, "Accent", b.at(0.505, -0.3, -0.8), b.at(0.505, -0.3, 0.8), 0.62, 10)
    for s in (-1, 1):
        for t0, t1, st in ((0.1, 0.43, 0), (0.58, 0.9, 1)):
            y = b.flank(q, "Primary", t0, t1, 0.02, 0.9, s, 0.1, 0.5)
            y = b.flank(q, "Secondary", t0 + 0.04, t1 - 0.04, 0.2, 0.74, s, 0.34)
            b.bolts(q, (t0 + 0.07, t1 - 0.07), (0.47,), s, y)
            m = (t0 + t1) / 2
            a, c = b.mid(m - 0.075, 0.47, y), b.mid(m + 0.075, 0.47, y)
            bar(q, "Primary" if st else "Accent", a, c, 0.2, 0.34)
        # two rams under the bone, on their brackets
        guard(q, on(8.6, -1.3, s * 2.3), CLIMB, 5.0, 2.6, s, 0.6, 4, 1)
        ram(q, on(1.0, -2.5, s * 1.4), on(14.8, -2.3, s * 1.4), 0.55)
        tube(q, [on(1.8, -0.9, s * 2.0), on(5.0, -1.5, s * 2.3), on(12.0, -1.3, s * 2.3), on(16.6, -0.4, s * 2.0)], 0.3, (0.22, 0.5, 0.76))
    for t, ch in ((1.0, "Detail"), (14.8, "Detail")):
        bar(q, "Hardware", on(t, 0.0), on(t, -2.6), 1.7, 0.6)
        cyl(q, ch, on(t, -2.45, -2.4), on(t, -2.45, 2.4), 0.45, 8)
    for t in (5.2, 9.6):
        bar(q, "Accent", on(t - 0.35, -0.1), on(t + 0.35, -0.1), 1.45, 1.2)


def shin(q):
    b = KEEL_
    bearing(q, KNEE, 3.2, 2.35)
    banded(q, KNEE, 3.2, 2.35)
    bar(q, "Hardware", KNEE, below(21.6), 0.95, 0.85)
    # the stays that carry the keel
    bar(q, "Hardware", KNEE, P(6.1, 12.2), 1.5, 0.75)
    cyl(q, "Accent", P(4.4, 12.7, -1.85), P(4.4, 12.7, 1.85), 0.6, 8)
    bar(q, "Hardware", below(9.8), P(9.6, 2.4), 1.3, 0.8)
    bar(q, "Hardware", below(18.6), P(11.7, -4.2), 1.3, 0.8)
    # the tall keel above the knee: a white blade with warning bands
    b.body(q, "Hardware", 0.0, 0.34, wide=0.8, lift=-0.1, n=3)
    b.body(q, "Secondary", 0.02, 0.27, wide=1.12, lift=0.12, thick=0.5, n=3)
    for t in (0.13, 0.22):
        b.body(q, "Accent", t, t + 0.035, wide=1.25, lift=0.28, thick=0.5, n=1, c=0.15)
    shield(q, b, 0.29, 0.63, hatch=(0.32, 0.72), stripe=0.87, bolts=3)
    shield(q, b, 0.66, 0.99, hatch=(0.1, 0.48), stripe=0.72, bolts=3)
    b.body(q, "Hardware", 0.3, 0.98, wide=0.75, lift=-0.5, n=4)
    backing(q, b, (0.14, 0.36, 0.5, 0.77))
    for s in (-1, 1):
        for t0, t1 in ((0.34, 0.59), (0.71, 0.93)):
            y = b.flank(q, "Primary", t0, t1, 0.04, 0.88, s, 0.08, 0.6)
            y = b.flank(q, "Secondary", t0 + 0.03, t1 - 0.03, 0.2, 0.7, s, 0.32)
            b.bolts(q, (t0 + 0.06, t1 - 0.06), (0.45,), s, y)
        y = b.flank(q, "Accent", 0.11, 0.27, 0.12, 0.8, s, 0.18)
        b.bolts(q, (0.15, 0.23), (0.45,), s, y, 0.26)
        a, c = P(0.9, 11.8, s * 2.3), P(8.5, -1.4, s * 2.3)
        guard(q, a.lerp(c, 0.56), c - a, 4.6, 2.2, s, 0.7, 4, 1)
        ram(q, P(0.9, 11.8, s * 1.55), P(8.5, -1.4, s * 1.55), 0.45)
        tube(q, [P(0.4, 11.4, s * 2.6), P(3.4, 4.8, s * 2.7), P(7.4, -3.2, s * 2.4), P(10.0, -6.0, s * 2.2)], 0.28, (0.2, 0.45, 0.72))
    for t in (5.4, 9.8, 14.2, 18.6):
        bar(q, "Detail", below(t - 0.3), below(t + 0.3), 1.25, 1.05)
    # a ram bar down the outer face of the lower shield
    tube(q, [b.at(0.66, 0.2), b.at(0.7, 0.85), b.at(0.93, 0.85), b.at(0.97, 0.2)], 0.3, (0.33, 0.66))


def foot(q):
    bearing(q, ANKLE, 2.4, 1.75)
    a, tip = P(11.45, -7.4), P(14.2, -19.95)
    u = (tip - a).normalized()
    f = Vector((-u.z, 0, u.x))
    spun(q, "Hardware", a, tip, [(0, 1.3), (0.4, 1.35), (0.75, 0.9), (1, 0.12)], 6)
    for t, r, ch in ((0.3, 1.65, "Detail"), (0.52, 1.5, "Accent"), (0.62, 1.3, "Primary"), (0.72, 1.12, "Accent")):
        c = a.lerp(tip, t)
        cyl(q, ch, c - u * 0.4, c + u * 0.4, r, 10)
    toe = Blade([(12.6, -5.4, 1.0, 0.3, -0.5), (13.5, -9.4, 1.8, 0.55, -0.5), (13.9, -13.2, 1.4, 0.4, -0.45), (14.2, -16.6, 0.45, 0.15, -0.3)], (1, 0, 0.2))
    toe.body(q, "Secondary", n=4)
    toe.body(q, "Primary", 0.24, 0.62, wide=0.55, lift=0.2, thick=0.35, n=2, c=0.15)
    hazard(q, toe.frame(0.73, 0.06), 2.2, 0.8, 3)
    for t in (0.14, 0.66):
        _, n, _, w, _, _ = toe.get(t)
        for s in (-1, 1):
            hexb(q, toe.at(t, 0.05, s * w * 0.65), n, 0.28)
    for s in (-1, 1):
        plate(q, "Primary", [(10.5, -4.4), (12.3, -4.6), (13.5, -8.6), (13.2, -11.2), (11.2, -10.0), (10.2, -7.2)], s * 1.3, s * 2.5)
        plate(q, "Accent", [(10.9, -7.3), (12.6, -6.9), (13.0, -9.0), (12.8, -10.0), (11.4, -9.2)], s * 2.35, s * 2.8)
        for x, z in ((11.4, -7.9), (12.4, -9.1)):
            hexb(q, (x, s * 2.8, z), (0, s, 0), 0.3)
        hexb(q, (11.0, s * 2.5, -5.2), (0, s, 0), 0.3)
    bar(q, "Hardware", ANKLE, a, 1.3, 1.1)


def make_leg(name, parts):
    b = Remake(name, (30, 12, 40), COL, MESHES)
    look(b, **LOOK)
    for piece, fn in zip(("thigh", "shin", "foot"), parts):
        fn(b.node("keep" + piece, soft=0))
    return b


def build():
    return make_leg("RiotArchSpiderLeg", (thigh, shin, foot))
