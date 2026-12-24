"""Rebar Crawler: a crab's hooked leg of torn, mismatched sheets welded over a frame of bent rebar, with a ram inside the bend.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

import random

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, junk_look, rust, torn

GRADE = "Junk"
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
COLS = {"Primary": ("Primary", "Red"), "Secondary": ("Secondary",), "Accent": ("Accent",), "Hardware": ("Hardware",), "Detail": ("Detail",)}
MESHES = {f"{m}.{p}": [(p.lower(), cs), ("keep" + p.lower(), cs)] for p in ("Thigh", "Shin", "Foot") for m, cs in COLS.items()}
PLAIN = 9000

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


def cyl(q, ch, a, b, r, sides=10, ends=0.1):
    if r < 2.0:  # a small sleeve needs no chamfer
        spun(q, ch, a, b, [(0, r), (1, r)], min(sides, 8))
    else:
        spun(q, ch, a, b, [(0, r * 0.8), (ends, r), (1 - ends, r), (1, r * 0.8)], sides)


# A build that fills this gets closed bolt heads and smooth weld beads, both kept as they are in the far model: {node: keep node}.
# JunkSpiderLeg2 leaves it empty.
HEADS = {}


def hexb(q, at, n, r=0.38, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    if q in HEADS:
        # It goes right through a thin sheet, so it stands proud whichever way `n` points.
        r = max(r * 0.95, 0.42)
        spun(HEADS[q], ch, at - n * 0.48, at + n * 0.52, [(0, r * 0.95), (1, r * 0.82)], 5)
        return
    spun(q, ch, at - n * 0.15, at + n * r * 0.95, [(0, r * 1.05), (1, r * 0.8)], 5)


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


def drum(q, k, at, half, r, cap, wrap=True):
    """A scrap joint across the leg: a dark drum, a crooked steel rim and a painted hub cap on both sides."""
    cyl(k, "Hardware", at - YY * half, at + YY * half, r, 12)
    for s in (-1, 1):
        cyl(k, "Detail", at + YY * s * (half - 0.7), at + YY * s * (half - 0.15), r * 1.13, 12, 0.2)
        cyl(k, cap, at + YY * s * (half - 0.1), at + YY * s * (half + 0.55), r * 0.62, 10, 0.25)
        hexb(k, at + YY * s * (half + 0.55), (0, s, 0), r * 0.27, "Hardware")
        n = 3 if q in HEADS else 5
        for i in range(n):
            t = TAU * i / n + 0.3 * s
            hexb(q, at + Vector((math.cos(t) * r * 0.85, s * (half - 0.1), math.sin(t) * r * 0.85)), (0, s, 0), 0.36)
    if wrap:
        for y in (-0.45, 0.25):
            cyl(q, "Detail", at + YY * y * half, at + YY * (y * half + 0.4), r * 1.08, 12, 0.3)


def ram(q, k, a, b, r, body):
    """A salvaged ram: eyes, a painted barrel with a gland and a dull rod."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.56)
    cyl(k, body, a, m, r, 8, 0.05)
    cyl(k, "Hardware", m - u * 0.5, m + u * 0.4, r * 1.35, 8)
    cyl(k, "Detail", m, b, r * 0.58, 8, 0.02)
    if q in HEADS:
        q = HEADS[q]
    for t, ch in ((0.18, "Detail"), (0.37, "Hardware"), (0.79, "Hardware")):
        p = a.lerp(b, t)
        cyl(q, ch, p - u * 0.35, p + u * 0.35, r * (1.22 if t < 0.5 else 0.95), 8)
    for e in (a, b):
        cyl(k, "Hardware", e - YY * r * 1.35, e + YY * r * 1.35, r, 8)
        for s in (-1, 1):
            hexb(q, e + YY * s * r * 1.3, (0, s, 0), r * 0.6)


