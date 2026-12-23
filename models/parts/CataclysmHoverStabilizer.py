"""Cataclysm hover stabilizer, "Eye of the Storm" (Hurricane). A ball of perfectly still water lies level in the eye of a machine
storm: a waterspout of turbine blades spins under it, four armored storm arms wheel around it and torn vanes circle loose"""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#1b5f99",
    Secondary="#132b48",
    Accent="#d98a42",
    Hardware="#16191f",
    Detail="#c3ced6",
    Ivory="#e8f2f4",
    Gold="#e9b646",
)
MESHES = {
    "Primary.HaloA": [("storm*", None)],
    "Secondary.HaloB": [("loose*", None)],
    "Secondary": [("*", ("Primary", "Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Gold", "Detail"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#86eaff"
PLAIN = 9000
# The middle of the water ball.
EYE = Vector((0, 0, 1.75))
ARMS, LOOSE = 4, 4


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zt(q, ch, prof, n=48, turn=0.0):
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def plate(q, ch, rows):
    """A thick armor plate from rows of (inner top, outer top) points."""
    rings = []
    for a, b, thick in rows:
        n = Vector((0, 0, thick))
        d = (b - a).normalized() * min(0.14, thick * 0.4)
        rings.append([tuple(v) for v in (a - n / 2 + d, b - n / 2 - d, b, b + n / 2 - d, a + n / 2 + d, a)])
    q.loft(ch, FLAT, rings)


def arm(u, k=0):
    """The middle line of a storm arm: it winds outwards and climbs like the rim of a whirlpool."""
    a = TAU * k / ARMS + u * 2.5
    return a, 2.55 + 2.55 * u**0.8, -0.85 + 2.0 * u**1.5


def build():
    b = Remake("CataclysmHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the foot: a round storm drain plate with a grate and six anchor lugs
    zt(p, "Hardware", [(-6, 0.3), (-6, 4.0), (-5.6, 4.25), (-5.3, 3.9), (-5.3, 0.3)])
    zt(p, "Accent", [(-5.35, 3.2), (-5.35, 3.75), (-5.05, 3.6), (-5.05, 3.2)])
    for i in range(6):
        a = TAU * i / 6
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab(
            "Secondary", frame(e * 3.7 + Vector((0, 0, -6)), e, t), [(0, -0.9), (1.0, -0.65), (1.35, 0), (1.0, 0.65), (0, 0.9)], 0.75, 0.18
        )
        p.bolt(frame(e * 4.45 + Vector((0, 0, -5.26)), X, Y), 0, 0, 0, 0.36)
    for i in range(24):
        a = TAU * i / 24
        p.slab("Detail", frame(P2(a, 1.6, -5.32), P2(a, 1), P2(a + math.pi / 2, 1)), box(0, -0.11, 1.55, 0.11), 0.14, 0.03)
    # the still core of the spout: a column with light slits
    zt(p, "Secondary", [(-5.35, 0.2), (-5.35, 1.45), (-4.6, 0.85), (-1.6, 0.7), (-0.7, 1.5), (-0.55, 0.2)], 32)
    for z in (-4.3, -3.2, -2.1):
        zt(p, "Gold", [(z - 0.14, 0.6), (z - 0.14, 1.02), (z + 0.14, 1.02), (z + 0.14, 0.6)], 32)
    g = b.node("slits", (0, 0, 0))
    for i in range(6):
        a = TAU * i / 6 + 0.2
        for z0, z1 in ((-4.05, -3.45), (-2.95, -2.35), (-1.9, -1.4)):
            pipe(g, "Glow", [P2(a, 0.8, z0), P2(a, 0.8, z1)], 0.13, 8, 1)
    # three buttresses carry the cup of the eye
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        V_ = lambda r, z: e * r + Vector((0, 0, z))
        p.bent(
            "Secondary",
            [V_(3.5, -5.3), V_(4.35, -4.2), V_(4.2, -2.6), V_(3.0, -1.35), V_(2.0, -0.75)],
            [1.45, 1.05, 0.9, 0.85, 0.9],
            0.7,
            t,
            0.18,
        )
        p.bent("Ivory", [V_(4.75, -4.3), V_(4.6, -2.7), V_(3.35, -1.2)], [0.45, 0.4, 0.35], 0.22, t, 0.06)
        p.piston(V_(2.4, -4.9), V_(3.85, -2.9), 0.32, 0.42)
        for r, z in ((4.72, -4.15), (4.5, -2.7)):
            f = face(V_(r + 0.12, z), t, Z, e)
            p.bolt(f, 0.3, 0, 0, 0.2)
            p.bolt(f, -0.3, 0, 0, 0.2)
        spun(p, "Accent", V_(3.55, -5.0) - t * 0.95, V_(3.55, -5.0) + t * 0.95, ring(0, 0.45, 1.9, 0.12), 14)
    # the cup: a copper ring with a seal that the water lies in, and three small pads
    zt(p, "Accent", [(-0.95, 1.5), (-0.95, 2.15), (-0.7, 2.4), (-0.35, 2.3), (-0.3, 1.9), (-0.55, 1.5)])
    zt(p, "Hardware", [(-0.45, 1.55), (-0.45, 2.05), (-0.15, 2.0), (-0.15, 1.6)])
    for i in range(16):
        a = TAU * i / 16
        e = P2(a, 1)
        trim.bolt(face(e * 2.36 + Vector((0, 0, -0.62)), P2(a + math.pi / 2, 1), Z, e), 0, 0, 0, 0.14)
    w = b.node("water", (0, 0, 0))
    bmesh.ops.create_icosphere(w.mesh["Glow"], subdivisions=4, radius=2.4, matrix=Matrix.Translation(EYE))
    # the spinning storm: a spout of twisted blades between toothed rings
    s = b.node("storm", (0, 0, 0))
    for k in range(7):
        pts, wide, widths = [], [], []
        for i in range(9):
            u = i / 8
            a = TAU * k / 7 + u * 2.3
            r = 1.35 + 1.55 * u**1.6
            pts.append(P2(a, r, -4.75 + 3.3 * u))
            wide.append(P2(a, 1, 0.25))
            widths.append(0.65 + 0.85 * math.sin(math.pi * (0.15 + 0.75 * u)))
        s.bent("Primary" if k % 2 else "Ivory", pts, widths, 0.2, wide, 0.05)
        pipe(s, "Accent", [p_ + Vector(w_).normalized() * (d * 0.5) for p_, w_, d in zip(pts, wide, widths)], 0.11, 6, 2)
    for z, r in ((-4.55, 1.75), (-3.0, 2.1), (-1.55, 3.05)):
        zt(s, "Hardware", [(z - 0.2, r - 0.25), (z - 0.2, r + 0.12), (z + 0.2, r + 0.12), (z + 0.2, r - 0.25)])
        zt(s, "Gold", [(z - 0.05, r), (z - 0.05, r + 0.22), (z + 0.05, r + 0.22), (z + 0.05, r)])
    # the four storm arms: overlapping plates with a white leading edge, a copper spine and vent slats
    for k in range(ARMS):
        for j, (u0, u1) in enumerate(((0.0, 0.3), (0.25, 0.55), (0.5, 0.78), (0.73, 1.0))):

            def rows(inner, outer, lift, th):
                out = []
                for i in range(6):
                    u = u0 + (u1 - u0) * i / 5
                    a, r, z = arm(u, k)
                    wd = 1.55 * (1 - 0.72 * u) + 0.2
                    a1 = a - 0.1
                    out.append(
                        (
                            P2(a, r + wd * inner, z + lift + wd * inner * 0.35 + j * 0.07),
                            P2(a1, r + wd * outer, z + lift + wd * outer * 0.35 + j * 0.07),
                            th,
                        )
                    )
                return out

            plate(s, "Primary" if j % 2 == 0 else "Secondary", rows(-0.55, 0.5, 0, 0.34))
            plate(s, "Ivory", rows(0.34, 0.62, 0.14, 0.26))
            plate(s, "Secondary" if j % 2 == 0 else "Primary", rows(-0.28, 0.12, 0.24, 0.2))
            for u in (u0 + 0.06, u1 - 0.08):
                a, r, z = arm(u, k)
                s.rivet(frame(P2(a, r - 0.12, z + 0.33 + j * 0.07), X, Y), 0, 0, 0, 0.17)
        pipe(
            s,
            "Accent",
            [P2(a, r - (1.55 * (1 - 0.72 * u) + 0.2) * 0.55, z - 0.02) for u in [i / 14 for i in range(15)] for a, r, z in [arm(u, k)]],
            0.14,
            8,
            2,
        )
        a, r, z = arm(1.0, k)
        s.horn("Ivory", [P2(a - 0.05, r, z + 0.3), P2(a + 0.2, r + 0.22, z + 0.55), P2(a + 0.42, r + 0.2, z + 0.95)], [0.3, 0.2, 0.03], 6)
    # loose in the wind: two torn weather vanes and two cups of a wind gauge
    for i in range(LOOSE):
        a = TAU * i / LOOSE + 0.55
        q = b.node(f"loose{i}", P2(a, 4.55, 3.55 + (0.55 if i % 2 else 0)), (0, 0, a + math.pi / 2), 0.05)
        if i % 2 == 0:
            f = frame((0, 0.09, 0), X, Z)
            q.slab("Ivory", f, [(-1.5, -0.95), (-0.55, -0.3), (-0.55, 0.3), (-1.55, 0.9), (-1.15, 0.2), (-1.35, -0.15)], 0.18, 0.04)
            q.slab(
                "Primary", frame((0, 0.13, 0), X, Z), [(-1.35, -0.7), (-0.7, -0.22), (-0.7, 0.22), (-1.35, 0.65), (-1.0, 0.1)], 0.26, 0.04
            )
            pipe(q, "Accent", [(-0.75, 0, 0), (0.95, 0, 0)], 0.14, 8, 1)
            q.slab("Gold", f, [(0.8, -0.48), (1.65, 0), (0.8, 0.48), (1.0, 0)], 0.2, 0.05)
            spun(q, "Hardware", (0, 0, -0.35), (0, 0, 0.35), ring(0, 0.3, 0.7, 0.07), 12)
            spun(q, "Gold", (0, 0, 0.33), (0, 0, 0.6), [(0, 0.2), (1, 0.05)], 10)
        else:
            # a cup: a deep shell with a rim, on a broken arm
            q.turned(
                "Primary",
                (-0.45, 0, 0),
                (0.6, 0, 0),
                [(0, 0.1), (0.1, 0.45), (0.35, 0.72), (0.7, 0.86), (1, 0.9), (1.0, 0.76), (0.7, 0.7), (0.3, 0.45), (0.2, 0.05)],
                24,
            )
            q.turned("Ivory", (0.5, 0, 0), (0.72, 0, 0), ring(0.76, 0.98, 0.22, 0.05), 24)
            pipe(q, "Accent", [(-0.4, 0, 0), (-1.0, 0, -0.05), (-1.5, 0.05, -0.3)], 0.15, 8, 3)
            spun(q, "Hardware", (-1.55, 0.05, -0.33), (-1.3, 0.03, -0.2), ring(0, 0.27, 0.28, 0.05), 10)
    b.shine = dict(
        Primary=(0.55, 0.3), Secondary=(0.55, 0.38), Accent=(0.85, 0.36), Detail=(0.8, 0.35), Ivory=(0.15, 0.4), Gold=(0.75, 0.34)
    )
    b.spots["eye"] = list(EYE)
    b.spots["loose"] = LOOSE
    chips(p, 30, 3, "Secondary", 0.7)
    return b
