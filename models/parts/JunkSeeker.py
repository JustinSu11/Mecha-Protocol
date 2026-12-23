"""Seeker of grade 1, Junk: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (-0.5, 10, 0.5)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    b = Remake("JunkSeeker", (8, 20, 8), JUNK, MESHES)
    p = b.main
    BX, BZ = -0.5, 0.5  # barrel axis
    A = lambda y: V((BX, y, BZ))

    def side(x, y, z, s=1):
        return face((x, y, z), (0, 1, 0), (0, 0, 1), (s, 0, 0))

    # barrel: two lengths of water pipe, spliced and wired, long and thin
    pipe(p, "Red", [A(-3.5), A(2.0), A(9.6)], 0.46, 10, 1)
    spun(p, "Secondary", A(-3.4), A(1.2), [(0, 0.7), (0.06, 0.82), (0.94, 0.82), (1, 0.66)], 12)
    for y, ch, r in ((1.4, "Detail", 0.78), (6.6, "Accent", 0.72), (8.3, "Detail", 0.66)):
        spun(p, ch, A(y), A(y + 0.55), ring(0.4, r, 0.55, 0.1), 12)
    spun(p, "Hardware", A(8.9), A(9.95), ring(0.3, 0.74, 1.05, 0.14), 12)
    wire(p, A(2.6), A(3.5), 0.6, 5, 0.11)
    wire(p, A(7.2), A(7.9), 0.58, 4, 0.11)
    # searching head: a lamp drum in a bent yoke, above the barrel near the front
    HZ = 2.65
    H = lambda y: V((BX, y, HZ))
    spun(p, "Primary", H(3.5), H(5.9), [(0, 0.7), (0.15, 1.05), (0.45, 1.15), (0.5, 1.28), (0.62, 1.2), (1, 1.2)], 20)
    spun(p, "Detail", H(5.7), H(6.45), ring(0.82, 1.38, 0.75, 0.14), 20)
    spun(p, "Hardware", H(5.8), H(6.35), [(0, 1.0), (0.55, 0.9), (0.85, 0.6), (1, 0.15)], 20)
    spun(p, "Hardware", H(2.9), H(3.6), [(0, 0.4), (0.4, 0.75), (1, 0.8)], 12)

    def hood(u, v):
        a = math.radians(150 - 120 * u)
        return (BX + math.cos(a) * 1.42, 4.6 + 2.0 * v, HZ + math.sin(a) * 1.42)

    torn(p, "Accent", hood, 8, 4, 0.22, jag=0.4, seed=4)
    for s in (-1, 1):
        strap(
            p,
            [V((BX + s * 1.5, 4.7, HZ)), V((BX + s * 1.55, 4.7, HZ - 1.3)), V((BX + s * 0.5, 4.7, BZ + 0.7))],
            0.7,
            (0, 1, 0),
            "Hardware" if s < 0 else "Secondary",
            0.3,
        )
        spun(p, "Detail", (BX + s * 1.15, 4.7, HZ), (BX + s * 1.82, 4.7, HZ), [(0, 0.42), (0.75, 0.42), (1, 0.28)], 6)
    spun(p, "Accent", A(4.2), A(5.2), ring(0.4, 0.86, 1.0, 0.12), 12)
    braid(p, [H(3.0), V((BX - 0.7, 1.6, HZ + 0.7)), V((BX - 0.9, -1.4, HZ + 0.2)), V((BX - 0.5, -3.6, 1.9))], 0.22)
    pipe(p, "Detail", [V((BX - 0.7, 4.0, HZ + 1.0)), V((BX - 1.2, 3.6, 3.9)), V((BX - 1.4, 2.2, 3.85))], 0.09, 5)
    # open cell block: three darts down the outer side, three along the bottom (one shared)
    CELLS = ((2.55, 0.7), (2.55, -0.9), (2.55, -2.5), (0.85, -2.5), (-0.85, -2.5))
    for k, (x, z) in enumerate(CELLS):
        c = lambda y: V((x, y, z))
        ch = ("Accent", "Secondary", "Primary", "Secondary", "Accent")[k]
        tip = ("Primary", "Accent", "Secondary", "Primary", "Detail")[k]
        y1 = 2.6 + (0.5, 0, 0.7, 0.1, 0.4)[k]
        spun(p, ch, c(-4.3), c(y1), [(0, 0.34), (0.03, 0.48), (0.97, 0.48), (1, 0.42)], 14)
        spun(p, tip, c(y1), c(y1 + 1.35), [(0, 0.55), (0.12, 0.55), (0.55, 0.38), (1, 0.05)], 14)
        spun(p, "Detail", c(y1 - 0.45), c(y1 - 0.15), ring(0.3, 0.57, 0.3, 0.06), 12)
        for d in (45, 135, 225, 315):
            o = V((math.cos(math.radians(d)), 0, math.sin(math.radians(d))))
            f = frame(c(0) + o * 0.4, (0, 1, 0), o)
            p.slab(
                "Hardware" if (k + d // 90) % 4 == 0 else tip,
                f @ Matrix.Translation((0, 0, -0.07)),
                [(-2.6, 0), (-0.8, 0), (-1.7, 0.62), (-2.8, 0.62)],
                0.14,
                0.03,
            )
    # rack: crooked end frames and bent straps
    for y, ch in ((-3.7, "Hardware"), (0.9, "Primary")):
        for q0, q1 in (((2.55, 1.45), (2.55, -3.2)), ((3.2, -2.5), (-1.6, -2.5))):
            for o in ((-0.68, 0), (0.68, 0)) if q0[0] == q1[0] else ((0, -0.68), (0, 0.68)):
                strap(
                    p,
                    [
                        V((q0[0] + o[0], y, q0[1] + o[1])),
                        V(((q0[0] + q1[0]) / 2 + o[0], y + 0.12, (q0[1] + q1[1]) / 2 + o[1])),
                        V((q1[0] + o[0], y, q1[1] + o[1])),
                    ],
                    0.55,
                    (0, 1, 0),
                    ch,
                    0.24,
                )
    for x, z, ch in ((3.3, 0.0, "Accent"), (3.3, -3.15, "Red"), (-1.5, -3.2, "Hardware")):
        strap(p, [V((x, -3.9, z)), V((x + 0.08, -1.4, z - 0.06)), V((x, 1.1, z))], 0.34, (1, 0, 1), ch, 0.24)
    weld(p, [V((3.3, 0.9, z)) for z in (1.3, 0.4, -0.6)], 0.14)
    wire(p, V((2.55, 1.0, -0.1)), V((3.3, 1.0, -0.1)), 0.4, 3, 0.09)
    # machinery behind: a dark receiver under torn covers
    p.slab("Hardware", frame((-1.9, -6.4, -0.1), (0, 1, 0), (0, 0, 1)), box(-2.9, -2.0, 3.0, 2.0, 0.6), 3.0, 0.25)
    torn(p, "Primary", flat_(side(1.22, -6.9, 0.25), 3.8, 3.0), 9, 7, 0.26, jag=0.45, seed=31)
    torn(p, "Secondary", flat_(side(1.3, -4.6, -0.9), 3.0, 2.7), 8, 6, 0.26, holes=[(0.6, 0.5, 0.18)], jag=0.5, seed=32)
    patch(p, "Accent", side(1.55, -6.0, 0.5), 1.9, 1.4, 33, 0.22)
    torn(
        p,
        "Secondary",
        flat_(face((-0.4, -6.6, 2.05), (0, 1, 0), (1, 0, 0), (0, 0, 1)), 4.4, 3.2),
        9,
        7,
        0.26,
        holes=[(0.3, 0.65, 0.15)],
        jag=0.45,
        seed=34,
    )
    patch(p, "Primary", face((-0.2, -5.2, 2.3), (0, 1, 0), (1, 0, 0), (0, 0, 1)), 2.0, 1.7, 35, -0.3)
    torn(
        p,
        "Accent",
        flat_(face((-0.3, -6.5, -2.2), (0, 1, 0), (1, 0, 0), (0, 0, -1)), 4.6, 3.1),
        9,
        7,
        0.26,
        holes=[(0.55, 0.45, 0.14)],
        jag=0.5,
        seed=36,
    )
    for y, z in ((-8.5, 1.3), (-8.4, -1.2), (-4.1, 1.5)):
        p.bolt(side(1.45, y, z), 0, 0, 0, 0.25, "Detail")
    coil(p, "Accent", V((1.9, -8.6, -2.3)), V((1.9, -4.8, -2.3)), 0.5, 8, 0.12)
    pipe(p, "Hardware", [(1.9, -8.9, -2.3), (1.9, -4.4, -2.3)], 0.32, 8, 1)
    spun(p, "Secondary", (-0.6, -8.9, 2.9), (-0.6, -3.9, 2.9), [(0, 0.45), (0.08, 0.82), (0.92, 0.82), (1, 0.45)], 14)
    for y in (-7.8, -5.2):
        spun(p, "Detail", (-0.6, y, 2.9), (-0.6, y + 0.35, 2.9), ring(0.7, 0.97, 0.35, 0.08), 14)
    braid(p, [(-0.6, -3.9, 2.9), (-0.5, -2.8, 2.7), (-0.5, -2.6, 1.6), A(-2.2)], 0.24)
    braid(p, [(-1.0, -9.0, 0.6), (-0.6, -9.55, -0.9), (1.0, -9.4, -2.0), (1.9, -8.9, -2.3)], 0.26)
    braid(p, [(0.6, -9.3, -1.0), (2.6, -9.2, -0.6), (2.9, -6.6, 1.9), (2.5, -3.2, 1.6)], 0.22)
    bp = face((0.1, -9.55, 0.2), (1, 0, 0.12), (-0.12, 0, 1), (0, -1, 0))
    torn(p, "Accent", flat_(bp, 3.6, 3.8), 8, 8, 0.3, holes=[(0.3, 0.7, 0.14)], jag=0.55, seed=41)
    for x, y in ((-1.3, -1.4), (1.3, -1.3), (1.2, 1.4)):
        p.bolt(bp, x, y, 0.18, 0.24, "Detail")
    for y, z, s in ((-8.3, -0.6, 0.5), (-4.0, 0.9, 0.42)):
        p.piston((-2.9, y, z), (-0.9, y + 0.9, z - 1.3), s * 0.8)
    # bearing to the mech
    lug(p, (-3.6, -5.6, 0), (-2.0, -5.6, 0), 2.1)
    strap(p, [(-2.3, -5.6, 1.5), (-1.5, -5.6, 2.35), (0.6, -5.6, 2.35)], 0.9, (0, 1, 0), "Primary", 0.3)
    strap(p, [(-2.3, -5.6, -1.5), (-1.6, -5.6, -2.3), (0.6, -5.6, -2.35)], 0.9, (0, 1, 0), "Red", 0.3)

    def rs(f, w, h, seed, ru=0.3):
        rust(p, flat_(f, w, h), 0.5, 0.5, ru, 0.28, seed, lift=0.2)

    for k, (y, z) in enumerate(((-7.9, -0.9), (-5.0, 1.1), (-4.0, -1.4))):
        rs(side(1.3, y, z), 1.9, 1.6, 40 + k)
    rs(face((0.7, -7.8, 2.1), (0, 1, 0), (1, 0, 0), (0, 0, 1)), 1.8, 1.6, 50)
    rs(face((-1.4, -5.0, -2.25), (0, 1, 0), (1, 0, 0), (0, 0, -1)), 1.8, 1.6, 51)
    rs(bp, 3.6, 3.8, 52, 0.18)
    for k, (deg, y) in enumerate(((20, 5.0), (80, 4.4), (200, 5.2))):
        rust(
            p,
            lambda u, v: tuple(
                H(y - 0.6 + 1.2 * v) + V((math.cos(math.radians(deg - 30 + 60 * u)), 0, math.sin(math.radians(deg - 30 + 60 * u)))) * 1.24
            ),
            0.5,
            0.5,
            0.25,
            0.3,
            60 + k,
            lift=0.14,
        )
    chips(p, 18, 3, "Primary", 0.6)
    chips(p, 18, 5, "Secondary", 0.6)
    chips(p, 10, 6, "Accent", 0.5)
    junk_look(b)
    return b
