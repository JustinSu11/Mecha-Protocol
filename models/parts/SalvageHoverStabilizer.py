"""Salvage hover stabilizer. A heavy flywheel in a yoke made of two mismatched arms, on a bearing off another machine, under a
guard of odd plates, joined with bare steel adapter plates, new bolts, clamps and a ratchet strap."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
MESHES = meshes()
MESHES.pop("Glow")

XV, ZV = Vector((1, 0, 0)), Vector((0, 0, 1))
C = Vector((0, 0, 0.55))  # the axle
R = 4.0


def face_(o, t, u, e):
    return frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)


def P(a, r, x=0.0):
    """A point around the axle: a is the angle from forward, over the top to the back."""
    return C + Vector((x, math.cos(a) * r, math.sin(a) * r))


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    b = Remake("SalvageHoverStabilizer", (12, 12, 12), PAINT, MESHES)
    look(b, **MAT)
    p = b.main
    # ---- the base: a round bolted flange, an orange bearing housing and a steel race
    spun(p, "Ivory", (0, 0, -6), (0, 0, -5.3), [(0, 5.5), (0.15, 5.8), (0.85, 5.8), (1, 5.5)], 32)
    for i in range(18):
        a = TAU * i / 18 + 0.3
        p.bolt(frame((math.cos(a) * 5.15, math.sin(a) * 5.15, -5.35), X, Y), 0, 0, 0, 0.3, "Detail")
    spun(p, "Primary", (0, 0, -5.35), (0, 0, -4.5), [(0, 4.6), (0.6, 4.6), (1, 4.1)], 28)
    spun(p, "Hardware", (0, 0, -4.55), (0, 0, -4.15), [(0, 3.7), (1, 3.7)], 24)
    spun(p, "Ivory", (0, 0, -4.2), (0, 0, -3.75), [(0, 3.4), (0.7, 3.4), (1, 3.0)], 24)
    for i in range(8):
        a = TAU * i / 8
        p.bolt(frame((math.cos(a) * 4.0, math.sin(a) * 4.0, -4.55), X, Y), 0, 0, 0, 0.22, "Detail")
    # ---- two yoke arms from two machines, each doubled by a steel plate
    for s, ch in ((1, "Accent"), (-1, "Secondary")):
        f = face_((s * 2.65, 0, 0), Y, Z, (s, 0, 0))
        k = 1 if f.col[0][1] > 0 else -1
        arm = [
            (k * y, z) for y, z in ((-3.4, -4.5), (3.4, -4.5), (2.9, -2.6), (1.6, 0.6), (1.1, 1.9), (-1.1, 1.9), (-1.6, 0.6), (-2.9, -2.6))
        ]
        p.slab(ch, f, arm if k > 0 else arm[::-1], 1.0, 0.22)
        plate = [(k * y, z) for y, z in ((-2.4, -3.9), (2.4, -3.9), (1.0, -1.2), (-1.0, -1.2))]
        p.slab("Ivory", f @ Matrix.Translation((0, 0, 0.95)), plate if k > 0 else plate[::-1], 0.3, 0.09)
        for y, z in ((-1.8, -3.5), (1.8, -3.5), (0, -1.7)):
            p.bolt(f, k * y, z, 1.22, 0.3, "Detail")
        e = C + XV * s * 3.6
        spun(p, "Hardware", e, e + XV * s * 0.75, [(0, 1.6), (0.7, 1.6), (1, 1.35)], 20)
        flange(p, e + XV * s * 0.85, XV * s, 0.7, 1.5, 0.4, 8)
        spun(p, "Primary", e + XV * s * 0.9, e + XV * s * 1.55, [(0, 0.85), (0.6, 0.8), (1, 0.55)], 18)
        spun(p, "Detail", e + XV * s * 1.5, e + XV * s * 1.9, [(0, 0.4), (1, 0.3)], 6)
        # a hose from the base to the axle
        braid(p, [(s * 3.2, -3.8, -4.6), (s * 4.7, -3.4, -3.2), (s * 4.9, -2.0, -0.8), (s * 4.55, -0.7, 0.4)], 0.32, "Ivory", "Hardware")
    spun(p, "Ivory", C - XV * 3.7, C + XV * 3.7, [(0, 0.65), (1, 0.65)], 14)
    # ---- the flywheel: a thick rim in sea green with a steel tyre, orange hub and fat spokes
    for r0, r1, w, ch in ((2.95, 3.75, 1.5, "Accent"), (3.7, R, 1.0, "Ivory")):
        prof = [(-w, r0), (-w, r1 - 0.2), (-w + 0.2, r1), (w - 0.2, r1), (w, r1 - 0.2), (w, r0)]
        p.loft(
            ch,
            F,
            [
                [tuple(C + Vector((x, math.cos(TAU * i / 32) * r, math.sin(TAU * i / 32) * r))) for i in range(40)]
                for x, r in prof + prof[:1]
            ],
            False,
        )
    spun(p, "Primary", C - XV * 1.3, C + XV * 1.3, [(0, 0.9), (0.15, 1.3), (0.85, 1.3), (1, 0.9)], 20)
    for i in range(5):
        a = TAU * i / 5 + 0.35
        d = Vector((0, math.cos(a), math.sin(a)))
        p.bent("Hardware", [C + d * 1.1, C + d * 3.1], [1.0, 0.8], 1.1, XV.cross(d), 0.2)
        p.bent("Ivory", [C + d * 1.3 + XV * 0.65, C + d * 3.0 + XV * 0.65], [0.45, 0.4], 0.25, XV.cross(d))
        p.bent("Ivory", [C + d * 1.3 - XV * 0.65, C + d * 3.0 - XV * 0.65], [0.45, 0.4], 0.25, XV.cross(d))
    for i in range(8):
        a = TAU * i / 8
        for s in (1, -1):
            at = C + Vector((s * 1.42, math.cos(a) * 3.35, math.sin(a) * 3.35))
            p.bolt(face_(at, (0, 1, 0), (0, 0, 1), (s, 0, 0)), 0, 0, 0, 0.27, "Detail")
    # ---- the guard over the top and the back: three plates from three machines
    for ch, a0, a1, w in (("Primary", 52, 106, 2.5), ("Secondary", 112, 162, 2.3), ("Accent", 168, 204, 2.5)):
        pts = [P(math.radians(a0 + (a1 - a0) * i / 5), 4.75) for i in range(6)]
        p.bent(ch, pts, [w * 1.7] + [w * 2] * 4 + [w * 1.7], 0.5, XV, 0.18)
        for a in (a0 + 7, a1 - 7):
            a = math.radians(a)
            out = Vector((0, math.cos(a), math.sin(a)))
            for s in (1, -1):
                p.bolt(face_(P(a, 4.95, s * (w - 0.5)), XV, XV.cross(out), out), 0, 0, 0, 0.27, "Detail")
    # steel adapter bands over the gaps, and a strap with its buckle
    for a in (109, 165):
        p.bent("Ivory", [P(math.radians(a + d), 4.97) for d in (-7, 0, 7)], [5.2] * 3, 0.3, XV, 0.1)
        for x in (-1.7, 0, 1.7):
            t = math.radians(a)
            out = Vector((0, math.cos(t), math.sin(t)))
            p.bolt(face_(P(t, 5.08, x), XV, XV.cross(out), out), 0, 0, 0, 0.25, "Detail")
    p.bent("Gold", [P(math.radians(a), 5.1) for a in range(55, 210, 14)], [0.8] * 12, 0.2, XV)
    out = Vector((0, math.cos(math.radians(150)), math.sin(math.radians(150))))
    ratchet(p, P(math.radians(150), 5.1), XV.cross(out), out, 0.6)
    number(
        p,
        face_(P(math.radians(132), 5.02), XV, XV.cross(P(math.radians(132), 1) - C), P(math.radians(132), 1) - C),
        "7",
        1.6,
        "Hardware",
        2,
        0.05,
    )
    # the guard hangs on two brackets from the arms
    for s, c in ((1, "Primary"), (-1, "Accent")):
        twin_bracket(p, (s * 3.3, -0.6, 1.2), P(math.radians(130), 4.6, s * 2.3), 0.4, XV, 0.22, "Ivory", c)
        twin_bracket(p, (s * 3.0, -2.6, -3.4), P(math.radians(194), 4.6, s * 2.0), 0.4, XV, 0.2, c, "Ivory")
    for ch, n, s in (("Primary", 8, 3), ("Secondary", 5, 5), ("Accent", 7, 8)):
        chips(p, n, s, ch, 0.6)
    return b
