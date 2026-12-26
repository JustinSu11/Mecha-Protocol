"""Nightstalker: a four-legged mech's leg of midnight knives: six blades sweep back past a hunter's eye on the knee, over one
keel blade with indigo light inside.

The blades, their fullers and their pivots follow folding knives and the sting and pincers of the scorpion of the reference sheet
(photo by Paisley Scotland, CC BY). The leg follows the walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.WarlordQuadLeg import MESHES, bar, bolts, grille, hose, joint, line, ram, rect, rivet_, sized, taper

GRADE = "Warlord"
GLOW = "#6a5cff"
PAINTS = dict(
    Primary="#1f274f",  # midnight blue
    Secondary="#5650c4",  # indigo
    Red="#5650c4",
    Accent="#d8a840",
    Gold="#d8a840",  # the one bright metal
    Ivory="#d8d4ea",
    Hardware="#121318",  # black metal
    Detail="#646b80",
    Glow="#6a5cff",
)
PLAIN = 8800

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE, TIP = V((-20, 0, 0)), V((-2.1, 0, 7.9)), V((13.1, 0, -13.2)), V((14.9, 0, -21.5))
WAY = (KNEE - HIP).normalized()
RISE = V((-WAY.z, 0, WAY.x))
SHIN = (ANKLE - KNEE).normalized()
FRONT = V((-SHIN.z, 0, SHIN.x))  # out of the bend
FRONT = FRONT if FRONT.x > 0 else -FRONT


def night(point):
    q = V(point)
    return [(0.2, 0.12, 0.8), (0.4, 0.28, 1.0), (0.55, 0.45, 1.0), (0.92, 0.88, 1.0)], 0.5 + 0.5 * noise.noise(q * 0.6)


SHADES = {f"Glow.{cap}": lit(PAINTS["Glow"], night) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- shared by the two legs


def pt(x, z, y=0.0):
    return V((x, y, z))


def way_of(at, t, out):
    c, d = at(t)
    n = d.cross(Yv).normalized()
    return c, d, n if n.dot(out) > 0 else -n


KEELCUT = [(-1, -0.45), (-1, 0.25), (-0.5, 0.68), (0, 1.0), (0.5, 0.68), (1, 0.25), (1, -0.45), (0.55, -0.75), (-0.55, -0.75)]


def keel(k, ch, at, sizes, out, t0, t1, grow=1.0, n=3, cut=KEELCUT, flare=1.1):
    """A plate along a path, cut to a sharp ridge, flaring at its lower end."""
    rings = []
    ts = [(t0, 0.82), *((t0 + (t1 - t0) * (0.08 + 0.84 * i / n), 1.0 + (flare - 1) * (i / n) ** 2) for i in range(n + 1)), (t1, flare * 0.9)]
    for t, q in ts:
        c, d, m = way_of(at, t, out)
        a, b = sized(sizes, t)
        rings.append([tuple(c + Yv * u * a * grow * q + m * v_ * b * grow * q) for u, v_ in cut])
    k.loft(ch, FLAT, rings)


def prism(k, ch, f, outline, depth):
    """A plate without chamfers: what the far model can afford for small pieces."""
    k.loft(ch, f, [[(x, y, 0) for x, y in outline], [(x, y, depth) for x, y in outline]])


def block(k, ch, c, d, n, long, wide, high, cut=0.3):
    """A chamfered block: long along d, high along n, wide along y."""
    c, d, n = V(c), V(d).normalized(), V(n).normalized()
    ring_ = [(-1, -1), (-1, 1 - cut), (-1 + cut, 1), (1 - cut, 1), (1, 1 - cut), (1, -1)]
    k.loft(ch, FLAT, [[tuple(c + d * t + Yv * u * wide * q + n * v_ * high * q) for u, v_ in ring_] for t, q in ((-long, 0.9), (long, 0.9))])


def hip_bearing(p, rim="Gold", teeth=10):
    """The black round bearing on the mech."""
    prof = [(0.13, 1.0), (0.13, 3.0), (0, 3.2), (0, 4.2), (0.25, 4.5), (0.4, 4.5), (0.5, 3.4), (1, 3.1)]
    spun(p.trim, "Hardware", HIP, HIP + Xv * 3.4, prof, 32)
    spun(p.far, "Hardware", HIP, HIP + Xv * 3.4, [(t, r - 0.03) for t, r in prof], 12)
    bolts(p, HIP + Xv * 0.45, Yv, -Zv, 2.25, 8, 0.32)
    spun(p.far, "Detail", HIP + Xv * 0.05, HIP + Xv * 0.55, [(0, 1.15), (0.5, 1.35), (1, 1.35)], 8)
    spun(p.far, rim, HIP + Xv * 1.5, HIP + Xv * 2.2, [(0, 3.8), (0.5, 4.1), (1, 3.6)], 12)
    bolts(p, HIP + Xv * 2.15, Yv, Zv, 3.65, teeth, 0.28)


def barrel(p, at, r, half, rim):
    """A joint along y: a black barrel with two raised bands, a flange of bright metal on each end with bolts."""
    at = V(at)
    low = [(0, r * 0.74), (0.05, r), (0.22, r), (0.25, r * 0.82), (0.75, r * 0.82), (0.78, r), (0.95, r), (1, r * 0.74)]
    spun(p.far, "Hardware", at - Yv * half, at + Yv * half, low, 12)
    for t in (0.34, 0.5, 0.66):
        spun(p.trim, "Detail", at + Yv * half * (2 * t - 1.1), at + Yv * half * (2 * t - 0.9), [(0, r * 0.82), (0.2, r * 0.93), (0.8, r * 0.93), (1, r * 0.82)], 28)
    for s in (-1, 1):
        e = at + Yv * s * half
        spun(p.trim, rim, e - Yv * s * 0.2, e + Yv * s * 0.3, [(0, r * 0.86), (0.6, r * 0.86), (1, r * 0.76)], 32)
        spun(p.far, rim, e - Yv * s * 0.2, e + Yv * s * 0.29, [(0, r * 0.85), (1, r * 0.78)], 10)
        boltring(p.trim, e + Yv * s * 0.28, Xv, Zv * -s, r * 0.68, 8, r * 0.09, 0.2, "Detail")


def cable(p, pts, r, spine, every=3.0):
    """A braided hose with clamps, each on a short strut back to the frame, and a socket on a strut at each end."""
    hose(p, pts, r, every, spine, 3)
    for end, near in ((V(pts[0]), V(pts[1])), (V(pts[-1]), V(pts[-2]))):
        d = (end - near).normalized()
        spun(p.far, "Detail", end - d * 0.35, end + d * 0.55, [(0, r * 2.2), (1, r * 2.0)], 6)
        spun(p.far, "Hardware", end, spine(end), [(0, 0.4), (1, 0.4)], 4)


def stud(p, at, way, r=0.36, ch="Gold"):
    """A six-sided bolt head that the far model carries too."""
    at, way = V(at), V(way).normalized()
    spun(p.far, ch, at - way * 0.3, at + way * r * 0.9, [(0, r), (1, r * 0.66)], 6)


def overlay(p, at, sizes, out, t0, t1, studs=True):
    """A raised plate over the ridge and both slopes of a keel's plate: an indigo seam, a midnight plate on it, and on the thigh a
    gold line along the ridge and two gold bolts."""
    long = t1 - t0

    def spot(t, u, lift):
        x = (t - t0) / long
        q = 1.0 + 0.1 * min(max((x - 0.08) / 0.84, 0), 1)  # the flare of the plate under it
        c, d, m = way_of(at, t, out)
        a, b = sized(sizes, t)
        v_ = 1 - 0.64 * abs(u) if abs(u) <= 0.5 else 0.68 - 0.86 * (abs(u) - 0.5)
        return c + Yv * u * a * q + m * (v_ * b * q + lift), m

    for ch, wide, lift, x0, x1 in (("Secondary", 0.86, 0.22, 0.12, 0.92), ("Primary", 0.66, 0.46, 0.18, 0.86)):
        rings = []
        for x, k in ((x0, 0.62), (x0 + (x1 - x0) * 0.4, 1.0), (x1, 0.78)):
            t, w = t0 + long * x, wide * k
            us = (-w, -min(0.5, w * 0.7), 0, min(0.5, w * 0.7), w)
            rings.append([tuple(spot(t, u, lift)[0]) for u in us] + [tuple(spot(t, u, -0.3)[0]) for u in (w, 0, -w)])
        p.far.loft(ch, FLAT, rings)
    if not studs:
        return
    pipe(p.far, "Gold", [spot(t0 + long * x, 0, 0.5)[0] for x in (0.28, 0.52, 0.76)], 0.24, 3, 1)
    for s in (-1, 1):
        at_, m = spot(t0 + long * 0.55, s * 0.38, 0.46)
        stud(p, at_, m + Yv * s * 0.45)


# ---------------------------------------------------------------- small knives


def knife(p, at, out, wide, thick, inlay="Secondary", edge="Gold", n=6):
    """A flat blade along a path: a sharp edge of bright metal on the side of `out`, an indigo panel on each face with a slit of
    light in it, and a thick dark back with rivets."""
    def spot(t):
        c, d, m = way_of(at, t, out)
        w = max(sized(wide, t)[0], 0.08)
        h = thick * (1 - 0.75 * t**2)
        return c, d, m, w, h

    rings, rim, spine = [], [], []
    for i in range(n + 1):
        c, d, m, w, h = spot(i / n)
        rings.append([tuple(c + m * u * w + Yv * v_ * h) for u, v_ in ((1, 0), (0.45, 1), (-0.72, 1), (-1, 0.5), (-1, -0.5), (-0.72, -1), (0.45, -1))])
        rim.append(c + m * w * 0.97)
        spine.append(c - m * w * 0.95)
    p.far.loft("Primary", FLAT, rings)
    pipe(p.far, edge, rim, lambda t: 0.3 * (1 - t) + 0.1, 3, 1)
    pipe(p.trim, "Detail", spine[:-1], lambda t: 0.28 * (1 - t) + 0.12, 6, 1)
    for s in (-1, 1):
        for ch, t0, t1, u0, u1, lift, far in ((inlay, 0.1, 0.8, -0.6, 0.3, 0.17, p.far), ("Glow", 0.2, 0.66, -0.3, -0.02, 0.34, p.far)):
            strip = []
            for i in range(3):
                t = t0 + (t1 - t0) * i / 2
                c, d, m, w, h = spot(t)
                q = 0.25 if i in (0, 2) else 1.0
                mid = (u0 + u1) / 2
                a, b = c + m * w * (mid + (u0 - mid) * q), c + m * w * (mid + (u1 - mid) * q)
                y0, y1 = Yv * s * (h - 0.1), Yv * s * (h + lift)
                strip.append([tuple(a + y0), tuple(a + y1), tuple(b + y1), tuple(b + y0)])
            far.loft(ch, FLAT, strip)
        for t in (0.1, 0.34, 0.58):
            c, d, m, w, h = spot(t)
            rivet_(p, c - m * w * 0.75 + Yv * s * h, Yv * s, 0.3)


def pivot(p, at, y0, y1, r):
    """The pin that a blade folds on: a black axle across the leg with a bright cap at each end."""
    at = V(at)
    for s in (-1, 1):
        a, b = at + Yv * s * y0, at + Yv * s * y1
        spun(p.far, "Hardware", a, b, [(0, r), (1, r)], 8)
        spun(p.far, "Gold", b - Yv * s * 0.15, b + Yv * s * 0.45, [(0, r * 0.75), (0.6, r * 0.75), (1, r * 0.45)], 8)
        boltring(p.trim, b + Yv * s * 0.02, Xv, Zv * -s, r * 0.86, 6, r * 0.11, 0.3, "Detail")
        spun(p.trim, "Detail", b + Yv * s * 0.4, b + Yv * s * 0.62, [(0, r * 0.3), (1, r * 0.22)], 6)


# ---------------------------------------------------------------- thigh


def thigh(p):
    hip_bearing(p)
    barrel(p, HIP + Xv * 3.3, 2.55, 3.3, "Gold")
    for s in (-1, 1):  # a star of light on each end of the hip
        e = HIP + Xv * 3.3 + Yv * s * 3.5
        spun(p.far, "Hardware", e - Yv * s * 0.2, e + Yv * s * 0.4, [(0, 1.5), (1, 1.2)], 10)
        spun(p.far, "Glow", e + Yv * s * 0.2, e + Yv * s * 0.6, [(0, 0.8), (1, 0.4)], 8)
    a, b = HIP + WAY * 2.0, KNEE - WAY * 1.6
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.0, -1.3, 1.0, 1.3, 0.35)] for z in (0, (b - a).length)])
    at = line([HIP + WAY * 4.6 + RISE * 1.3, HIP + WAY * 10.5 + RISE * 1.9, KNEE - WAY * 3.0 + RISE * 1.0])
    sizes = [(2.0, 1.6), (3.0, 2.9), (1.9, 1.8)]
    keel(p.far, "Glow", at, sizes, RISE, 0.06, 0.94, 0.76, 2)
    for i, (t0, t1) in enumerate(((0.0, 0.3), (0.35, 0.66), (0.71, 1.0))):
        keel(p.far, "Primary", at, sizes, RISE, t0, t1, 1.0, 1)
        # a small back blade on every plate, swept toward the hip
        c, d, m = way_of(at, t0 + 0.2, RISE)
        _, high = sized(sizes, t0 + 0.2)
        root = c + m * (high * 0.85)
        fin = line([root + WAY * 1.2 - m * 0.2, root - WAY * 0.4 + m * 1.3, root - WAY * 3.0 + m * 2.2])
        knife(p, fin, WAY * -0.2 + m, [(0.9,), (0.8,), (0.08,)], 0.45, edge="Gold", n=5)
        for s in (-1, 1):  # indigo cheek with a slit, and a gold lip on the lower edge
            c, d, m = way_of(at, (t0 + t1) / 2, RISE)
            wide, high = sized(sizes, (t0 + t1) / 2)
            f = face(c + Yv * s * (wide - 0.05) - m * 0.1, d, m, Yv * s)
            long = (t1 - t0) * 6.6
            out = [(-long, -0.9), (long * 0.6, -0.9), (long, 0.0), (long * 0.6, 0.55), (-long * 0.7, 0.55)]
            prism(p.far, "Secondary", f, out, 0.4)
            prism(p.far, "Glow", f @ Matrix.Translation((-long * 0.1, -0.2, 0.34)), rect(long * 0.9, 0.34), 0.2)
            for x in (-long * 0.72, long * 0.55):
                p.trim.bolt(f, x, -0.3, 0.4, 0.3, "Gold")
        overlay(p, at, sizes, RISE, t0, t1)
    # Under the thigh: two rams on their brackets, two feed cables and two coolers.
    a, b = HIP + V((3.4, 0, -3.2)), KNEE + V((-2.0, 0, -3.3))
    for s in (-1, 1):
        ram(p, a + Yv * s * 1.3, b + Yv * s * 1.3, 0.8)
        c = a.lerp(b, 0.3) + Yv * s * 1.3
        spun(p.far, "Gold", c - (b - a).normalized() * 0.3, c + (b - a).normalized() * 0.3, [(0, 1.0), (1, 1.0)], 8)
        cable(p, [HIP + V((3.0, s * 2.6, -1.4)), HIP + V((7.0, s * 3.1, -0.8)), HIP + V((11.5, s * 2.9, 1.6)), KNEE + V((-2.6, s * 2.4, -1.2))], 0.34,
              lambda q: HIP + WAY * (q - HIP).dot(WAY) + Yv * q.y * 0.3)
        f = face(HIP + WAY * 8.6 - RISE * 0.6 + Yv * s * 1.5, WAY, RISE, Yv * s)
        prism(p.far, "Detail", f, rect(4.2, 2.0), 0.4)
        for x in (-1.3, -0.4, 0.5, 1.4):
            prism(p.far, "Hardware", f @ Matrix.Translation((x, 0, 0.32)), rect(0.4, 1.7), 0.25)
    joint(p, a - Yv * 2.2, a + Yv * 2.2, 0.9)
    joint(p, b - Yv * 2.2, b + Yv * 2.2, 0.9)
    bar(p, HIP + V((3.4, 0, -1.2)), a, 0.75, "Hardware")
    bar(p, b, KNEE - WAY * 1.6, 0.75, "Hardware")
    for t in (0.34, 0.68):
        c = a.lerp(b, t)
        bar(p, c - Yv * 1.6, c + Yv * 1.6, 0.35, "Detail")
        bar(p, c, c + RISE * 2.4, 0.45, "Hardware")


# ---------------------------------------------------------------- shin

SPINE = [pt(-0.9, 12.4), pt(2.9, 8.0), pt(6.9, 1.4), pt(10.2, -5.4), pt(12.2, -10.0)]
SIZES = [(1.4, 1.3), (2.7, 2.9), (2.7, 2.9), (2.3, 2.5), (1.9, 2.0)]
# Each pair of knives: (x, z, y) of the pivot, the bend and the point, and the half width.
KNIVES = (
    ((8.8, -4.8, 2.5), (6.0, 4.4, 4.0), (-3.6, 13.0, 5.7), 2.0),
    ((6.0, 0.2, 2.6), (3.0, 9.6, 4.3), (-6.4, 17.8, 6.3), 1.95),
    ((3.6, 4.4, 2.7), (1.6, 13.0, 4.0), (-7.0, 20.5, 6.0), 1.65),
)


def eye(p):
    """The hunter's eye on the knee: an indigo iris with a slit, between two black lids with gold lashes."""
    barrel(p, KNEE, 3.0, 3.5, "Gold")
    for s in (-1, 1):
        f = face(KNEE + Yv * s * 3.55, X, Z, Yv * s)
        x = f.to_3x3().col[0].x  # +1 or -1: the lids mirror with it
        turn = f @ Matrix.Rotation(0.5 * x, 4, "Z") @ Matrix.Diagonal((1.1, 1.1, 1, 1))
        prism(p.far, "Hardware", turn, poly(12, 2.45), 0.5)
        prism(p.far, "Secondary", turn @ Matrix.Translation((0, 0, 0.4)), poly(10, 1.75), 0.35)
        prism(p.far, "Glow", turn @ Matrix.Translation((0, 0, 0.6)), poly(10, 1.3), 0.4)
        prism(p.far, "Hardware", turn @ Matrix.Translation((0, 0, 0.95)), [(0, -1.3), (0.32, 0), (0, 1.3), (-0.32, 0)], 0.3)
        prism(p.far, "Ivory", turn @ Matrix.Translation((0.5, 0.5, 0.95)), poly(5, 0.24), 0.3)
        upper = [(-3.4, 0.0), (-1.7, 0.85), (0, 1.15), (1.8, 0.9), (3.5, 0.3), (3.0, 2.1), (1.0, 3.0), (-1.4, 2.8), (-2.9, 1.7)]
        lower = [(-3.4, 0.0), (-2.6, -1.7), (-0.8, -2.6), (1.4, -2.4), (2.9, -1.2), (3.5, 0.3), (1.6, -0.9), (0, -1.15), (-1.8, -0.8)]
        for lid, ch in ((upper, "Primary"), (lower, "Primary")):
            prism(p.far, ch, turn @ Matrix.Translation((0, 0, 0.55)), lid, 0.75)
        for pts in (upper[:5], lower[5:] + lower[:1]):
            pipe(p.far, "Gold", [turn @ V((a, b, 1.34)) for a, b in pts], 0.2, 4, 1)
        for a, b in ((-1.7, 1.9), (2.0, 1.6), (0.0, -1.8)):
            stud(p, turn @ V((a, b, 1.3)), turn.to_3x3().col[2], 0.32)
        for a, b in ((-2.3, 2.2), (-0.4, 2.85)):  # lashes: two short blades off the brow
            prism(p.far, "Gold", turn @ Matrix.Translation((0, 0, 0.7)), [(a - 0.3, b - 0.4), (a + 0.6, b - 0.2), (a - 1.1, b + 0.9)], 0.35)


