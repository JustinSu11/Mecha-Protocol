"""Riot wheel. A black tire with chunky tread, a white dished rim with yellow lips, a hinged-plate fender with a striped ram hoop
and a fork with mesh guards. It rolls around x. y is forward."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
MESHES = {
    "Primary": [("wheel", ("Primary",))],
    "Secondary": [("wheel", ("Secondary",))],
    "Accent": [("wheel", ("Accent",))],
    "Hardware": [("wheel", ("Hardware",))],
    "Detail": [("wheel", ("Detail",))],
    "Detail.Fork": [("main", None)],
}

X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def rad(a):
    """Away from the axle at the angle a in degrees: 0 is forward, 90 is up."""
    a = math.radians(a)
    return Vector((0, math.cos(a), math.sin(a)))


def lathe(q, ch, prof, n=40):
    """A ring around the axle from (x, radius) points."""
    q.loft(ch, F, [[X_ * x + rad(360 * i / n) * r for i in range(n)] for x, r in prof + prof[:1]], False)


def sweep(q, ch, a0, a1, prof, n=8):
    """A piece of a ring around the axle: the (x, radius) outline drawn from angle a0 to a1."""
    q.loft(ch, F, [[X_ * x + rad(a0 + (a1 - a0) * k / n) * r for x, r in prof] for k in range(n + 1)], True)


def wheel(q):
    lathe(q, "Hardware", [(-3.0, 7.5), (-3.45, 8.3), (-3.5, 9.6), (-2.8, 10.45), (2.8, 10.45), (3.5, 9.6), (3.45, 8.3), (3.0, 7.5)])
    # two staggered rows of tread blocks
    for s in (-1, 1):
        for i in range(18):
            a = 20 * i + (0 if s < 0 else 10)
            sweep(
                q,
                "Hardware",
                a - 6.5,
                a + 6.5,
                [(s * 0.2, 10.3), (s * 3.45, 10.0), (s * 3.45, 10.5), (s * 2.9, 11.2), (s * 0.5, 11.2), (s * 0.2, 10.9)],
                2,
            )
    # rim barrel, yellow lips and a black dish floor
    lathe(q, "Secondary", [(-3.25, 6.5), (-3.45, 7.0), (-3.3, 7.65), (3.3, 7.65), (3.45, 7.0), (3.25, 6.5), (1.0, 6.3), (-1.0, 6.3)])
    spun(q, "Primary", -X_ * 1.1, X_ * 1.1, [(0, 6.2), (0.1, 6.45), (0.9, 6.45), (1, 6.2)], 32)
    for s in (-1, 1):
        lathe(q, "Accent", [(s * 3.2, 7.0), (s * 3.75, 7.15), (s * 3.75, 7.7), (s * 3.2, 7.9)])
        fr = face(X_ * s * 3.72, Y_, Z_, (s, 0, 0))
        for i in range(18):
            a = TAU * i / 18
            q.bolt(fr, math.cos(a) * 7.42, math.sin(a) * 7.42, 0.02, 0.27, "Detail")
        # six heavy spokes with vent bosses between them
        for i in range(6):
            a = 60 * i
            u, v = rad(a), rad(a + 90)
            rings = []
            for r, w, x0, x1 in ((2.2, 1.15, 1.0, 3.0), (4.4, 0.7, 1.0, 2.0), (6.6, 1.35, 1.0, 2.9)):
                rings.append(
                    [
                        u * r + v * t + X_ * s * x
                        for t, x in ((-w, x0), (w, x0), (w, x1 - 0.3), (w * 0.6, x1), (-w * 0.6, x1), (-w, x1 - 0.3))
                    ]
                )
            q.loft("Secondary", F, rings, True)
            for r in (5.6, 6.2):
                q.bolt(face(X_ * s * 2.7, Y_, Z_, (s, 0, 0)), *((u.y * r, u.z * r) if s > 0 else (-u.y * r, u.z * r)), 0.05, 0.25, "Detail")
            m = rad(a + 30) * 4.6
            spun(q, "Detail", m + X_ * s * 1.0, m + X_ * s * 1.7, [(0, 1.0), (0.6, 1.0), (1, 0.75)], 14)
            spun(q, "Hardware", m + X_ * s * 1.6, m + X_ * s * 1.95, [(0, 0.55), (0.7, 0.55), (1, 0.4)], 10)
        # hub with its bolt ring
        spun(q, "Detail", X_ * s * 1.0, X_ * s * 3.2, [(0, 3.2), (0.7, 3.2), (1, 2.9)], 28)
        spun(q, "Primary", X_ * s * 3.15, X_ * s * 3.6, [(0, 2.7), (0.6, 2.7), (1, 2.35)], 24)
        hub = face(X_ * s * 3.58, Y_, Z_, (s, 0, 0))
        for i in range(10):
            a = TAU * i / 10
            q.bolt(hub, math.cos(a) * 2.05, math.sin(a) * 2.05, 0.03, 0.34, "Detail")


def holder(q):
    # square mount plate with warning edges and bolt rows
    q.slab("Primary", face(Vector((0, 0, 11.3)), X_, Y_, Z_), box(-4.8, -4.8, 4.8, 4.8, 1.0), 0.7, 0.15)
    for s in (-1, 1):
        edge(q, face(Vector((s * 4.82, 0, 11.62)), Y_ * s, Z_, (s, 0, 0)), 7.4, 0.7)
        hexrow(q, face(Vector((0, 0, 11.3)), X_, Y_, Z_), (s * 3.9, -3.6), (s * 3.9, 3.6), 5, 0.66, 0.22)
    # fender: three hinged shield plates over the top, side skirts and a ram hoop on each side
    for a0, a1 in ((40, 71), (74, 106), (109, 140)):
        sweep(q, "Primary", a0, a1, [(-4.1, 11.3), (4.1, 11.3), (4.3, 11.55), (4.0, 11.85), (-4.0, 11.85), (-4.3, 11.55)])
        for s in (-1, 1):
            sweep(q, "Secondary", a0 + 1, a1 - 1, [(s * 3.85, 9.7), (s * 4.35, 9.9), (s * 4.35, 11.5), (s * 3.85, 11.5)], 6)
            for a in (a0 + 6, (a0 + a1) / 2, a1 - 6):
                c = X_ * s * 4.33 + rad(a) * 10.45
                spun(q, "Detail", c, c + X_ * s * 0.35, [(0, 0.3), (0.7, 0.3), (1, 0.2)], 6)
    for end, a in ((-1, 140), (1, 40)):
        # striped lip at both ends of the fender
        for k in range(6):
            x = -4.2 + 1.4 * k
            c = rad(a + end * 2.5) * 11.2
            spun(
                q, "Accent" if k % 2 == 0 else "Primary", c + X_ * x, c + X_ * (x + 1.4), [(0, 0.45), (0.1, 0.6), (0.9, 0.6), (1, 0.45)], 10
            )
    for s in (-1, 1):
        pipe(q, "Hardware", [X_ * s * 4.5 + rad(a) * 10.0 for a in range(38, 143, 13)], 0.35, 8, 1)
        for a in (58, 122):
            c = X_ * s * 4.5 + rad(a) * 10.0
            spun(q, "Detail", c - rad(a + 90) * 0.5, c + rad(a + 90) * 0.5, [(0, 0.42), (0.2, 0.5), (0.8, 0.5), (1, 0.42)], 8)
        # fork arm: a slanted shield plate from the mount down to the axle
        f = face(Vector((s * 3.95, 0, 0)), Y_ * s, Z_, (s, 0, 0))
        out = [(-1.3, -1.7), (1.3, -1.7), (2.0, 4.0), (3.6, 9.2), (3.6, 11.4), (-3.6, 11.4), (-3.6, 9.2), (-2.0, 4.0)]
        q.slab("Primary", f, out, 0.5, 0.12)
        q.slab("Secondary", f @ Matrix.Translation((0, 0, 0.45)), [(-1.0, 1.8), (1.0, 1.8), (2.7, 8.8), (-2.7, 8.8)], 0.22, 0.07)
        edge(q, f @ Matrix.Translation((0, 10.1, 0)), 6.0, 1.1, 0.55)
        for k in (-1, 1):
            hexrow(q, f, (k * 0.75, 2.2), (k * 2.2, 8.3), 5, 0.67, 0.22)
        cage(q, f @ Matrix.Translation((0, 6.3, 0.62)), 2.3, 3.4, 0.3, 0.7, 0.08, 0.15)
        # axle cap, clamp and the brake hose
        spun(q, "Hardware", X_ * s * 3.9, X_ * s * 4.75, [(0, 1.6), (0.7, 1.6), (1, 1.35)], 20)
        spun(q, "Accent", X_ * s * 4.7, X_ * s * 5.0, [(0, 0.85), (0.7, 0.85), (1, 0.65)], 14)
        boltring(q, X_ * s * 4.73, Y_, Z_, 1.15, 6, 0.2)
        for k in (-1, 1):
            a, b = Vector((s * 4.45, k * 2.9, 9.0)), Vector((s * 4.45, k * 1.15, 1.2))
            m = a.lerp(b, 0.55)
            spun(q, "Hardware", a, m, [(0, 0.3), (0.08, 0.45), (0.92, 0.45), (1, 0.3)], 12)
            spun(q, "Detail", m, b, [(0, 0.25), (1, 0.25)], 10)
            spun(
                q,
                "Accent",
                m - (b - a).normalized() * 0.2,
                m + (b - a).normalized() * 0.2,
                [(0, 0.45), (0.3, 0.56), (0.7, 0.56), (1, 0.45)],
                12,
            )


def build():
    b = Remake("RiotWheel", (10, 24, 24), COL, MESHES)
    b.round = (1, 2)
    look(b, **LOOK)
    holder(b.main)
    wheel(b.node("wheel", (0, 0, 0)))
    chips(b.main, 8, 4, "Secondary", 0.35)
    return b