def rod(q, k, pts, r=0.45, ch="Detail", clamp="Hardware", every=2.9, grip=1.5):
    """A bent bar or cable through points, with a sleeve at both ends and a clamp every few studs."""
    path = [Vector(p) for p in pts]
    sides = 5
    if k in HEADS:
        k, sides = HEADS[k], 4
    else:
        path = curve(path, 2) if len(path) > 2 else path
    pipe(k, ch, path, r, sides, 1)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        cyl(k, "Hardware", e - d * 0.2, e + d * 1.0, r * 1.6, 6 if sides == 4 else 8)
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
        cyl(k, clamp, at - u * 0.32, at + u * 0.32, r * grip, 6 if sides == 4 else 8)
    return path


def weld(k, pts, r=0.22):
    """A fat weld bead with few faces, so the far model keeps it."""
    r *= 1.3
    if k in HEADS:
        pipe(HEADS[k], "Detail", [Vector(p) for p in pts], r * 1.15, 4, 1)
        return
    pts = [Vector(p) for p in pts]
    pipe(k, "Detail", pts, lambda t: r * (1 + 0.35 * (int(t * (len(pts) - 1) + 0.5) % 2)), 3, 1)


class Horn:
    """A curved tapering piece of the leg: its middle line, and its half width (y) and half depth along it."""

    def __init__(self, points, sizes, out):
        self.path = curve([Vector(p) for p in points], 8)
        self.sizes, self.out = sizes, Vector(out)

    def c(self, t):
        x = t * (len(self.path) - 1)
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

    def roof(self, t0, t1, lift=0.0, dh=0.0, grow=0.0, u0=-1.0, u1=1.0):
        """The outer face as a surface for torn(): u across, v along."""

        def f(u, v):
            t, s = t0 + (t1 - t0) * v, u0 + (u1 - u0) * u
            return self.at(t, s, 1 - 0.45 * s * s, s * grow, dh + lift * v)

        return f

    def flank(self, side, t0, t1, h0, h1, lift=0.0, dy=0.0):
        """A flank as a surface for torn(): u along, v from the inner to the outer edge."""

        def f(u, v):
            t, h = t0 + (t1 - t0) * u, h0 + (h1 - h0) * v
            return self.at(t, side, h, side * (dy + lift * u))

        return f

    def core(self, q, k, ribs, wide=0.62, deep=0.66, t0=0.02, t1=0.98):
        """The dark inside, which shows wherever a sheet is torn, and crooked bars across it on the inner side."""
        rings = []
        for i in range(9):
            t = t0 + (t1 - t0) * i / 8
            sec = [(-1, -0.6), (-0.55, -1), (0.55, -1), (1, -0.6), (1, 0.6), (0.55, 1), (-0.55, 1), (-1, 0.6)]
            rings.append([self.at(t, y * wide, h * deep) for y, h in sec])
        q.loft("Hardware", I4, rings)
        for i, t in enumerate(ribs):
            a, b = self.ab(t)
            x = self.at(t, 0, -deep, 0, -0.2)
            tilt = self.along(t) * (0.35 if i % 2 else -0.35)
            bar(k, ("Detail", "Accent", "Detail", "Secondary")[i % 4], x - YY * (a * wide + 0.35) - tilt, x + YY * (a * wide + 0.35) + tilt, 0.4, 0.32)
            for s in (-1, 1) if q not in HEADS else ():
                hexb(q, x + YY * s * a * 0.4 + tilt * s * 0.6 - self.n(t) * 0.3, -self.n(t), 0.38)


def sheet(q, k, f, ch, nu, nv, seed, holes=(), jag=0.28, th=0.34, bolts=((0.14, 0.16), (0.86, 0.84))):
    """A torn sheet on the surface f, bolted at its corners."""
    torn(q, ch, f, nu, nv, th, holes=holes, jag=jag, seed=seed)
    for u, v in bolts:
        hexb(q, f(u, v), out_of(f, u, v), 0.4)