def shin(p):
    at = line(SPINE, 10)
    eye(p)
    # The keel blade: a core of light under five dark plates, each with an indigo flank and a gold ridge.
    keel(p.far, "Glow", at, SIZES, FRONT, 0.05, 0.96, 0.8, 5)
    cuts = ((0.0, 0.16), (0.2, 0.37), (0.41, 0.59), (0.63, 0.79), (0.83, 1.0))
    for i, (t0, t1) in enumerate(cuts):
        keel(p.far, "Primary", at, SIZES, FRONT, t0, t1, 1.0, 1)
        pipe(p.far, "Gold", [way_of(at, t, FRONT)[0] + way_of(at, t, FRONT)[2] * (sized(SIZES, t)[1] * q + lift) for t, q, lift in ((t0 + 0.015, 0.98, 0.1), ((t0 + t1) / 2, 1.04, 0.52), (t1, 1.08, 0.1))], 0.27, 4, 1)
        tm = (t0 + t1) / 2
        c, d, m = way_of(at, tm, FRONT)
        wide, high = sized(SIZES, tm)
        long = (t1 - t0) * 11.5
        for s in (-1, 1):
            f = face(c + Yv * s * (wide - 0.02) - m * high * 0.12, d, m, Yv * s)
            flip = 1 if f.to_3x3().col[1].dot(m) > 0 else -1
            shape = [(-long, -0.8 * flip), (long * 0.55, -0.8 * flip), (long, 0.15 * flip), (long * 0.35, 0.9 * flip), (-long * 0.75, 0.9 * flip)]
            shape = shape if flip > 0 else shape[::-1]
            prism(p.far, "Secondary", f, shape, 0.45)
            if i % 2:
                for x in (-0.6, 0.15, 0.9):
                    prism(p.far, "Hardware", f @ Matrix.Translation((x * long * 0.7, 0, 0.36)), [(-0.42, -0.6), (-0.02, -0.6), (0.42, 0.6), (0.02, 0.6)], 0.25)
            else:
                prism(p.far, "Glow", f @ Matrix.Translation((-long * 0.1, 0, 0.36)), [(-long * 0.55, -0.2), (long * 0.55, -0.2), (long * 0.7, 0.2), (-long * 0.45, 0.2)], 0.22)
            for x in (-long * 0.78, long * 0.62):
                p.trim.bolt(f, x, -0.3 * flip, 0.45, 0.3, "Gold")
        overlay(p, at, SIZES, FRONT, t0, t1, studs=False)
        # a clamp band of black metal in every gap
        if i < 4:
            c, d, m = way_of(at, t1 + 0.02, FRONT)
            wide, high = sized(SIZES, t1 + 0.02)
            block(p.far, "Detail", c + m * high * 0.72, d, m, 0.34, wide * 0.3, high * 0.2)
    # The six knives.
    out = (FRONT + V((0.1, 0, 0.3))).normalized()
    for i, (a, b, c, w) in enumerate(KNIVES):
        for s in (-1, 1):
            A, B, C = (pt(q[0], q[1], s * q[2]) for q in (a, b, c))
            path = line([A, B, C], 8)
            knife(p, path, out, [(w * 0.62,), (w,), (w * 0.9,), (w * 0.55,), (0.08,)], 0.6)
            # the guard of the blade and a small ram that holds it open
            q, d, m = way_of(path, 0.1, out)
            block(p.far, "Gold", q, d, m, 0.45, 1.05, w * 0.95)
            q, d, m = way_of(path, 0.36, out)
            foot_ = way_of(at, min(0.75 - 0.27 * i + 0.02, 0.9), FRONT)
            anchor = foot_[0] + Yv * s * 1.6
            end = q - Yv * s * 0.45
            spun(p.far, "Hardware", anchor, anchor.lerp(end, 0.6), [(0, 0.45), (1, 0.45)], 6)
            spun(p.far, "Detail", anchor.lerp(end, 0.55), end, [(0, 0.3), (1, 0.3)], 6)
            spun(p.far, "Gold", anchor.lerp(end, 0.52), anchor.lerp(end, 0.66), [(0, 0.6), (1, 0.6)], 6)
        pivot(p, (a[0], 0, a[1]), 1.6, a[2] + 0.75, 1.15)
    # The hook at the top of the keel, back over the eye.
    top = SPINE[0]
    hook = line([top + V((0.5, 0, -0.8)), top + V((-1.0, 0, 1.4)), top + V((-4.0, 0, 2.2))])
    knife(p, hook, V((0.3, 0, 1)), [(1.3,), (1.0,), (0.08,)], 0.7, n=6)
    # Inside the bend: the spar, ribs on it, two rams, two cables.
    a, b = KNEE + SHIN * 1.5, ANKLE - SHIN * 2.4
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.0, -1.2, 1.0, 1.2, 0.4)] for z in (0, (b - a).length)])
    back = -FRONT
    for i in range(6):
        c = a.lerp(b, (i + 0.5) / 6)
        block(p.far, "Primary", c, SHIN, back, 0.72, 1.65, 1.35)
        block(p.far, "Gold", c + back * 1.35, SHIN, back, 0.22, 0.75, 0.25)
        if i < 5:
            m = a.lerp(b, (i + 1) / 6)
            f = face(m + back * 0.95, SHIN, SHIN.cross(back), back)
            prism(p.far, "Glow" if i % 2 else "Detail", f, rect(1.3, 1.7), 0.3)
            for y in (-0.5, 0.5):
                p.trim.slab("Hardware", f @ Matrix.Translation((0, y, 0.25)), rect(1.5, 0.3), 0.3, 0.05)
    ram_a, ram_b = KNEE + V((-0.6, 0, -3.7)), KNEE.lerp(ANKLE, 0.66) + V((-2.7, 0, -1.6))
    for s in (-1, 1):
        ram(p, ram_a + Yv * s * 1.5, ram_b + Yv * s * 1.5, 0.75)
        c = ram_a.lerp(ram_b, 0.3) + Yv * s * 1.5
        d = (ram_b - ram_a).normalized()
        spun(p.far, "Gold", c - d * 0.3, c + d * 0.3, [(0, 0.95), (1, 0.95)], 8)
        cable(p, [KNEE + V((-2.2, s * 2.8, 1.2)), KNEE + V((-0.4, s * 3.4, -5.2)), KNEE.lerp(ANKLE, 0.45) + V((-2.6, s * 2.8, -1.6)), KNEE.lerp(ANKLE, 0.8) + V((-1.4, s * 1.5, -0.6))], 0.34,
              lambda q: KNEE + SHIN * (q - KNEE).dot(SHIN) + Yv * q.y * 0.3)
    joint(p, ram_a - Yv * 2.4, ram_a + Yv * 2.4, 0.9)
    joint(p, ram_b - Yv * 2.4, ram_b + Yv * 2.4, 0.9)
    bar(p, KNEE, ram_a, 0.8, "Hardware")
    bar(p, ram_b, KNEE.lerp(ANKLE, 0.7), 0.8, "Hardware")
    # The cuff over the ankle: indigo, gold rims and a ring of little knives.
    down = V((0.36, 0, -1)).normalized()
    c = V((11.4, 0, -8.6))
    spun(p.far, "Secondary", c, c + down * 2.4, [(0, 2.4), (0.14, 3.0), (0.86, 3.0), (1, 2.4)], 12)
    for t in (0.14, 0.86):
        spun(p.far, "Gold", c + down * (2.4 * t - 0.25), c + down * (2.4 * t + 0.25), [(0, 3.15), (1, 3.15)], 12)
    u = Yv
    w = down.cross(u).normalized()
    for i in range(8):
        a_ = TAU * (i + 0.5) / 8
        r = u * math.cos(a_) + w * math.sin(a_)
        root = c + down * 0.6 + r * 2.85
        side = down.cross(r).normalized()
        shape = [root + side * 0.62, root + r * 0.55 + down * 0.3, root - side * 0.62, root - r * 0.3]
        tipp = root + down * 2.6 + r * 0.55
        p.far.loft("Primary", FLAT, [[tuple(q) for q in shape], [tuple(tipp + (q - root) * 0.08) for q in shape]])


