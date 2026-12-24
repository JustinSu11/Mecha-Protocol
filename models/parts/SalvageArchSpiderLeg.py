"""Crowbar: a thin, high arched spider leg of bolted beam sections, a curved guard over the knee and a long ribbed stake.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.SalvageSpiderLeg2 import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000

KNEE_, ANKLE_ = P(1.5, 13.6), P(11.2, -6.5)
CLIMB = (KNEE_ - HIP).normalized()
CROWN = Vector((-CLIMB.z, 0, CLIMB.x))


def arch(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone. The knee is 19.7 from the hip."""
    return HIP + CLIMB * t + CROWN * h + YY * y


def xz(p):
    return (p.x, p.z)


THIGH = Blade(
    [xz(arch(t, h)) for t, h in ((1.6, 2.5), (6.0, 3.5), (11.0, 3.9), (17.8, 2.9))],
    [xz(arch(t, h)) for t, h in ((1.6, -0.9), (6.0, -0.6), (11.0, -0.5), (17.8, -1.0))],
    [2.6, 2.8, 2.7, 2.4], 0.15, 0.75,
)
SHIN = Blade([(4.4, 11.4), (9.4, 5.2), (12.4, -0.8), (14.2, -6.2)], [(2.6, 9.6), (6.6, 3.4), (8.8, -2.0), (10.2, -6.4)], [1.9, 2.3, 2.6, 2.7], 0.15, 0.75)
LOWER, UPPER = (0.0, 0.5, 0.0), (0.47, 1.0, 0.05)


def knee_guard(q, k):
    """The curved cap over the knee: an orange hood with a cream lip, on two black cheeks."""
    pts, w = [(5.4, 13.9), (4.2, 16.8), (1.6, 18.5), (-1.0, 17.6), (-2.6, 15.8)], (1.8, 2.5, 2.7, 2.3, 1.5)
    rings = []
    for i, ((x, z), ww) in enumerate(zip(pts, w)):
        a, b = Vector(pts[max(i - 1, 0)]), Vector(pts[min(i + 1, len(pts) - 1)])
        d = (b - a).normalized()
        n = P(d.y, -d.x)
        if n.dot(P(x, z) - KNEE_) < 0:
            n = -n
        sec = [(-ww, -1.1), (-ww, -0.4), (-ww * 0.65, 0.1), (ww * 0.65, 0.1), (ww, -0.4), (ww, -1.1)]
        rings.append([P(x, z, y) + n * h for y, h in sec])
    q.loft("Primary", I4, rings)
    for s in (-1, 1):
        plate(q, "Hardware", [(-0.8, 14.2), (-1.4, 16.6), (1.4, 17.8), (3.6, 16.4), (3.6, 14.0)], s * 1.1, s * 2.0, 0.15)
        bolts(q, [(-0.6, 16.3), (1.4, 17.0), (3.0, 15.9)], s * 2.0, 0.34)
    for i, (x, z) in ((1, (4.2, 16.8)), (3, (-1.0, 17.6))):
        n = (P(x, z) - KNEE_).normalized()
        for s in (-1, 1):
            hexb(q, P(x, z, s * w[i] * 0.55) + n * 0.1, n, 0.4)
    for i, ch, half in ((0, "Secondary", 1.5), (3, "Secondary", 1.6)):
        # a second layer on the lip and on the tail of the hood, with two dark slots
        u, v_ = P(*pts[i]), P(*pts[i + 1])
        n = (u.lerp(v_, 0.5) - KNEE_).normalized()
        bar(q, ch, u.lerp(v_, 0.12) + n * 0.15, u.lerp(v_, 0.88) + n * 0.15, half, 0.28)
        for t in (0.38, 0.66):
            bar(k, "Hardware", u.lerp(v_, t - 0.07) + n * 0.42, u.lerp(v_, t + 0.07) + n * 0.42, half - 0.35, 0.14)
    bar(q, "Ivory", P(0.0, 18.7), P(2.9, 18.3), 1.2, 0.25)
    for x, z in ((0.55, 18.75), (2.35, 18.5)):
        hexb(q, (x, 0, z + 0.2), (0.1, 0, 1), 0.36)