def out_of(f, u, v, seen=None):
    n = (V(f(u + 1e-3, v)) - V(f(u - 1e-3, v))).cross(V(f(u, v + 1e-3)) - V(f(u, v - 1e-3))).normalized()
    return n


def facing(f, u, v, toward):
    n = out_of(f, u, v)
    return n if n.dot(toward) > 0 else -n


def patch_on(q, k, f, ch, u, v, du, dv, toward, seed, lift=0.3):
    """A crooked piece of another sheet on the surface f, welded along two sides and bolted."""
    d = random.Random(seed)
    turn = d.uniform(-0.22, 0.22)

    def g(a, b):
        x, y = (a - 0.5) * du, (b - 0.5) * dv
        x, y = x + y * turn * du / max(dv, 0.01), y - x * turn * dv / max(du, 0.01)
        return V(f(u + x, v + y)) + facing(f, u + x, v + y, toward) * lift

    torn(q, ch, g, 3, 3, 0.3, jag=0.3, seed=seed)
    weld(k, [g(0.04, 0.1), g(0.02, 0.5), g(0.06, 0.92), g(0.6, 0.97)])
    for a, b in ((0.25, 0.22), (0.8, 0.75))[: 1 if q in HEADS else 2]:
        hexb(q, g(a, b) + facing(f, u, v, toward) * 0.1, facing(f, u, v, toward), 0.38)


def strap_round(k, q, horn, t, ch="Hardware", w=0.55, h0=-0.55, grow=0.4, dh=0.45):
    """A bent flat strap over one end of a segment, down both flanks."""
    pts = [horn.at(t, -1, h0, -grow), horn.at(t, -1, 0.55, -grow), horn.at(t, -0.55, 0.9, 0, dh), horn.at(t, 0.0, 1.0, 0, dh), horn.at(t, 0.55, 0.9, 0, dh), horn.at(t, 1, 0.55, grow), horn.at(t, 1, h0, grow)]
    k.bent(ch, pts, [w * 2] * len(pts), 0.34, horn.along(t), 0.06)
    for i, n in ((0, -YY), (-1, YY), (2, horn.n(t)), (4, horn.n(t))):
        hexb(q, pts[i] + n * 0.15, n, 0.42)


def wrap(k, horn, t, turns=3, gap=0.6, ch="Detail", grow=0.3, r=0.17):
    """Wire wound by hand round a piece, with a loose end."""
    pts = []
    span = turns * gap / max((horn.c(1) - horn.c(0)).length, 1)
    for i in range(turns * 7 + 1):
        s = i / (turns * 7)
        a, b = horn.ab(t + span * s)
        an = TAU * turns * s
        pts.append(horn.c(t + span * s) + YY * math.cos(an) * (a + grow) + horn.n(t + span * s) * math.sin(an) * (b + grow * 0.7))
    pts.append(pts[-1] + Vector((0.5, 0.6, -0.9)))
    pipe(k, ch, pts, r, 3, 1)


def mount(q, k):
    """The round black bearing that joins the body, and the hip drum."""
    spun(k, "Hardware", P(-15.0, 0), P(-13.4, 0), [(0, 2.6), (0.15, 3.1), (0.75, 3.1), (1, 2.5)], 16)
    cyl(k, "Detail", P(-13.6, 0), P(-13.0, 0), 2.75, 14)
    for i in range(6):
        t = TAU * i / 6 + 0.4
        hexb(q, Vector((-13.0, math.cos(t) * 2.2, math.sin(t) * 2.2)), (1, 0, 0), 0.4)
    drum(q, k, HIP, 3.0, 2.0, "Primary", False)
    cyl(k, "Detail", P(-14.8, 0), P(-14.95, 0), 2.2, 12)
    cyl(k, "Hardware", P(-14.88, 0), P(-15.0, 0), 1.45, 10)
    bar(k, "Accent", P(-14.88, -1.2, -0.3), P(-14.88, 1.2, 0.35), 0.35, 0.12)
    for i in range(5):
        t = TAU * i / 5
        hexb(q, Vector((-14.66, math.cos(t) * 1.82, math.sin(t) * 1.82)), (-1, 0, 0), 0.36)


