"""Seeker of grade 5, Military: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.2, 10, 0.5)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 10000


def build():
    # Military seeker: a long army rifle barrel, a searching head in a yoke over it, an open cell block with five finned darts. Mech at -x
    b = Remake("MilitarySeeker", (8, 20, 8), dict(COL), MESHES)
    p = b.main
    BX, BZ = 0.2, 0.5  # the barrel's axis

    def beam(ch, y0, y1, x0, x1, z0, z1, c=0.25, e=0.14):
        p.loft(
            ch,
            F,
            [[(x, y, z) for x, z in box(x0 + i, z0 + i, x1 - i, z1 - i, c)] for y, i in ((y0, e), (y0 + e, 0), (y1 - e, 0), (y1, e))],
            True,
        )

    k = b.node("keep")  # the muzzle, the buckles and the noses of the darts stay whole in the game model

    def tubey(ch, x, z, prof, sides=16, q=p):
        spun(q, ch, (x, prof[0][0], z), (x, prof[-1][0], z), [((y - prof[0][0]) / (prof[-1][0] - prof[0][0]), r) for y, r in prof], sides)

    # ---- the barrel: one long thin barrel to +y, with a jacket, cooling fins and a muzzle brake
    tubey("Secondary", BX, BZ, [(-2.0, 0.9), (-1.7, 1.02), (1.6, 1.02), (1.9, 0.8)])
    for y in (2.0, 2.45, 2.9, 3.35):
        tubey("Detail", BX, BZ, [(y, 0.72), (y + 0.05, 0.82), (y + 0.17, 0.82), (y + 0.22, 0.72)])
    tubey("Detail", BX, BZ, [(1.8, 0.46), (9.0, 0.4)])
    for y, ch in ((5.6, "Accent"), (6.1, "Accent")):
        tubey(ch, BX, BZ, [(y, 0.5), (y + 0.06, 0.57), (y + 0.24, 0.57), (y + 0.3, 0.5)])
    tubey("Secondary", BX, BZ, [(8.3, 0.55), (8.5, 0.72), (9.75, 0.72), (10.0, 0.58)], 14, k)
    for y in (8.75, 9.3):
        tubey("Hardware", BX, BZ, [(y, 0.76), (y + 0.22, 0.76)], 14, k)
    tubey("Hardware", BX, BZ, [(9.9, 0.34), (10.0, 0.32)], 12)
    # ---- the receiver: a dark core in olive faceted plates
    beam("Hardware", -8.75, -1.7, -1.5, 1.6, -0.8, 1.55, 0.5)
    for s in (-1, 1):
        f = FR((0.05 + s * 1.55, -5.05, 0.4), (s, 0, 0), Z)
        plate(p, f, 6.0, 2.1, "Primary", 0.3, 0.5, False, False)
        for u in (-2.6, 2.6):
            row(p, f, (u, -0.55), (u, 0.55), 0.3, 3, 0.15)
        p.slab("Secondary", f @ Matrix.Translation((s * 0.7, 0, 0.28)), box(-1.38, -0.96, 1.38, 0.96, 0.28), 0.14, 0.05)
        stencil(p, f @ Matrix.Translation((s * 0.7, 0, 0.28)), "05", 1.62, 0.14)
        for u in (-1.9, -1.2):
            latch(k, f @ Matrix.Translation((s * u, 0.5, 0.3)), 0.5)
    ribbed(p, FR((0.05, -5.3, 1.6), Z, Y), 2.6, 5.2, "Secondary", 0.4, 3)
    eye(p, (0.05, -7.3, 2.1), Z, 0.7, Y)
    # end plate with arrows
    p.slab("Primary", FR((0.05, -8.65, 0.3), (0, -1, 0), Z), box(-1.85, -1.55, 1.85, 1.55, 0.6), 0.5, 0.18)
    p.slab("Secondary", FR((0.05, -9.15, 0.3), (0, -1, 0), Z), box(-1.2, -0.9, 1.2, 0.9, 0.35), 0.3, 0.1)
    for s in (-1, 1):
        row(p, FR((0.05, -9.15, 0.3), (0, -1, 0), Z), (s * 1.5, -0.9), (s * 1.5, 0.9), 0, 3, 0.16)
    tubey("Detail", 0.05, 0.3, [(-10.0, 0.35), (-9.8, 0.55), (-9.3, 0.55)], 14)
    # ---- the searching head, in front above the barrel: mast, yoke, faceted head, round lens looking forward
    HX, HZ = 0.2, 2.7
    beam("Secondary", 1.5, 3.3, -0.55, 0.95, 1.2, 1.75, 0.15)
    tubey("Hardware", HX, 1.55, [(1.2, 0.2), (1.3, 0.2)])
    spun(p, "Hardware", (HX, 2.9, 1.3), (HX, 2.9, 1.95), [(0, 0.7), (0.3, 0.5), (1, 0.55)], 14)
    p.slab("Primary", FR((HX, 2.9, 1.75), Z, Y), box(-1.85, -0.65, 1.85, 0.65, 0.25), 0.32, 0.1)
    for s in (-1, 1):
        f = FR((HX + s * 1.55, 3.2, HZ - 0.15), (s, 0, 0), Z)
        p.slab("Primary", f, [(-0.7, -0.8), (0.7, -0.8), (0.95, 0.1), (0.45, 0.85), (-0.45, 0.85), (-0.7, 0.1)], 0.3, 0.1)
        spun(p, "Detail", (HX + s * 1.75, 3.35, HZ), (HX + s * 2.15, 3.35, HZ), [(0, 0.48), (0.6, 0.48), (1, 0.3)], 12)
        spun(p, "Hardware", (HX + s * 1.1, 3.35, HZ), (HX + s * 1.6, 3.35, HZ), [(0, 0.36), (1, 0.36)], 10)
    beam("Primary", 2.2, 5.3, HX - 1.15, HX + 1.15, HZ - 0.95, HZ + 1.0, 0.5, 0.25)
    beam("Hardware", 1.95, 2.3, HX - 0.8, HX + 0.8, HZ - 0.7, HZ + 0.7, 0.3, 0.08)
    for s in (-1, 1):
        row(p, FR((HX, 3.6, HZ + 1.0), Z, Y), (s * 0.6, -1.0), (s * 0.6, 1.0), 0, 3, 0.14)
    p.slab("Secondary", FR((HX, 3.9, HZ + 1.0), Z, Y), box(-0.34, -1.2, 0.34, 1.2, 0.12), 0.22, 0.08)
    tubey("Secondary", HX, HZ, [(5.15, 1.05), (5.9, 1.1), (6.05, 1.0)], 16)
    tubey("Detail", HX, HZ, [(5.95, 1.0), (6.3, 1.0), (6.45, 0.82)], 18, k)
    tubey("Hardware", HX, HZ, [(6.4, 0.76), (6.52, 0.65), (6.6, 0.3)], 18, k)
    p.slab("Accent", FR((HX, 5.85, HZ + 1.06), Z, Y), box(-0.55, -0.35, 0.55, 0.35, 0.15), 0.14, 0.04)
    for s in (-1, 1):
        braid(
            p,
            [(HX + s * 0.6, 2.1, HZ), (HX + s * 0.9, 1.0, HZ + 0.1), (HX + s * 0.7, -0.6, 2.0), (HX + s * 0.7, -2.3, 1.6)],
            0.16,
            "Hardware",
        )
    # ---- the cell block: two olive trays joined by posts, open on the sides, five finned darts with noses out of the front
    CX0, CX1 = 0.7, 3.75
    for z0, z1 in ((-0.95, -0.55), (-4.0, -3.6)):
        beam("Primary", -4.6, 2.3, CX0, CX1, z0, z1, 0.15, 0.1)
    for y in (-4.35, 2.05):
        for x in (CX0 + 0.22, CX1 - 0.22):
            beam("Secondary", y - 0.28, y + 0.28, x - 0.22, x + 0.22, -3.7, -0.8, 0.08, 0.06)
        for z in (-0.75, -3.8):
            flush(p, FR((CX1, y, z), X, Z), 0, 0, 0, 0.16)
    beam("Secondary", -5.2, -4.3, CX0, CX1, -4.0, -0.55, 0.5)
    beam("Hardware", -3.0, -0.5, CX0 - 0.7, CX0 + 0.05, -3.2, 0.0, 0.2)
    chevrons(p, FR((2.2, -1.1, -4.0), (0, 0, -1), X), 3, 0.9, -0.08)
    for x, z in ((3.15, -1.5), (3.15, -3.05), (1.5, -1.5), (1.5, -3.05), (2.35, -2.27)):
        tubey("Detail", x, z, [(-3.9, 0.36), (-3.6, 0.46), (2.9, 0.46), (3.1, 0.4)], 14)
        tubey("Accent", x, z, [(3.0, 0.46), (3.3, 0.48), (4.0, 0.4), (4.4, 0.3)], 14, k)
        tubey("Hardware", x, z, [(4.36, 0.32), (4.45, 0.3), (5.0, 0.08)], 14, k)
        tubey("Accent", x, z, [(2.45, 0.5), (2.7, 0.5)], 14)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            e = V(math.cos(a), 0, math.sin(a))
            p.slab("Accent", frame(V(x, -3.5, z), Y, e), [(-0.2, 0.3), (2.2, 0.3), (1.1, 0.92), (-0.2, 0.92)], 0.16, 0.03)
    for y in (-2.0, 0.9):
        beam("Secondary", y - 0.2, y + 0.2, CX0, CX0 + 0.25, -3.7, -0.8, 0.05, 0.05)
    for y, r in ((-2.6, 0.26), (-1.2, 0.2)):
        braid(p, [(0.3, y - 3.4, -0.7), (0.2, y - 2.4, -2.2 - r), (0.3, y - 1.1, -2.4), (0.6, y - 0.1, -2.0)], r, "Hardware")
    # ammunition box under the receiver
    beam("Hardware", -8.0, -5.2, -1.2, 2.4, -3.0, -0.7, 0.4)
    ribbed(p, FR((2.4, -6.6, -1.9), X, Z), 2.6, 2.0, "Secondary", 0.4, 3)
    ribbed(p, FR((0.6, -6.6, -3.0), (0, 0, -1), X), 2.6, 3.0, "Primary", 0.4, 3)
    ribbed(p, FR((-1.2, -6.6, -1.9), (-1, 0, 0), Z), 2.6, 2.0, "Primary", 0.3, 3)
    p.piston((-0.6, -3.6, -1.9), (0.1, 0.8, -0.3), 0.42, 0.45)
    # ---- the bearing on the mech side
    M = V(-3.6, -4.4, 0)
    lug(p, tuple(M), (-2.3, -4.4, 0), 1.75)
    spun(p, "Secondary", (-2.45, -4.4, 0), (-1.8, -4.4, 0), [(0, 2.1), (0.2, 2.3), (0.75, 2.3), (1, 2.1)], 8)
    boltring(p, (-2.47, -4.4, 0), Z, Y, 2.0, 8, 0.17, TAU / 16)
    spun(p, "Hardware", (-1.9, -4.4, 0), (-1.3, -4.4, 0), [(0, 1.6), (1, 1.4)], 16)
    look(b, Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    return b
