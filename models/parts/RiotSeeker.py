"""Seeker of grade 4, Riot: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.5, 10, 0.35)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Tier 4 Riot seeker: a long thin barrel, a guarded lens head above its front, five darts in an open tube frame, shielded machinery behind
    b = Remake("RiotSeeker", (8, 20, 8), COL, MESHES)
    p = b.main

    def beam(ch, x0, x1, z0, z1, y0, y1, c=0.3):
        o = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    BX, BZ = 0.5, 0.35

    def rod(ch, y0, y1, prof, n=16):
        spun(p, ch, (BX, y0, BZ), (BX, y1, BZ), prof, n)

    # ---- the barrel: thin, with steel collars, a striped sleeve and a muzzle
    rod("Hardware", -4.0, 9.5, [(0, 0.46), (1, 0.42)])
    rod("Primary", -2.0, 2.6, [(0, 0.6), (0.05, 0.78), (0.95, 0.78), (1, 0.6)], 16)
    for y in (2.8, 6.6, 7.9):
        rod("Detail", y, y + 0.42, [(0, 0.5), (0.25, 0.68), (0.75, 0.68), (1, 0.5)])
    for i in range(5):
        rod(
            "Accent" if i % 2 == 0 else "Primary", 7.0 - 3.9 + i * 0.34, 7.34 - 3.9 + i * 0.34, [(0, 0.5), (0.1, 0.6), (0.9, 0.6), (1, 0.5)]
        )
    spun(p, "Detail", (BX, 8.9, BZ), (BX, 10.0, BZ), [(0, 0.5), (0.15, 0.78), (0.85, 0.78), (1, 0.62), (0.99, 0.3), (0.75, 0.28)], 16)
    rod("Secondary", 3.9, 5.7, [(0, 0.55), (0.1, 0.76), (0.9, 0.76), (1, 0.55)])
    # ---- searching head: turntable on the barrel, yoke, drum with a dark lens, a tube guard over it
    HY, HZ = 5.2, 2.5
    spun(p, "Detail", (BX, 4.8, BZ + 0.55), (BX, 4.8, BZ + 1.05), [(0, 0.75), (0.3, 0.9), (1, 0.75)], 16)
    beam("Secondary", BX - 1.6, BX + 1.6, 1.35, 1.75, 4.35, 5.35, 0.15)
    for s in (-1, 1):
        x = BX + s * 1.42
        beam("Secondary", x - 0.2, x + 0.2, 1.5, HZ + 0.35, 4.45, 5.3, 0.12)
        spun(p, "Accent", (x, HY - 0.3, HZ), (x + s * 0.55, HY - 0.3, HZ), [(0, 0.55), (0.6, 0.55), (1, 0.32)], 8)
    spun(p, "Primary", (BX, 3.6, HZ), (BX, 6.1, HZ), [(0, 0.7), (0.15, 1.1), (0.85, 1.18), (1, 1.18)], 20)
    spun(p, "Detail", (BX, 6.05, HZ), (BX, 6.75, HZ), [(0, 1.18), (0.3, 1.28), (0.85, 1.28), (1, 1.1), (0.99, 0.92), (0.3, 0.9)], 24)
    spun(p, "Hardware", (BX, 6.0, HZ), (BX, 6.65, HZ), [(0, 0.93), (0.4, 0.85), (0.75, 0.55), (1, 0.15)], 24)
    spun(p, "Detail", (BX, 3.3, HZ), (BX, 3.62, HZ), [(0, 0.4), (0.5, 0.75), (1, 0.72)], 12)
    for s in (-1, 1):
        x = BX + s * 1.25
        rambar(
            p,
            [
                (x * 1.0, 4.0, HZ + 0.7),
                (BX + s * 0.9, 4.6, HZ + 1.25),
                (BX + s * 0.9, 7.1, HZ + 1.15),
                (BX + s * 1.25, 7.3, HZ - 0.5),
                (x, 5.3, 1.6),
            ],
            0.17,
            (1,),
        )
    pipe(p, "Hardware", [(BX - 0.9, 7.1, HZ + 1.15), (BX + 0.9, 7.1, HZ + 1.15)], 0.17, 8, 1)
    pipe(p, "Detail", [(BX, 3.4, HZ), (BX - 0.6, 1.6, HZ + 0.6), (BX - 0.7, -1.0, 1.9), (BX - 0.6, -3.6, 1.6)], 0.2, 8, 4)
    # ---- five darts, noses forward, in an open cradle of tubes below the barrel
    DARTS = [(-0.35, -1.55), (1.3, -1.55), (2.85, -1.55), (0.47, -2.9), (2.1, -2.9)]
    for x, z in DARTS:

        def part_(ch, prof, n=14):
            spun(p, ch, (x, -3.6, z), (x, 4.9, z), prof, n)

        part_("Secondary", [(0, 0.35), (0.02, 0.56), (0.76, 0.56)])
        part_("Accent", [(0.76, 0.6), (0.83, 0.6)])
        part_("Primary", [(0.83, 0.56), (0.9, 0.44), (0.96, 0.24), (1, 0.04)])
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            e = V3(math.cos(a), 0, math.sin(a))
            f = face(V3(x, 0, z) + e * 0.45, Y, e, e.cross(Y))
            sx = 1 if (f.to_3x3() @ V3(1, 0, 0)).y > 0 else -1
            o = [(sx * u, v) for u, v in ((1.7, 0), (3.3, 0), (2.0, 0.72), (1.45, 0.72))]
            o = o if sx > 0 else o[::-1]
            p.slab("Primary", f, o, 0.16, 0.03)
    for y in (-3.3, 0.9):
        for z in (-0.78, -3.62):
            rambar(p, [(-1.2, y, z), (3.6, y, z)], 0.19)
        for x in (-1.15, 3.6):
            pipe(p, "Hardware", [(x, y, -0.78), (x, y, -3.62)], 0.22, 8, 1)
        for x in (-1.15, 3.6):
            for z in (-0.78, -3.62):
                spun(p, "Detail", (x, y - 0.35, z), (x, y + 0.35, z), [(0, 0.24), (0.2, 0.34), (0.8, 0.34), (1, 0.24)], 8)
        pipe(p, "Detail", [(-1.15, y, -2.28), (3.6, y, -2.28)], 0.13, 6, 1)
    rambar(p, [(3.6, -3.3, -3.62), (3.6, 0.9, -3.62)], 0.2, (0,))
    rambar(p, [(-1.15, -3.3, -3.62), (-1.15, 0.9, -3.62)], 0.2)
    for x, z in ((3.6, -0.78), (-1.15, -0.78)):
        pipe(p, "Hardware", [(x, -3.3, z), (x, 0.9, z)], 0.19, 8, 1)
    for x in (0.0, 2.2):
        beam("Detail", x, x + 0.45, -1.0, -0.55, -3.4, 1.0, 0.1)
    # ---- machinery behind: black receiver, white shields, caged cylinders, steel fins
    beam("Primary", -1.3, 2.3, -0.85, 1.65, -8.6, -3.4, 0.5)
    beam("Hardware", -1.45, 2.45, -1.0, 1.8, -4.1, -3.4, 0.5)
    beam("Hardware", -1.45, 2.45, -1.0, 1.8, -8.9, -8.2, 0.5)
    shield(p, face((2.32, -6.2, 0.4), Y, Z, X), 4.3, 2.5, "Secondary", "Primary", 0.34, True, True)
    tilt = math.radians(30)
    shield(
        p,
        face((-0.3, -6.2, 2.15), Y, (math.cos(tilt), 0, math.sin(tilt)), (-math.sin(tilt), 0, math.cos(tilt))),
        4.4,
        2.4,
        "Secondary",
        "Primary",
        0.34,
        False,
        False,
    )
    cage(p, face((1.3, -6.2, 1.8), Y, X, Z), 3.6, 1.6, 0.55, 0.6, 0.08, 0.15)
    beam("Hardware", -1.1, 1.9, -2.6, -0.8, -8.4, -4.2, 0.4)
    for x in (-0.25, 1.25):
        spun(p, "Detail", (x, -8.7, -2.75), (x, -4.3, -2.75), [(0, 0.35), (0.06, 0.7), (0.94, 0.7), (1, 0.35)], 14)
        for y in (-7.8, -5.6):
            spun(p, "Accent", (x, y, -2.75), (x, y + 0.4, -2.75), [(0, 0.7), (0.2, 0.82), (0.8, 0.82), (1, 0.7)], 14)
    cage(p, face((0.5, -6.4, -3.35), Y, X, (0, 0, -1)), 3.6, 2.6, 0.3, 0.7, 0.08, 0.16)
    beam("Secondary", -1.2, 1.9, -0.7, 1.4, -9.7, -8.8, 0.5)
    edge(p, face((0.35, -9.72, 0.35), X, Z, (0, -1, 0)), 2.8, 0.7)
    for y in (-9.1, -9.0):
        pass
    for z in (-0.45, 1.15):
        pipe(p, "Detail", [(0.35, -9.6, z), (0.35, -9.95, z)], 0.3, 10, 1)
    pipe(p, "Accent", [(0.9, -8.4, -2.75), (2.0, -9.2, -2.2), (2.2, -8.6, -0.6), (1.8, -8.3, -0.3)], 0.24, 8, 4)
    # ---- bearing on the mech side
    lug(p, (-3.6, -5.6, 0.1), (-1.9, -5.6, 0.1), 2.0)
    spun(p, "Primary", (-2.2, -5.6, 0.1), (-1.25, -5.6, 0.1), [(0, 1.5), (0.4, 1.7), (1, 1.7)], 8)
    for i in range(8):
        a = TAU * i / 8
        spun(
            p,
            "Detail",
            (-2.2, -5.6 + math.cos(a) * 1.35, 0.1 + math.sin(a) * 1.35),
            (-2.5, -5.6 + math.cos(a) * 1.35, 0.1 + math.sin(a) * 1.35),
            [(0, 0.24), (0.7, 0.24), (1, 0.15)],
            6,
        )
    chips(p, 12, 4, "Secondary", 0.35)
    look(b, **LOOK)
    return b