def spike(q, k, tip, w0=2.0, d0=1.6):
    """The one sharp point, broad at the ankle, bound with wire."""
    rings = []
    tip = Vector(tip)
    for f, w, d in ((0.05, w0, d0), (0.42, w0 * 0.85, d0 * 0.85), (0.72, w0 * 0.55, d0 * 0.6), (1.0, 0.12, 0.12)):
        c = ANKLE.lerp(tip, f) + Vector((0.25 * math.sin(f * math.pi), 0, 0))
        sec = [(-w, -d * 0.4), (-w * 0.6, -d), (w * 0.6, -d), (w, -d * 0.4), (w, d * 0.4), (w * 0.6, d), (-w * 0.6, d), (-w, d * 0.4)]
        rings.append([c + Vector((a, y, a * 0.3)) for y, a in sec])
    k.loft("Hardware", I4, rings)


# ---------------------------------------------------------------- this design


THIGH = Horn([on(0.9, 0.7), on(5.0, 1.8), on(8.5, 1.7), on(11.6, 0.6)], [(2.3, 1.7), (3.5, 3.1), (3.4, 3.0), (2.2, 1.7)], RISE)
BLADE = Horn([P(-6.6, 18.6), P(0.4, 13.0), P(6.6, 2.8), P(12.0, -11.0)], [(0.3, 0.35), (2.3, 2.1), (3.8, 3.4), (4.1, 3.6), (3.4, 3.0), (2.4, 2.2)], (1, 0, 0.5))


def over(h, t, y, dh):
    """A point `dh` above the roof sheets of a piece."""
    return h.at(t, y, 1 - 0.45 * y * y, 0, dh)


def thigh(q, k):
    mount(q, k)
    h = THIGH
    bar(q, "Hardware", on(0.5, 0), on(12.4, 0), 1.5, 1.0)
    h.core(q, q, (0.28, 0.55, 0.82), 0.66, 0.62)
    # two crab plates from different wrecks, the hip one over the knee one
    sheet(q, k, h.roof(0.46, 0.98, dh=-0.05), "Secondary", 6, 5, 3, holes=[(0.68, 0.55, 0.13)])
    sheet(q, k, h.roof(0.02, 0.52, lift=0.5, dh=0.1, grow=0.1), "Primary", 7, 5, 4)
    for s in (-1, 1):
        sheet(q, k, h.flank(s, 0.04, 0.5, -0.5, 0.55, lift=0.25), "Primary", 5, 4, 10 + s)
        sheet(q, k, h.flank(s, 0.47, 0.96, -0.55, 0.55), "Secondary" if s < 0 else "Accent", 5, 4, 14 + s)
        side = YY * s
        patch_on(q, k, h.flank(s, 0.04, 0.5, -0.5, 0.55, lift=0.25), "Accent" if s < 0 else "Secondary", 0.55, 0.52, 0.45, 0.55, side, 21 + s)
        patch_on(q, k, h.flank(s, 0.47, 0.96, -0.55, 0.55), "Primary", 0.5, 0.42, 0.4, 0.6, side, 25 + s)
        rust(q, h.flank(s, 0.04, 0.5, -0.5, 0.55, lift=0.25), 0.2, 0.35, 0.12, 0.2, 31 + s, lift=0.24)
        weld(k, [h.at(0.49, s, -0.5, s * 0.3), h.at(0.47, s, 0.0, s * 0.45), h.at(0.5, s, 0.55, s * 0.3), h.at(0.48, s * 0.55, 0.88, 0, 0.3), h.at(0.5, 0, 1.0, 0, 0.35)], 0.25)
    # a crooked patch and rust on top, a strap, wire at the knee end
    patch_on(q, k, h.roof(0.02, 0.52, lift=0.5, dh=0.1, grow=0.1), "Accent", 0.42, 0.55, 0.45, 0.5, h.n(0.3), 41)
    patch_on(q, k, h.roof(0.46, 0.98, dh=-0.05), "Detail", 0.28, 0.45, 0.36, 0.5, h.n(0.7), 42)
    strap_round(q, q, h, 0.14)
    wrap(q, h, 0.86, 3, 0.55)
    # under the bone: two odd rams and a cable
    for s, ch in ((-1, "Accent"), (1, "Secondary")):
        ram(q, k, on(1.4, -2.3, s * 1.4), on(11.0, -2.4, s * 1.4), 0.68, ch)
        rod(q, q, [on(0.8, -1.0, s * 3.0), on(4.0, -2.4, s * 3.5), on(8.0, -2.0, s * 3.4), on(10.8, -0.8, s * 2.8)], 0.34, "Hardware", "Hardware")
    for t in (1.4, 11.0):
        bar(k, "Detail", on(t, -0.4), on(t, -2.6), 2.2, 0.45)