# ---------------------------------------------------------------- foot


def foot(p):
    barrel(p, ANKLE, 2.05, 2.7, "Gold")
    for s in (-1, 1):
        e = ANKLE + Yv * s * 2.85
        spun(p.far, "Secondary", e - Yv * s * 0.2, e + Yv * s * 0.45, [(0, 1.15), (1, 0.95)], 10)
        spun(p.far, "Glow", e + Yv * s * 0.3, e + Yv * s * 0.7, [(0, 0.6), (1, 0.3)], 8)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    out = out if out.x > 0 else -out

    def on(t):
        return ANKLE.lerp(TIP, t)

    taper(p.far, "Hardware", [ANKLE, on(0.4), on(0.68), on(0.98)], [1.75, 1.6, 1.0, 0.1], 8)
    spun(p.far, "Glow", on(0.22), on(0.32), [(0, 1.8), (1, 1.75)], 12)
    spun(p.far, "Gold", on(0.31), on(0.4), [(0, 1.95), (0.5, 2.15), (1, 1.75)], 12)
    # Three knives close round the point: the sting.
    for way, wide, off in ((out, 1.15, 1.75), (-out, 0.8, 1.45), (Yv, 1.1, 1.8), (-Yv, 1.1, 1.8)):
        side = d.cross(way).normalized()
        ch = "Primary" if way in (out, -out) else "Secondary"
        rings = []
        for t, o, w, th in ((0.1, off * 0.85, 0.7, 0.4), (0.36, off * 1.12, 1.0, 0.55), (0.66, off * 0.82, 0.7, 0.4), (1.0, 0.04, 0.05, 0.05)):
            c = on(t) + way * o
            rings.append([tuple(c + side * wide * w * u + way * th * v_) for u, v_ in ((-1, -0.2), (0, 1.0), (1, -0.2), (0, -0.8))])
        p.far.loft(ch, FLAT, rings)
        pipe(p.far, "Gold", [on(0.12) + way * (off * 0.85 + 0.42), on(0.36) + way * (off * 1.12 + 0.55), on(0.66) + way * (off * 0.82 + 0.4), on(0.93) + way * 0.45], 0.2, 4, 1)
        rivet_(p, on(0.26) + way * (off + 0.5), way, 0.3)


