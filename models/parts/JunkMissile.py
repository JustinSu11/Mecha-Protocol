"""Missile of grade 1, Junk: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (1.9, 12, 1.5)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    b = Remake("JunkMissile", (16, 24, 14), JUNK, MESHES)
    p = b.main
    MX, MZ, R = 1.9, 1.5, 2.25

    def cyl(a0, a1, y0, y1, r, cx=MX, cz=MZ, wob=0.0):  # angle 0 = +x, 90 = up
        def P(u, v):
            a = math.radians(a0 + (a1 - a0) * u)
            rr_ = r + wob * math.sin(u * 7 + v * 9)
            return (cx + math.cos(a) * rr_, y0 + (y1 - y0) * v, cz + math.sin(a) * rr_)

        return lambda u, v: P(1 - u, v)

    at = lambda deg, y, r=R: V((MX + math.cos(math.radians(deg)) * r, y, MZ + math.sin(math.radians(deg)) * r))
    A = lambda y: V((MX, y, MZ))
    # dark inner tank, seen through the holes and the missing plate
    spun(p, "Hardware", A(-9), A(6.5), [(0, 1.0), (0.05, 1.6), (0.95, 1.6), (1, 1.2)])
    for y in (-2.6, -1.4, -0.2, 1.0, 2.2):
        spun(p, "Detail", A(y), A(y + 0.35), ring(1.4, 1.9, 0.35, 0.08))
    braid(p, [at(20, -3, 1.9), at(55, -1.2, 2.05), at(15, 0.6, 2.0), at(50, 2.8, 1.85)], 0.2)
    coil(p, "Accent", at(-20, -2.5, 1.75), at(-20, 2.5, 1.75), 0.3, 9, 0.09)
    # body: rolled sheets of different origin. One plate is gone on the outer side
    torn(p, "Secondary", cyl(75, 385, -9.2, -3.2, R, wob=0.04), 26, 6, 0.24, holes=[(0.72, 0.45, 0.11)], jag=0.3, seed=3)
    torn(p, "Secondary", cyl(70, 318, -2.9, 2.9, R + 0.03, wob=0.05), 20, 8, 0.24, holes=[(0.62, 0.7, 0.1)], jag=0.55, seed=8)
    torn(p, "Primary", cyl(-42, 6, -2.9, -0.6, R - 0.05), 5, 4, 0.22, jag=0.6, seed=5)
    torn(p, "Secondary", cyl(0, 360, 3.1, 6.6, R + 0.02, wob=0.03), 30, 4, 0.26, jag=0.25, seed=4)
    # old yellow band, dented warhead of rust orange, welded on crooked
    torn(p, "Accent", cyl(0, 360, 5.6, 7.1, R + 0.22), 30, 2, 0.3, jag=0.3, seed=12)
    spun(
        p,
        "Primary",
        A(6.9),
        A(12.0),
        [(0, 2.3), (0.08, 2.38), (0.3, 2.2), (0.34, 1.95), (0.38, 2.08), (0.6, 1.65), (0.82, 0.95), (0.95, 0.45), (1, 0.15)],
        24,
    )
    spun(p, "Hardware", A(11.4), A(12.0), [(0, 0.6), (0.6, 0.35), (1, 0.08)], 10)
    weld(p, [at(d, 7.0 + 0.12 * math.sin(d / 25), R + 0.2) for d in range(0, 361, 30)], 0.2)
    patch(p, "Accent", face(at(35, 8.6, 2.05), (0, 1, 0), at(125, 0, 1) - A(0), at(35, 0, 1) - A(0)), 2.0, 1.5, 21, 0.2)
    patch(p, "Primary", face(at(8, -6.0, R + 0.14), (0, 1, 0), (0, 0, 1), (1, 0, 0.12)), 2.7, 2.1, 7, -0.2)
    patch(p, "Accent", face(at(112, 1.0, R + 0.14), (0, 1, 0), at(202, 0, 1) - A(0), at(112, 0, 1) - A(0)), 2.6, 1.8, 9, 0.25)
    for y in (-9.0, -3.1, 3.0):
        weld(p, [at(d, y + 0.15 * math.sin(d / 33), R + 0.08) for d in range(80, 381, 30)], 0.16)
    # tail: a crimped dirty nozzle
    spun(p, "Hardware", A(-10.8), A(-8.9), [(0, 1.45), (0.1, 1.55), (0.4, 1.15), (1, 1.7)], 20)
    spun(p, "Red", A(-10.9), A(-10.4), ring(1.2, 1.65, 0.5, 0.1), 14)

    # fins: no two alike
    def fin(deg, ch, pts, seed, t=0.3):
        e = at(deg, 0, 1) - A(0)
        o = A(0) + e * (R - 0.2)
        f = frame(o, (0, 1, 0), e)
        p.slab(ch, f @ Matrix.Translation((0, 0, -t / 2)), pts, t, 0.07)
        weld(p, [V((o.x, y, o.z)) + e * 0.3 for y in (pts[0][0], (pts[0][0] + pts[1][0]) / 2, pts[1][0])], 0.2)
        for s in (1, -1):
            fs = f @ Matrix.Translation((0, 0, s * t / 2))
            ys = sum(q[0] for q in pts) / len(pts)
            if s < 0:
                fs = frame(fs @ V((0, 0, 0)), (0, -1, 0), e)
                ys = -ys
            for x, y in ((-0.7, 0.7), (0.8, 0.9)):
                p.bolt(fs, ys + x, y, 0, 0.2, "Detail")

    fin(45, "Primary", [(-9.4, 0), (-4.2, 0), (-7.2, 2.9), (-8.2, 2.5), (-8.6, 3.0), (-10.4, 2.8)], 1)
    fin(135, "Accent", [(-9.6, 0), (-5.2, 0), (-7.6, 2.5), (-10.0, 2.5)], 2, 0.36)
    fin(225, "Primary", [(-9.4, 0), (-4.4, 0), (-7.0, 2.4), (-7.9, 1.4), (-8.4, 2.6), (-10.2, 2.7)], 3)
    fin(315, "Primary", [(-9.3, 0), (-4.0, 0), (-7.6, 3.0), (-10.5, 2.9)], 4)
    # holding rings: dark bands, one split and tied with wire
    for y, a0, a1 in ((-3.9, 0, 360), (4.2, 60, 395)):
        torn(p, "Hardware", cyl(a0, a1, y - 0.65, y + 0.65, R + 0.42), 30, 2, 0.4, jag=0.12, seed=int(y + 20))
        for d in (60, 120, 200):
            p.bolt(face(at(d, y, R + 0.62), (0, 1, 0), at(d + 90, 0, 1) - A(0), at(d, 0, 1) - A(0)), 0, 0, 0, 0.25, "Detail")
        for d in (232, 310):
            strap(p, [at(d, y, R + 0.6), V((MX + math.cos(math.radians(d)) * 1.8, y, -1.7))], 1.0, (0, 1, 0), "Red", 0.4)
    wire(p, at(32, 4.2, R + 0.7), at(62, 4.2, R + 0.7), 0.65, 4, 0.12)
    # rail: two bent girders with rungs, the front end wired
    for x, z, ch in ((0.2, -2.0, "Primary"), (3.6, -2.0, "Red")):
        pipe(p, ch, [(x, -10, z), (x, -2, z - 0.1), (x, 4, z), (x + 0.1, 8.6, z - 0.45)], 0.55, 6)
        for y in (-10, 8.6):
            spun(
                p,
                "Hardware",
                (x + (0.1 if y > 0 else 0), y - 0.25, z - (0.45 if y > 0 else 0)),
                (x + (0.1 if y > 0 else 0), y + 0.3, z - (0.45 if y > 0 else 0)),
                [(0, 0.5), (0.2, 0.75), (0.8, 0.75), (1, 0.5)],
                8,
            )
    for y in (-9, -6.2, -1.8, 1.2, 6.4):
        pipe(p, "Hardware", [(0.2, y, -2.15), (1.9, y + 0.2, -2.4), (3.6, y - 0.15, -2.15)], 0.28, 6)
    wire(p, (3.62, 5.2, -2.05), (3.66, 7.0, -2.2), 0.75, 6, 0.13)
    # machinery box behind and below, covered in crooked plates
    core = frame((-0.3, -5.0, -4.3), (0, 1, 0), (0, 0, 1))
    p.slab("Hardware", frame((-2.8, -5.2, -4.4), (0, 1, 0), (0, 0, 1)), box(-4.3, -1.7, 4.3, 1.9, 0.7), 4.6, 0.3)
    torn(p, "Primary", flat_(face((2.05, -6.8, -4.3), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 4.8, 3.6), 10, 7, 0.3, jag=0.45, seed=31)
    torn(
        p,
        "Secondary",
        flat_(face((2.2, -2.2, -4.55), (0, 1, 0.12), (0, -0.12, 1), (1, 0, 0)), 4.4, 2.9),
        9,
        6,
        0.3,
        holes=[(0.66, 0.5, 0.17)],
        jag=0.5,
        seed=32,
    )
    weld(p, [(2.35, -4.4, -5.8), (2.4, -4.3, -4.5), (2.3, -4.5, -3.1)], 0.22)
    for y, z in ((-8.6, -3.1), (-8.5, -5.5), (-5.0, -3.0), (-1.0, -3.6), (-0.9, -5.5)):
        p.bolt(face((2.38, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 0, 0, 0, 0.27, "Detail")
    patch(p, "Accent", face((2.4, -6.6, -4.5), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 2.2, 1.6, 33, 0.2)
    torn(p, "Secondary", flat_(face((-0.4, -7.4, -6.35), (1, 0, 0), (0, 1, 0), (0, 0, -1)), 4.6, 3.6), 9, 7, 0.3, jag=0.5, seed=34)
    torn(
        p,
        "Accent",
        flat_(face((-0.2, -3.2, -6.55), (1, 0.1, 0), (-0.1, 1, 0), (0, 0, -1)), 4.2, 3.4),
        8,
        7,
        0.28,
        holes=[(0.35, 0.6, 0.16)],
        jag=0.5,
        seed=35,
    )
    braid(p, [(1.2, -9.4, -5.6), (3.2, -10.6, -4.6), (3.0, -10.4, -2.6), (MX, -9.8, -0.4)], 0.25)
    braid(p, [(1.4, -1.0, -4.8), (3.6, 0.8, -5.6), (3.8, 2.4, -3.6), (2.4, 2.0, -2.3)], 0.25)
    spun(p, "Secondary", (0.6, 0.2, -4.7), (0.6, 4.8, -4.7), [(0, 0.7), (0.08, 1.25), (0.92, 1.25), (1, 0.7)], 16)
    for y in (1.0, 3.6):
        spun(p, "Detail", (0.6, y, -4.7), (0.6, y + 0.4, -4.7), ring(1.1, 1.4, 0.4, 0.08), 16)
        pipe(p, "Red", [(0.6, y + 0.2, -3.4), (0.8, y + 0.2, -2.3)], 0.3, 6)
    wire(p, (0.6, 2.0, -4.7), (0.6, 2.9, -4.7), 1.35, 4, 0.1)
    # blast plate at the back: a torn old-yellow road sheet, leaning, braced by one strap
    bp = face((1.2, -11.2, -1.2), (1, 0, 0.08), (-0.08, -0.12, 1), (0, -1, 0))
    torn(p, "Accent", flat_(bp, 7.2, 6.4), 14, 13, 0.34, holes=[(0.22, 0.72, 0.1), (0.8, 0.2, 0.08)], jag=0.6, seed=41)
    patch(p, "Primary", bp @ Matrix.Translation((1.5, 1.3, 0.24)), 2.8, 2.2, 42, -0.3)
    for x in (-2.4, 2.6):
        pipe(p, "Hardware", [bp @ V((x, -1.6, -0.25)), (0.2 + x * 0.5, -9.0, -3.4)], 0.34, 6)
    for x, y in ((-3, -2.6), (3, -2.7), (-2.9, 0.2)):
        p.bolt(bp, x, y, 0.2, 0.28, "Detail")
    # arm to the mech
    lug(p, (-7.6, -4.4, -3.4), (-5.2, -4.4, -3.4), 2.5)
    for y, z in ((-6.0, -2.4), (-2.8, -4.6)):
        pipe(p, "Hardware", [(-5.6, -4.4, -3.4), (-4.0, y, z), (-2.6, y, z)], 0.65, 8)
    strap(p, [(-5.4, -4.4, -1.2), (-4.0, -4.4, -1.6), (-2.6, -4.4, -2.3)], 1.6, (0, 1, 0), "Primary", 0.4)
    piston = p.piston((-5.4, -3.0, -4.4), (-2.6, 0.2, -5.2), 0.5)
    braid(p, [(-5.0, -5.8, -3.6), (-4.4, -8.0, -5.0), (-2.6, -8.2, -4.4)], 0.22)
    for k, (deg, y) in enumerate(
        (
            (95, -7.5),
            (20, -8.2),
            (-25, -4.6),
            (100, 4.6),
            (10, 5.2),
            (55, -5.0),
            (150, -1),
            (200, 4.5),
            (-35, 4.3),
            (48, 9.4),
            (-20, 8.0),
            (130, 9.0),
        )
    ):
        rr_ = R + 0.02 if y < 6.9 else (2.05 if y < 9 else 1.85)
        rust(p, cyl(deg - 30, deg + 30, y - 1.2, y + 1.2, rr_), 0.5, 0.5, 0.25 + 0.1 * (k % 3), 0.3, k)
    for k, (y, z) in enumerate(((-7.8, -5.2), (-5.4, -3.2), (-1.4, -5.6), (-3.8, -5.9))):
        rust(p, flat_(face((2.3, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 2.4, 2.0), 0.5, 0.5, 0.3, 0.28, 40 + k)
    rust(p, flat_(bp, 7.2, 6.4), 0.72, 0.3, 0.14, 0.16, 50, lift=0.24)
    rust(p, flat_(bp, 7.2, 6.4), 0.3, 0.25, 0.12, 0.1, 51, lift=0.24)
    chips(p, 30, 3, "Primary", 0.9)
    chips(p, 30, 5, "Secondary", 0.9)
    chips(p, 14, 6, "Accent", 0.8)
    junk_look(b)
    return b