def shin(q, k):
    h = BLADE
    drum(q, k, KNEE, 4.2, 2.3, "Accent")
    # the cheeks that hold the blade on the knee
    for s in (-1, 1):
        for a, b in ((KNEE, h.at(0.36, 0, -0.5)), (KNEE, h.at(0.55, 0, -0.5))):
            bar(k, "Hardware", a + YY * s * 1.9, b + YY * s * 1.9, 0.55, 0.85)
            hexb(q, a.lerp(b, 0.6) + YY * s * 2.45, (0, s, 0), 0.45)
    h.core(q, q, (0.24, 0.36, 0.49, 0.62, 0.75, 0.88), 0.62, 0.66, 0.06, 0.99)
    bar(q, "Hardware", KNEE, P(11.6, -12.6), 1.0, 0.8)
    # the sharp upper end: a bent point of rusty plate
    rings = []
    for t, k_ in ((0.0, 0.5), (0.07, 0.8), (0.15, 1.0), (0.2, 0.9)):
        a, b = h.ab(t)
        rings.append([h.at(t, y * k_, z * k_) for y, z in ((-1, -0.55), (-0.5, -1), (0.5, -1), (1, -0.55), (1, 0.55), (0.5, 1), (-0.5, 1), (-1, 0.55))])
    q.loft("Primary", I4, rings)
    for s in (-1, 1):
        weld(k, [h.at(0.04, s, 0.3, s * 0.1), h.at(0.11, s, 0.1, s * 0.12), h.at(0.17, s, 0.25, s * 0.12)], 0.2)
        hexb(q, h.at(0.13, s, -0.2, s * 0.05), (0, s, 0), 0.45)
    # four crab segments, each over the next one
    segs = ((0.17, 0.38, "Accent"), (0.34, 0.60, "Secondary"), (0.56, 0.82, "Secondary"), (0.78, 0.99, "Primary"))
    for i, (t0, t1, ch) in enumerate(segs):
        roof = h.roof(t0, t1, lift=0.55, dh=0.0, grow=0.15)
        sheet(q, k, roof, ch, 5, 6, 50 + i, holes=[(0.3, 0.55, 0.12)] if i == 1 else [(0.68, 0.5, 0.15)] if i == 3 else ())
        for s in (-1, 1):
            f = h.flank(s, t0, t1, -0.62, 0.55, lift=0.35, dy=-0.05)
            side = YY * s
            if (i, s) == (2, 1):
                # one plate is gone: its bent frame and the works show
                for a, b in (((0.0, 0.0), (1.0, 0.85)), ((0.05, 0.92), (0.9, 0.1))):
                    rod(q, q, [f(*a), V(f(0.5, 0.5)) + side * 0.25, f(*b)], 0.36, "Detail", "Accent", 2.4)
                rod(q, q, [V(f(0.0, 0.95)), V(f(1.0, 0.95))], 0.4, "Secondary", "Hardware", 2.6)
                continue
            sheet(q, k, f, ch, 6, 5, 60 + i * 2 + s, holes=[(0.68, 0.35, 0.14)] if (i, s) == (1, -1) else ())
    # crooked patches of the other colors, rust, welds along the joins
    plans = {0: ("Primary", 0.55, 0.5), 1: ("Primary", 0.38, 0.62), 2: ("Accent", 0.52, 0.45), 3: ("Accent", 0.45, 0.55)}
    for i, (t0, t1, ch) in enumerate(segs):
        ch2, u, v_ = plans[i]
        for s in (-1, 1):
            if (i, s) == (2, 1):
                continue
            f = h.flank(s, t0, t1, -0.62, 0.55, lift=0.35, dy=-0.05)
            patch_on(q, k, f, ch2, u + 0.06 * s, v_, 0.48, 0.5, YY * s, 70 + i * 2 + s)
            rust(q, f, 0.3 if i % 2 else 0.72, 0.2 if i % 2 else 0.78, 0.14, 0.15, 80 + i + s, lift=0.24)
    patch_on(q, k, h.roof(0.34, 0.60, lift=0.55, grow=0.15), "Accent", 0.62, 0.45, 0.5, 0.42, h.n(0.47), 91)
    patch_on(q, k, h.roof(0.56, 0.82, lift=0.55, grow=0.15), "Primary", 0.42, 0.5, 0.55, 0.45, h.n(0.69), 92)
    patch_on(q, k, h.roof(0.17, 0.38, lift=0.55, grow=0.15), "Detail", 0.5, 0.55, 0.45, 0.35, h.n(0.27), 93)
    rust(q, h.roof(0.78, 0.99, lift=0.55, grow=0.15), 0.4, 0.45, 0.22, 0.18, 94, lift=0.24)
    for t in (0.37, 0.80):
        for s in (-1, 1):
            weld(k, [h.at(t, s, -0.55, s * 0.35), h.at(t + 0.012, s, -0.05, s * 0.4), h.at(t - 0.008, s, 0.5, s * 0.35), h.at(t, s * 0.55, 0.87, 0, 0.55), h.at(t, 0, 1.0, 0, 0.62)], 0.26)
    strap_round(q, q, h, 0.585, "Hardware", 0.6, -0.8, 0.45, 0.8)
    strap_round(q, q, h, 0.93, "Detail", 0.45, -0.7, 0.35, 0.75)
    wrap(q, h, 0.215, 4, 0.55)
    wrap(q, h, 0.475, 3, 0.5, "Detail", 0.75, 0.2)
    # the two lowest shells are patched all over: every few studs something sits on them
    blue, red = h.roof(0.56, 0.82, lift=0.55, grow=0.15), h.roof(0.78, 0.99, lift=0.55, grow=0.15)
    for u, v, ch, seed in ((0.2, 0.36, "Accent", 201), (0.8, 0.72, "Primary", 202)):
        patch_on(k, k, blue, ch, u, v, 0.34, 0.3, h.n(0.69), seed, 0.34)
    for u in (0.2, 0.78):
        weld(k, [V(blue(u + 0.04 * (-1) ** j, 0.08 + 0.2 * j)) + facing(blue, u, 0.08 + 0.2 * j, h.n(0.69)) * 0.2 for j in range(5)], 0.3)
    strap_round(k, k, h, 0.715, "Detail", 0.4, -0.45, 0.6, 0.9)
    patch_on(k, k, red, "Accent", 0.34, 0.2, 0.46, 0.34, h.n(0.83), 203, 0.45)
    patch_on(k, k, red, "Secondary", 0.22, 0.72, 0.34, 0.3, h.n(0.93), 204, 0.34)
    wrap(k, h, 0.855, 2, 0.6, "Detail", 0.75, 0.2)
    # a bent bar lashed over the back, and a scrap pipe stub welded crooked onto it
    q.bent("Hardware", [over(h, t, y, 0.8) for t, y in ((0.36, -0.85), (0.42, -0.5), (0.48, -0.1), (0.55, 0.35), (0.62, 0.85))], [0.9] * 5, 0.34, h.along(0.49), 0.06)
    for t, y in ((0.36, -0.85), (0.62, 0.85)):
        hexb(q, over(h, t, y, 1.0), h.n(t), 0.45)
    a, b = over(h, 0.66, 0.3, 0.85), over(h, 0.77, -0.25, 0.85)
    u = (b - a).normalized()
    cyl(k, "Accent", a, b, 0.62, 7)
    for c in (a, b, a.lerp(b, 0.5)):
        cyl(q, "Hardware", c - u * 0.3, c + u * 0.3, 0.9, 8)
    # the rebar it is named after: two long bent bars down the inner edge
    for s in (-1, 1):
        rod(q, q, [h.at(t, s * 0.72, -0.8, 0, -0.35) for t in (0.18, 0.34, 0.5, 0.66, 0.82, 0.96)], 0.46, "Red", "Hardware")
    # a ram and cables across the inside of the bend
    for s in (-1, 1):
        ram(q, k, P(0.1, 3.9, s * 1.6), P(7.3, -8.4, s * 1.6), 0.68, "Primary" if s < 0 else "Accent")
    for x, z, bx, bz in ((0.1, 3.9, 2.2, 5.4), (7.3, -8.4, 9.2, -6.8)):
        bar(k, "Detail", P(x - 0.2, z - 0.1), P(bx, bz), 2.0, 0.55)