def thigh(q, k):
    mount(q)
    b = THIGH
    bar(q, "Hardware", arch(0.4, 0.3), arch(18.0, 0.3), 1.5, 1.1)
    b.spine(q, 4)
    b.shell(q, "Accent", LOWER, 1.3)
    b.shell(q, "Secondary", UPPER, 1.3)
    b.bridge(q, 0.485, 1.6)
    # lower section: a steel patch, pressed ribs and a filler cap
    b.louvre(q, k, LOWER, 0.24, 0.4, 1.4, 3)
    b.cap(k, LOWER, 0.12, -0.6, "Primary", 0.6)
    b.ribs(q, "Accent", LOWER, 0.08, 0.2, (0.9,))
    b.patch(k, LOWER, 0.43, 0.455, -2.2, 2.2, "Hardware", 0.2)
    # upper section: a patch, ribs and a strap
    b.steel(q, k, UPPER, 0.56, 0.7, -1.9, 1.9)
    b.ribs(q, "Secondary", UPPER, 0.73, 0.86, (-0.9, 0.9))
    b.lashing(k, UPPER, 0.93)  # past the number plate
    for s in (-1, 1):
        b.flank(q, "Primary" if s < 0 else "Secondary", 0.06, 0.44, 0.14, 0.82, s)
        b.flank(q, "Accent" if s < 0 else "Primary", 0.54, 0.94, 0.14, 0.82, s)
        b.slots(q, k, 0.08, 0.42, s, 0.36, 0.6)
        pl = [b.at(t, kk) for t, kk in ((0.6, 0.12), (0.88, 0.12), (0.88, 0.86), (0.6, 0.86))]
        y = s * (b.w(0.74) - 0.15)
        plate(q, "Ivory", [xz(p) for p in pl], y - s * 0.4, y, 0.15)
        right = WAY_ if s < 0 else -WAY_
        digits(k, b.at(0.74, 0.48, y + s * 0.05), right, CROWN, "15", 2.1, "Hardware")
        for t in (0.625, 0.855):
            for kk in (0.24, 0.74):
                p = b.at(t, kk)
                hexb(q, (p.x, y, p.z), (0, s, 0), 0.3)
        ram(q, arch(2.4, -2.2, s * 1.2), arch(15.0, -2.2, s * 1.2), 0.68, "Primary")
        bands(k, arch(2.4, -2.2, s * 1.2), arch(15.0, -2.2, s * 1.2), 0.68)
        cable(q, k, [arch(1.6, -1.2, s * 2.6), arch(6.0, -2.7, s * 2.8), arch(12.0, -2.4, s * 2.8), arch(17.2, -1.2, s * 2.3)], 0.3)
    for t in (2.4, 15.0):
        bar(q, "Ivory", arch(t, -0.6), arch(t, -2.3), 1.9, 0.55)


WAY_ = CLIMB


