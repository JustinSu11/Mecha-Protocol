"""Roadblock: a riot vehicle's four-legged mech leg whose blade is one wide hinged shield wall with ram bars on a black frame.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved; the finish
follows riot vehicles (https://inkasarmored.com/inkas-armored-riot-control-vehicle/ and
https://www.army-technology.com/products/little-bear-riot-vehicle/). y is forward, z is up, x is sideways.
Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5).

The other two Riot four-legged legs use the pieces of this one."""

from kit.kit import inset
from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))


def V(x, y, z):
    return Vector((x, y, z))


HIP, KNEE, ANKLE, TIP = V(-17.19, 0, 0), V(-2.14, 0, 7.88), V(13.1, 0, -13.2), V(14.9, 0, -21.4)


class Axis:
    """A straight run in the leg's side view: t along it, h out of it (to the outer face), y across."""

    def __init__(self, a, b):
        self.a = Vector(a)
        d = Vector(b) - self.a
        self.len = d.length
        self.u = d.normalized()
        self.n = V(-self.u.z, 0, self.u.x)

    def __call__(self, t, h=0.0, y=0.0):
        return self.a + self.u * t + self.n * h + YY * y


THIGH = Axis(HIP, KNEE)


def flat(q, ch, A, pts, h0, h1, c=0.18):
    """A plate that faces out: a (t, y) outline, from h0 to h1, chamfered on the h1 face."""
    e = [Vector(p) for p in pts]
    area = sum(e[i - 1].x * e[i].y - e[i].x * e[i - 1].y for i in range(len(e)))
    if area < 0:
        e.reverse()
    top = inset([tuple(p) for p in e], c)
    d = 1 if h1 > h0 else -1
    q.loft(ch, I4, [[A(p.x, h0, p.y) for p in e], [A(p.x, h1 - d * c, p.y) for p in e], [A(p.x, h1, p.y) for p in top]])


def side(q, ch, A, pts, y0, y1, c=0.18):
    """A plate on a flank: a (t, h) outline, from y0 to y1, chamfered on the y1 face."""
    e = [Vector(p) for p in pts]
    area = sum(e[i - 1].x * e[i].y - e[i].x * e[i - 1].y for i in range(len(e)))
    if area < 0:
        e.reverse()
    top = inset([tuple(p) for p in e], c)
    d = 1 if y1 > y0 else -1
    q.loft(ch, I4, [[A(p.x, p.y, y0) for p in e], [A(p.x, p.y, y1 - d * c) for p in e], [A(p.x, p.y, y1) for p in top]])


def oct_(t0, t1, w0, w1=None, c=0.6):
    """A (t, y) outline with cut corners, w0 wide at t0 and w1 at t1."""
    w1 = w0 if w1 is None else w1
    return [(t0, -w0 + c), (t0 + c, -w0), (t1 - c, -w1), (t1, -w1 + c), (t1, w1 - c), (t1 - c, w1), (t0 + c, w0), (t0, w0 - c)]


def beam(q, ch, a, b, w, d, w1=None, d1=None):
    """A square bar with cut edges from a to b: w across the leg, d in the side view."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    f = V(1, 0, 0).cross(u) if abs(u.x) < 0.3 else YY.cross(u)
    f.normalize()
    g = u.cross(f).normalized()
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.25
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + g * x + f * y for x, y in o])
    q.loft(ch, I4, rings)


def cyl(q, ch, a, b, r, sides=10, ends=0.12):
    a, b = Vector(a), Vector(b)
    e = min(ends, 0.3)
    if r <= 0.85:  # small pieces: a plain ring at each end is enough
        spun(q, ch, a, b, [(0, r), (1, r * 0.9)], min(sides, 8 if ch in ("Accent", "Secondary") else 6))
    else:
        spun(q, ch, a, b, [(0, r * 0.8), (e, r), (1 - e, r), (1, r * 0.8)], sides)


def hexb(q, at, n, r=0.34, ch="Detail"):
    """A hex bolt head standing out along n."""
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.08, at + n * r * 0.95, [(0, r * 1.08), (1, r * 0.84)], 4)


def stripe(q, at, right, up, w, h, n):
    """Black and yellow warning edge."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()

    def quad(ch, pts, lo, hi):
        q.loft(ch, I4, [[at + r * x + u * y + out * z for x, y in pts] for z in (lo, hi)])

    quad("Accent", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -0.05, 0.15)
    s = w / n
    for i in range(n):
        x = -w / 2 + s * i + s * 0.05
        quad("Primary", [(x, -h / 2 + 0.02), (x + s * 0.45, -h / 2 + 0.02), (x + s * 0.9, h / 2 - 0.02), (x + s * 0.45, h / 2 - 0.02)], 0.09, 0.3)


