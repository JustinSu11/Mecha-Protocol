"""Backdraft: a four-legged mech's leg wrapped in rings of wine red flame tongues that sweep up from brass burners, with hot
pink fire between them.

References from the sheet: the scorpion (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmQuadLeg import (
    ANKLE, BLADE, HIP, KNEE, MESHES, OUT, RISE, SHIN, TIP, WAY, Xv, Yv, V,
    build_leg, column, cuff, drumlet, line, mount, normal, point, rod, under_shin, under_thigh,
)

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#761332",  # wine
    Secondary="#c22b47",  # crimson
    Accent="#ff8a3c",
    Gold="#eab45a",  # brass
    Hardware="#151218",
    Detail="#938c98",
    Glow="#ff4796",
)
GLOW = "#ff4796"
PLAIN = 10500


def tongue(p, pts, width, thick, out, ch="Primary", inner="Secondary", spine=True, broad=False):
    """One flame: a flat blade with a ridge along a curve, widest near its root and drawn out to a point. A second, brighter
    tongue lies on it, with a brass spine."""
    path = curve([V(q) for q in pts], 8)
    out = V(out).normalized()

    def at(t):
        x = min(max(t, 0), 1) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        d = (path[i + 1] - path[i]).normalized()
        n = (out - d * out.dot(d)).normalized()
        return path[i].lerp(path[i + 1], x - i), d, n, d.cross(n)

    def blade(chan, w, th, lift, t0, t1, sizes):
        rings = []
        for t, k in sizes:
            c, d, n, s = at(t0 + (t1 - t0) * t)
            c = c + n * lift
            rings.append([tuple(c + s * u * width * w * k + n * v * th * max(k, 0.35)) for u, v in ((-1, 0), (-0.5, 0.78), (0.5, 0.78), (1, 0), (0, -0.55))])
        p.far.loft(chan, FLAT, rings)

    outer = ((0, 0.6), (0.2, 1.0), (0.5, 0.82), (0.76, 0.46), (1.0, 0.04))
    middle = ((0, 0.6), (0.25, 1.0), (0.65, 0.6), (1.0, 0.05))
    if broad:  # the two long flames stay wide nearly to their points
        outer = ((0, 0.6), (0.2, 1.0), (0.55, 0.95), (0.82, 0.62), (1.0, 0.04))
        middle = ((0, 0.6), (0.25, 1.0), (0.7, 0.72), (1.0, 0.05))
    blade(ch, 1.0, thick, 0.0, 0.0, 1.0, outer)
    if inner:
        blade(inner, 0.5, thick * 0.7, thick * 0.72, 0.06, 0.8, middle)

    def size(sizes, t):
        for (a, ka), (b, kb) in zip(sizes, sizes[1:]):
            if t <= b:
                return ka + (kb - ka) * (t - a) / (b - a)
        return sizes[-1][1]

    def top(t):  # the face the spine lies on
        if inner:
            return thick * 0.72 + 0.78 * thick * 0.7 * max(size(middle, (t - 0.06) / 0.74), 0.35)
        return 0.78 * thick * max(size(outer, t), 0.35)

    if spine:
        crest = []
        for t in (0.1, 0.2, 0.3, 0.42, 0.54, 0.66):
            c, d, n, s = at(t)
            crest.append(c + n * top(t))
        pipe(p.far, "Gold", crest, 0.24, 3, 1)
        c, d, n, s = at(0.14)
        for side in (-1, 1):
            p.trim.bolt(face(c + s * side * width * 0.66 + n * thick * 0.56, d, s, n), 0, 0, 0, 0.26, "Gold")


def ring_frame(at, t):
    c, d = at(t)
    n = normal(d)
    return c, d, n


def burner(p, at, t, r, out=OUT, nozzles=6, turn=0.0):
    """A brass burner ring around the core that the flames come out of, with a nozzle of pink fire between each two."""
    c, d = at(t)
    n = normal(d, out)
    spun(p.far, "Hardware", c - d * 0.85, c + d * 0.85, [(0, r * 0.86), (0.2, r), (0.8, r), (1, r * 0.86)], 8)
    spun(p.far, "Gold", c - d * 0.35, c + d * 0.35, [(0, r * 1.1), (1, r * 1.1)], 8)
    for i in range(nozzles):
        a = TAU * (i + 0.5) / nozzles + turn
        way = Yv * math.cos(a) + n * math.sin(a)
        q = c + way * r * 0.95
        drumlet(p.trim, "Detail", q - way * 0.4, q + way * 0.75, 0.62, 8)
        spun(p.trim, "Glow", q + way * 0.6, q + way * 0.98, [(0, 0.38), (1, 0.3)], 8)
        p.trim.bolt(face(c + d * 0.86 + way * r * 0.72, way, d.cross(way), d), 0, 0, 0, 0.24, "Detail")


def whorl(p, at, t, r, long, width, angles, out=OUT, flare=1.0, seed=1, swirl=0.75):
    """A ring of flames of unequal length that rise from a burner toward the top of the leg and all curl the same way."""
    d_ = random.Random(seed)
    c, d = at(t)
    n = normal(d, out)

    def way(a):
        return Yv * math.cos(a) + n * math.sin(a)

    for i, a in enumerate(angles):
        k = (1.3, 0.72, 1.08, 0.9, 0.62)[i % 5] * d_.uniform(0.94, 1.06)
        if a is None:
            continue  # a long flame runs here
        root = c + way(a) * r * 0.92
        mid = c - d * long * k * 0.38 + way(a + swirl * 0.2) * (r + 1.0 * flare)
        high = c - d * long * k * 0.72 + way(a + swirl * 0.6) * (r + 0.7 * flare)
        end = c - d * long * k + way(a + swirl * 1.05) * (r + 1.5 * flare)
        tongue(p, [root + d * 0.3, mid, high, end], width * (0.75 + 0.25 * k), 0.7, way(a + swirl * 0.3), spine=i % 2 == 0)


def embers(p, centre, axis, radius, count, seed, start=0.0, size=1.0):
    """Loose flames that have torn off and circle the leg."""
    d_ = random.Random(seed)
    centre, axis = V(centre), V(axis).normalized()
    w = axis.cross(Yv).normalized()
    for i in range(count):
        a = start + TAU * i / count
        out = Yv * math.cos(a) + w * math.sin(a)
        along_ = axis.cross(out).normalized()
        c = centre + out * radius + axis * d_.uniform(-1.0, 1.0)
        k = size * d_.uniform(0.95, 1.3)
        pts = [c - along_ * 1.5 * k + axis * 0.6 * k, c + out * 0.3 * k, c + along_ * 1.0 * k - axis * 0.9 * k, c + along_ * 1.6 * k - axis * 2.0 * k]
        tongue(p, pts, 0.85 * k, 0.45, out, "Primary" if i % 2 else "Secondary", None, spine=False)


def core(p, at, t0, t1, r0, r1, out, hoops=()):
    """The fire inside, in a cage of black bars."""
    rings = []
    n_ = 8
    for i in range(n_ + 1):
        t = t0 + (t1 - t0) * i / n_
        c, d = at(t)
        n = normal(d, out)
        r = (r0 + (r1 - r0) * i / n_) * (1.0 if i % 2 == 0 else 0.86)
        if i in (0, n_):
            r *= 0.7
        rings.append([tuple(c + (Yv * math.cos(TAU * k / 8) + n * math.sin(TAU * k / 8)) * r) for k in range(8)])
    p.far.loft("Glow", FLAT, rings)
    for t in hoops:  # black bands with a brass lug on each side, so the fire shows only in slots
        c, d = at(t)
        r = r0 + (r1 - r0) * (t - t0) / (t1 - t0)
        spun(p.far, "Hardware", c - d * 0.55, c + d * 0.55, [(0, r * 1.14), (1, r * 1.14)], 8)
        for s_ in (-1, 1):
            drumlet(p.far, "Gold", c + Yv * s_ * r * 0.95, c + Yv * s_ * (r * 1.14 + 0.6), 0.55, 4)
    for k in range(5):
        a = TAU * (k + 0.5) / 5
        pts = []
        for i in range(5):
            t = t0 + (t1 - t0) * (0.04 + 0.92 * i / 4)
            c, d = at(t)
            n = normal(d, out)
            r = r0 + (r1 - r0) * i / 4
            pts.append(c + (Yv * math.cos(a) + n * math.sin(a)) * (r * 1.08))
        pipe(p.far, "Hardware", pts, 0.34, 4, 1)


def thigh(p):
    mount(p)
    under_thigh(p)
    at = line([HIP + WAY * 2.6 + RISE * 1.2, HIP + WAY * 8.5 + RISE * 2.2, HIP + WAY * 13.5 + RISE * 2.0, KNEE - WAY * 1.8 + RISE * 1.1])
    core(p, at, 0.02, 0.98, 2.5, 2.3, RISE, (0.5,))
    # Burners along the thigh. Their flames lick toward the hip and end over the burner before.
    for i, (t, ang) in enumerate(((0.36, 0), (0.66, 1), (0.95, 0))):
        burner(p, at, t, 3.0, RISE, 6, 0.5 * i)
        whorl(p, at, t, 3.0, (5.4, 7.6, 7.75)[i], 1.75, (1.45, 0.3, 2.45, -0.75), RISE, 0.75 + 0.15 * i, 10 + i, 0.6)
    embers(p, at(0.5)[0] + RISE * 0.3, WAY, 7.1, 2, 3, 0.45, 1.05)


def shin(p):
    under_shin(p)
    at = line(BLADE, 14)
    core(p, at, 0.24, 0.97, 2.7, 2.6, OUT, (0.3, 0.52, 0.81))
    for i, (t, r, long, width) in enumerate(((0.37, 3.4, 6.2, 2.1), (0.64, 3.8, 11.5, 2.25), (0.93, 3.3, 12.0, 2.1))):
        burner(p, at, t, r, OUT, 6, 0.4 * i)
        whorl(p, at, t, r, long, width, (None, 2.35, -0.1, 3.6, -1.35) if i == 1 else (1.1, 2.35, -0.1, 3.6, -1.35) if i else (None, 2.95, -1.0, 4.1), OUT, 0.5 + 0.25 * i, 20 + i, 0.8)

    def up(t, lift, y):
        c, d = at(t)
        return c + normal(d) * lift + Yv * y

    # The two long flames that run from the shin past the knee and end in a swept point each.
    tongue(p, [up(0.66, 3.0, 0.0), up(0.42, 4.4, 0.0), up(0.22, 3.4, 0.2), up(0.08, 2.2, 0.3), V((-9.0, 0.5, 21.2))], 3.3, 1.05, (0.6, 0, 0.8), broad=True)
    tongue(p, [up(0.5, 2.0, 2.6), up(0.3, 2.6, 3.3), up(0.12, 0.6, 3.0), V((-7.4, 2.8, 17.0)), V((-10.4, 2.7, 18.4))], 2.3, 0.85, (0.4, 0.6, 0.7))
    tongue(p, [up(0.5, 1.6, -2.6), up(0.28, 1.0, -3.2), up(0.12, -1.2, -2.8), V((-8.0, -2.4, 13.6)), V((-10.4, -2.6, 13.8))], 1.7, 0.75, (0.3, -0.7, 0.6))
    for t in (0.5, 0.78):
        c, d = at(t)
        a = KNEE + SHIN * (c - KNEE).dot(SHIN)
        for s in (-1, 1):
            rod(p.far, a + Yv * s * 1.0, c + Yv * s * 1.6, 0.55, "Hardware")
    cuff(p)
    c, d = at(0.5)
    embers(p, c + normal(d) * 0.3, d, 7.4, 5, 5, 0.25, 1.1)


def foot(p):
    point(p, "Primary", "Secondary")
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    for s in (-1, 1):
        for i, a in enumerate((-1.25, 1.25)):
            way = (out * math.sin(a) + d * math.cos(a)).normalized()
            q = ANKLE + way * 1.6 + Yv * s * 2.4
            tongue(p, [q, q + way * 0.9 + Yv * s * 0.5 - d * 0.4, q + way * 1.3 - d * 1.6, q + way * 2.0 - d * 2.8], 0.9, 0.45, Yv * s + way * 0.4, "Secondary", None, False)


def build():
    return build_leg("CataclysmQuadLeg2", PAINTS, thigh, shin, foot)