def foot(q, k):
    drum(q, k, ANKLE, 3.0, 2.1, "Primary", False)
    spike(q, k, (13.9, 0, -19.95), 2.1, 1.6)
    # a torn guard on the outer face of the point, and side scraps
    out = Horn([P(12.75, -12.2), P(13.55, -15.0), P(14.0, -18.2)], [(2.5, 0.9), (2.3, 0.8), (0.9, 0.3)], (1, 0, 0.2))
    sheet(q, k, out.roof(0.0, 0.9, dh=-0.1), "Primary", 5, 5, 101, jag=0.3, bolts=((0.2, 0.18), (0.8, 0.18)))
    patch_on(q, k, out.roof(0.0, 0.9, dh=-0.1), "Accent", 0.5, 0.52, 0.55, 0.38, Vector((1, 0, 0.2)), 102)
    for s in (-1, 1):
        f = Horn([P(11.8, -14.2), P(13.0, -16.2), P(13.6, -18.0)], [(2.35, 1.6), (1.9, 1.2), (0.9, 0.5)], (1, 0, 0.3)).flank(s, 0.0, 0.9, -0.8, 0.85)
        sheet(q, k, f, "Secondary" if s < 0 else "Accent", 4, 3, 104 + s, jag=0.35, bolts=((0.2, 0.3), (0.2, 0.75), (0.7, 0.5)))
    for f, r in ((0.28, 1.95), (0.55, 1.6)):
        c = ANKLE.lerp(P(13.9, -19.95), f) + Vector((0.2, 0, 0))
        d = (P(13.9, -19.95) - ANKLE).normalized()
        cyl(k, "Detail", c, c + d * 0.4, r, 10)
    ram(q, k, P(9.9, -11.4, 0), P(11.4, -16.6, 0), 0.6, "Accent")


def build():
    b = Remake("JunkSpiderLeg", (30, 12, 40), PAINTS, MESHES)
    junk_look(b)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        HEADS.update({q: k, k: k})
        make(q, k)
    return b
