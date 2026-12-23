"""God hover stabilizer, "Divine Balance" (Final Judgment). Golden scales on the sword of judgment: a bolt of lightning lies weighed
in each pan, the beam rocks to find its level, and a great wheel of rays turns behind the light at its fulcrum"""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#f1eadb",
    Secondary="#1c36b0",
    Accent="#e8ac2c",
    Hardware="#2a2436",
    Detail="#cfd8e6",
    Ivory="#fbf3df",
    Gold="#f7bb2c",
)
MESHES = {
    "Accent.LawA": [("beam*", None)],
    "Glow.LawA": [("bolt*", None)],
    "Accent.HaloA": [("halo*", None)],
    "Primary": [("*", ("Primary", "Ivory", "Detail"))],
    "Accent": [("*", ("Accent", "Gold", "Hardware", "Secondary"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#fff29a"
PLAIN = 9000
# The knife edge that the beam rests on.
PIVOT = Vector((0, 0, 2.55))
# Where the pans hang, out from the middle, and the height of their rims.
OUT, RIM = 4.2, -1.7


def zt(q, ch, prof, n=48, turn=0.0, at=(0, 0, 0)):
    q.loft(
        ch,
        Matrix.Translation(at),
        [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def upright(at, s=1):
    """A plane that faces -y (s = 1) or +y (s = -1)."""
    return face(at, X, Z, yv(-s))


def build():
    b = Remake("GodHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the plinth: eight sided steps of marble with gold mouldings and a blue band with gold studs
    zt(p, "Primary", [(-6, 0.3), (-6, 3.95), (-5.65, 4.1), (-5.35, 3.9), (-5.35, 0.3)], 8, TAU / 16)
    zt(p, "Accent", [(-5.42, 3.0), (-5.42, 3.75), (-5.25, 3.85), (-5.12, 3.65), (-5.12, 3.0)], 8, TAU / 16)
    zt(p, "Secondary", [(-5.2, 0.3), (-5.2, 3.15), (-4.7, 3.0), (-4.7, 0.3)], 8, TAU / 16)
    zt(p, "Primary", [(-4.75, 0.3), (-4.75, 3.15), (-4.5, 3.2), (-4.2, 2.2), (-4.2, 0.3)], 8, TAU / 16)
    zt(p, "Gold", [(-4.55, 2.5), (-4.55, 3.25), (-4.4, 3.2), (-4.4, 2.5)], 8, TAU / 16)
    for i in range(8):
        a = TAU * i / 8
        e, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        f = face(e * 2.85 + Vector((0, 0, -4.95)), t, Z, e)
        p.slab("Gold", f, poly(4, 0.3, 0), 0.34, 0.07)
        for x in (-0.75, 0.75):
            trim.rivet(f, x, 0, 0.3, 0.11)
    # the sword of judgment holds it all up, its point in the plinth: a white steel blade with a blue fuller between gold edges
    blade = [(0, -4.75), (0.82, -3.7), (0.95, 0.95), (-0.95, 0.95), (-0.82, -3.7)]
    p.slab("Detail", frame((0, 0.34, 0), X, Z), blade, 0.68, 0.24, both=True)
    for s in (1, -1):
        f = upright((0, -0.34 * s, 0), s)
        p.slab("Secondary", f, [(0, -4.05), (0.3, -3.45), (0.34, 0.8), (-0.34, 0.8), (-0.3, -3.45)], 0.1, 0.04)
        for x in (-0.6, 0.6):
            pipe(p, "Gold", [(x, -0.42 * s, -3.6), (x * 1.12, -0.42 * s, 0.85)], 0.09, 8, 1)
        for z in (-3.05, -2.3, -1.55):
            p.slab("Glow", f, [(0, z - 0.26), (0.17, z), (0, z + 0.26), (-0.17, z)], 0.16, 0.03)
        # the graduated arc that the pointer swings over
        arc_pts = [(math.sin(a) * 2.75, -0.62 * s, PIVOT.z - math.cos(a) * 2.75) for a in [i / 10 * 0.9 - 0.45 for i in range(11)]]
        p.bent("Primary", arc_pts, [0.55] * 11, 0.2, [Vector((x, 0, z - PIVOT.z)).normalized() for x, _, z in arc_pts], 0.05)
        for i in range(9):
            a = (i - 4) * 0.095
            u, v = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            p.slab(
                "Hardware",
                face((math.sin(a) * 2.75, -0.73 * s, PIVOT.z - math.cos(a) * 2.75), u, v, yv(-s)),
                box(-0.04, -0.2 if i % 4 == 0 else -0.11, 0.04, 0.2 if i % 4 == 0 else 0.11),
                0.06,
                0.01,
            )
    # the crossguard, a hilt of blue leather and two scrolled braces down to the plinth
    for s in (-1, 1):
        p.horn(
            "Gold",
            [(s * 0.4, 0, 1.2), (s * 1.5, 0, 1.05), (s * 2.35, 0, 0.6), (s * 2.55, 0, -0.05), (s * 2.2, 0, -0.35)],
            [0.46, 0.34, 0.24, 0.18, 0.1],
            8,
        )
        pipe(
            p,
            "Accent",
            [
                (s * 0.7, 0, -4.35),
                (s * 2.7, 0, -4.2),
                (s * 3.05, 0, -3.2),
                (s * 1.95, 0, -2.55),
                (s * 1.0, 0, -2.9),
                (s * 1.35, 0, -3.5),
                (s * 1.95, 0, -3.3),
            ],
            lambda t: 0.32 - 0.2 * t,
            10,
            8,
        )
        p.ball("Glow", (s * 2.2, 0, -0.35), 0.24, 10)
    p.slab("Gold", upright((0, 0.55, 1.2)), poly(8, 0.85, TAU / 16), 1.1, 0.18)
    zt(p, "Secondary", [(1.3, 0.1), (1.3, 0.5), (2.0, 0.44), (2.0, 0.1)], 20)
    for z in (1.45, 1.65, 1.85):
        zt(p, "Gold", [(z - 0.05, 0.42), (z - 0.05, 0.56), (z + 0.05, 0.56), (z + 0.05, 0.42)], 20)
    # the yoke and the knife edge
    for s in (-1, 1):
        p.bent("Gold", [(0, s * 0.45, 1.85), (0, s * 0.95, 2.1), (0, s * 0.9, 2.75)], [0.95, 0.75, 0.85], 0.28, X, 0.07)
    spun(p, "Detail", PIVOT - yv(1.1), PIVOT + yv(1.1), [(0, 0.12), (0.08, 0.26), (0.92, 0.26), (1, 0.12)], 10)
    for s in (1, -1):
        c = PIVOT - yv(1.12 * s)
        spun(p, "Gold", c, c - yv(0.3 * s), [(0, 1.02), (0.5, 1.08), (1, 0.82)], 32)
        p.ball("Glow", c - yv(0.22 * s), 0.66, 24)
        for turn in (0.0, math.pi / 2):  # a cage of two gold bands over the light
            pipe(
                p,
                "Accent",
                [
                    c - yv(s * (0.22 + 0.7 * math.cos(a))) + Vector((math.cos(turn), 0, math.sin(turn))) * (0.7 * math.sin(a))
                    for a in [i / 8 * math.pi - math.pi / 2 for i in range(9)]
                ],
                0.08,
                6,
                1,
            )
        for i in range(8):
            a = TAU * i / 8
            u = Vector((math.cos(a), 0, math.sin(a)))
            p.horn("Gold", [c + u * 0.9 - yv(0.2 * s), c + u * 1.38 - yv(0.12 * s)], [0.15, 0.03], 6)
    # the beam: two tapered arms with a pierced blue inlay and hooks at their ends, and the pointer
    q = b.node("beam", PIVOT)
    q_loft = q.loft
    q.loft = lambda ch, place, rings, caps=True: q_loft(ch, Matrix.Translation(-PIVOT) @ place, rings, caps)
    for s in (-1, 1):
        q.slab(
            "Gold",
            frame((0, 0.3, 0), X, Z),
            [
                (s * 0.2, PIVOT.z - 0.62),
                (s * 1.6, PIVOT.z - 0.3),
                (s * OUT, PIVOT.z - 0.14),
                (s * OUT, PIVOT.z + 0.24),
                (s * 1.6, PIVOT.z + 0.45),
                (s * 0.2, PIVOT.z + 0.62),
            ][::s],
            0.6,
            0.13,
            both=True,
        )
        for y in (-0.34, 0.34):
            pipe(q, "Secondary", [(s * 0.9, y, PIVOT.z + 0.08), (s * 3.3, y, PIVOT.z + 0.06)], lambda t: 0.2 - 0.12 * t, 8, 1)
            for x in (1.5, 2.6, 3.5):
                q.rivet(face((s * x, y, PIVOT.z + 0.06), X, Z, yv(y)), 0, 0, 0, 0.13)
        pipe(
            q,
            "Accent",
            [
                (s * 0.8, 0, PIVOT.z + 0.55),
                (s * 1.7, 0, PIVOT.z + 1.05),
                (s * 2.5, 0, PIVOT.z + 0.82),
                (s * 2.3, 0, PIVOT.z + 0.55),
                (s * 1.95, 0, PIVOT.z + 0.68),
            ],
            lambda t: 0.17 - 0.09 * t,
            8,
            8,
        )
        end = Vector((s * (OUT + 0.15), 0, PIVOT.z + 0.04))
        spun(q, "Accent", end - yv(0.55), end + yv(0.55), ring(0, 0.46, 1.1, 0.12), 16)
        q.ball("Ivory", end + Vector((0, 0, 0.62)), 0.3, 12)
        q.loop("Gold", [end + Vector((math.cos(TAU * k / 10) * 0.28, 0, -0.55 + math.sin(TAU * k / 10) * 0.28)) for k in range(10)], 0.1, 6)
        # three chains down to the pan: oval links that turn a quarter from one to the next
        hang = end + Vector((0, 0, -0.85))
        for j in range(3):
            a = TAU * j / 3 + math.pi / 2
            foot = Vector((s * OUT + math.cos(a) * 1.52, math.sin(a) * 1.52, RIM + 0.12))
            d = foot - hang
            n = int(d.length / 0.34)
            u = d.normalized()
            v = u.orthogonal().normalized()
            w = u.cross(v)
            for i in range(n):
                c = hang + d * ((i + 0.5) / n)
                across_ = v if i % 2 else w
                q.loop("Gold", [c + u * math.cos(TAU * k / 8) * 0.24 + across_ * math.sin(TAU * k / 8) * 0.14 for k in range(8)], 0.065, 5)
        # the pan: a gold dish with a rolled rim, white inside, a blue band below
        at = (s * OUT, 0, 0)
        zt(
            q,
            "Accent",
            [
                (RIM - 0.75, 0.15),
                (RIM - 0.62, 0.95),
                (RIM - 0.25, 1.5),
                (RIM + 0.05, 1.68),
                (RIM + 0.18, 1.55),
                (RIM - 0.05, 1.42),
                (RIM - 0.38, 0.85),
                (RIM - 0.45, 0.15),
            ],
            36,
            at=at,
        )
        zt(q, "Gold", [(RIM, 1.6), (RIM, 1.76), (RIM + 0.16, 1.74), (RIM + 0.2, 1.6)], 36, at=at)
        zt(q, "Ivory", [(RIM - 0.5, 0.05), (RIM - 0.42, 0.95), (RIM - 0.24, 1.18), (RIM - 0.34, 0.05)], 36, at=at)
        zt(q, "Secondary", [(RIM - 0.5, 1.18), (RIM - 0.36, 1.45), (RIM - 0.28, 1.4), (RIM - 0.42, 1.13)], 36, at=at)
        spun(q, "Gold", (s * OUT, 0, RIM - 1.2), (s * OUT, 0, RIM - 0.7), [(0, 0.06), (0.3, 0.26), (0.55, 0.14), (0.8, 0.4), (1, 0.3)], 12)
        for j in range(3):
            a = TAU * j / 3 + math.pi / 2
            q.ball("Gold", Vector((s * OUT + math.cos(a) * 1.6, math.sin(a) * 1.6, RIM + 0.14)), 0.22, 10)
        # the bolt that is weighed: a thick forged zigzag with two sparks of its own
        bolt = b.node(f"bolt{(s + 1) // 2}", PIVOT)
        outline = [(-0.3, 0), (0.0, 1.25), (-0.8, 1.0), (-0.1, 2.95), (0.72, 2.95), (0.2, 1.9), (0.9, 2.1)]
        bolt.slab("Glow", Matrix.Translation(-PIVOT) @ upright((s * OUT, 0.2, RIM - 0.25)), outline, 0.4, 0.07, both=True)
    needle = [
        (-0.13, PIVOT.z),
        (-0.08, PIVOT.z - 2.5),
        (-0.26, PIVOT.z - 2.55),
        (0, PIVOT.z - 3.15),
        (0.26, PIVOT.z - 2.55),
        (0.08, PIVOT.z - 2.5),
        (0.13, PIVOT.z),
    ]
    for s in (1, -1):
        q.slab("Gold", upright((0, -0.82 * s, 0), s), needle, 0.14, 0.04)
    # the rays of the verdict: long marble blades with a gold spine stand out from behind the wheel, three to each side
    for s_ in (-1, 1):
        for deg, far, wide in ((46, 4.65, 0.5), (23, 6.45, 0.62), (-1, 5.5, 0.45)):
            a = math.radians(deg)
            u, t = Vector((s_ * math.cos(a), 0, math.sin(a))), Vector((-s_ * math.sin(a), 0, math.cos(a)))
            f = face(PIVOT + u * 2.55 + yv(1.0), t, u, yv(-1))
            L = far - 2.55
            p.slab("Primary", f, [(-wide * 0.45, 0), (wide * 0.45, 0), (wide, L * 0.55), (0, L), (-wide, L * 0.55)], 0.3, 0.1)
            p.slab("Gold", f, [(-0.14, 0.1), (0.14, 0.1), (0.1, L * 0.62), (0, L * 0.82), (-0.1, L * 0.62)], 0.42, 0.05)
            p.slab("Secondary", f @ Matrix.Translation((0, 0.55, 0)), box(-wide * 0.72, -0.13, wide * 0.72, 0.13, 0.05), 0.46, 0.04)
            p.ball("Gold", PIVOT + u * (2.55 + 0.55) + yv(0.45), 0.2, 10)
    # the wheel of judgment behind: two rings with blue inlay, twelve rays, long and short, and gems between
    h = b.node("halo", PIVOT)
    for r0, r1, ch in ((2.0, 2.28, "Gold"), (2.62, 2.8, "Accent")):
        h.loft(
            ch,
            FLAT,
            [
                [(math.cos(TAU * i / 64) * r, y, math.sin(TAU * i / 64) * r) for i in range(64)]
                for y, r in ((0.55, r0), (0.55, r1), (0.9, r1), (0.9, r0), (0.55, r0))
            ],
            False,
        )
    h.loft(
        "Secondary",
        FLAT,
        [
            [(math.cos(TAU * i / 64) * r, y, math.sin(TAU * i / 64) * r) for i in range(64)]
            for y, r in ((0.65, 2.26), (0.65, 2.64), (0.8, 2.64), (0.8, 2.26), (0.65, 2.26))
        ],
        False,
    )
    for i in range(12):
        a = TAU * i / 12
        u, t = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        f = frame(u * 2.7 + yv(0.93), t, u)
        L = 0.95 if i % 2 == 1 else 0.6
        h.slab("Gold" if i % 2 else "Ivory", f, [(-0.34, 0), (0.34, 0), (0.12, L * 0.55), (0, L), (-0.12, L * 0.55)], 0.42, 0.1)
        for s in (0.55, 0.9):
            spun(
                h,
                "Glow" if False else "Ivory",
                u * 2.44 + yv(s),
                u * 2.44 + yv(s + (-0.18 if s < 0.7 else 0.18)),
                [(0, 0.17), (1, 0.08)],
                8,
            )
    b.shine = dict(
        Primary=(0.1, 0.32),
        Secondary=(0.6, 0.28),
        Accent=(0.78, 0.42),
        Detail=(0.85, 0.28),
        Gold=(0.75, 0.44),
        Ivory=(0.2, 0.3),
        Hardware=(0.5, 0.4),
    )
    b.spots["pivot"] = list(PIVOT)
    b.spots["pans"] = [[s * OUT, 0, RIM] for s in (-1, 1)]
    return b
