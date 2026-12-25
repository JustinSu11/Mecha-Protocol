"""Coat Hanger: a tall crab arch of torn rust and faded blue plates welded over a frame of bent wire bar, on one sharp point.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

import random

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, junk_look, rust, torn

GRADE = "Junk"
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
COLS = {"Primary": ("Primary", "Red"), "Secondary": ("Secondary",), "Accent": ("Accent",), "Hardware": ("Hardware",), "Detail": ("Detail",)}
MESHES = {f"{m}.{p}": [(p.lower(), cs), ("keep" + p.lower(), cs)] for p in ("Thigh", "Shin", "Foot") for m, cs in COLS.items()}
PLAIN = 9600

I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))


def P(x, z, y=0.0):
    return Vector((x, y, z))


HIP, KNEE, ANKLE, TIP = P(-12.8, 0), P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.9)
CLIMB = (KNEE - HIP).normalized()
CROWN = Vector((-CLIMB.z, 0, CLIMB.x))
SHIN = (ANKLE - KNEE).normalized()
FRONT = Vector((-SHIN.z, 0, SHIN.x))  # the outer face of the shin


def on(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone, how far to the side."""
    return HIP + CLIMB * t + CROWN * h + YY * y


def low(t, h=0.0, y=0.0):
    """A point along the shin: how far from the knee, how far outside the bone, how far to the side."""
    return KNEE + SHIN * t + FRONT * h + YY * y


def cyl(q, ch, a, b, r, sides=8):
    if r < 1.6:
        spun(q, ch, a, b, [(0, r), (1, r)], min(sides, 8))
    else:
        spun(q, ch, a, b, [(0, r * 0.82), (0.14, r), (0.86, r), (1, r * 0.82)], sides)


def hexb(q, at, n, r=0.38, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.15, at + n * r * 0.95, [(0, r * 1.1), (1, r * 0.85)], 4)


def bar(q, ch, a, b, w, d=None):
    """A strut with cut edges from a to b: w to each side (y), d in the side view."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    n = u.cross(YY)
    n = n.normalized() if n.length > 0.01 else Vector((1, 0, 0))
    s = n.cross(u).normalized()
    d = d or w
    c = min(w, d) * 0.3
    o = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
    q.loft(ch, I4, [[p + s * y + n * h for y, h in o] for p in (a, b)])


def drum(q, at, half, r, cap, wrap=True, bolts=4):
    """A scrap joint across the leg: a dark drum, a crooked steel rim and a painted hub cap on both sides."""
    cyl(q, "Hardware", at - YY * half, at + YY * half, r, 12)
    for s in (-1, 1):
        cyl(q, "Detail", at + YY * s * (half - 0.7), at + YY * s * (half - 0.15), r * 1.13, 12)
        cyl(q, cap, at + YY * s * (half - 0.1), at + YY * s * (half + 0.55), r * 0.62, 7)
        hexb(q, at + YY * s * (half + 0.55), (0, s, 0), r * 0.27, "Hardware")
        for i in range(bolts):
            t = TAU * i / bolts + 0.3 * s
            hexb(q, at + Vector((math.cos(t) * r * 0.85, s * (half - 0.1), math.sin(t) * r * 0.85)), (0, s, 0), 0.38)
    if wrap:
        for y in (-0.45, 0.25):
            cyl(q, "Detail", at + YY * y * half, at + YY * (y * half + 0.4), r * 1.1, 10)


def ram(q, a, b, r, body):
    """A salvaged ram: eyes, a painted barrel with a gland and a dull rod."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.56)
    cyl(q, body, a, m, r, 7)
    cyl(q, "Hardware", m - u * 0.5, m + u * 0.4, r * 1.35, 7)
    cyl(q, "Detail", m, b, r * 0.58, 6)
    for t, ch in ((0.22, "Detail"), (0.8, "Hardware")):
        p = a.lerp(b, t)
        cyl(q, ch, p - u * 0.35, p + u * 0.35, r * (1.22 if t < 0.5 else 0.95), 7)
    for e in (a, b):
        cyl(q, "Hardware", e - YY * r * 1.45, e + YY * r * 1.45, r, 6)


