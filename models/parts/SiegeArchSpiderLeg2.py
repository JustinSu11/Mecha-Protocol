"""Road Roller: a thin, high arched spider leg with three armored road rollers riding the arch, one huge jack cylinder for a shin
and a broad chisel blade.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.SiegeArchSpiderLeg import *  # noqa: F403

GRADE = "Siege"
PLAIN = 9500

# the rollers: along the thigh, out from it, radius
WHEELS = ((3.4, 2.15, 2.65), (9.6, 2.25, 3.05), (16.3, 2.5, 3.4))


def disc(k, ch, at, half, r, sides=14, c=0.18):
    pin(k, ch, at - SIDE * half, at + SIDE * half, r, sides, c)


def roller(k, T, t, h, r):
    """A road roller across the leg: a steel tyre with cleats, a recessed dark web and a hub with a ring of rivets."""
    at = T(t, h)
    disc(k, "Hardware", at, 1.55, r - 0.55, 10, 0.1)
    for s in (1, -1):
        disc(k, "Secondary", at + SIDE * s * 1.45, 0.45, r, 12, 0.2)
        e, o = at + SIDE * s * 1.85, SIDE * s
        pin(k, "Hardware", e - o * 0.1, e + o * 0.16, r * 0.7, 10, 0.06)
        pin(k, "Primary", e, e + o * 0.5, r * 0.45, 10, 0.14)
        k.turned("Accent", e + o * 0.45, e + o * 0.85, [(0, r * 0.2), (1, r * 0.13)], 8)
        for i in range(4):
            a = TAU * i / 4 + 0.6
            way = T.u * math.cos(a) + T.n * math.sin(a)
            rivet(k, e + o * 0.12 + way * r * 0.58, o, 0.32)
    # cleats across the tyre, between the two rims
    for i in range(7):
        a = TAU * i / 7 + 0.2
        way = T.u * math.cos(a) + T.n * math.sin(a)
        side_ = T.n * math.cos(a) - T.u * math.sin(a)
        p = at + way * (r - 0.4)
        k.loft(
            "Primary",
            FLAT,
            [[tuple(p + side_ * a_ + way * b_ + SIDE * y) for a_, b_ in ((-0.45, -0.25), (0.45, -0.25), (0.3, 0.45), (-0.3, 0.45))] for y in (-1.05, 1.05)],
        )


def thigh(k):
    mount(k)
    T = THIGH
    bar(k, "Hardware", T(0.4, -0.1), T(19.6, -0.1), 0.8, 0.95)
    for t, h, r in WHEELS:
        roller(k, T, t, h, r)
    # the frame: a stepped girder on each flank from hub to hub, over the rollers
    for s in (1, -1):
        for (t0, h0, _), (t1, h1, _) in zip(WHEELS, WHEELS[1:]):
            a, b = T(t0, h0, s * 2.7), T(t1, h1, s * 2.7)
            bar(k, "Primary", a, b, 0.72, 0.28)
            m, d = a.lerp(b, 0.5), (b - a).normalized()
            bar(k, "Secondary", m - d * 1.5 + SIDE * s * 0.36, m + d * 1.5 + SIDE * s * 0.36, 0.95, 0.2)
            for e in (-0.85, 0.85):
                rivet(k, m + d * e + SIDE * s * 0.56, SIDE * s, 0.36)
        for t, h, _ in WHEELS:
            pin(k, "Secondary", T(t, h, s * 2.3), T(t, h, s * 3.15), 0.85, 8, 0.14)
            rivet(k, T(t, h, s * 3.15), SIDE * s, 0.45, "Detail")
        # struts from the frame down to the rail
        for t, h, _ in WHEELS:
            bar(k, "Primary", T(t - 0.5, -0.4, s * 2.2), T(t, h, s * 2.7), 0.45, 0.25)
        pin(k, "Hardware", T(2.0, -0.3, 0), T(2.0, -0.3, s * 2.3), 0.5, 8)
    # the shock absorber across the inside of the bend
    ram(k, T(1.9, -3.1), T(15.0, -2.6), 0.62)
    for s in (1, -1):
        prism(k, "Primary", T, [(1.0, 0.2), (3.2, 0.2), (2.6, -3.4), (1.3, -3.4)], s * 0.78, s * 1.3, 0.14)
        prism(k, "Primary", T, [(14.0, 0.2), (17.0, 0.2), (15.7, -3.0), (14.4, -3.0)], s * 0.78, s * 1.3, 0.14)
        hose(k, [T(1.4, -0.8, s * 1.9), T(5.5, -1.5, s * 1.8), T(10.5, -1.5, s * 1.8), T(15.5, -0.7, s * 1.9)], 0.3)


def hoop_(k, ch, S, t, h, r, w):
    pin(k, ch, S(t - w / 2, h), S(t + w / 2, h), r, 12, 0.16)


def shin(k):
    S = SHIN
    drum(k, KNEE, 3.0, 2.3, "Primary", 5)
    bar(k, "Hardware", S(0.0, 0.3), S(S.long, 0.2), 0.95, 0.95)
    # the jack: a fat cylinder in stepped hoops
    hoop_(k, "Secondary", S, 7.1, 1.0, 2.1, 8.6)
    for t, r, w, ch in ((2.6, 2.6, 1.2, "Primary"), (5.6, 2.35, 0.7, "Accent"), (10.2, 2.4, 0.9, "Primary"), (11.8, 2.75, 1.3, "Primary")):
        hoop_(k, ch, S, t, 1.0, r, w)
    for s in (1, -1):
        prism(k, "Primary", S, oct2(6.3, 9.4, -0.1, 2.1, 0.4), s * 1.9, s * 2.4, 0.14)
        for t in (7.1, 8.6):
            rivet(k, S(t, 1.0, s * 2.4), SIDE * s, 0.45)
        for t in (2.6, 11.8):
            keyblock(k, S, t, 1.0, s * 2.55, 1.2, 1.6, 0.45)
        rib(k, S, 3.2, 5.6, 2.8, 0.1, 0.8, s * 0.0)
    prism(k, "Primary", S, [(6.2, 2.8), (9.6, 2.8), (9.0, 3.55), (6.8, 3.55)], -0.9, 0.9, 0.16)
    for t in (7.2, 8.6):
        rivet(k, S(t, 3.55), S.n, 0.4)
    # the ram rod, its guide sleeves and the gland
    k.turned("Detail", S(12.2, 1.0), S(19.4, 1.0), [(0, 1.15), (1, 1.15)], 10)
    for t, r, w, ch in ((13.1, 1.7, 1.2, "Hardware"), (15.6, 1.55, 0.8, "Accent"), (18.2, 1.9, 1.4, "Primary")):
        hoop_(k, ch, S, t, 1.0, r, w)
    slabs(k, S, 19.0, 22.0, -1.0, 2.6, 1.55, "Secondary", "Primary", rivets=False, c=0.6)
    for s in (1, -1):
        keyblock(k, S, 20.5, 0.8, s * 2.19, 1.4, 1.8, 0.4)
    for s in (1, -1):
        # guide rods from the big hoop to the gland block
        pin(k, "Secondary", S(11.8, -0.9, s * 1.75), S(19.6, -0.9, s * 1.75), 0.38, 8)
        pin(k, "Primary", S(15.1, -0.9, s * 1.75), S(16.1, -0.9, s * 1.75), 0.55, 8)
        hose(k, [S(0.9, -1.0, s * 2.0), S(5.0, -1.9, s * 2.3), S(11.0, -2.0, s * 2.3), S(16.0, -1.9, s * 2.2), S(20.0, -0.2, s * 2.0)], 0.3)
    ram(k, S(2.4, -2.9), S(18.6, -2.4), 0.5)
    for t0, t1, h in ((0.8, 3.8, -3.2), (17.2, 20.0, -2.7)):
        prism(k, "Primary", S, [(t0, 0.0), (t1, 0.0), (t1 - 0.6, h), (t0 + 0.6, h)], -0.45, 0.45, 0.12)


def foot(k):
    drum(k, ANKLE, 2.7, 1.9, "Secondary", 5)
    F = Seg(ANKLE, TIP)
    long = F.long

    def out(h):  # F.n may point either way: + is away from the hip
        return h if F.n.x > 0 else -h

    def blade(ch, pts, y0, y1, c=0.14):
        prism(k, ch, F, [(t, out(h)) for t, h in pts], y0, y1, c)

    # a broad chisel: dark core, a steel edge, two layers of slab on each flank
    blade("Hardware", [(0.4, -1.3), (3.0, -1.9), (9.0, -1.0), (long - 1.4, -0.2), (long - 1.4, 0.5), (8.0, 1.6), (1.0, 1.4)], -0.7, 0.7, 0.12)
    blade("Detail", [(7.6, -1.35), (long, -0.05), (long - 2.0, 0.55), (8.0, 1.15)], -0.8, 0.8, 0.1)
    for s in (1, -1):
        blade("Secondary", [(1.2, -1.7), (4.0, -2.2), (8.2, -1.35), (9.0, 1.2), (2.4, 1.9), (1.2, 1.5)], s * 0.62, s * 1.15, 0.16)
        blade("Primary", [(2.2, -1.2), (4.2, -1.6), (6.8, -1.0), (7.0, 0.9), (2.8, 1.3), (2.2, 1.0)], s * 1.1, s * 1.55, 0.14)
        blade("Accent", [(8.2, -1.2), (9.3, -1.05), (9.9, 1.0), (8.9, 1.15)], s * 0.62, s * 1.0, 0.08)
        for t, h in ((3.0, -0.6), (3.2, 0.6), (5.8, -0.6), (6.0, 0.4)):
            rivet(k, F(t, out(h), s * 1.55), SIDE * s, 0.33)
    blade("Primary", [(0.8, 1.0), (6.0, 1.3), (5.4, 2.25), (1.4, 2.35)], -0.5, 0.5, 0.14)


def build():
    return make("SiegeArchSpiderLeg2", thigh, shin, foot)