def stripe_out(q, A, t, h, w, height=1.0, n=5):
    """A warning edge across an outer face."""
    stripe(q, A(t, h), (0, 1, 0), -A.u, w, height, n) if YY.cross(-A.u).dot(A.n) > 0 else stripe(q, A(t, h), (0, -1, 0), -A.u, w, height, n)


def stripe_flank(q, A, t, h, y, w, height=0.9, n=3):
    """A warning edge on a flank, along the run."""
    right = A.u if A.u.cross(A.n).dot(YY * y) > 0 else -A.u
    stripe(q, A(t, h, y), right, A.n, w, height, n)


def guard(q, A, t0, t1, w, h, lift=0.55, nt=3, ny=3):
    """SIGNATURE. A steel mesh guard on a tube frame and four legs, over an outer face at height h."""

    def P(t, y, z=lift):
        return A(t, h + z, y)

    pipe(q, "Hardware", [P(t0, -w), P(t1, -w), P(t1, w), P(t0, w), P(t0, -w)], 0.32, 6, 1)
    for i in range(1, nt):
        t = t0 + (t1 - t0) * i / nt
        pipe(q, "Detail", [P(t, -w), P(t, w)], 0.16, 4, 1)
    for i in range(1, ny):
        y = -w + 2 * w * i / ny
        pipe(q, "Detail", [P(t0, y, lift + 0.1), P(t1, y, lift + 0.1)], 0.16, 4, 1)
    for t in (t0, t1):
        for y in (-w, w):
            cyl(q, "Detail", P(t, y, -0.25), P(t, y, lift + 0.4), 0.46, 6)


def hinge(q, at, w=1.8, r=0.45):
    """Three knuckles on a pin across the leg."""
    at = Vector(at)
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        a = -w / 2 + w / 3 * i
        cyl(q, ch, at + YY * (a + 0.04), at + YY * (a + w / 3 - 0.04), r if i != 1 else r * 1.14, 8)


def drum(q, at, half, r, bolts=3):
    """A joint: a ribbed black drum, a white collar and a yellow cap with a ring of bolts on each end, across the leg."""
    at = Vector(at)
    spun(q, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.82), (0.05, r), (0.28, r), (0.31, r * 0.82), (0.69, r * 0.82), (0.72, r), (0.95, r), (1, r * 0.82)], 14)
    for s in (-1, 1):
        cyl(q, "Secondary", at + YY * s * (half - 0.15), at + YY * s * (half + 0.35), r * 0.8, 14)
        cyl(q, "Accent", at + YY * s * (half + 0.2), at + YY * s * (half + 0.7), r * 0.46, 14)
        hexb(q, at + YY * s * (half + 0.68), (0, s, 0), r * 0.24)
        for i in range(bolts):
            t = TAU * i / bolts + 0.3
            hexb(q, at + V(math.cos(t) * r * 0.62, s * (half + 0.33), math.sin(t) * r * 0.62), (0, s, 0), 0.3)


def ram(q, a, b, r, sleeve=True):
    """A hydraulic ram: eyes on both ends, a dark cylinder with a gland, a bright rod, a white guard sleeve."""
    a, b = Vector(a), Vector(b)
    d = b - a
    u = d.normalized()
    m = a + d * 0.6
    spun(q, "Hardware", a, m, [(0, r * 0.8), (0.07, r * 1.1), (0.9, r * 1.1), (1, r)], 10)
    cyl(q, "Accent", m - u * 0.5, m + u * 0.35, r * 1.4, 10)
    spun(q, "Detail", m, b, [(0, r * 0.7), (1, r * 0.7)], 8)
    for e in (a, b):
        cyl(q, "Detail", e - YY * r * 1.35, e + YY * r * 1.35, r * 0.95, 8)
    if sleeve:
        p = a + d * 0.28
        cyl(q, "Secondary", p - u * 1.0, p + u * 1.0, r * 1.42, 10)
        cyl(q, "Accent", p + u * 0.9, p + u * 1.3, r * 1.55, 8)
    cyl(q, "Detail", a + d * 0.84 - u * 0.35, a + d * 0.84 + u * 0.35, r * 1.05, 8)