def rod(q, pts, r=0.45, ch="Detail", clamp="Hardware", every=2.9, grip=1.55, smooth=2):
    """A bent bar or cable through points, with a sleeve at both ends and a clamp every few studs."""
    path = [Vector(p) for p in pts]
    path = curve(path, smooth) if len(path) > 2 and smooth > 1 else path
    pipe(q, ch, path, r, 5, 1)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        cyl(q, "Hardware", e - d * 0.2, e + d * 0.9, r * 1.6, 6)
    steps = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(steps)
    n = max(0, math.ceil(total / every) - 1)
    for i in range(n):
        left = total * (i + 1) / (n + 1)
        for a, b, d in zip(path, path[1:], steps):
            if left <= d:
                break
            left -= d
        at, u = a.lerp(b, left / d), (b - a).normalized()
        cyl(q, clamp, at - u * 0.32, at + u * 0.32, r * grip, 6)
    return path


def weld(q, pts, r=0.28):
    """A fat weld bead with few faces."""
    pts = [Vector(p) for p in pts]
    pipe(q, "Detail", pts, lambda t: r * (1 + 0.35 * (int(t * (len(pts) - 1) + 0.5) % 2)), 3, 1)


class Horn:
    """A curved tapering piece of the leg: its middle line, and its half width (y) and half depth along it."""

    def __init__(self, points, sizes, out):
        self.path = curve([Vector(p) for p in points], 8)
        self.sizes, self.out = sizes, Vector(out)

    def c(self, t):
        x = min(max(t, 0), 1) * (len(self.path) - 1)
        i = max(0, min(int(x), len(self.path) - 2))
        return self.path[i].lerp(self.path[i + 1], x - i)

    def ab(self, t):
        x = min(max(t, 0), 1) * (len(self.sizes) - 1)
        i = min(int(x), len(self.sizes) - 2)
        f = x - i
        return [a + (b - a) * f for a, b in zip(self.sizes[i], self.sizes[i + 1])]

    def along(self, t):
        return (self.c(t + 0.02) - self.c(t - 0.02)).normalized()

    def n(self, t):
        n = self.along(t).cross(YY).normalized()
        return n if n.dot(self.out) > 0 else -n

    def at(self, t, y=0.0, h=0.0, dy=0.0, dh=0.0):
        """y and h as shares of the half sizes, dy and dh in studs on top."""
        a, b = self.ab(t)
        return self.c(t) + YY * (y * a + dy) + self.n(t) * (h * b + dh)

    def roof(self, t0, t1, lift=0.0, dh=0.0, grow=0.0):
        """The outer face as a surface for torn(): u across, v along."""

        def f(u, v):
            t, s = t0 + (t1 - t0) * v, -1.0 + 2.0 * u
            return self.at(t, s, 1 - 0.45 * s * s, s * grow, dh + lift * v)

        return f

    def flank(self, side, t0, t1, h0, h1, lift=0.0, dy=0.0):
        """A flank as a surface for torn(): u along, v from the inner to the outer edge."""

        def f(u, v):
            t, h = t0 + (t1 - t0) * u, h0 + (h1 - h0) * v
            return self.at(t, side, h, side * (dy + lift * u))

        return f

    def core(self, q, ribs, wide=0.84, deep=0.78, t0=0.02, t1=0.96, n=7):
        """The dark inside, which shows wherever a sheet is torn, and crooked bars across it on the inner side."""
        rings = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            sec = [(-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.55), (0.55, 0.8), (-0.55, 0.8), (-1, 0.55)]
            rings.append([self.at(t, y * wide, h * deep) for y, h in sec])
        q.loft("Hardware", I4, rings)
        for i, t in enumerate(ribs):
            a, b = self.ab(t)
            x = self.at(t, 0, -deep, 0, -0.15)
            tilt = self.along(t) * (0.35 if i % 2 else -0.35)
            bar(q, ("Detail", "Accent", "Detail", "Secondary")[i % 4], x - YY * (a * wide + 0.3) - tilt, x + YY * (a * wide + 0.3) + tilt, 0.42, 0.34)
            for s in (-1, 1):
                hexb(q, x + YY * s * a * 0.42 + tilt * s * 0.6 - self.n(t) * 0.3, -self.n(t), 0.4)


