"""Riot hover pad. A black duct with four white shield segments and striped lips, a caged five-blade fan, ram bars under it and
a square mount plate on four arms. It blows down. y is forward."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary",))],
    "Accent": [("main", ("Accent",))],
    "Hardware": [("main", ("Hardware",))],
    "Detail": [("main", ("Detail",))],
    "Hardware.Fan": [("fan", None)],
}

X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def rad(a):
    a = math.radians(a)
    return Vector((math.cos(a), math.sin(a), 0))


def lathe(q, ch, prof, n=48):
    """A ring around z from (radius, z) points."""
    q.loft(ch, F, [[rad(360 * i / n) * r + Z_ * z for i in range(n)] for r, z in prof + prof[:1]], False)


def sweep(q, ch, a0, a1, prof, n=10):
    q.loft(ch, F, [[rad(a0 + (a1 - a0) * k / n) * r + Z_ * z for r, z in prof] for k in range(n + 1)], True)


def duct(p):
    lathe(p, "Hardware", [(7.1, -2.9), (7.5, -3.4), (8.7, -3.4), (8.9, -2.8), (8.9, 0.6), (8.4, 1.2), (7.4, 1.2), (7.1, 0.7)])
    lathe(p, "Detail", [(7.0, -3.3), (7.55, -3.75), (8.1, -3.3), (7.55, -3.2)])
    for k in range(4):
        a = 90 * k
        # white shield segment with a black raised band, bolt rows and a striped lip
        sweep(p, "Secondary", a - 34, a + 34, [(8.7, -2.2), (9.7, -1.7), (9.8, 0.4), (9.2, 1.3), (8.3, 1.7), (8.3, 1.1), (8.7, 0.5)])
        sweep(p, "Primary", a - 25, a + 25, [(9.55, -1.1), (9.82, -0.9), (9.82, 0.2), (9.55, 0.4)])
        # a steel mesh over the opening, and hex bolts around it
        for d in range(-21, 22, 7):
            pipe(p, "Detail", [rad(a + d) * 9.88 - Z_ * 1.15, rad(a + d) * 9.88 + Z_ * 0.45], 0.11, 5, 1)
        for z in (-1.15, -0.35, 0.45):
            pipe(p, "Detail", [rad(a - 23 + 46 * j / 8) * 9.88 + Z_ * z for j in range(9)], 0.11, 5, 1)
        for d in (-30, 30):
            for z in (-1.3, 0.55):
                c = rad(a + d) * 9.65 + Z_ * z
                spun(p, "Detail", c, c + rad(a + d) * 0.32, [(0, 0.3), (0.75, 0.3), (1, 0.2)], 6)
        for j in range(8):
            a0 = a - 34 + 8.5 * j
            sweep(p, "Accent" if j % 2 == 0 else "Primary", a0, a0 + 8.4, [(8.7, -3.2), (9.55, -2.9), (9.75, -1.8), (8.7, -2.2)], 2)
        for d in (-20, -10, 0, 10, 20):
            c = rad(a + d) * 9.0 + Z_ * 1.35
            spun(p, "Detail", c - Z_ * 0.2, c + (rad(a + d) * 0.45 + Z_ * 0.55) * 0.7, [(0, 0.34), (0.75, 0.34), (1, 0.22)], 6)
        for d in (-29, 29):
            # hinge at the top of the plate
            h = rad(a + d * 0.6) * 8.5 + Z_ * 1.75
            t = rad(a + d * 0.6 + 90)
            spun(p, "Hardware", h - t * 0.9, h + t * 0.9, [(0, 0.3), (0.1, 0.42), (0.9, 0.42), (1, 0.3)], 10)
            spun(p, "Detail", h - t * 0.32, h + t * 0.32, [(0, 0.46), (1, 0.46)], 10)
        # in the gap: a clamp bracket that holds the arm
        g = a + 45
        sweep(p, "Primary", g - 8, g + 8, [(8.6, -2.6), (9.4, -2.2), (9.4, 0.8), (8.6, 1.5)], 3)
        for z in (-1.6, 0.2):
            c = rad(g) * 9.35 + Z_ * z
            spun(p, "Detail", c, c + rad(g) * 0.45, [(0, 0.45), (0.7, 0.45), (1, 0.3)], 6)
        # arm to the middle
        u, v = rad(g), rad(g + 90)
        rings = []
        for r, w, z0, z1 in ((2.6, 1.0, 1.7, 3.2), (7.4, 0.7, 1.0, 2.2), (8.6, 0.9, 0.6, 1.7)):
            rings.append(
                [u * r + v * s + Z_ * z for s, z in ((-w, z0), (w, z0), (w, z1 - 0.3), (w - 0.3, z1), (-w + 0.3, z1), (-w, z1 - 0.3))]
            )
        p.loft("Secondary", F, rings, True)
        pipe(p, "Detail", [u * 3.0 + Z_ * 1.2, u * 6.0 + Z_ * 0.2, u * 7.3 + Z_ * 0.2], 0.34, 8, 1)
        # mesh over the fan between two arms
        inner = 3.4
        for r in (4.6, 6.0):
            pipe(p, "Detail", [rad(a - 45 + 90 * j / 9) * r + Z_ * 0.75 for j in range(10)], 0.13, 5, 1)
        for d in (-28, -14, 0, 14, 28):
            pipe(p, "Detail", [rad(a + d) * inner + Z_ * 0.95, rad(a + d) * 7.3 + Z_ * 0.95], 0.12, 5, 1)
        pipe(p, "Hardware", [rad(a - 45 + 90 * j / 9) * inner + Z_ * 0.85 for j in range(10)], 0.3, 8, 1)


def middle(p):
    spun(p, "Hardware", (0, 0, 0.4), (0, 0, 2.9), [(0, 2.2), (0.2, 3.0), (0.85, 3.0), (1, 2.6)], 24)
    p.slab("Primary", face(Vector((0, 0, 2.8)), X_, Y_, Z_), box(-4.0, -4.0, 4.0, 4.0, 1.0), 1.0, 0.18)
    for s in (-1, 1):
        edge(p, face(Vector((s * 4.02, 0, 3.3)), Y_ * s, Z_, (s, 0, 0)), 5.8, 0.75)
        edge(p, face(Vector((0, s * 4.02, 3.3)), X_ * -s, Z_, (0, s, 0)), 5.8, 0.75)
        hexrow(p, face(Vector((0, 0, 2.8)), X_, Y_, Z_), (s * 3.1, -3.0), (s * 3.1, 3.0), 5, 0.96, 0.26)
        hexrow(p, face(Vector((0, 0, 2.8)), X_, Y_, Z_), (-1.6, s * 3.1), (1.6, s * 3.1), 3, 0.96, 0.26)
    # two hoses over the top, from the plate to the duct
    for s in (-1, 1):
        pts = [
            Vector((s * 3.6, s * 1.0, 2.9)),
            Vector((s * 6.0, s * 1.6, 3.3)),
            Vector((s * 8.0, s * 1.2, 2.7)),
            Vector((s * 8.1, s * 0.8, 1.2)),
        ]
        pipe(p, "Hardware", pts, 0.55, 10, 4)
        for e, d in ((pts[0], pts[1] - pts[0]), (pts[3], pts[2] - pts[3])):
            d.normalize()
            spun(p, "Accent", e, e + d * 0.9, [(0, 0.75), (0.2, 0.85), (0.8, 0.85), (1, 0.65)], 14)
            spun(p, "Detail", e + d * 0.85, e + d * 1.3, [(0, 0.68), (1, 0.62)], 12)


def under(p):
    # motor on struts, and two striped ram bars with cross tubes under the fan
    spun(p, "Primary", (0, 0, -1.0), (0, 0, 0.6), [(0, 1.8), (0.3, 2.2), (1, 2.2)], 20)
    for s in (-1, 1):
        x = s * 3.4
        rambar(p, [(x, -7.3, -2.8), (x, -5.2, -3.55), (x, 5.2, -3.55), (x, 7.3, -2.8)], 0.42, (1,))
        pipe(p, "Hardware", [(-7.3, s * 3.4, -3.0), (7.3, s * 3.4, -3.0)], 0.34, 8, 1)
        for k in (-1, 1):
            clampblock(p, (x, k * 3.4, -3.3), Y_, 0.42)
    for y in (-1.15, 1.15):
        pipe(p, "Detail", [(-7.6, y, -3.0), (7.6, y, -3.0)], 0.16, 6, 1)


def fan(q):
    spun(q, "Detail", (0, 0, -2.6), (0, 0, -1.0), [(0, 0.9), (0.3, 1.9), (1, 1.9)], 20)
    for i in range(5):
        a = 72 * i
        rings = []
        for r, w, t, z in ((1.7, 0.75, 0.6, -1.7), (4.2, 1.45, 0.5, -1.75), (6.75, 1.75, 0.38, -1.8)):
            u, v = rad(a + (r - 1.7) * 2.5), rad(a + (r - 1.7) * 2.5 + 90)
            rings.append(
                [
                    u * r + v * s + Z_ * (z + h)
                    for s, h in ((-w, t), (-w * 0.7, t + 0.2), (w, -t + 0.2), (w, -t - 0.1), (w * 0.7, -t - 0.2), (-w, t - 0.3))
                ]
            )
        q.loft("Detail", F, rings, True)
        c = rad(a + 36) * 1.2 - Z_ * 2.4
        spun(q, "Hardware", c, c - Z_ * 0.3, [(0, 0.28), (1, 0.2)], 6)


def build():
    b = Remake("RiotHoverPad", (20, 20, 8), COL, MESHES)
    b.round = (0, 1)
    look(b, **LOOK)
    p = b.main
    duct(p)
    middle(p)
    under(p)
    fan(b.node("fan", (0, 0, 0)))
    chips(p, 10, 4, "Secondary", 0.45)
    return b
