"""Seeker of grade 6, Siege: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 10, 0.5)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Siege seeker: one long thin barrel, a searching lens in an iron yoke above it, an open cell of five darts outside and below
    b = Remake("SiegeSeeker", (8, 20, 8), PAINT, MESHES)
    p = b.main
    p.bevel = 0
    BZ = 0.5

    def cyl(ch, x, z, y0, y1, r, sides=16, c=0.1):
        spun(p, ch, (x, y0, z), (x, y1, z), [(0, r - c), (c / (y1 - y0), r), (1 - c / (y1 - y0), r), (1, r - c)], sides)

    # ---- the barrel: long and thin, thick iron bands, a keyed muzzle
    cyl("Primary", 0, BZ, -1.0, 9.6, 0.46, 16)
    cyl("Secondary", 0, BZ, -1.0, 2.6, 0.85, 16, 0.18)
    for y in (3.4, 6.0):
        cyl("Secondary", 0, BZ, y, y + 0.55, 0.72, 16, 0.14)
        cyl("Accent", 0, BZ, y + 0.55, y + 0.75, 0.62, 14, 0.04)
    keyring(p, (0, 8.95, BZ), Y, 0.92, 0.5, 0.9, 4, "Secondary", TAU / 8, 28)
    cyl("Hardware", 0, BZ, 9.3, 9.92, 0.34, 12, 0.04)
    spun(p, "Primary", (0, 9.4, BZ), (0, 10, BZ), [(0, 0.7), (0.7, 0.72), (1, 0.56), (1, 0.34), (0.3, 0.32)], 16)
    # ---- the receiver behind: dark core, layered slabs, a blast plate at the tail
    p.slab("Hardware", frame((-1.6, -8.6, -1.2), X, Y), box(0, 0, 2.7, 8.2, 0.6), 2.8, 0.25)
    fr = face((-1.6, -4.5, 0.2), Y, Z, (-1, 0, 0))
    stack(p, fr, box(-3.9, -1.5, 3.9, 1.5, 0.7), ("Secondary",), 0.5, 0.4, 0.32)
    top = face((-0.25, -4.6, 1.55), X, Y, (0, 0, 1))
    z = stack(p, top, box(-1.5, -3.8, 1.5, 3.6, 0.7), ("Primary", "Secondary"), 0.42, 0.4, 0.28)
    for y in (-2.0, 1.6):
        keyblock(p, top @ Matrix.Translation((0, y, z - 0.05)), 2.0, 1.0, 0.35)
    scars(p, top, 3, 0.7, 2.6, z, 4)
    side = face((1.1, -6.8, 0.35), Y, Z, X)
    z = stack(p, side, box(-2.1, -1.5, 2.1, 1.55, 0.6), ("Primary", "Secondary"), 0.5, 0.4, 0.32)
    scars(p, side, 2, 1.0, 0.7, z, 9)
    bf = face((-0.2, -8.6, 0.1), X, Z, (0, -1, 0))
    z = stack(
        p,
        bf,
        [(-2.3, -1.6), (-1.5, -2.4), (1.5, -2.4), (2.3, -1.6), (2.3, 1.8), (1.5, 2.6), (-1.5, 2.6), (-2.3, 1.8)],
        ("Primary", "Secondary"),
        0.48,
        0.4,
        0.34,
    )
    keyring(p, (-0.2, -9.35, 0.1), Y, 1.15, 0.35, 0.6, 6, "Accent")
    # ---- the drum, the recoil absorbers and the feed below
    spun(
        p,
        "Primary",
        (-2.4, -5.8, -2.4),
        (1.0, -5.8, -2.4),
        [(0, 0.9), (0.1, 1.45), (0.24, 1.45), (0.27, 1.15), (0.73, 1.15), (0.76, 1.45), (0.9, 1.45), (1, 0.9)],
        24,
    )
    coil(p, "Detail", (-1.45, -5.8, -2.4), (0.05, -5.8, -2.4), 1.22, 6, 0.13)
    for x, s in ((-2.4, -1), (1.0, 1)):
        hugerivet(p, (x, -5.8, -2.4), (s, 0, 0), 0.55)
    absorber(p, (-1.7, -7.8, 2.75), (-1.7, -1.4, 2.2), 0.46)
    for y in (-7.8, -1.4):
        p.slab("Primary", frame((-2.15, y - 0.45, 1.0), X, Y), box(0, 0, 0.9, 0.9, 0.25), 1.5, 0.14)
    braid(p, [(-1.4, -4.4, -2.2), (-2.6, -3.0, -2.4), (-2.6, -1.0, -1.4), (-1.0, -0.2, 0.0)], 0.3, "Accent")
    pipe(p, "Detail", [(-1.5, -8.2, -1.4), (-2.4, -7.6, -1.0), (-2.4, -1.2, -0.4), (-0.8, 1.4, -0.1)], 0.24, 8, 3)
    # ---- the searching head: a round lens in a thick yoke above the barrel, far in front
    HY, HZ = 4.7, 2.55

    def lathe(ch, prof, sides=28):
        spun(p, ch, (0, HY, HZ), (0, HY + 1, HZ), prof, sides)

    lathe("Primary", [(-1.5, 0.55), (-1.2, 1.05), (0.4, 1.18), (0.45, 1.35), (1.0, 1.35)])
    lathe("Secondary", [(-0.45, 1.12), (-0.4, 1.33), (0.0, 1.36), (0.05, 1.14)])
    lathe("Detail", [(1.0, 1.28), (1.35, 1.18), (1.38, 0.9), (1.05, 0.86)])
    lathe("Hardware", [(1.0, 0.92), (1.18, 0.75), (1.3, 0.35), (1.33, 0.05)])
    for i in range(6):
        e, t = E2(TAU * i / 6)
        hugerivet(p, V(0, HY + 1.01, HZ) + V(e.x, 0, e.z) * 1.16, (0, 1, 0), 0.15, "Accent")
    p.slab("Primary", frame((-0.95, HY + 0.2, HZ + 1.05), X, Y), box(0, 0, 1.9, 1.35, 0.35), 0.3, 0.08)
    for s in (-1, 1):
        pipe(p, "Secondary", [(s * 0.65, HY - 0.3, 1.0), (s * 1.6, HY - 0.1, 1.5), (s * 1.6, HY - 0.1, HZ)], 0.3, 8, 1)
        hugerivet(p, (s * 1.75, HY - 0.1, HZ), (s, 0, 0), 0.5)
        spun(p, "Hardware", (s * 1.1, HY - 0.1, HZ), (s * 1.8, HY - 0.1, HZ), [(0, 0.34), (1, 0.34)], 12)
    p.slab("Primary", frame((-1.0, HY - 0.85, 0.9), X, Y), box(0, 0, 2.0, 1.2, 0.3), 0.55, 0.14)
    braid(p, [(0, HY - 1.4, HZ), (-0.3, 2.0, 3.0), (-0.4, 0.1, 2.8), (-0.6, -1.2, 2.0)], 0.22, "Accent")

    # ---- the dart cell: open on the outer side and in front, five finned darts with their noses out
    def dart(x, z):
        cyl("Primary", x, z, -3.6, 2.3, 0.42, 14, 0.08)
        cyl("Detail", x, z, 2.0, 2.32, 0.47, 14, 0.05)
        spun(p, "Accent", (x, 2.3, z), (x, 3.7, z), [(0, 0.46), (0.3, 0.45), (0.75, 0.26), (1, 0.04)], 14)
        cyl("Hardware", x, z, 1.55, 1.8, 0.46, 12, 0.04)
        for i in range(4):
            e, t = E2(TAU * i / 4 + math.pi / 4)
            e = V(e.x, 0, e.z)
            f = frame(V(x, 1.9, z) + e * 0.3, yv(1), e)
            f.translation -= (f.to_3x3() @ V(0, 0, 1)) * 0.06
            p.slab("Secondary", f, [(0, 0), (1.25, 0), (0.35, 0.55), (0, 0.55)], 0.16, 0.02)

    for x, z in ((3.05, -0.45), (3.05, -1.75), (3.05, -3.05), (1.75, -1.1), (1.75, -2.45)):
        dart(x, z)
    p.slab("Primary", frame((0.8, -4.5, -3.75), X, Y), box(0, 0, 3.05, 5.2, 0.4), 0.2, 0.06)  # floor
    p.slab("Primary", frame((0.8, -4.5, 0.2), X, Y), box(0, 0, 3.05, 5.2, 0.4), 0.4, 0.1)  # roof
    for y0 in (-4.7, -0.1):  # thick bands around the darts
        for z in (-3.75, 0.2):
            p.slab("Secondary", frame((0.7, y0, z - 0.05), X, Y), box(0, 0, 3.3, 0.7, 0.18), 0.42, 0.12)
        for x in (0.7, 3.5):
            p.slab("Secondary", frame((x, y0, -3.5), X, Y), box(0, 0, 0.45, 0.55, 0.1), 3.8, 0.12) if x < 1 else None
        for z in (-3.55, 0.4):
            hugerivet(p, (3.75, y0 + 0.35, z), (1, 0, 0), 0.26)
        for z in (-1.1, -2.4):
            pipe(p, "Secondary", [(0.9, y0 + 0.3, z - 0.02), (3.75, y0 + 0.3, z - 0.02)], 0.14, 6, 1) if y0 < -1 else None
    p.slab("Primary", face((2.4, -4.5, -1.75), X, Z, (0, -1, 0)), box(-1.6, -2.1, 1.6, 2.2, 0.5), 0.55, 0.16)
    for u in (-0.9, 0.9):
        for v in (-1.3, 1.3):
            hugerivet(p, (2.4 + u, -5.05, -1.75 + v), (0, -1, 0), 0.28)
    # armor over the cell: a stepped roof slab and a thick strap across the darts
    rf = face((2.3, -1.95, 0.6), X, Y, (0, 0, 1))
    zz = stack(p, rf, box(-1.45, -2.4, 1.45, 2.4, 0.5), ("Secondary", "Primary"), 0.36, 0.36, 0.26)
    ob = face((3.27, -2.2, -1.75), Y, Z, X)
    p.slab("Secondary", ob, box(-0.6, -2.2, 0.6, 2.2, 0.25), 0.45, 0.12)
    for v in (-1.75, -0.6, 0.6, 1.75):
        hugerivet(p, ob @ V(0, v, 0.45), (1, 0, 0), 0.26)
    # ---- the bearing to the mech
    lug(p, (-3.6, -3.4, -0.2), (-2.2, -3.4, -0.2), 1.55)
    keyring(p, (-2.45, -3.4, -0.2), X, 2.05, 0.55, 0.7, 6, "Primary")
    stack(p, face((-2.15, -3.4, -0.2), Y, Z, X), box(-2.2, -1.8, 2.2, 1.8, 0.7), ("Primary",), 0.55, 0.4, 0.28) if False else p.slab(
        "Primary", face((-2.15, -3.4, -0.2), Y, Z, X), box(-2.3, -1.9, 2.3, 1.9, 0.7), 0.55, 0.18
    )
    # iron ribs under the barrel
    buttress(p, (0, -0.4, -0.3), (0, 3.6, -0.3), (0, 0, -1), 1.7, 0.75)
    p.slab("Primary", frame((-1.5, -4.0, -1.75), X, Y), box(0, 0, 2.6, 3.6, 0.5), 0.55, 0.18)
    chips(p, 14, 6, "Secondary", 0.5)
    chips(p, 10, 3, "Primary", 0.4)
    look(b, **LOOK)
    return b