def facing(f, u, v, toward):
    n = (V(f(u + 1e-3, v)) - V(f(u - 1e-3, v))).cross(V(f(u, v + 1e-3)) - V(f(u, v - 1e-3))).normalized()
    return n if n.dot(toward) > 0 else -n


def sheet(q, f, ch, nu, nv, seed, toward, holes=(), jag=0.26, th=0.34, bolts=((0.16, 0.17), (0.84, 0.83))):
    """A torn sheet on the surface f, bolted at its corners."""
    torn(q, ch, f, nu, nv, th, holes=holes, jag=jag, seed=seed)
    for u, v in bolts:
        n = facing(f, u, v, toward)
        hexb(q, V(f(u, v)) + n * 0.1, n, 0.42)  # its back stays inside the sheet


def patch_on(q, f, ch, u, v, du, dv, toward, seed, lift=0.3, welds=True):
    """A crooked piece of another sheet on the surface f, welded along one side and bolted."""
    d = random.Random(seed)
    turn = d.uniform(-0.25, 0.25)

    def g(a, b):
        x, y = (a - 0.5) * du, (b - 0.5) * dv
        x, y = x + y * turn * du / max(dv, 0.01), y - x * turn * dv / max(du, 0.01)
        return V(f(u + x, v + y)) + facing(f, u + x, v + y, toward) * lift

    torn(q, ch, g, 2, 2, 0.3, jag=0.34, seed=seed)
    if welds:
        weld(q, [g(0.03, 0.08), g(0.0, 0.5), g(0.05, 0.94), g(0.62, 0.98)], 0.22)
    hexb(q, g(0.76, 0.72) + facing(f, u, v, toward) * 0.1, facing(f, u, v, toward), 0.45)


def strap_round(q, horn, t, ch="Hardware", w=0.55, h0=-0.6, grow=0.45, dh=0.5):
    """A bent flat strap over a segment, down both flanks."""
    pts = [horn.at(t, -1, h0, -grow), horn.at(t, -1, 0.6, -grow), horn.at(t, -0.5, 0.92, 0, dh), horn.at(t, 0.5, 0.92, 0, dh), horn.at(t, 1, 0.6, grow), horn.at(t, 1, h0, grow)]
    q.bent(ch, pts, [w * 2] * len(pts), 0.34, horn.along(t), 0.0)
    for i, n in ((0, -YY), (-1, YY), (2, horn.n(t)), (3, horn.n(t))):
        hexb(q, pts[i] + n * 0.15, n, 0.44)


def wrap(q, horn, t, turns=3, gap=0.6, ch="Detail", grow=0.3, r=0.2):
    """Wire wound by hand round a piece, with a loose end."""
    pts = []
    span = turns * gap / max((horn.c(1) - horn.c(0)).length, 1)
    for i in range(turns * 7 + 1):
        s = i / (turns * 7)
        a, b = horn.ab(t + span * s)
        an = TAU * turns * s
        pts.append(horn.c(t + span * s) + YY * math.cos(an) * (a + grow) + horn.n(t + span * s) * math.sin(an) * (b + grow * 0.7))
    pts.append(pts[-1] + Vector((0.5, 0.6, -0.9)))
    pipe(q, ch, pts, r, 3, 1)


