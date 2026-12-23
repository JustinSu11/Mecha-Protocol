"""Military hover stabilizer. A gyroscope in army steel: a bolted round base with a bearing, two faceted yoke arms, a heavy spoked
flywheel on an axle along x, and a segmented guard over its top and back. Latches, lifting eyes, ribbed covers and bone stencils."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
MESHES = meshes()
MESHES.pop("Glow")

XV = Vector(X)


def build():
    b = Remake("MilitaryHoverStabilizer", (12, 12, 12), COL, MESHES)
    look(b, **LOOK)
    p = b.main
    marks = b.node("keep", soft=0)  # painted numbers, which the game model keeps as they are
    C = Vector((0, 0, 0.9))  # the middle of the flywheel
    # The base: a bolted round plate and a bearing.
    spun(p, "Secondary", (0, 0, -6), (0, 0, -5.0), [(0, 5.3), (0.6, 5.3), (1, 4.9)], 32)
    boltring(p, (0, 0, -4.98), X, Y, 4.45, 12, 0.26)
    spun(p, "Hardware", (0, 0, -5.0), (0, 0, -4.4), [(0, 3.6), (1, 3.6)], 28)
    spun(p, "Detail", (0, 0, -4.7), (0, 0, -4.15), [(0, 3.0), (0.5, 3.15), (1, 2.9)], 28)
    spun(p, "Primary", (0, 0, -4.2), (0, 0, -3.4), [(0, 2.5), (0.6, 2.4), (1, 1.8)], 24)
    for y in (-1, 1):
        ribbed(p, FR((0, y * 3.2, -4.98), (0, 0, 1), (0, y, 0)), 3.6, 1.6, "Primary", 0.45, 4)
        for x in (-1.0, 1.0):
            latch(p, FR((x, y * 3.2, -4.45), (0, 0, 1), (0, y, 0)), 0.6)
    # Two faceted yoke arms.
    for s in (-1, 1):
        f = FR((s * 3.55, 0, 0), (s, 0, 0), Z)
        arm = [(-3.4, -5.0), (3.4, -5.0), (1.9, -1.0), (1.8, 2.2), (0.8, 3.0), (-0.8, 3.0), (-1.8, 2.2), (-1.9, -1.0)]
        p.slab("Secondary", f, arm, 0.8, 0.2)
        p.slab("Primary", f @ Matrix.Translation((0, 0, 0.7)), [(-2.3, -4.4), (2.3, -4.4), (1.2, -1.5), (-1.2, -1.5)], 0.65, 0.2)
        for u in (-1.6, 0, 1.6):
            flush(p, f, u, -3.9, 1.35, 0.22)
        # The bearing cap on the axle.
        spun(p, "Primary", C + XV * s * 4.2, C + XV * s * 5.0, [(0, 1.7), (0.6, 1.6), (1, 1.25)], 20)
        spun(p, "Accent", C + XV * s * 4.9, C + XV * s * 5.3, [(0, 0.9), (1, 0.75)], 16)
        spun(p, "Hardware", C + XV * s * 5.2, C + XV * s * 5.7, [(0, 0.45), (1, 0.3)], 6)
        boltring(p, C + XV * s * 5.0, Y, Z, 1.2, 6, 0.2)
        # A cable from the base to the axle.
        braid(p, [(s * 2.2, -4.2, -4.6), (s * 4.6, -4.4, -3.0), (s * 5.0, -2.6, -0.6), (s * 4.7, -1.3, 0.6)], 0.32, "Accent")
        eye(p, (s * 4.3, 2.7, -4.9), Z, 0.6, Y)
        stencil(marks, FR((s * 4.92, 0, -2.6), (s, 0, 0), Z), "05", 1.2)
    bar = lambda a, c, r, ch: pipe(p, ch, [a, c], r, 10, 1)
    bar(C - XV * 4.4, C + XV * 4.4, 0.55, "Detail")
    # The flywheel: a thick rim, six spokes and a hub with bolts.
    rim = [(0, 3.0), (0, 3.75), (0.15, 4.0), (0.85, 4.0), (1, 3.75), (1, 3.0), (0.8, 2.8), (0.2, 2.8), (0, 3.0)]
    spun(p, "Hardware", C - XV * 1.3, C + XV * 1.3, rim, 36)
    for s in (-1, 1):
        spun(p, "Detail", C + XV * s * 1.15, C + XV * s * 1.5, [(0, 3.7), (1, 3.55), (1, 3.1), (0.2, 3.0), (0, 3.7)], 36)
        for i in range(12):
            a = TAU * i / 12
            flush(p, FR(C + Vector((s * 1.5, math.cos(a) * 3.35, math.sin(a) * 3.35)), (s, 0, 0), Z), 0, 0, 0, 0.2)
        spun(p, "Secondary", C + XV * s * 0.3, C + XV * s * 1.55, [(0, 1.5), (0.7, 1.4), (1, 1.0)], 20)
        boltring(p, C + XV * s * 1.55, Y, Z, 0.9, 6, 0.18)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        d = Vector((0, math.cos(a), math.sin(a)))
        bar(C + d * 1.0, C + d * 2.95, 0.48, "Primary")
    # The guard over the top and the back, in three plates with exact gaps.
    at = lambda a, r: (math.cos(a) * r, C.z + math.sin(a) * r)
    for a0, a1 in ((48, 92), (96, 140), (144, 188)):
        ang = [math.radians(a0 + (a1 - a0) * i / 4) for i in range(5)]
        for ch, half, r0, r1 in (("Secondary", 2.3, 4.35, 4.7), ("Primary", 1.85, 4.65, 5.05)):
            rings = [[(x, *at(a, r)) for x, r in ((-half, r0), (half, r0), (half, r1), (-half, r1))] for a in ang]
            p.loft(ch, F, rings, True)
        for a in (ang[0] + 0.1, ang[-1] - 0.1):
            y, z = at(a, 5.05)
            for x in (-1.45, 1.45):
                flush(p, FR((x, y, z), (0, math.cos(a), math.sin(a)), X), 0, 0, 0, 0.2)
    for s in (-1, 1):
        pipe(p, "Accent", [(s * 2.4, *at(math.radians(50 + i * 22.7), 4.55)) for i in range(7)], 0.2, 6, 1)
        # Stays that hold the guard on the arms.
        bar(Vector((s * 2.0, *at(math.radians(118), 4.6))), Vector((s * 4.0, -0.9, 2.6)), 0.34, "Hardware")
    y, z = at(math.radians(188), 4.5)
    p.piston(Vector((0, -3.4, -4.8)), Vector((0, y, z)), 0.6, 0.5)
    return b
