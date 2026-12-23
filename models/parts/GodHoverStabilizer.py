"""God hover stabilizer, "Divine Balance" (Final Judgment). A golden balance in the round: behind a turning sun ring stands a short
collar, on it a ring that rocks on its two pivots, and on rigid arms of that ring two pans that each weigh a forked bolt"""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#f1eadb",
    Secondary="#1c36b0",
    Accent="#d98e12",
    Hardware="#2a2436",
    Ivory="#fbf3df",
    Gold="#f7bb2c",
)
MESHES = {
    "Accent.LawA": [("beam*", None)],
    "Glow.LawA": [("bolt*", None)],
    "Accent.HaloA": [("sun*", None)],
    "Primary": [("*", ("Primary", "Ivory", "Secondary"))],
    "Accent": [("*", ("Accent", "Gold", "Hardware"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
PLAIN = 9000
# The middle of the rocking ring, where the pans stand out from it, and the height of their rims.
PIVOT = Vector((0, 0, -0.35))
OUT, RIM = 4.35, 0.45
# The two bolts, as points over their pan: the trunk and one fork.
TRUNK = [(0, 0, 0), (0.45, 0.1, 1.05), (-0.3, -0.1, 1.6), (0.3, 0.05, 2.7), (-0.2, 0, 3.15), (0.15, 0, 4.3)]
FORK = [(-0.3, -0.1, 1.6), (-0.95, -0.15, 2.2), (-0.7, -0.1, 2.55), (-1.15, -0.1, 3.4)]


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zt(q, ch, prof, n=64, at=(0, 0, 0)):
    """A lathed ring around an upright axis from (z, r) points."""
    q.loft(
        ch,
        Matrix.Translation(at),
        [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def forks(s):
    """The two strokes of one bolt where they stand, with the thickness at each point."""
    foot = Vector((s * OUT, 0, RIM))
    for path, wide in ((TRUNK, [0.4, 0.42, 0.38, 0.34, 0.28, 0.04]), (FORK, [0.3, 0.26, 0.2, 0.03])):
        yield [foot + Vector((x * s, y, z)) for x, y, z in path], wide


def stroke(q, path, wide):
    """A flat-edged stroke of lightning: a thin star in cross section, a white middle with four sharp blue edges."""
    rings = []
    for i, (c, w) in enumerate(zip(path, wide)):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized() if abs(d.y) > 0.9 else Vector(Y).cross(d).normalized()
        v = d.cross(u)
        rings.append(
            [tuple(c + (u * math.cos(TAU * k / 8) + v * math.sin(TAU * k / 8)) * w * (1 if k % 2 == 0 else 0.34)) for k in range(8)]
        )
    q.loft("Glow", Matrix.Translation(-PIVOT), rings)


def build():
    b = Remake("GodHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the collar: round, short and thick: marble drum, gold mouldings and a blue band with gold studs
    zt(p, "Primary", [(-6, 0.4), (-6, 2.95), (-5.7, 3.1), (-5.45, 2.95), (-5.45, 0.4)])
    zt(p, "Secondary", [(-5.45, 0.4), (-5.45, 2.8), (-4.55, 2.8), (-4.55, 0.4)])
    zt(p, "Primary", [(-4.55, 0.4), (-4.55, 2.95), (-4.2, 2.9), (-3.55, 2.1), (-3.55, 0.4)])
    for z, r in ((-5.45, 3.05), (-4.55, 3.05)):
        zt(p, "Gold", [(z - 0.13, r - 0.4), (z - 0.13, r), (z, r + 0.1), (z + 0.13, r), (z + 0.13, r - 0.4)])
    for i in range(12):
        a = TAU * i / 12
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab("Gold", face(e * 2.82 + Vector((0, 0, -5.0)), t, Z, e), poly(4, 0.36, 0), 0.24, 0.06)
        arc(p, "Gold", FLAT, 2.6, 3.0, a + 0.22, a + 0.3, -5.4, -4.6, 0.08, 2)
    # the sun ring around the collar: two gold hoops, a blue track, and sixteen faceted rays that rise, long and short
    sun = b.node("sun", (0, 0, 0))
    for r0, r1 in ((2.85, 3.25), (3.75, 4.15)):
        zt(sun, "Gold", [(-4.1, r0 + 0.08), (-4.1, r1 - 0.08), (-3.9, r1), (-3.55, r1 - 0.14), (-3.55, r0 + 0.14), (-3.9, r0)])
    zt(sun, "Secondary", [(-4.05, 3.2), (-4.05, 3.8), (-3.75, 3.8), (-3.75, 3.2)])
    for i in range(16):
        a = TAU * i / 16
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        far, wide, high = (5.95, 0.62, -2.15) if i % 2 == 0 else (5.05, 0.42, -2.9)
        root, tip = e * 3.9 + Vector((0, 0, -3.8)), e * far + Vector((0, 0, high))
        mid = root.lerp(tip, 0.28)
        for side, ch in ((1, "Gold" if i % 2 == 0 else "Secondary"), (-1, "Accent" if i % 2 == 0 else "Secondary")):
            sun.loft(
                ch,
                FLAT,
                [
                    [tuple(c + t * side * wd), tuple(c + Vector((0, 0, lift))), tuple(c - Vector((0, 0, 0.12)))][::side]
                    for c, wd, lift in ((root, wide * 0.6, 0.3), (mid, wide, 0.38), (tip, 0.02, 0.03))
                ],
            )
        if i % 2 == 0:
            sun.ball("Gold", e * 3.5 + Vector((0, 0, -3.5)), 0.2, 10)
    # the stem: a fluted column and the fork that carries the ring by its two pivots
    zt(p, "Gold", [(-3.6, 0.3), (-3.6, 1.5), (-3.2, 1.35), (-2.9, 0.8), (-1.5, 0.65), (-1.25, 1.05), (-1.0, 0.3)], 32)
    for i in range(8):
        a = TAU * i / 8
        pipe(p, "Secondary", [P2(a, 0.82, -2.85), P2(a, 0.66, -1.5)], 0.14, 6, 1)
    for s in (-1, 1):
        path = [(0, s * 0.7, -2.0), (0, s * 1.55, -1.8), (0, s * 2.1, -1.0), (0, s * 2.05, PIVOT.z)]
        p.bent("Gold", path, [0.95, 0.75, 0.65, 0.95], 0.4, X, 0.1)
        p.bent("Secondary", [(0.24, s * 1.1, -1.95), (0.24, s * 1.6, -1.75), (0.24, s * 2.05, -1.0)], [0.2, 0.2, 0.2], 0.12, X, 0.03)
        spun(p, "Gold", (0, s * 1.7, PIVOT.z), (0, s * 3.15, PIVOT.z), ring(0, 0.34, 1.65, 0.08), 16)
        spun(p, "Accent", (0, s * 3.0, PIVOT.z), (0, s * 3.4, PIVOT.z), [(0, 0.62), (0.6, 0.55), (1, 0.18)], 8)
    # the light of the verdict in the middle: a faceted star stone on the stem
    spun(p, "Gold", (0, 0, -1.1), (0, 0, -0.75), [(0, 0.6), (0.6, 0.95), (1, 0.75)], 8)
    spun(p, "Glow", (0, 0, -0.8), (0, 0, 0.85), [(0, 0.3), (0.42, 0.78), (1, 0.03)], 8)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        p.horn("Gold", [P2(a, 0.8, -0.85), P2(a, 1.25, -0.3), P2(a, 1.0, 0.45)], [0.2, 0.15, 0.03], 6)
    # the balance: a ring around the middle that rocks, with a rigid arm out to each pan
    q = b.node("beam", PIVOT)
    q_loft = q.loft
    q.loft = lambda ch, place, rings, caps=True: q_loft(ch, Matrix.Translation(-PIVOT) @ place, rings, caps)
    z = PIVOT.z
    zt(
        q,
        "Gold",
        [
            (z - 0.32, 2.3),
            (z - 0.32, 2.72),
            (z - 0.16, 2.88),
            (z + 0.16, 2.88),
            (z + 0.32, 2.72),
            (z + 0.32, 2.3),
            (z + 0.16, 2.18),
            (z - 0.16, 2.18),
        ],
    )
    for k in (-0.34, 0.34):
        zt(q, "Secondary", [(z + k - 0.05, 2.36), (z + k - 0.05, 2.64), (z + k + 0.05, 2.64), (z + k + 0.05, 2.36)])
    for i in range(24):
        a = TAU * i / 24
        q.ball("Ivory", P2(a, 2.9, z), 0.15, 8)
    for s in (-1, 1):
        v = lambda x, y, h: Vector((s * x, y, h))
        for y in (-0.6, 0.6):
            q.bent("Gold", [v(2.5, y, z + 0.1), v(3.2, y, z + 0.14), v(OUT, y * 0.75, RIM - 0.62)], [0.5, 0.4, 0.34], 0.34, Y, 0.08)
            q.bent("Accent", [v(2.45, y, z - 0.3), v(3.1, y, -1.55), v(OUT, y * 0.5, RIM - 1.0)], [0.34, 0.3, 0.3], 0.26, Y, 0.06)
        spun(q, "Secondary", v(3.05, 0, -1.45), v(3.05, 0, z + 0.2), [(0, 0.2), (0.5, 0.27), (1, 0.2)], 10)
        at = (s * OUT, 0, 0)
        zt(
            q,
            "Gold",
            [
                (RIM - 1.15, 0.2),
                (RIM - 0.95, 0.95),
                (RIM - 0.5, 1.42),
                (RIM, 1.58),
                (RIM + 0.22, 1.5),
                (RIM - 0.08, 1.34),
                (RIM - 0.55, 0.85),
                (RIM - 0.68, 0.2),
            ],
            36,
            at=at,
        )
        zt(q, "Accent", [(RIM - 0.08, 1.45), (RIM - 0.08, 1.6), (RIM + 0.14, 1.6), (RIM + 0.22, 1.45)], 36, at=at)
        zt(q, "Ivory", [(RIM - 0.68, 0.05), (RIM - 0.56, 0.85), (RIM - 0.14, 1.3), (RIM - 0.5, 0.05)], 36, at=at)
        zt(q, "Secondary", [(RIM - 0.52, 1.24), (RIM - 0.32, 1.45), (RIM - 0.24, 1.38), (RIM - 0.45, 1.18)], 36, at=at)
        spun(q, "Gold", v(OUT, 0, RIM - 1.7), v(OUT, 0, RIM - 1.05), [(0, 0.05), (0.3, 0.26), (0.55, 0.14), (0.8, 0.42), (1, 0.3)], 12)
        spun(q, "Accent", v(OUT, 0, RIM - 0.68), v(OUT, 0, RIM + 0.05), [(0, 0.55), (0.5, 0.4), (1, 0.28)], 8)
        for j in range(8):
            a = TAU * j / 8 + TAU / 16
            q.ball("Gold", v(OUT, 0, 0) + P2(a, 1.56, RIM + 0.04), 0.13, 8)
        bolt = b.node(f"bolt{(s + 1) // 2}", PIVOT)
        for path, wide in forks(s):
            stroke(bolt, path, wide)
    b.shine = dict(Primary=(0.1, 0.32), Secondary=(0.6, 0.28), Accent=(0.8, 0.36), Gold=(0.8, 0.34), Ivory=(0.2, 0.3))
    b.spots["pivot"] = list(PIVOT)
    b.spots["pans"] = [[s * OUT, 0, RIM] for s in (-1, 1)]
    b.spots["strokes"] = [[[list(c) for c in path] for path, _ in forks(s)] for s in (-1, 1)]
    return b


def near(point):
    """How far a point is from the middle of the nearest stroke."""
    best = 9.0
    for s in (-1, 1):
        for path, _ in forks(s):
            for a, c in zip(path, path[1:]):
                d = c - a
                t = min(1, max(0, (point - a).dot(d) / d.dot(d)))
                best = min(best, (point - a - d * t).length)
    return best


def judged(point):
    """The bolts: white in the middle, blue violet towards the edges."""
    return [(1.00, 1.00, 1.00), (0.64, 0.55, 1.00), (0.29, 0.13, 0.88)], (near(point) - 0.08) / 0.22


SHADES = {"Glow.LawA": lit(GLOW, judged), "Glow": lambda point, _facing: (1.0, 0.72, 0.2)}
