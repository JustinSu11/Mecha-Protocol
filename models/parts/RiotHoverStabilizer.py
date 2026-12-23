"""Riot hover stabilizer. A flywheel in a black yoke with white side plates, a slanted shield guard over its top and back, mesh on the
guard and a striped ram bar in front. y is forward, it is joined at the bottom."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
MESHES = meshes()
MESHES.pop("Glow")

X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
C = Vector((0, 0.3, 0.8))  # the middle of the flywheel


def rad(a):
    """Away from the axle at the angle a in degrees: 0 is forward, 90 is up."""
    a = math.radians(a)
    return Vector((0, math.cos(a), math.sin(a)))


def build():
    b = Remake("RiotHoverStabilizer", (12, 12, 12), COL, MESHES)
    look(b, **LOOK)
    p = b.main
    # base plate, bearing, hex bolts and a warning ring
    spun(p, "Primary", (0, 0, -6), (0, 0, -4.7), [(0, 5.3), (0.25, 5.7), (0.75, 5.7), (1, 5.2)], 32)
    for i in range(24):
        a0, a1 = TAU * i / 24, TAU * (i + 0.96) / 24
        arc(p, "Accent" if i % 2 else "Hardware", F, 5.05, 5.5, a0, a1, -4.8, -4.5, 0.08, 2)
    boltring(p, (0, 0, -4.65), X_, Y_, 4.45, 12, 0.34)
    spun(p, "Hardware", (0, 0, -4.7), (0, 0, -3.95), [(0, 3.9), (0.7, 3.9), (1, 3.5)], 32)
    spun(p, "Detail", (0, 0, -3.95), (0, 0, -3.55), [(0, 3.3), (0.6, 3.3), (1, 3.0)], 32)
    boltring(p, (0, 0, -3.55), X_, Y_, 2.6, 8, 0.28)
    # flywheel: thick rim, spokes, bolts
    w = [(-1.5, 2.9), (-1.5, 3.65), (-1.1, 4.0), (1.1, 4.0), (1.5, 3.65), (1.5, 2.9), (1.1, 2.65), (-1.1, 2.65)]
    p.loft("Hardware", F, [[C + X_ * x + rad(360 * i / 32) * r for i in range(32)] for x, r in w + w[:1]], False)
    p.loft(
        "Accent",
        F,
        [
            [C + X_ * x + rad(360 * i / 32) * r for i in range(32)]
            for x, r in ((-0.45, 3.9), (-0.45, 4.12), (0.45, 4.12), (0.45, 3.9), (-0.45, 3.9))
        ],
        False,
    )
    for s in (-1, 1):
        f = face(C + X_ * s * 0.5, Y_, Z_, (s, 0, 0))
        for i in range(6):
            m = Matrix.Rotation(TAU * i / 6 + 0.25, 4, "Z")
            p.slab("Detail", f @ m, [(0.6, -0.6), (2.85, -0.38), (2.85, 0.38), (0.6, 0.6)], 0.6, 0.14)
        fr = face(C + X_ * s * 1.45, Y_, Z_, (s, 0, 0))
        for i in range(12):
            a = TAU * i / 12
            p.bolt(fr, math.cos(a) * 3.28, math.sin(a) * 3.28, 0.02, 0.28, "Detail")
    spun(p, "Secondary", C - X_ * 1.4, C + X_ * 1.4, [(0, 0.9), (0.15, 1.25), (0.85, 1.25), (1, 0.9)], 16)
    spun(p, "Detail", C - X_ * 4.5, C + X_ * 4.5, [(0, 0.5), (0.04, 0.65), (0.96, 0.65), (1, 0.5)], 14)
    # yoke arms
    for s in (-1, 1):
        f = face(Vector((s * 2.35, 0.3, 0)), Y_ * s, Z_, (s, 0, 0))
        out = [(-3.1, -4.2), (3.1, -4.2), (1.45, 1.0), (0.9, 1.9), (-0.9, 1.9), (-1.45, 1.0)]
        p.slab("Primary", f, out, 0.75, 0.16)
        p.slab("Secondary", f @ Matrix.Translation((0, 0, 0.72)), [(-1.9, -3.0), (1.9, -3.0), (0.95, -0.9), (-0.95, -0.9)], 0.35, 0.09)
        edge(p, f @ Matrix.Translation((0, -3.55, 0)), 4.6, 0.8, 0.77)
        for x in (-1, 1):
            hexrow(p, f, (x * 1.1, -2.6), (x * 0.65, -1.3), 2, 1.07, 0.26)
        spun(p, "Hardware", C + X_ * s * 3.0, C + X_ * s * 3.75, [(0, 1.45), (0.6, 1.45), (1, 1.2)], 16)
        spun(p, "Accent", C + X_ * s * 3.75, C + X_ * s * 4.15, [(0, 1.0), (0.6, 1.0), (1, 0.8)], 16)
        boltring(p, C + X_ * s * 3.75, Y_, Z_, 1.2, 6, 0.2)
        # cable from the base to the axle
        pts = [Vector((s * 4.5, -2.4, -4.7)), Vector((s * 5.2, -2.6, -2.4)), Vector((s * 5.0, -0.6, -0.2)), C + X_ * s * 4.3]
        pipe(p, "Hardware", pts, 0.38, 10, 4)
        spun(p, "Detail", pts[0] - Z_ * 0.1, pts[0] + Z_ * 0.8, [(0, 0.65), (0.7, 0.6), (1, 0.42)], 12)
        spun(p, "Detail", C + X_ * s * 4.0, C + X_ * s * 4.75, [(0, 0.6), (0.7, 0.6), (1, 0.4)], 12)
    # slanted shield plates over the top and the back
    for k, (a0, a1) in enumerate(((58, 100), (106, 148), (154, 196))):
        m = (a0 + a1) / 2
        n = rad(m)
        up = X_.cross(n).normalized()
        f = face(C + n * 4.38, X_, up, n)
        p.slab("Hardware", f @ Matrix.Translation((0, 0, -0.12)), box(-2.35, -1.62, 2.35, 1.62, 0.6), 0.25, 0.06)
        p.slab("Secondary", f, box(-2.15, -1.48, 2.15, 1.48, 0.55), 0.5, 0.14)
        for x in (-1.7, 1.7):
            hexrow(p, f, (x, -0.9), (x, 0.9), 3, 0.5, 0.23)
        if k == 1:
            cage(p, f @ Matrix.Translation((0, 0, 0.5)), 2.4, 2.0, 0.38, 0.65, 0.09, 0.17)
        else:
            edge(p, f, 2.6, 1.1, 0.52)
    for s in (-1, 1):
        pipe(p, "Hardware", [C + X_ * s * 2.35 + rad(a) * 4.25 for a in range(55, 201, 29)], 0.3, 8, 1)
        for a in (80, 140):
            pipe(p, "Hardware", [C + X_ * s * 2.9 + rad(a) * 0.9, C + X_ * s * 2.35 + rad(a) * 4.25], 0.32, 8, 1)
    # ram bar in front
    rambar(p, [(-3.9, 3.4, -4.6), (-3.9, 5.35, -1.2), (3.9, 5.35, -1.2), (3.9, 3.4, -4.6)], 0.42, (1,))
    for s in (-1, 1):
        pipe(p, "Hardware", [(s * 3.0, 1.6, -1.6), (s * 3.9, 5.0, -1.8)], 0.3, 8, 1)
        clampblock(p, (s * 3.9, 4.6, -2.5), Vector((0, 1.95, 3.4)), 0.42)
    chips(p, 10, 4, "Secondary", 0.35)
    return b