def mount(q, cap="Primary", reach=0.0):
    """The round black bearing that joins the body, and the hip drum. A ring and a hub stand proud of the recessed disc.
    `reach` carries the bearing's face further toward the mech, for a model that gets squeezed into its block."""
    spun(q, "Hardware", P(-14.5 - reach, 0), P(-13.4, 0), [(0, 2.95), (0.1, 3.1), (0.68, 3.1), (1, 2.5)], 14)
    cyl(q, "Detail", P(-13.6, 0), P(-13.0, 0), 2.75, 12)
    for i in range(5):
        t = TAU * i / 5 + 0.4
        hexb(q, Vector((-13.0, math.cos(t) * 2.2, math.sin(t) * 2.2)), (1, 0, 0), 0.42)
    drum(q, HIP, 3.0, 2.0, cap, False)
    spun(q, "Detail", P(-14.4 - reach, 0), P(-14.72 - reach, 0), [(0, 1.95), (0.5, 1.95), (1, 1.75)], 12)
    spun(q, cap, P(-14.6 - reach, 0), P(-14.9 - reach, 0), [(0, 1.3), (0.5, 1.3), (1, 1.05)], 8)
    spun(q, "Hardware", P(-14.8 - reach, 0), P(-15.0 - reach, 0), [(0, 0.62), (1, 0.5)], 6)
    for i in range(5):
        t = TAU * i / 5 + 0.8
        hexb(q, Vector((-14.5 - reach, math.cos(t) * 2.5, math.sin(t) * 2.5)), (-1, 0, 0), 0.4)


def point(q, side_ch="Accent", front_ch="Primary", w=1.0):
    """The ankle and the one sharp point, with torn guards bound round it."""
    drum(q, ANKLE, 2.3, 1.7, front_ch, False, 3)
    tip = TIP
    rings = []
    for f, a, d in ((0.04, 1.75, 1.5), (0.4, 1.45, 1.25), (0.72, 0.9, 0.8), (1.0, 0.1, 0.1)):
        c = ANKLE.lerp(tip, f) + Vector((0.2 * math.sin(f * math.pi), 0, 0))
        a, d = a * w, d * w
        sec = [(-a, -d * 0.4), (-a * 0.55, -d), (a * 0.55, -d), (a, -d * 0.4), (a, d * 0.4), (a * 0.55, d), (-a * 0.55, d), (-a, d * 0.4)]
        rings.append([c + Vector((x, y, x * 0.22)) for y, x in sec])
    q.loft("Hardware", I4, rings)
    out = Horn([P(12.15, -7.4), P(13.45, -11.0), P(14.1, -15.4)], [(1.75, 0.6), (2.0, 0.75), (0.6, 0.3)], (1, 0, 0.3))
    sheet(q, out.roof(0.0, 0.95, dh=-0.1), front_ch, 4, 4, 101, out.n(0.4), jag=0.3, bolts=((0.22, 0.2), (0.78, 0.2), (0.5, 0.62)))
    patch_on(q, out.roof(0.0, 0.95, dh=-0.1), side_ch if front_ch != side_ch else "Detail", 0.5, 0.42, 0.6, 0.3, out.n(0.4), 102, 0.28, False)
    for s in (-1, 1):
        f = Horn([P(10.9, -7.2), P(12.3, -10.2), P(13.0, -13.6)], [(2.0, 1.3), (1.75, 1.1), (0.7, 0.5)], (1, 0, 0.35)).flank(s, 0.0, 0.92, -0.85, 0.8)
        sheet(q, f, side_ch if s > 0 else "Secondary", 4, 2, 104 + s, YY * s, jag=0.35, bolts=((0.2, 0.3), (0.62, 0.55)))
    d = (tip - ANKLE).normalized()
    for f, r in ((0.6, 1.3), (0.74, 0.98)):
        c = ANKLE.lerp(tip, f) + Vector((0.14, 0, 0))
        cyl(q, "Detail", c, c + d * 0.4, r * w, 8)


# ---------------------------------------------------------------- this design


THIGH = Horn([on(1.4, 1.2), on(9, 3.1), on(17, 3.2), on(24.0, -0.2)], [(1.8, 1.5), (2.9, 2.8), (3.0, 2.9), (2.3, 2.2), (0.6, 0.5)], CROWN)
SCYTHE = Horn([P(4.4, 11.4), P(8.7, 4.6), P(11.7, -1.8), P(12.9, -7.6)], [(0.9, 0.8), (2.2, 2.1), (2.4, 2.3), (1.7, 1.7)], (1, 0, 0.45))


