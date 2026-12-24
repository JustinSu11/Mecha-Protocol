"""Bayonet Crawler: a crab leg with a round hip guard, an armored casing over the knee and one long bare steel knife below it.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.MilitarySpiderLeg import *  # noqa: F403

GUARD = (6.4, 3.8)


def thigh(q):
    mount(q)
    under_thigh(q)
    big = Shell([(p.x, p.z) for p in (on(-0.4, 1.0), on(2.6, 4.6), on(6.0, 4.4), on(8.2, 2.7))], [1.8, 4.3, 4.2, 2.9], 1.2, RISE, 0.0)
    big.build(q, "Primary")
    big.rim(q, 0.9, 0.98, "Accent")
    big.cover(q, 0.05, 0.27, 1.5, ribs=3)  # the hatch on the slope down to the hip
    big.cover(q, 0.37, 0.61, 1.8, ribs=2)
    big.cover(q, 0.69, 0.86, 1.8, ribs=1)
    small = Shell([(p.x, p.z) for p in (on(7.9, 2.2), on(10.0, 3.1), on(11.9, 2.4))], [2.5, 2.9, 2.2], 1.3, RISE, 0.0)
    small.build(q, "Secondary")
    small.cover(q, 0.2, 0.8, 1.1, "Primary", ribs=2)
    eye_(q, big.ridge(0.65, 0.1)[0], big.ridge(0.65, 0.1)[1], 0.75)
    for s0, s1, slats in ((0.4, 0.62, (0.45, 0.57)), (0.7, 0.88, (0.75, 0.83))):  # slats in a plate on each slope of the guard
        for k in (-1, 1):
            rings = []
            for s in (s0, s1):
                _, _, n, w = big.at(s)
                a, b = big.top(s, k * w * 0.66), big.top(s, k * w * 0.96)
                rings.append([a - n * 0.15, a + n * 0.15, b + n * 0.15, b - n * 0.15])
            q.loft("Secondary", I4, rings)
            for s in slats:
                _, tan, n, w = big.at(s)
                a, b = big.top(s, k * w * 0.7, 0.2), big.top(s, k * w * 0.92, 0.2)
                prof = ((-0.26, -0.15), (0.26, -0.15), (0.2, 0.14), (-0.2, 0.14))
                q.loft("Hardware", I4, [[p + tan * u + n * v for u, v in prof] for p in (a, b)])
    for s in (-1, 1):
        pts = [on(2.2, -0.4), on(7.2, -0.5), on(8.0, 2.4), on(6.0, 3.6), on(2.6, 3.6), on(0.8, 1.0)]
        cheek(q, "Secondary", [(p.x, p.z) for p in pts], 3.15, s, 1.5)
        for t, h in ((2.4, 0.2), (4.3, 0.1), (6.8, 0.2), (6.6, 2.4), (2.6, 2.4)):
            p = on(t, h)
            bolt(q, (p.x, s * 3.15, p.z), (0, s, 0), 0.3)
        p = on(4.4, 1.5, s * 3.2)
        bar(q, "Primary", p - WAY * 1.5, p + WAY * 1.5, 0.18, 0.6)
        bar(q, "Hardware", p - WAY * 0.8 + Vector((0, s * 0.18, 0)), p + WAY * 0.8 + Vector((0, s * 0.18, 0)), 0.12, 0.25)


def casing(q):
    """The armor over the knee: three square plates with exact gaps."""
    line = [(-9.9, 11.8), (-6.6, 13.5), (-3.3, 14.6), (-0.4, 14.0), (2.6, 12.3), (4.9, 9.0), (7.0, 5.0)]
    parts = (
        (Shell(line[0:3], [2.3, 2.7, 2.8], 2.0, (0, 0, 1), 0.0), "Secondary", "Primary"),
        (Shell(line[2:5], [2.8, 3.0, 3.0], 2.2, (0.3, 0, 1), 0.0), "Primary", "Secondary"),
        (Shell(line[4:7], [3.0, 3.0, 2.6], 2.0, (1, 0, 0.6), 0.0), "Secondary", "Primary"),
    )
    for i, (sh, ch, top) in enumerate(parts):
        sh.build(q, ch)
        sh.rim(q, 0.88, 0.98, "Accent")
        sh.cover(q, 0.14, 0.74, 1.5 if i != 1 else 1.8, top, ribs=(2, 0, 3)[i])
        if i == 1:
            sh.latch(q, 0.45, -0.9)
            sh.latch(q, 0.45, 0.9)
    # a bolted cover on the open end behind the knee
    p, tan, n, w = parts[0][0].at(0.0)
    across_bar(q, "Primary", p - n * 1.0 - tan * 0.1, n, -tan, w - 0.7, 0.7, 0.25)
    across_bar(q, "Hardware", p - n * 1.0 - tan * 0.38, n, -tan, w - 1.3, 0.2, 0.1)
    for y in (-w + 1.0, w - 1.0):
        for h in (-0.55, -1.45):
            bolt(q, p + n * h - tan * 0.35 + YY * y, -tan, 0.3)
    eye_(q, parts[0][0].top(0.12, 0, 0.1), parts[0][0].at(0.12)[2], 0.8)
    for s in (-1, 1):
        for pts, y in (
            ([(-8.6, 9.6), (-4.0, 11.3), (-3.6, 13.6), (-7.0, 12.2)], 2.75),
            ([(-3.0, 9.6), (0.6, 9.4), (2.0, 11.4), (-0.4, 13.2), (-3.0, 13.5)], 3.25),
            ([(2.2, 8.4), (5.0, 3.4), (6.6, 4.8), (4.3, 9.0), (2.8, 10.8)], 3.05),
        ):
            cheek(q, "Primary", pts, y, s, 1.0)
            c = Vector((sum(x for x, _ in pts) / len(pts), sum(z for _, z in pts) / len(pts)))
            for x, z in pts[:3]:
                bolt(q, (c.x + (x - c.x) * 0.66, s * y, c.y + (z - c.y) * 0.66), (0, s, 0), 0.3)
        flank_number(q, (-1.0, s * 3.25, 11.1), s, "07", 1.8, (1, 0, -0.05))
    # it hangs from the knee on a black web with bare pins
    bar(q, "Hardware", KNEE, P(-1.4, 11.6), 1.6, 1.0)
    bar(q, "Hardware", KNEE, P(2.8, 10.2), 1.2, 0.7)
    bar(q, "Secondary", P(-6.4, 10.4), KNEE, 0.9, 0.7)
    for x, z in ((-5.6, 11.2), (-1.2, 10.6), (1.6, 10.0)):
        cyl(q, "Detail", (x, -3.0, z), (x, 3.0, z), 0.5)


def knife(q):
    """A broad flat blade of bare steel, sharpened on its outer side, held to the leg by olive clamps."""
    # outer edge and spine, from the guard down past the ankle
    edge = [(7.9, 5.0), (11.3, 0.6), (13.9, -5.8), (14.95, -11.0), (13.4, -15.6)]
    spine = [(4.6, 2.6), (7.3, -1.4), (10.0, -6.8), (11.6, -11.4), (12.9, -15.0)]
    rings = []
    for (ax, az), (bx, bz), h in zip(edge, spine, (0.95, 1.0, 1.0, 0.9, 0.25)):
        a, b = P(ax, az), P(bx, bz)
        m, e = b.lerp(a, 0.62), b.lerp(a, 0.96)
        rings.append([b + YY * -h * 0.7, b + YY * h * 0.7, b.lerp(a, 0.1) + YY * h, m + YY * h, e + YY * 0.12, a, e - YY * 0.12, m - YY * h, b.lerp(a, 0.1) - YY * h])
    q.loft("Detail", I4, rings)
    # the ground bevel: a bone white band along the edge
    for i in range(3):
        for s in (-1, 1):
            pts = []
            for j in (i, i + 1):
                a, b = P(*edge[j]), P(*spine[j])
                pts.append((b.lerp(a, 0.7), b.lerp(a, 0.84)))
            (a0, a1), (b0, b1) = pts
            q.loft("Accent", I4, [[p + YY * s * y for p, y in ((a0, 0.9), (a1, 0.55), (b1, 0.55), (b0, 0.9))], [p + YY * s * y for p, y in ((a0, 1.14), (a1, 0.8), (b1, 0.8), (b0, 1.14))]])
    # the fuller, a black groove along both flats, and a ribbed steel spine
    for i in range(3):
        for s in (-1, 1):
            a = P(*spine[i]).lerp(P(*edge[i]), 0.36)
            b = P(*spine[i + 1]).lerp(P(*edge[i + 1]), 0.36)
            bar(q, "Hardware", a.lerp(b, 0.1) + YY * s * 1.0, a.lerp(b, 0.9) + YY * s * 1.0, 0.14, 0.42)
        a, b = P(*spine[i]), P(*spine[i + 1])
        d = (b - a).normalized()
        for t in (0.3, 0.55, 0.8):
            c = a.lerp(b, t)
            bar(q, "Hardware", c - d * 0.34, c + d * 0.34, 0.95, 0.42)
    # clamps round the blade
    for i, t, ch in ((0, 0.75, "Secondary"), (1, 0.92, "Primary"), (2, 0.95, "Secondary")):
        a = P(*edge[i]).lerp(P(*edge[i + 1]), t)
        b = P(*spine[i]).lerp(P(*spine[i + 1]), t)
        u = (a - b).normalized()
        along_ = (P(*edge[i + 1]) - P(*edge[i])).normalized()
        across_bar(q, ch, b.lerp(a, 0.3), along_, u, 1.45, 0.75, (a - b).length * 0.34)
        for s in (-1, 1):
            for k in (0.14, 0.48):
                c = b.lerp(a, k)
                bolt(q, (c.x, s * 1.45, c.z), (0, s, 0), 0.34)
    # the guard: a flanged drum across the root, and two braces back to the bone
    g = P(*GUARD)
    cyl(q, "Secondary", g - YY * 2.9, g + YY * 2.9, 1.7, 14)
    for s in (-1, 1):
        cyl(q, "Accent", g + YY * s * 1.7, g + YY * s * 2.1, 1.9, 14)
        cyl(q, "Primary", g + YY * s * 2.75, g + YY * s * 3.2, 1.3, 14)
        cyl(q, "Detail", g + YY * s * 3.1, g + YY * s * 3.5, 0.6, 8)
        for i in range(4):
            t = TAU * i / 4 + 0.4
            bolt(q, g + Vector((math.cos(t) * 0.95, s * 3.2, math.sin(t) * 0.95)), (0, s, 0), 0.26, "Hardware")
    bar(q, "Hardware", KNEE, g, 1.4, 0.9)
    bar(q, "Hardware", KNEE.lerp(ANKLE, 0.4), P(8.4, -2.2), 1.2, 0.7)
    bar(q, "Hardware", KNEE.lerp(ANKLE, 0.72), P(11.2, -8.6), 1.2, 0.7)


def shin(q):
    shin_works(q)
    casing(q)
    knife(q)


def foot(q):
    """A slim black point between two olive plates."""
    ankle_(q)
    rings = []
    for x, z, w, d in ((12.0, -13.6, 1.8, 1.4), (13.0, -16.2, 1.5, 1.15), (13.95, -20.0, 0.12, 0.1)):
        sec = [(-w, -d * 0.4), (-w * 0.6, -d), (w * 0.6, -d), (w, -d * 0.4), (w, d * 0.4), (w * 0.6, d), (-w * 0.6, d), (-w, d * 0.4)]
        rings.append([P(x + a, z, y) for y, a in sec])
    q.loft("Hardware", I4, rings)
    for s in (-1, 1):
        cheek(q, "Primary", [(11.0, -11.6), (13.0, -12.0), (14.2, -15.6), (12.3, -16.4)], 2.2, s, 0.9)
        for x, z in ((12.4, -15.4), (13.4, -15.0)):
            bolt(q, (x, s * 2.2, z), (0, s, 0), 0.34)
        bar(q, "Accent", P(11.9, -13.2, s * 2.25), P(13.2, -14.0, s * 2.25), 0.14, 0.36)
    d, n = Vector((0.27, 0, -1)).normalized(), Vector((1, 0, 0.27)).normalized()
    across_bar(q, "Secondary", (13.45, 0, -14.8), d, n, 1.9, 1.3, 0.32)
    for t in (-0.65, 0.65):
        across_bar(q, "Hardware", P(13.45, -14.8) + d * t + n * 0.34, d, n, 1.2, 0.22, 0.12)
    cyl(q, "Detail", P(12.3, -15.4, -2.0), P(12.3, -15.4, 2.0), 0.45)
    ram(q, P(10.4, -12.4), P(12.4, -16.0), 0.48)


def build():
    return make("MilitarySpiderLeg3", (thigh, shin, foot))
