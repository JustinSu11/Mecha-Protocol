"""Military wheel. A factory army wheel: a black tire with chevron tread on a deep olive rim with ribbed spokes and a bolted hub,
held by an armored fork with a finned damper, latches and stencils under a faceted fender."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
MESHES = {"Detail.Fork": [("main", None)]}
MESHES.update({c: [("wheel", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")})


def around(a):
    """The direction at angle `a` around the x axle (0 is up), and the one along the circle."""
    return Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))


def ring_x(q, ch, x0, x1, r0, r1, sides=36, c=0.18):
    w = abs(x1 - x0)
    prof = [(0, r1 - c), (c / w, r1), (1 - c / w, r1), (1, r1 - c), (1, r0 + c), (1 - c / w, r0), (c / w, r0), (0, r0 + c), (0, r1 - c)]
    spun(q, ch, (x0, 0, 0), (x1, 0, 0), prof, sides)


def wheel(q):
    # The tire: rounded shoulders, and two staggered rows of chunky tread blocks.
    prof = [
        (0, 7.9),
        (0, 9.2),
        (0.07, 10.1),
        (0.18, 10.45),
        (0.82, 10.45),
        (0.93, 10.1),
        (1, 9.2),
        (1, 7.9),
        (0.9, 7.2),
        (0.1, 7.2),
        (0, 7.9),
    ]
    spun(q, "Hardware", (-3.5, 0, 0), (3.5, 0, 0), prof, 40)
    n = 18
    for s in (-1, 1):
        for i in range(n):
            a = TAU * (i + (0.25 if s > 0 else -0.25)) / n
            rings = []
            for x, lead, r in ((0.2, 0.09, 11.2), (2.6, -0.02, 11.2), (3.45, -0.05, 10.5)):
                pts = []
                for half, rr in ((-0.095, 10.25), (0.095, 10.25), (0.072, r), (-0.072, r)):
                    d, _ = around(a + lead + half)
                    pts.append(tuple(d * rr + Vector((s * x, 0, 0))))
                rings.append(pts)
            q.loft("Hardware", FLAT, rings, True)
    # The rim barrel, its lips with a flush bolt circle, and the dish floor deep inside.
    ring_x(q, "Secondary", -3.0, 3.0, 6.4, 7.35, 36)
    ring_x(q, "Hardware", -1.3, 1.3, 2.0, 6.6, 36)
    for s in (-1, 1):
        ring_x(q, "Primary", s * 2.7, s * 3.65, 6.35, 7.75, 40, 0.3)
        ring_x(q, "Accent", s * 3.0, s * 3.75, 6.15, 6.55, 36, 0.1)
        for i in range(18):
            d, _ = around(TAU * i / 18)
            flush(q, FR(d * 7.1 + Vector((s * 3.65, 0, 0)), (s, 0, 0), d), 0, 0, 0, 0.28)
        # Six spokes that climb out of the dish, each with a rib and a bolt at both ends.
        for i in range(6):
            a = TAU * i / 6
            d, t = around(a)

            def sec(r, x, w, th, d=d, t=t, s=s):
                return [
                    tuple(d * r + t * u + Vector((s * xx, 0, 0)))
                    for u, xx in ((-w, x - th), (w, x - th), (w, x - 0.2), (w - 0.25, x), (-w + 0.25, x), (-w, x - 0.2))
                ]

            q.loft("Primary", FLAT, [sec(2.2, 3.1, 0.85, 1.6), sec(4.4, 2.35, 0.95, 1.0), sec(6.55, 3.15, 1.45, 1.7)], True)
            q.loft("Secondary", FLAT, [sec(2.7, 3.3, 0.24, 0.5), sec(4.4, 2.65, 0.26, 0.5), sec(6.0, 3.2, 0.3, 0.5)], True)
            flush(q, FR(d * 6.05 + Vector((s * 3.15, 0, 0)), (s, 0, 0), d), 0.8, 0, 0, 0.3)
            flush(q, FR(d * 6.05 + Vector((s * 3.15, 0, 0)), (s, 0, 0), d), -0.8, 0, 0, 0.3)
            # A bare steel drum behind each window between the spokes.
            e, _ = around(a + TAU / 12)
            spun(q, "Detail", e * 4.7 + Vector((s * 1.2, 0, 0)), e * 4.7 + Vector((s * 1.65, 0, 0)), [(0, 1.05), (0.6, 0.95), (1, 0.6)], 16)
            spun(q, "Hardware", e * 4.7 + Vector((s * 1.6, 0, 0)), e * 4.7 + Vector((s * 1.85, 0, 0)), [(0, 0.45), (1, 0.38)], 8)
        # The hub: a stepped drum, a bone ring, a bolt ring and a finned cap.
        spun(q, "Secondary", (s * 1.2, 0, 0), (s * 3.4, 0, 0), [(0, 2.9), (0.7, 2.9), (0.8, 2.65), (1, 2.6)], 28)
        ring_x(q, "Accent", s * 3.3, s * 3.55, 1.55, 2.1, 28, 0.06)
        boltring(q, (s * 3.42, 0, 0), Y, Z, 2.38, 10, 0.24)
        spun(q, "Primary", (s * 3.3, 0, 0), (s * 3.95, 0, 0), [(0, 1.6), (0.6, 1.55), (1, 1.15)], 20)
        spun(q, "Detail", (s * 3.9, 0, 0), (s * 4.15, 0, 0), [(0, 0.75), (1, 0.6)], 6)


def fork(p, marks):
    # The mount plate with its bolt rows.
    p.slab("Secondary", frame((0, 0, 11.2), X, Y), box(-5.0, -6.0, 5.0, 6.0, 1.4), 0.8, 0.2)
    for s in (-1, 1):
        row(p, FR((s * 5.0, 0, 11.6), (s, 0, 0), Z), (-4.2, 0), (4.2, 0), 0, 6, 0.24)
        row(p, FR((0, s * 6.0, 11.6), (0, s, 0), Z), (-3.2, 0), (3.2, 0), 0, 5, 0.24)
    # The fender: five faceted plates over the top quarter, with exact gaps.
    for i in range(5):
        a = -0.84 + i * 0.42
        ch = "Primary" if i % 2 == 0 else "Secondary"
        rings = []
        for aa in (a - 0.195, a + 0.195):
            d, _ = around(aa)
            rings.append(
                [
                    tuple(d * r + Vector((x, 0, 0)))
                    for x, r in ((-4.2, 11.4), (4.2, 11.4), (4.2, 11.6), (3.6, 11.98), (-3.6, 11.98), (-4.2, 11.6))
                ]
            )
        p.loft(ch, FLAT, rings, True)
        d, _ = around(a)
        for x in (-2.8, 2.8):
            flush(p, FR(d * 11.97 + Vector((x, 0, 0)), d, X), 0, 0, 0, 0.24)
    for s in (-1, 1):
        f = FR((s * 4.05, 0, 0), (s, 0, 0), Z)
        # The fork arm: a dark backing and a faceted olive plate, wide at the top.
        p.slab(
            "Secondary",
            f,
            [(-2.4, -2.7), (2.4, -2.7), (2.9, 1.0), (5.4, 9.0), (5.4, 11.4), (-5.4, 11.4), (-5.4, 9.0), (-2.9, 1.0)],
            0.45,
            0.12,
        )
        p.slab(
            "Primary",
            f @ Matrix.Translation((0, 0, 0.4)),
            [(-1.7, 1.8), (1.7, 1.8), (4.6, 9.2), (4.6, 10.9), (-4.6, 10.9), (-4.6, 9.2)],
            0.35,
            0.12,
        )
        for e in (-1, 1):
            row(p, f, (e * 1.55, 3.0), (e * 3.9, 9.0), 0.75, 5, 0.19)
            latch(p, f @ Matrix.Translation((e * 3.3, 10.0, 0.6)), 0.6)
        stencil(marks, f @ Matrix.Translation((0, 8.7, 0)), "05", 1.5, 0.78)
        chevrons(marks, f @ Matrix.Translation((0, 6.9, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), 2, 1.1, 0.75)
        ribbed(p, f @ Matrix.Translation((0, 4.3, 0.55)), 2.5, 2.6, "Secondary", 0.25, 3)
        # The axle block: a bolted cap.
        spun(p, "Secondary", (s * 4.3, 0, 0), (s * 4.85, 0, 0), [(0, 2.4), (0.7, 2.35), (1, 2.0)], 24)
        spun(p, "Accent", (s * 4.8, 0, 0), (s * 4.95, 0, 0), [(0, 1.35), (1, 1.3)], 20)
        spun(p, "Primary", (s * 4.9, 0, 0), (s * 5.0, 0, 0), [(0, 1.0), (1, 0.8)], 16)
        boltring(p, (s * 4.87, 0, 0), Y, Z, 1.75, 8, 0.2)
        # A finned damper down each edge of the arm.
        for e in (-1, 1):
            a, b = Vector((s * 4.5, e * 5.3, 10.6)), Vector((s * 4.5, e * 2.6, 1.0))
            m = a.lerp(b, 0.55)
            spun(p, "Hardware", a, m, [(0, 0.3), (0.05, 0.45), (1, 0.45)], 12)
            for t in (0.2, 0.42, 0.64, 0.86):
                spun(p, "Detail", a.lerp(m, t), a.lerp(m, t + 0.1), [(0, 0.55), (0.5, 0.68), (1, 0.55)], 12)
            spun(p, "Detail", m, b, [(0, 0.28), (1, 0.28)], 8)
            for at in (a, b):
                spun(p, "Secondary", at - Vector((s * 0.4, 0, 0)), at + Vector((s * 0.5, 0, 0)), [(0, 0.55), (1, 0.45)], 10)
        eye(p, (s * 4.0, 0, 11.3), (s * 0.75, 0, 0.65), 0.4, Y)


def build():
    b = Remake("MilitaryWheel", (10, 24, 24), COL, MESHES)
    b.round = (1, 2)
    look(b, **LOOK)
    fork(b.main, b.node("keep", soft=0))
    wheel(b.node("wheel", soft=0.08))
    return b