def plates(q, h, segs, gone=(), seed=10, t_holes=()):
    """Crab segments of torn sheet along a piece, each over the next one. `gone` lists (segment, side) left open."""
    for i, (t0, t1, top, left, right) in enumerate(segs):
        roof = h.roof(t0, t1, lift=0.5, dh=0.0, grow=0.16)
        sheet(q, roof, top, 4, 4, seed + i, h.n((t0 + t1) / 2), holes=[(0.3, 0.55, 0.14)] if i in t_holes else ())
        for s, ch in ((-1, left), (1, right)):
            if (i, s) in gone:
                continue
            f = h.flank(s, t0, t1, -0.86, 0.56, lift=0.34, dy=-0.04)
            sheet(q, f, ch, 4, 3, seed + 20 + i * 2 + s, YY * s, holes=[(0.66, 0.36, 0.15)] if (i + s) % 3 == 0 else ())


def thigh(q):
    mount(q, reach=0.62)
    h = THIGH
    bar(q, "Hardware", on(0.5, 0), on(10.0, 1.6), 1.4, 1.0)
    h.core(q, (0.2, 0.42, 0.63, 0.8))
    plates(q, h, ((0.02, 0.29, "Primary", "Primary", "Primary"), (0.25, 0.53, "Primary", "Primary", "Primary"), (0.49, 0.75, "Secondary", "Secondary", "Secondary"), (0.71, 0.92, "Secondary", "Secondary", "Secondary")), gone=((1, 1),), seed=3, t_holes=(2,))
    # half of one flank is gone: a low scrap is left, and bent wire bar over the dark inside
    f = h.flank(1, 0.25, 0.53, -0.86, 0.56, lift=0.34, dy=0.1)
    sheet(q, h.flank(1, 0.25, 0.53, -0.86, -0.12, lift=0.34, dy=-0.04), "Accent", 4, 2, 33, YY, jag=0.4, bolts=((0.2, 0.4), (0.8, 0.4)))
    rod(q, [f(0.0, 0.5), f(0.5, 0.92), f(1.0, 0.55)], 0.34, "Detail", "Accent", 2.4)
    rod(q, [f(0.02, 0.95), f(0.5, 0.45), f(0.98, 0.95)], 0.34, "Secondary", "Hardware", 2.4)
    # the hook end: a solid point of rusty plate that hangs past the knee
    rings = []
    for t, k in ((0.88, 1.05), (0.95, 0.85), (1.0, 0.35)):
        rings.append([h.at(t, y * k, z * k) for y, z in ((-1, -0.6), (-0.5, -1), (0.5, -1), (1, -0.6), (1, 0.6), (0.5, 1), (-0.5, 1), (-1, 0.6))])
    q.loft("Primary", I4, rings)
    for s in (-1, 1):
        hexb(q, h.at(0.93, s, 0.0, s * 0.05), (0, s, 0), 0.45)
    # patches, rust and welds
    patch_on(q, h.roof(0.02, 0.29, lift=0.5, grow=0.16), "Secondary", 0.45, 0.52, 0.55, 0.5, h.n(0.15), 41)
    patch_on(q, h.roof(0.49, 0.75, lift=0.5, grow=0.16), "Accent", 0.6, 0.45, 0.5, 0.45, h.n(0.62), 42)
    patch_on(q, h.roof(0.25, 0.53, lift=0.5, grow=0.16), "Detail", 0.4, 0.55, 0.46, 0.34, h.n(0.4), 43)
    patch_on(q, h.roof(0.71, 0.92, lift=0.5, grow=0.16), "Primary", 0.55, 0.5, 0.5, 0.45, h.n(0.8), 44, 0.3, False)
    for s, t0, t1, ch, u in ((-1, 0.25, 0.53, "Accent", 0.5), (-1, 0.71, 0.92, "Primary", 0.45), (1, 0.02, 0.29, "Secondary", 0.6), (1, 0.49, 0.75, "Primary", 0.42), (-1, 0.02, 0.29, "Secondary", 0.6), (1, 0.71, 0.92, "Secondary", 0.5)):
        f = h.flank(s, t0, t1, -0.86, 0.56, lift=0.34, dy=-0.04)
        patch_on(q, f, ch, u, 0.55, 0.46, 0.5, YY * s, 70 + int(t0 * 20) + s)
    rust(q, h.flank(-1, 0.49, 0.75, -0.86, 0.56, lift=0.34), 0.5, 0.35, 0.2, 0.22, 31, lift=0.26)
    for t in (0.275, 0.73):
        for s in (-1, 1):
            weld(q, [h.at(t, s, -0.65, s * 0.3), h.at(t + 0.012, s, 0.0, s * 0.42), h.at(t - 0.008, s, 0.55, s * 0.3), h.at(t, s * 0.5, 0.9, 0, 0.5), h.at(t, 0, 1.0, 0, 0.55)])
    strap_round(q, h, 0.13)
    strap_round(q, h, 0.66, "Detail", 0.5, -0.7, 0.45, 0.75)
    wrap(q, h, 0.835, 2, 0.6)
    # the coat hanger: one bent wire bar lashed along the top, with its hook
    top = [h.at(t, y, 1.0, 0, d) for t, y, d in ((0.17, 0.45, 0.45), (0.3, -0.35, 1.1), (0.45, 0.4, 1.15), (0.58, -0.3, 1.2), (0.7, 0.2, 1.0))]
    rod(q, top, 0.3, "Detail", "Hardware", 2.9)
    for p, t in ((top[0], 0.17), (top[-1], 0.7)):
        bar(q, "Hardware", p, p - h.n(t) * 1.0, 0.55, 0.4)
    # under the bone: two odd rams and cables
    for s, ch in ((-1, "Accent"), (1, "Secondary")):
        ram(q, on(1.4, -2.0, s * 1.35), on(14.8, -0.9, s * 1.35), 0.66, ch)
        rod(q, [on(0.8, -0.8, s * 2.7), on(5.5, -1.7, s * 3.1), on(11.0, -0.6, s * 3.2), on(15.6, 0.7, s * 2.9)], 0.32, "Hardware", "Detail", 3.0)
    bar(q, "Detail", on(1.6, -0.3), on(1.6, -2.5), 2.1, 0.45)
    bar(q, "Detail", on(14.8, 1.8), on(14.8, -1.3), 2.1, 0.5)