def shin(q, k):
    drum(q, KNEE_, 3.6, 2.35, "Accent")
    knee_guard(q, k)
    b = SHIN
    bone = P(10.9, -6.0)
    bar(q, "Hardware", KNEE_, b.at(0.1, 0.3), 1.0, 0.7)
    bar(q, "Hardware", KNEE_, bone, 0.9, 0.75)
    for t in (0.26, 0.48, 0.7, 0.9):
        a, c = KNEE_.lerp(bone, t - 0.025), KNEE_.lerp(bone, t + 0.025)
        bar(q, "Accent" if t in (0.48, 0.9) else "Ivory", a, c, 1.25, 1.05)
        for s in (-1, 1):
            hexb(q, (a + c) / 2 + YY * s * 1.2, (0, s, 0), 0.36)
    b.spine(q, 4)
    low, high_ = (0.0, 0.52, 0.0), (0.49, 1.0, 0.05)
    b.shell(q, "Primary", low)
    b.shell(q, "Accent", high_)
    b.bridge(q, 0.505, 1.3)
    b.steel(q, k, low, 0.09, 0.24, -1.4, 1.4)
    b.lashing(k, low, 0.35)
    b.cap(k, low, 0.44, 0.0, "Secondary", 0.6)
    b.louvre(q, k, high_, 0.6, 0.76, 1.6, 3)
    b.patch(k, high_, 0.8, 0.825, -2.2, 2.2, "Hardware", 0.2)
    b.ribs(k, "Accent", high_, 0.84, 0.98, (-1.0, 1.0))  # no paint chips on these small ribs
    for s in (-1, 1):
        b.flank(q, "Secondary", 0.07, 0.45, 0.14, 0.82, s)
        b.flank(q, "Primary", 0.56, 0.95, 0.12, 0.84, s)
        b.slots(q, k, 0.1, 0.42, s, 0.36, 0.6)
        b.slots(q, k, 0.6, 0.92, s, 0.34, 0.62)
    for s in (-1, 1):
        a, c = P(1.2, 10.6, s * 1.25), P(8.3, -2.2, s * 1.25)
        ram(q, a, c, 0.55, "Primary")
        bands(k, a, c, 0.55)
        cable(q, k, [P(0.6, 11.6, s * 2.6), P(3.6, 5.0, s * 2.9), P(7.0, -1.4, s * 2.8), P(9.8, -5.6, s * 2.3)], 0.28)
    for x, z, bx, bz in ((1.2, 10.6, 3.2, 11.0), (8.3, -2.2, 10.0, -2.8)):
        bar(q, "Ivory", P(x - 0.2, z), P(bx, bz), 1.0, 0.6)


def foot(q, k):
    drum(q, ANKLE_, 2.9, 1.95, "Primary")
    # a long stake: a painted sleeve, ribbed rings and one sharp point
    a, b = P(11.35, -7.2), P(14.2, -19.95)
    u = (b - a).normalized()
    spun(q, "Hardware", a, b, [(0, 1.1), (0.42, 1.05), (0.72, 0.95), (1, 0.1)], 10)
    for t, r, ch in ((0.12, 1.75, "Hardware"), (0.49, 1.6, "Ivory"), (0.6, 1.55, "Primary"), (0.71, 1.4, "Ivory")):
        c = a.lerp(b, t)
        cyl(k, ch, c - u * 0.42, c + u * 0.42, r, 12)
    s0, s1 = a.lerp(b, 0.19), a.lerp(b, 0.43)
    spun(q, "Accent", s0, s1, [(0, 1.45), (0.08, 1.7), (0.92, 1.55), (1, 1.3)], 14)
    side = Vector((-u.z, 0, u.x))
    for s in (-1, 1):
        c, d = a.lerp(b, 0.23), a.lerp(b, 0.39)
        bar(q, "Ivory", c + YY * s * 1.6, d + YY * s * 1.5, 0.2, 0.7)
        for e in (c.lerp(d, 0.18), c.lerp(d, 0.82)):
            hexb(q, e + YY * s * 1.75, (0, s, 0), 0.34)
        plate(q, "Secondary", [(10.0, -7.0), (12.3, -6.4), (13.2, -9.4), (11.6, -10.2)], s * 1.5, s * 2.3, 0.2)
        bolts(q, [(10.8, -7.3), (12.0, -7.2), (12.4, -9.2)], s * 2.3, 0.32)
    front = side if side.x > 0 else -side
    bar(q, "Ivory", a.lerp(b, 0.2) + front * 1.7, a.lerp(b, 0.42) + front * 1.55, 0.7, 0.2)
    for t in (0.23, 0.39):
        hexb(q, a.lerp(b, t) + front * 1.85, front, 0.34)


def build():
    b = Remake("SalvageArchSpiderLeg", (30, 12, 40), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    q = b.nodes[1][1]
    chips(q, 10, 11, "Secondary", 0.7)
    q = b.nodes[3][1]
    chips(q, 14, 12, "Primary", 0.7)
    return b
