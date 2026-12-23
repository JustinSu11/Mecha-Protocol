"""Junk hover pad, "Leaf Blower". A giant backpack leaf blower laid flat: an orange plastic scroll housing with its intake down, so
that the fan shows from below, a two-stroke engine beside it, a pull cord, a ribbed blow tube that bends down, and the carry frame
with its straps on top as the mount. Dead leaves whirl around its underside."""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#f2660f",
    Accent="#1f9c94",
    Hardware="#1c1a1b",
    Detail="#c9ccc8",
    Ivory="#e8dcb4",
    Red="#c8241c",
    Copper="#a8521d",
)
MESHES = {
    "Detail.Fan": [("fan", ("Detail",))],
    "Copper.HaloA": [("leaves", ("Copper",))],
    "Primary": [("*", ("Primary", "Red", "Accent", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb030"
PLAIN = 9000
# The middle of the housing and of its fan
S = Vector((-2.0, 1.0, 0))


def pol(a, r, z, c=None):
    return (c or Vector((0, 0, 0))) + Vector((math.cos(a) * r, math.sin(a) * r, z))


def wall(a):
    """How far out the scroll housing reaches at an angle: it grows all the way round to where the tube leaves."""
    return 5.7 + 1.55 * ((a % TAU) / TAU)


def embers(at, _normal):
    d = Vector(at) - S
    return [(0.55, 0.13, 0.0), (1.0, 0.42, 0.02), (1.0, 0.8, 0.25)], flicker(at, 0.8) * 1.1 - 0.25 * (d.length - 4)


SHADES = {"Glow": lit(GLOW, lambda at: ([(0.5, 0.12, 0.0), (1.0, 0.45, 0.03), (1.0, 0.82, 0.3)], flicker(at, 0.9)))}


def build():
    b = Remake("JunkHoverPad", (20, 20, 8), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    zz = Vector(Z)
    zup = lambda at: frame(at, X, Y)

    # the scroll housing: two stamped halves with a seam flange, open in the middle
    n = 64
    rows = []
    for i in range(n + 1):
        a = TAU * i / n * 0.999
        r = wall(a)
        sec = [
            (4.75, -2.7),
            (5.25, -2.95),
            (r - 0.55, -2.7),
            (r, -2.1),
            (r, -1.25),
            (r + 0.3, -1.2),
            (r + 0.3, -0.75),
            (r, -0.7),
            (r, -0.05),
            (r - 0.65, 0.55),
            (4.75, 0.8),
        ]
        rows.append([tuple(pol(a, q, z, S)) for q, z in sec])
    p.loft("Primary", FLAT, rows)
    # screw bosses on the seam
    for i in range(9):
        a = TAU * (i + 0.6) / 9.6
        c = pol(a, wall(a) + 0.28, 0, S)
        spun(p, "Primary", c - zz * 1.55, c - zz * 0.45, [(0, 0.3), (0.2, 0.48), (0.8, 0.48), (1, 0.3)], 10)
        p.bolt(zup(c - zz * 0.45), 0, 0, 0, 0.24)
    # moulded ribs over the top half
    for i in range(10):
        a = TAU * i / 10 + 0.25
        p.bent(
            "Primary",
            [pol(a, 2.9, 1.05, S), pol(a, 4.6, 0.9, S), pol(a, wall(a) - 0.65, 0.6, S), pol(a, wall(a) - 0.05, 0.0, S)],
            [0.45] * 4,
            0.28,
            pol(a + math.pi / 2, 1, 0),
            0.07,
        )
    # the intake: a black lip, a wire guard of two thin rings and six spokes, and the back wall behind the fan
    for r, z, t in ((4.95, -2.98, 0.32), (3.1, -3.5, 0.09)):
        pipe(p, "Hardware", [pol(TAU * i / 48, r, z, S) for i in range(49)], t, 8, 1)
    for i in range(6):
        a = TAU * i / 6 + 0.2
        pipe(p, "Hardware", [pol(a, 0.45, -3.75, S), pol(a, 3.1, -3.5, S), pol(a, 4.95, -3.0, S)], 0.1, 6, 3)
    spun(p, "Hardware", pol(0, 0, -3.65, S), pol(0, 0, -3.9, S), [(0, 0.7), (0.6, 0.6), (1, 0.3)], 14)
    spun(p, "Hardware", pol(0, 0, -0.2, S), pol(0, 0, 0.75, S), [(0, 4.85), (1, 4.85)], 36)
    # the hot shine deep in the intake, between the blades
    g = b.node("heat", (0, 0, 0), None, 0)
    g.loft(
        "Glow",
        FLAT,
        [[tuple(pol(TAU * i / 48, r, z, S)) for i in range(48)] for r, z in ((3.0, -0.3), (4.7, -0.55), (4.7, -0.25), (3.0, -0.1))],
        False,
    )
    # the fan: ten swept blades on a hub
    fan = b.node("fan", tuple(S + zz * -2.0), None, 0.02)
    spun(fan, "Detail", (0, 0, 0.9), (0, 0, -1.35), [(0, 1.7), (0.35, 1.7), (0.55, 1.25), (0.85, 0.8), (1, 0.25)], 20)
    for i in range(10):
        a = TAU * i / 10
        pts, turn, wide = [], [], []
        for k in range(6):
            u = k / 5
            q = a + 0.6 * u**1.4
            pts.append(pol(q, 1.4 + 3.2 * u, -0.45 + 0.1 * u))
            tang = pol(q + math.pi / 2, 1, 0)
            turn.append((tang * 0.8 + zz * 0.6).normalized())
            wide.append(0.85 + 0.75 * u)
        fan.bent("Detail", pts, wide, 0.14, turn, 0.04)

    # the recoil starter on top, with its pull cord and T handle
    spun(p, "Hardware", pol(0, 0, 0.75, S), pol(0, 0, 1.95, S), [(0, 3.0), (0.3, 3.0), (0.55, 2.6), (1, 2.3)], 32)
    for i in range(14):
        a = TAU * i / 14
        p.slab("Primary", frame(pol(a, 1.75, 1.96, S), pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)), box(-0.5, -0.14, 0.55, 0.14, 0.06), 0.14, 0.03)
    spun(p, "Primary", pol(0, 0, 1.9, S), pol(0, 0, 2.45, S), [(0, 0.95), (0.6, 0.85), (1, 0.45)], 18)
    boltring(p, pol(0, 0, 1.3, S), X, Y, 2.85, 5, 0.22, 0.4)
    cord = [pol(2.7, 2.6, 1.5, S), pol(2.6, 4.6, 1.9, S), pol(2.55, 6.7, 1.6, S), pol(2.55, 7.6, 0.7, S)]
    pipe(p, "Detail", cord, 0.13, 6, 4)
    h = cord[-1]
    side = pol(2.55 + math.pi / 2, 1, 0)
    pipe(p, "Red", [h - side * 1.05, h - side * 0.4 - zz * 0.15, h + side * 0.4 - zz * 0.15, h + side * 1.05], 0.34, 8, 3)

    # the blow tube: an elbow off the housing, then ribbed black hose that bends down into a flat orange nozzle
    way = [
        Vector((4.0, -0.4, -1.15)),
        Vector((4.5, 2.8, -1.15)),
        Vector((5.0, 6.0, -1.2)),
        Vector((6.2, 7.6, -1.4)),
        Vector((7.6, 7.6, -1.9)),
        Vector((8.1, 7.3, -2.8)),
    ]
    pipe(p, "Primary", [Vector((3.6, -2.6, -1.15)), way[0], way[1]], 1.55, 16, 3)
    pipe(p, "Hardware", way[1:], lambda u: 1.32 + 0.24 * max(0, math.sin(u * TAU * 11)) ** 0.5, 14, 14)
    for at, ahead in ((way[1], way[2] - way[0]), (way[4], way[5] - way[3])):
        t = ahead.normalized()
        spun(p, "Detail", at - t * 0.35, at + t * 0.35, ring(1.45, 1.85, 0.7, 0.12), 20)
        p.bolt(frame(at + zz * 1.95, X, Y), 0, 0, 0, 0.28)
    n0 = way[-1]
    spun(p, "Primary", n0 + zz * 0.4, n0 - zz * 1.15, [(0, 1.5), (0.15, 1.75), (0.5, 1.5), (0.85, 1.8), (1, 1.65), (1, 1.3), (0.8, 1.2)], 20)
    spun(p, "Hardware", n0 - zz * 0.5, n0 - zz * 0.8, [(0, 1.3), (1, 1.3)], 16)
    # the throttle grip on the tube, with its cable back to the engine
    spun(p, "Hardware", (5.0, 5.0, 0.2), (5.0, 5.0, 1.5), [(0, 0.45), (0.2, 0.55), (1, 0.45)], 10)
    pipe(p, "Hardware", [(5.0, 3.8, 1.6), (5.0, 5.2, 1.85), (5.0, 6.2, 1.4)], 0.42, 8, 3)
    p.slab("Red", zup(Vector((5.0, 5.3, 2.15))), box(-0.22, -0.45, 0.22, 0.45, 0.12), 0.35, 0.06)
    braid(p, [Vector((5.0, 4.0, 1.5)), Vector((6.3, 2.4, 1.8)), Vector((7.0, 0.2, 1.4)), Vector((6.6, -2.0, 1.0))], 0.16, "Hardware")

    # the two-stroke engine: crankcase, a finned cylinder, spark plug and lead
    e = Vector((6.1, -5.0, 0))
    ez = lambda z: e + zz * z
    spun(p, "Hardware", ez(-2.8), ez(-0.9), [(0, 1.9), (0.15, 2.3), (0.85, 2.3), (1, 1.9)], 24)
    boltring(p, ez(-0.9), X, Y, 1.95, 6, 0.24)
    for k in range(6):
        r = 2.55 - 0.1 * k
        p.slab("Detail", zup(ez(-0.8 + 0.42 * k)), box(-r, -r, r, r, 0.85), 0.17, 0.05)
    spun(p, "Hardware", ez(-0.9), ez(1.75), [(0, 1.45), (1, 1.45)], 16)
    spun(p, "Primary", ez(1.75), ez(2.45), [(0, 1.9), (0.4, 1.9), (1, 1.25)], 20)
    spun(p, "Ivory", ez(2.4), ez(3.15), [(0, 0.45), (0.3, 0.55), (0.4, 0.35), (0.6, 0.48), (0.7, 0.3), (1, 0.3)], 10)
    spun(p, "Hardware", ez(3.1), ez(3.55), [(0, 0.55), (1, 0.45)], 10)
    pipe(p, "Red", [ez(3.45), ez(3.7) + Vector((-0.9, 0.5, 0)), Vector((4.2, -3.6, 2.4)), Vector((2.0, -2.0, 1.4))], 0.2, 8, 4)
    # the muffler, with slots that glow
    p.slab("Hardware", zup(Vector((8.75, -5.0, -2.3))), box(-0.85, -2.3, 0.85, 2.3, 0.45), 2.7, 0.25)
    mf = face(Vector((9.62, -5.0, -0.95)), Y, Z, X)
    for y in (-1.3, -0.45, 0.4, 1.25):
        p.slab("Glow", mf @ Matrix.Translation((y, 0, 0)), box(-0.22, -0.8, 0.22, 0.8, 0.18), 0.1, 0.03)
    p.slab("Detail", mf @ Matrix.Translation((0, 1.1, 0.05)), box(-1.8, -0.14, 1.8, 0.14), 0.16, 0.03)
    for y in (-1.95, 1.95):
        p.bolt(mf, y, -0.95, 0.05, 0.2)
    # the carburettor's air filter box, teal and taped
    p.slab("Accent", zup(Vector((6.6, -1.4, -2.2))), box(-1.7, -1.15, 1.7, 1.15, 0.5), 2.7, 0.3)
    p.vent(zup(Vector((6.6, -1.4, 0.52))), 2.6, 1.5, 4)
    p.slab("Ivory", zup(Vector((7.6, -1.4, -2.3))), box(-0.28, -1.22, 0.28, 1.22), 2.92, 0.04)

    # the fuel tank: a milky tub with a red cap, held by two steel bands
    tank = [(-2.6, 0.5), (-2.9, 0.15), (-2.7, -0.0), (0.3, 0.0), (0.9, 0.35)]
    rows = []
    for z, shrink in ((-2.9, 0.7), (-2.4, 0.05), (0.2, 0.0), (0.8, 0.3), (1.0, 0.9)):
        rows.append([(x, y, z) for x, y in box(-9.3 + shrink, -8.9 + shrink, -3.0 - shrink, -5.3 - shrink, 1.0)])
    p.loft("Ivory", FLAT, rows)
    for x in (-7.7, -4.6):
        p.bent("Hardware", [(x, -9.0, -2.2), (x, -9.05, 0.4), (x, -7.1, 1.15), (x, -5.2, 0.4), (x, -5.2, -2.2)], [0.55] * 5, 0.14, Vector(X), 0.03)
    spun(p, "Red", (-6.2, -7.2, 0.9), (-6.2, -7.2, 1.8), [(0, 0.7), (0.4, 0.85), (0.9, 0.85), (1, 0.6)], 12)
    braid(p, [Vector((-3.2, -6.4, -0.8)), Vector((0.2, -7.6, -0.6)), Vector((2.8, -7.0, -1.4)), Vector((4.6, -5.8, -1.8))], 0.2, "Red")

    # the carry frame on top: two bent tubes, cross bars, a bolted plate where the mech holds it
    for x in (-5.4, 1.4):
        pipe(
            p,
            "Hardware",
            [(x, -7.3, 0.6), (x, -6.9, 3.0), (x, -4.8, 3.6), (x, 4.6, 3.6), (x, 6.4, 3.0), (x, 6.9, 0.2)],
            0.34,
            10,
            4,
        )
    for y in (-4.6, 4.4):
        pipe(p, "Hardware", [(-5.4, y, 3.6), (1.4, y, 3.6)], 0.3, 8, 1)
    p.slab("Detail", zup(Vector((-2.0, 0, 3.3))), box(-2.6, -2.6, 2.6, 2.6, 0.9), 0.5, 0.14)
    boltring(p, Vector((-2.0, 0, 3.81)), X, Y, 2.0, 8, 0.22)
    for x in (-3.9, -0.1):
        pipe(p, "Hardware", [(x, -4.6, 3.6), (x, 4.4, 3.6)], 0.24, 8, 1)
    # the straps: wide teal webbing with a pad, hung over the frame's sides, with steel buckles
    for x, lean in ((-5.4, -1), (1.4, 1)):
        for y in (-2.6, 2.4):
            way_ = [(x, y, 3.95), (x + lean * 1.5, y, 3.4), (x + lean * 2.3, y + 0.3, 1.6), (x + lean * 2.6, y + 0.5, -0.4)]
            if lean > 0:
                way_ = [(x, y, 3.95), (x + 1.7, y, 3.3), (x + 3.0, y + 0.3, 1.9), (x + 3.6, y + 0.5, 0.9)]
            p.bent("Accent", [Vector(q) for q in way_], [1.25, 1.25, 1.1, 0.9], 0.2, Vector(Y), 0.05)
            end = Vector(way_[-1])
            p.slab("Detail", zup(end - zz * 0.45), box(-0.3, -0.62, 0.3, 0.62, 0.12), 0.45, 0.08)
    # junk repairs: tape, a riveted tin patch, a warning label and scuffs
    for a in (3.55,):
        p.bent(
            "Detail",
            [pol(a, wall(a) - 2.0, 0.85, S), pol(a, wall(a) - 0.5, 0.62, S), pol(a, wall(a) + 0.34, -0.9, S), pol(a, wall(a) + 0.03, -2.1, S)],
            [1.5] * 4,
            0.12,
            pol(a + math.pi / 2, 1, 0),
            0.02,
        )
    for a, text in ((4.6, 3), (1.6, 8)):
        out = pol(a, 1, 0)
        label(p, face(pol(a, wall(a) + 0.04, -1.9, S), pol(a + math.pi / 2, 1, 0), zz, out), 2.6, 1.0, "Ivory", 3, text)
    for a in (0.8, 2.2, 3.0, 5.3):
        stripes(p, face(pol(a, wall(a) + 0.04, -0.38, S), pol(a + math.pi / 2, 1, 0), zz, pol(a, 1, 0)), 1.8, 0.55, 4, "Ivory", "Hardware")
    chips(p, 30, 4, "Primary")

    # dead leaves, caught in the draft under the rim
    leaves = b.node("leaves", (0, 0, 0), None, 0)
    d = random.Random(5)
    for i in range(10):
        a = TAU * i / 10 + 0.15
        c = pol(a, 8.5 + 0.25 * (-1) ** i, -3.3 + 0.2 * d.uniform(-1, 1))
        turn = d.uniform(-1, 1) + a + math.pi / 2
        u = pol(turn, 1, 0)
        v = pol(turn + math.pi / 2, 1, 0) + zz * d.uniform(-0.5, 0.5)
        half = [(-1.25, 0.06), (-0.6, 0.55), (-0.2, 0.42), (0.15, 0.72), (0.5, 0.38), (0.75, 0.45), (1.3, 0.03)]
        pts = [c + (u * x + v * y) * 1.25 for x, y in half] + [c + (u * x - v * y) * 1.25 for x, y in reversed(half)]
        normal = u.cross(v).normalized()
        leaves.loft("Copper", FLAT, [[tuple(q - normal * 0.05) for q in pts], [tuple(q + normal * 0.05) for q in pts]])
        pipe(leaves, "Copper", [c - u * 1.7, c, c + u * 0.9], 0.08, 5, 1)

    b.shine = dict(
        Primary=(0.25, 0.3), Accent=(0.15, 0.55), Detail=(0.85, 0.28), Ivory=(0.05, 0.3), Red=(0.35, 0.3), Copper=(0.05, 0.7)
    )
    b.spots["nozzle"] = [n0.x, n0.y, n0.z - 1.2]
    b.spots["fan"] = [S.x, S.y, -3.4]
    b.spots["muffler"] = [9.8, -5.0, -0.9]
    # turned a quarter, so that the camera sees the housing, the engine and the tube side by side
    quarter = Matrix.Rotation(-math.pi / 2, 3, "Z")
    for _, part, at, _ in b.nodes:
        at.rotate(quarter)
        for bm in part.mesh.values():
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=quarter)
    for spot, at in b.spots.items():
        b.spots[spot] = list(quarter @ Vector(at))
    return b