def shin(q):
    h = SCYTHE
    drum(q, KNEE, 3.9, 2.15, "Accent")
    bar(q, "Hardware", KNEE, ANKLE, 0.9, 0.75)
    for t, ch in ((6.0, "Detail"), (11.5, "Accent"), (17.0, "Detail")):
        bar(q, ch, low(t - 0.35), low(t + 0.35), 1.2, 1.05)
        for s in (-1, 1):
            hexb(q, low(t, 0, s * 1.2), (0, s, 0), 0.4)
    # stays that carry the blade on the bone
    for t, u in ((3.2, 0.14), (10.0, 0.46), (16.6, 0.80)):
        a, b = low(t), h.at(u, 0, -0.6)
        bar(q, "Hardware", a, b, 1.3, 0.55)
        for s in (-1, 1):
            hexb(q, a.lerp(b, 0.45) + YY * s * 1.3, (0, s, 0), 0.45)
    h.core(q, (0.2, 0.38, 0.56, 0.74, 0.9), t0=0.03, t1=0.98)
    plates(q, h, ((0.1, 0.4, "Secondary", "Secondary", "Secondary"), (0.36, 0.7, "Primary", "Primary", "Primary"), (0.66, 0.97, "Primary", "Primary", "Primary")), gone=((2, -1),), seed=50, t_holes=(0, 1))
    f = h.flank(-1, 0.66, 0.97, -0.86, 0.56, lift=0.34, dy=0.05)
    rod(q, [f(0.0, 0.1), f(0.5, 0.85), f(1.0, 0.2)], 0.34, "Detail", "Accent", 2.4)
    rod(q, [f(0.05, 0.9), f(0.95, 0.05)], 0.34, "Primary", "Hardware", 2.4)
    # the torn upper point
    rings = []
    for t, k in ((0.0, 0.3), (0.06, 0.9), (0.14, 1.05)):
        rings.append([h.at(t, y * k, z * k) for y, z in ((-1, -0.6), (-0.5, -1), (0.5, -1), (1, -0.6), (1, 0.6), (0.5, 1), (-0.5, 1), (-1, 0.6))])
    q.loft("Primary", I4, rings)
    for t0, t1, s, ch, u in ((0.36, 0.7, -1, "Secondary", 0.4), (0.36, 0.7, 1, "Secondary", 0.6), (0.66, 0.97, 1, "Accent", 0.45), (0.1, 0.4, -1, "Primary", 0.55)):
        f = h.flank(s, t0, t1, -0.86, 0.56, lift=0.34, dy=-0.04)
        patch_on(q, f, ch, u, 0.52, 0.46, 0.55, YY * s, 80 + int(t0 * 20) + s)
    patch_on(q, h.roof(0.36, 0.7, lift=0.5, grow=0.16), "Secondary", 0.55, 0.5, 0.55, 0.45, h.n(0.53), 91)
    patch_on(q, h.roof(0.66, 0.97, lift=0.5, grow=0.16), "Detail", 0.45, 0.55, 0.55, 0.4, h.n(0.8), 92)
    upper = h.roof(0.1, 0.4, lift=0.5, grow=0.16)
    patch_on(q, upper, "Accent", 0.64, 0.28, 0.46, 0.34, h.n(0.19), 95)
    strap_round(q, h, 0.375, "Hardware", 0.45, -0.7, 0.45, 0.85)
    patch_on(q, upper, "Hardware", 0.68, 0.66, 0.34, 0.28, h.n(0.28), 98, 0.24, False)
    weld(q, [upper(u, v) + h.n(0.28) * 0.45 for u, v in ((0.46, 0.56), (0.6, 0.84), (0.9, 0.76))], 0.24)
    for t in (0.385, 0.685):
        for s in (-1, 1):
            weld(q, [h.at(t, s, -0.65, s * 0.3), h.at(t + 0.012, s, 0.0, s * 0.42), h.at(t - 0.008, s, 0.55, s * 0.3), h.at(t, s * 0.5, 0.9, 0, 0.5), h.at(t, 0, 1.0, 0, 0.55)])
    strap_round(q, h, 0.55, "Hardware", 0.55, -0.75, 0.45, 0.75)
    strap_round(q, h, 0.93, "Detail", 0.45, -0.7, 0.35, 0.7)
    wrap(q, h, 0.2, 3, 0.55)
    # inside the bend: two odd rams and a cable
    for s, ch in ((-1, "Primary"), (1, "Accent")):
        a, b = low(1.6, -2.1, s * 1.35), low(15.4, -1.9, s * 1.35)
        ram(q, a, b, 0.62, ch)
    for t in (1.6, 15.4):
        bar(q, "Detail", low(t, 0.3), low(t, -2.4), 2.0, 0.45)
    rod(q, [low(1.0, -0.6, -2.7), low(6.0, -3.0, -2.2), low(12.0, -3.1, -1.8), low(19.0, -0.8, -1.5)], 0.32, "Hardware", "Detail", 3.0)


def foot(q):
    point(q, "Accent", "Primary")
    ram(q, P(9.3, -5.2), P(11.5, -11.4), 0.55, "Accent")


def make(name, parts):
    b = Remake(name, (30, 12, 40), PAINTS, MESHES)
    junk_look(b)
    for piece, build_ in zip(("thigh", "shin", "foot"), parts):
        b.node(piece, soft=0)
        build_(b.node("keep" + piece, soft=0))
    return b


def build():
    return make("JunkArchSpiderLeg", (thigh, shin, foot))
