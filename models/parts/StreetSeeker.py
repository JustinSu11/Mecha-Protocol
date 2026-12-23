"""Seeker of grade 3, Street: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.4, 10, 0.1)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Street seeker: a slim hot-rod hunting gun. Lens in a yoke in front above one long polished barrel, five finned darts in an open chrome cell, engine box behind
    _c = coil
    globals()["coil"] = lambda q, ch, a, b, R, turns, r, *k: _c(q, ch, a, b, R, turns, r, 5, 8)  # lighter springs
    b = Remake("StreetSeeker", (8, 20, 8), STREET, MESHES)
    p = b.main
    BX, BZ = 0.4, 0.1

    def lathe(ch, prof, n=24, x=BX, z=BZ):
        p.loft(ch, F, [[(x + math.cos(TAU * i / n) * r, y, z + math.sin(TAU * i / n) * r) for i in range(n)] for y, r in prof], True)

    # ---- one long thin barrel to +y
    spun(p, "Accent", (BX, -2.6, BZ), (BX, 9.4, BZ), [(0, 0.42), (1, 0.36)], 16)
    BY = [(-3.0, 0.72), (-2.6, 0.95), (1.2, 0.95), (1.7, 0.68)]
    lathe("Primary", BY)
    twin(p, BY, 25, 0.0, BX, BZ, -2.5, 1.2, 30)
    for y, r in ((-2.4, 0.97), (1.15, 0.97), (6.4, 0.44)):
        vband(p, (BX, y, BZ), (0, 1, 0), r, 0.45)
    for y in (2.6, 3.2):
        spun(p, "Detail", (BX, y, BZ), (BX, y + 0.24, BZ), ring(0.34, 0.62, 0.24, 0.06), 16)
    spun(p, "Primary", (BX, 8.0, BZ), (BX, 9.3, BZ), [(0, 0.42), (0.15, 0.66), (0.85, 0.66), (1, 0.48)], 18)
    for y in (8.45, 8.85):
        for s in (1, -1):
            spun(p, "Hardware", (BX + s * 0.58, y, BZ), (BX + s * 0.7, y, BZ), [(0, 0.17), (1, 0.15)], 8)
    pipetip(p, (BX, 9.0, BZ), (0, 1, 0), 0.8, 0.42)
    # ---- the searching head: a lens in a yoke, above the barrel, in front
    HZ, HY = 2.2, 5.0
    spun(p, "Primary", (BX, HY - 1.5, HZ), (BX, HY + 0.9, HZ), [(0, 0.55), (0.2, 1.02), (0.45, 1.18), (1, 1.22)], 24)
    spun(p, "Accent", (BX, HY + 0.75, HZ), (BX, HY + 1.6, HZ), [(0, 1.3), (0.35, 1.45), (0.8, 1.42), (1, 1.3), (1, 1.05), (0.6, 1.0)], 32)
    spun(p, "Hardware", (BX, HY + 1.0, HZ), (BX, HY + 1.65, HZ), [(0, 1.08), (0.6, 0.9), (0.9, 0.55), (1, 0.15)], 28)
    spun(p, "Secondary", (BX, HY - 0.1, HZ), (BX, HY + 0.2, HZ), ring(1.1, 1.26, 0.3, 0.04), 24)
    vband(p, (BX, HY - 0.8, HZ), (0, 1, 0), 1.02, 0.4)
    spun(p, "Hardware", (BX, HY - 2.1, HZ), (BX, HY - 1.4, HZ), [(0, 0.4), (0.4, 0.62), (1, 0.6)], 16)
    for s in (1, -1):
        spun(p, "Accent", (BX + s * 1.0, HY, HZ), (BX + s * 1.85, HY, HZ), [(0, 0.5), (0.55, 0.5), (0.65, 0.62), (0.9, 0.6), (1, 0.4)], 16)
        flush(p, (BX + s * 1.85, HY, HZ), (s, 0, 0), 0.24)
        pipe(
            p,
            "Accent",
            [
                (BX + s * 1.55, HY, HZ),
                (BX + s * 1.55, HY - 0.5, HZ - 1.2),
                (BX + s * 0.9, HY - 0.7, HZ - 2.1),
                (BX + s * 0.3, HY - 0.7, BZ),
            ],
            0.24,
            10,
            3,
        )
    spun(p, "Primary", (BX, HY - 0.7, BZ + 0.2), (BX, HY - 0.7, BZ + 1.0), [(0, 0.72), (0.4, 0.72), (1, 0.5)], 16)
    vband(p, (BX, HY - 0.7, BZ), (0, 1, 0), 0.45, 0.5)
    anline(p, [(BX, HY - 2.0, HZ), (BX - 0.3, 1.8, HZ + 0.5), (BX - 0.5, 0.2, 1.9), (BX - 0.6, -2.0, 1.3)], 0.2)
    # ---- the cell block below: an open chrome frame with five finned darts, noses forward
    DARTS = [(-1.25, -2.95), (0.55, -2.95), (2.35, -2.95), (-0.35, -1.6), (1.45, -1.6)]
    for x, z in DARTS:
        spun(p, "Secondary", (x, -5.0, z), (x, 1.6, z), [(0, 0.42), (0.04, 0.52), (1, 0.52)], 16)
        spun(p, "Red", (x, 1.6, z), (x, 3.3, z), [(0, 0.54), (0.3, 0.52), (0.7, 0.34), (1, 0.06)], 16)
        spun(p, "Primary", (x, 0.2, z), (x, 0.9, z), ring(0.45, 0.58, 0.7, 0.08), 16)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            e = V(math.cos(a), 0, math.sin(a))
            o = V(x, 0, z) + e * 0.45
            nn = e.cross(V(0, 1, 0))
            Q = [o + V(0, y, 0) + e * h for y, h in ((-3.6, 0), (-4.5, 0.55), (-5.0, 0.55), (-5.0, 0))]
            p.loft("Primary", F, [[tuple(v - nn * 0.08) for v in Q], [tuple(v + nn * 0.08) for v in Q]], True)
    CEL = [(-2.0, -3.65), (3.1, -3.65), (3.35, -2.75), (2.0, -0.9), (-0.9, -0.9), (-2.25, -2.75)]
    for y in (-3.0, 0.0):
        for a, c in zip(CEL, CEL[1:] + CEL[:1]):
            pipe(p, "Accent", [(a[0], y, a[1]), (c[0], y, c[1])], 0.19, 8, 1)
        for x, z in CEL:
            spun(p, "Detail", (x, y - 0.26, z), (x, y + 0.26, z), [(0, 0.24), (0.3, 0.32), (0.7, 0.32), (1, 0.24)], 10)
    for x, z in (CEL[0], CEL[1], CEL[3], CEL[4]):
        pipe(p, "Accent", [(x, -5.6, z), (x, 0.1, z)], 0.19, 8, 1)
    p.slab("Primary", frame((-2.05, -5.4, -3.55), X, Y), box(0, 0, 5.2, 2.0, 0.4), 0.25, 0.07)
    p.slab("Hardware", frame((-1.9, -5.7, -3.6), X, Z), box(0, 0, 4.9, 3.0, 0.8), 0.5, 0.12)  # grows toward -y

    # ---- engine box behind: receiver, louvred and drilled cobalt covers
    def prism(ch, outline, y0, y1):
        p.loft(ch, F, [[(x, y0, z) for x, z in outline], [(x, y1, z) for x, z in outline]], True)

    core = [(-1.2, -1.2), (1.7, -1.2), (2.2, -0.5), (2.2, 1.1), (1.5, 1.8), (-1.0, 1.8), (-1.6, 1.1), (-1.6, -0.4)]
    prism("Hardware", core, -8.4, -2.8)
    for y0, y1 in ((-8.7, -8.1), (-3.3, -2.7)):
        prism("Hardware", [(0.3 + (x - 0.3) * 1.1, 0.3 + (z - 0.3) * 1.1) for x, z in core], y0, y1)
    prism("Hardware", [(-1.0, -3.6), (1.6, -3.6), (1.6, -1.0), (-1.0, -1.0)], -8.2, -5.8)
    louvres(p, frame((0.3, -5.6, 1.84), Y, (-1, 0, 0)), 4.6, 2.5, 3)
    drilled(p, frame((2.22, -5.6, 0.3), Y, Z), box(-2.1, -0.95, 2.1, 0.95, 0.35), [(-1.1, 0), (0, 0), (1.1, 0)], 0.42, "Primary", 0.3)
    for s in (0.27, -0.62):
        p.slab("Secondary", frame((2.24, -7.6, 0.3 + s), Y, Z), box(0, 0, 4.0, 0.32, 0.08), 0.33, 0.04)
    louvres(p, frame((0.3, -7.0, -3.65), Y, X), 2.0, 2.4, 2)
    # ---- recoil spring on top, side pipe on +x, blast cap at the back
    coilover(p, (-0.8, -8.6, 2.75), (-0.2, -2.4, 2.75), 0.55)
    for y in (-8.2, -2.8):
        p.slab("Hardware", frame((-1.2, y + 0.3, 1.7), X, Z), box(0, 0, 1.0, 1.0, 0.2), 0.6, 0.08)
    PX, PZ = 3.0, -0.55
    header(p, [((2.0, y, 0.5), (2.9, y - 0.3, 0.4), (PX, y - 1.1, PZ + 0.2)) for y in (-3.2, -4.5)], [None] * 2, 0.25)
    spun(p, "Accent", (PX, -3.6, PZ), (PX, -7.4, PZ), [(0, 0.15), (0.08, 0.5), (0.2, 0.62), (1, 0.64)], 18)
    vband(p, (PX, -7.1, PZ), (0, -1, 0), 0.64)
    pipetip(p, (PX, -7.4, PZ), (0, -1, 0), 2.2, 0.64)
    spun(p, "Accent", (0.3, -8.6, 0.3), (0.3, -9.8, 0.3), [(0, 1.5), (0.3, 1.6), (0.6, 1.45), (0.85, 1.0), (1, 0.9)], 28)
    spun(p, "Primary", (0.3, -9.7, 0.3), (0.3, -9.99, 0.3), [(0, 0.8), (1, 0.6)], 20)
    # ---- the bearing to the mech
    lug(p, (-3.6, -5.6, 0), (-2.6, -5.6, 0), 1.9)
    spun(p, "Hardware", (-2.7, -5.6, 0), (-1.2, -5.6, 0), [(0, 1.3), (0.5, 1.0), (1, 1.3)], 20)
    vband(p, (-2.0, -5.6, 0), (1, 0, 0), 1.08, 0.4)
    anline(p, [(-2.6, -4.4, -0.6), (-2.4, -3.0, -1.4), (-1.6, -2.2, -1.2), (-0.8, -2.8, -0.6)], 0.22)
    chips(p, 8, 3, "Primary", 0.4)
    look3(b)
    return b