def hose(q, pts, r=0.36, clamps=(0.5,)):
    P = pipe(q, "Hardware", [Vector(p) for p in pts], r, 6, 2)
    for e, n in ((P[0], P[1]), (P[-1], P[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.1, e + d * r * 2.4, r * 1.6, 8)
    for t in clamps:
        i = min(int(t * (len(P) - 1)), len(P) - 2)
        d = (P[i + 1] - P[i]).normalized()
        p = P[i].lerp(P[i + 1], 0.5)
        cyl(q, "Accent", p - d * 0.4, p + d * 0.4, r * 1.6, 8)


def rambar(q, pts, r=0.5, clamps=(), bands=()):
    """SIGNATURE. A tube ram bar with collars at its bends, split clamps and black and yellow sleeves."""
    P = [Vector(p) for p in pts]
    pipe(q, "Hardware", P, r, 6, 1)
    for p in P[1:-1]:
        cyl(q, "Detail", p - V(0, 0, 0.5), p + V(0, 0, 0.5), r * 1.45, 8)
    for i, t in clamps:
        a, b = P[i], P[i + 1]
        u = (b - a).normalized()
        p = a.lerp(b, t)
        cyl(q, "Detail", p - u * 0.45, p + u * 0.45, r * 1.5, 8)
    for i, t in bands:
        a, b = P[i], P[i + 1]
        u = (b - a).normalized()
        p = a.lerp(b, t)
        for j in range(3):
            cyl(q, "Accent" if j != 1 else "Primary", p + u * (j * 0.9 - 1.35), p + u * (j * 0.9 - 0.45), r * 1.4, 8, 0.05)


def bearing(q):
    """The round black bearing at the mech side, and the hip drum behind it."""
    x = -19.6
    spun(q, "Secondary", (x + 0.05, 0, 0), (x - 0.25, 0, 0), [(0, 2.65), (1, 2.5)], 14)
    spun(q, "Hardware", (x - 0.2, 0, 0), (x - 0.34, 0, 0), [(0, 1.5), (1, 1.5)], 14)
    spun(q, "Accent", (x - 0.3, 0, 0), (x - 0.4, 0, 0), [(0, 0.95), (1, 0.8)], 14)
    spun(q, "Hardware", (x, 0, 0), (x + 2.0, 0, 0), [(0, 3.0), (0.2, 3.5), (0.75, 3.5), (1, 3.0)], 16)
    face_ = lambda d, y, z: V(x - d, y, z)
    drum(q, HIP, 3.5, 2.75)
    for i in range(5):
        t = TAU * i / 5 + 0.2
        d = V(0, math.cos(t), math.sin(t))
        hexb(q, V(x + 1.0, 0, 0) + d * 3.45, d, 0.36)
        hexb(q, face_(0.25, 0, 0) + d * 2.0, (-1, 0, 0), 0.38)


def bone(q, w=1.3, d=1.2):
    """Hip bearing and the black core of the thigh, with collars."""
    bearing(q)
    A = THIGH
    beam(q, "Hardware", A(1.5), A(A.len - 1.5), w, d)
    for t in (4.6, 8.6, 12.6):
        beam(q, "Detail", A(t - 0.35), A(t + 0.35), w + 0.35, d + 0.3)


def under_rams(q, y=1.35, hoses=True):
    """Two rams under the thigh, from a bracket at the hip to the knee."""
    A = THIGH
    side(q, "Hardware", A, [(2.4, 0), (5.2, 0), (4.8, -3.4), (3.0, -3.4)], -2.1, 2.1, 0.3)
    for s in (-1, 1):
        ram(q, A(3.8, -2.9, s * y), A(15.6, -2.6, s * y), 0.62)
        if hoses:
            hose(q, [A(3.0, -0.6, s * 2.3), A(6.5, -3.8, s * 3.0), A(11.5, -3.4, s * 3.0), A(15.4, -1.2, s * 2.2)], 0.32)
    cyl(q, "Accent", A(3.8, -2.9, -2.4), A(3.8, -2.9, 2.4), 0.55, 8)
    side(q, "Hardware", A, [(14.2, 0), (16.6, 0), (16.2, -2.9), (14.9, -2.9)], -0.6, 0.6, 0.2)


def keel(q, A, t0, t1, h0, h1, w=1.9, fins=4):
    """The works on the inside of the bend: a gearbox with cooler fins and bolted covers."""
    side(q, "Hardware", A, [(t0, h1), (t0 + 1.4, h0), (t1 - 2.2, h0), (t1, h1)], -w, w, 0.35)
    for s in (-1, 1):
        for i in range(fins):
            t = t0 + 1.8 + i * 1.3
            side(q, "Detail", A, [(t, h0 + 0.4), (t + 0.55, h0 + 0.4), (t + 1.05, h1 - 0.3), (t + 0.5, h1 - 0.3)], s * (w - 0.1), s * (w + 0.55), 0.12)
        t = t0 + 1.8 + fins * 1.3 + 0.8
        side(q, "Secondary", A, [(t, h0 + 0.3), (t + 4.4, h0 + 0.3), (t + 5.2, h1 - 0.3), (t + 0.8, h1 - 0.3)], s * (w - 0.1), s * (w + 0.5), 0.22)
        side(q, "Primary", A, [(t + 1.3, h0 + 0.9), (t + 3.6, h0 + 0.9), (t + 3.9, h1 - 0.9), (t + 1.6, h1 - 0.9)], s * (w + 0.45), s * (w + 0.75), 0.1)
        for tt, hh in ((t + 0.8, h0 + 0.9), (t + 4.3, h1 - 0.9)):
            hexb(q, A(tt, hh, s * (w + 0.5)), (0, s, 0), 0.32)
        if t1 - t > 10:
            stripe_flank(q, A, t + 8.2, (h0 + h1) / 2, s * (w + 0.02), 3.6, 1.1, 3)


def collar(q, at=None, r=3.0):
    """The octagon cuff over the ankle with a black and yellow ring."""
    at = V(11.6, 0, -8.8) if at is None else Vector(at)
    u = (ANKLE - at).normalized()
    spun(q, "Primary", at, at + u * 2.4, [(0, r * 0.88), (0.15, r), (0.85, r), (1, r * 0.88)], 8)
    spun(q, "Accent", at + u * 0.75, at + u * 1.65, [(0, r * 1.02), (0.2, r * 1.1), (0.8, r * 1.1), (1, r * 1.02)], 8)
    f = V(1, 0, 0).cross(u).cross(u).normalized()
    g = u.cross(f).normalized()
    beam(q, "Hardware", at + u * 2.0, at.lerp(ANKLE, 0.92), r * 0.55, r * 0.5)
    for i in range(6):
        t = TAU * (i + 0.5) / 6
        d = f * math.cos(t) + g * math.sin(t)
        hexb(q, at + u * 0.45 + d * r * 0.92, d, 0.3)


def ankle(q, half=2.4, r=1.75):
    drum(q, ANKLE, half, r, 4)


def spear(q):
    """The foot: a broad leaf blade with a ridge, down to one point."""
    A = Axis(ANKLE, TIP)
    n = A.len
    ankle(q)
    # the dark blade, broad in the side view too
    q.loft("Hardware", I4, [[A(t, h, y) for h, y in ((lo, -w * 0.75), (lo, w * 0.75), (lo + 0.1, w), (hi - 0.1, w), (hi, w * 0.75), (hi, -w * 0.75), (hi - 0.1, -w), (lo + 0.1, -w))]
                             for t, lo, hi, w in ((0.0, -2.0, 1.2, 1.1), (2.6, -2.1, 1.2, 1.1), (4.6, -1.45, 1.2, 1.05), (n, -0.22, 0.0, 0.1))])
    plate = Axis(A(2.6, -2.1), A(4.6, -1.45))  # the plate behind, lying on the underside of the blade
    if plate.n.dot(A.n) > 0:
        plate.n = -plate.n
    flat(q, "Secondary", plate, oct_(0.05, 2.5, 0.9, 0.65, 0.25), -0.05, 0.4, 0.12)
    for t in (0.7, 1.8):
        hexb(q, plate(t, 0.4), plate.n, 0.34)
    # the white leaf on the outer face, its black rim under it, and a raised ridge: it lies on the blade and ends well
    # above the point, so that only the spike reaches the ground
    flat(q, "Primary", A, [(-0.6, -2.4), (2.4, -4.1), (4.4, -2.6), (5.9, -0.3), (5.9, 0.3), (4.4, 2.6), (2.4, 4.1), (-0.6, 2.4)], 0.85, 1.9, 0.3)
    flat(q, "Secondary", A, [(0.0, -1.9), (2.4, -3.3), (4.0, -2.1), (5.2, -0.35), (5.2, 0.35), (4.0, 2.1), (2.4, 3.3), (0.0, 1.9)], 1.75, 2.35, 0.22)
    flat(q, "Primary", A, [(3.0, -0.55), (4.2, -0.3), (4.8, 0), (4.2, 0.3), (3.0, 0.55)], 2.25, 2.7, 0.14)
    for s in (-1, 1):  # behind the leaf, on both wings: a rib with two bolts
        flat(q, "Detail", A, [(0.4, s * 2.1), (3.4, s * 2.1), (3.4, s * 2.6), (2.4, s * 3.4), (0.4, s * 2.6)], 0.95, 0.45, 0.12)
        for t in (1.0, 2.4):
            hexb(q, A(t, 0.45, s * 2.4), -A.n, 0.34)
    stripe_out(q, A, 2.0, 2.37, 4.4, 0.9, 4)
    for s in (-1, 1):
        for t, y in ((0.8, 1.5), (3.6, 2.0)):
            hexb(q, A(t, 2.35, s * y), A.n, 0.32)
        # a cheek on each flank of the blade
        side(q, "Primary", A, [(1.2, -1.5), (2.8, -1.7), (5.8, -0.3), (4.4, 0.8), (1.2, 0.8)], s * 1.0, s * 1.6, 0.18)
        side(q, "Secondary", A, [(2.0, -1.0), (3.0, -1.0), (4.6, -0.2), (3.6, 0.4), (2.0, 0.4)], s * 1.55, s * 1.95, 0.12)
        hexb(q, A(2.8, -0.3, s * 1.95), (0, s, 0), 0.34, "Accent")


# ---------------------------------------------------------------- Roadblock


def thigh(q):
    A = THIGH
    bone(q)
    under_rams(q)
    # the flat wide roof: two hinged shields over posts, the machinery shows in the gap
    for t in (4.0, 8.2, 12.8):
        for s in (-1, 1):
            beam(q, "Hardware", A(t, 0.6, s * 0.9), A(t, 2.2, s * 2.8), 0.45, 0.45)
    for t0, t1, w0, w1 in ((2.6, 8.4, 3.9, 4.7), (9.3, 15.0, 4.8, 4.3)):
        flat(q, "Primary", A, oct_(t0, t1, w0, w1, 0.9), 1.8, 2.75)
        flat(q, "Secondary", A, oct_(t0 + 0.55, t1 - 0.55, w0 - 0.65, w1 - 0.65, 0.6), 2.6, 3.3)
        for s in (-1, 1):
            for t in (t0 + 0.9, t1 - 0.9):
                hexb(q, A(t, 3.3, s * (min(w0, w1) - 1.2)), A.n, 0.32)
    # upper shield: a vision slot; lower: a warning edge
    flat(q, "Primary", A, oct_(4.0, 6.6, 2.2, 2.2, 0.4), 3.2, 3.75)
    for t in (4.75, 5.85):
        flat(q, "Detail", A, oct_(t - 0.22, t + 0.22, 1.8, 1.8, 0.1), 3.65, 4.0, 0.08)
    stripe_out(q, A, 13.3, 3.32, 6.6, 1.1, 5)
    guard(q, A, 10.0, 12.2, 2.6, 3.3, 0.5, 2, 4)
    for s in (-1, 1):
        hinge(q, A(8.85, 2.9, s * 2.6), 1.8, 0.5)
        # skirts on the flanks
        side(q, "Primary", A, [(3.6, 2.0), (13.6, 2.0), (12.4, -0.8), (5.2, -0.8)], s * 3.4, s * 4.2, 0.25)
        side(q, "Secondary", A, [(5.0, 1.3), (8.2, 1.3), (8.2, -0.3), (5.9, -0.3)], s * 4.1, s * 4.55, 0.14)
        side(q, "Secondary", A, [(9.0, 1.3), (12.4, 1.3), (11.7, -0.3), (9.0, -0.3)], s * 4.1, s * 4.55, 0.14)
        for t in (4.8, 8.6, 12.4):
            hexb(q, A(t, 1.65, s * 4.2), (0, s, 0), 0.3)
        for t in (5.6, 11.6):
            cyl(q, "Detail", A(t, 0.5, s * 1.2), A(t, 0.5, s * 3.6), 0.45, 8)


# The blade: from over the knee down to the cuff.
B = Axis((-2.86, 0, 17.6), (13.2, 0, -10.5))


def shin(q):
    drum(q, KNEE, 3.6, 2.9)
    # black frame behind the wall: two rails, cross bars, struts to the knee
    for s in (-1, 1):
        beam(q, "Hardware", B(1.0, -1.0, s * 2.9), B(31.0, -1.0, s * 2.3), 0.7, 0.8)
        side(q, "Hardware", B, [(6.0, -0.8), (12.6, -0.8), (10.3, -4.6), (8.0, -4.6)], s * 1.6, s * 2.4, 0.25)
    for t in (2.6, 8.8, 23.0, 29.0):
        cyl(q, "Detail", B(t, -1.1, -5.0), B(t, -1.1, 5.0), 0.5, 8)
        for s in (-1, 1) if t in (2.6, 29.0) else ():
            cyl(q, "Accent", B(t, -1.1, s * 3.7), B(t, -1.1, s * 4.5), 0.75, 8)
    # the shield wall: three hinged plates
    segs = ((0.0, 9.6, 6.1, 7.8), (10.6, 21.2, 8.2, 8.3), (22.2, 31.6, 7.9, 5.6))
    for t0, t1, w0, w1 in segs:
        flat(q, "Primary", B, oct_(t0, t1, w0, w1, 1.5), -0.6, 0.55, 0.3)
        flat(q, "Secondary", B, oct_(t0 + 0.7, t1 - 0.7, w0 - 1.0, w1 - 1.0, 1.0), 0.4, 1.15, 0.25)
        for s in (-1, 1):
            for i in range(3):
                k = i / 2
                t = t0 + 1.5 + (t1 - t0 - 3.0) * k
                hexb(q, B(t, 0.55, s * (w0 + (w1 - w0) * k - 0.48)), B.n, 0.34)
                if i == 2:
                    hexb(q, B(t, -0.6, s * (w0 + (w1 - w0) * k - 1.0)), -B.n, 0.34)
    for t in (10.1, 21.7):
        for s in (-1, 1):
            hinge(q, B(t, 0.2, s * 4.6), 2.4, 0.65)
    # top plate: a vision slot and a warning edge
    flat(q, "Primary", B, oct_(3.0, 6.8, 3.4, 3.8, 0.7), 1.05, 1.7)
    for t in (4.1, 5.6):
        flat(q, "Detail", B, oct_(t - 0.3, t + 0.3, 2.8, 2.8, 0.15), 1.6, 2.0, 0.1)
    for s in (-1, 1):
        for t in (3.5, 6.3):
            hexb(q, B(t, 1.7, s * 3.15), B.n, 0.3)
    stripe_out(q, B, 8.0, 1.18, 9.6, 1.15, 7)
    # middle plate: the mesh over a hatch
    flat(q, "Hardware", B, oct_(12.6, 19.2, 4.2, 4.2, 0.8), 1.05, 1.4)
    for t in (14.0, 15.9, 17.8):
        flat(q, "Detail", B, oct_(t - 0.35, t + 0.35, 3.2, 3.2, 0.2), 1.3, 1.65, 0.1)
    guard(q, B, 12.2, 19.6, 4.8, 1.15, 0.95, 3, 4)
    stripe_out(q, B, 11.9, 1.18, 8.0, 0.9, 7)
    # bottom plate: a second bolted layer and a wide warning edge
    flat(q, "Primary", B, oct_(23.6, 27.4, 4.6, 4.0, 0.8), 1.05, 1.75)
    flat(q, "Secondary", B, oct_(24.3, 26.7, 3.4, 3.0, 0.5), 1.65, 2.15)
    for s in (-1, 1):
        hexb(q, B(25.5, 2.15, s * 2.2), B.n, 0.4, "Accent")
        for t in (24.2, 26.8):
            hexb(q, B(t, 1.75, s * 3.8), B.n, 0.3)
    stripe_out(q, B, 29.3, 1.18, 8.2, 1.3, 6)
    # ram bars down both edges, on stand-offs
    for s in (-1, 1):
        rambar(q, [B(1.6, 0.2, s * 5.8), B(3.6, 1.9, s * 7.0), B(11.0, 2.0, s * 8.3), B(21.0, 2.0, s * 8.3), B(27.4, 1.9, s * 7.2), B(29.6, 0.2, s * 5.0)], 0.48,
               clamps=((2, 0.08), (2, 0.92)), bands=((1, 0.5), (3, 0.45)))
        for t, w in ((6.0, 6.4), (13.5, 7.0), (18.5, 7.0), (25.0, 6.4)):
            y = 8.3 if 10 < t < 22 else 7.55 if t < 10 else 7.6
            beam(q, "Hardware", B(t, 0.1, s * w), B(t, 1.95, s * y), 0.35, 0.35)
    # behind the wall: white back covers, a second mesh
    for t0, t1 in ((3.6, 7.8), (24.0, 28.0)):
        for s in (-1, 1):
            flat(q, "Secondary", B, [(t0, s * 3.8), (t1, s * 3.8), (t1, s * 5.6), (t0 + 0.8, s * 5.6), (t0, s * 4.8)], -0.5, -1.15)
            hexb(q, B((t0 + t1) / 2, -1.15, s * 4.7), -B.n, 0.36)
    for s in (-1, 1):
        flat(q, "Secondary", B, [(10.8, s * 3.6), (21.0, s * 3.6), (21.0, s * 6.0), (19.8, s * 6.8), (11.8, s * 6.8), (10.8, s * 6.0)], -0.5, -1.15)
        for t in (13.0, 14.6, 16.2, 17.8, 19.4):
            flat(q, "Primary", B, [(t - 0.35, s * 4.1), (t + 0.35, s * 4.1), (t + 0.35, s * 6.2), (t - 0.35, s * 6.2)], -1.05, -1.5, 0.1)
    # a bolted cover between the rails behind the top plate
    flat(q, "Secondary", B, oct_(3.4, 7.6, 2.0, 2.0, 0.6), -0.5, -1.2)
    for t in (4.6, 6.2):
        flat(q, "Primary", B, oct_(t - 0.3, t + 0.3, 1.4, 1.4, 0.15), -1.1, -1.55, 0.1)
    # keel, rams and hoses on the inside of the bend
    keel(q, B, 11.0, 29.6, -4.4, -1.0, 1.5, 3)
    for s in (-1, 1):
        ram(q, B(10.0, -4.4, s * 2.6), B(27.6, -3.4, s * 2.6), 0.66)
        cyl(q, "Hardware", B(27.6, -3.4, s * 1.4), B(27.6, -3.4, s * 3.2), 0.75, 8)
        hose(q, [B(8.6, -3.0, s * 3.4), B(14.0, -3.0, s * 4.4), B(20.0, -2.4, s * 4.0), B(24.5, -1.2, s * 3.4)], 0.38, (0.3, 0.7))
    cyl(q, "Accent", B(10.0, -4.4, -3.3), B(10.0, -4.4, 3.3), 0.6, 8)
    collar(q)


def foot(q):
    spear(q)


def make(name, thigh, shin, foot):
    b = Remake(name, (40, 18, 43), COL, MESHES)
    look(b, **LOOK)
    for piece, build_ in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        build_(b.node("keep" + piece, soft=0))
    return b


def build():
    return make("RiotQuadLeg", thigh, shin, foot)