def build():
    return make("WarlordQuadLeg2", PAINTS, thigh, shin, foot)


def make(name, paints, thigh_, shin_, foot_):
    b = Remake(name, (40, 18, 43), paints, MESHES)
    b.shine = dict(Primary=(0.55, 0.38), Secondary=(0.5, 0.35), Red=(0.45, 0.35), Gold=(0.85, 0.28), Ivory=(0.0, 0.55), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, fn in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        p = b.node(node)
        p.far = b.node(f"keep{node}", soft=0)
        p.trim = b.node(f"trim{node}", ornament=True)
        fn(p)
    # One tiny chip of each color in every piece, tucked into its machinery. A mesh with nothing but kept and close-up faces
    # would keep the close-up ones, torn to shards, in the far model.
    spar = {"thigh": (HIP.lerp(KNEE, 0.5), 1.3), "shin": (KNEE.lerp(ANKLE, 0.5), 1.2)}
    for node in ("thigh", "shin", "foot"):
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Gold", "Detail", "Glow")):
            if node in spar:
                at, half = spar[node]
                f = face(at + Yv * (half - 0.06) + V((i * 0.2 - 0.4, 0, 0)), X, Z, Yv)
            else:  # the top of the ankle's barrel, under the cuff
                f = face(ANKLE + V((-0.34, 0, 0.94)) * 2.02 + Yv * (i * 0.3 - 0.6), Y, X, V((-0.34, 0, 0.94)))
            prism(q, ch, f, poly(3, 0.07), 0.07)
    return b
