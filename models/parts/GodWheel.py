"""God wheel, "Sun Disc", Sunrise. The sun rolls: twelve white stones float around a golden sun wheel, and its light shines out between them. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#ece6d8",
    Secondary="#b7a98a",
    Accent="#e0a028",
    Hardware="#17171c",
    Detail="#8a5f1c",
    Gold="#ffc548",
    Red="#d8361c",
    Copper="#c9702c",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Accent.HaloA": [("kite*", None), ("halo", None)],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold", "Red", "Copper"))],
    "Detail": [("*", ("Detail", "Hardware", "Secondary"))],
}
# Roblox draws Neon with much more contrast by day, so a glow starts out paler than it should look.
GLOW = "#ff9676"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def sunlight(point, _facing):
    """Pale gold at the hub, deep gold at the rim."""
    far = math.hypot(point.y, point.z)
    hot = min(1, max(0, (7 - far) / 4)) if far < 7.2 else 0.6
    return (0.8 + 0.2 * hot, 0.72 + 0.28 * hot, 0.6 + 0.4 * hot)


SHADES = {"Glow": sunlight}


def build():
    b = Remake("GodWheel", (10, 24, 24), PAINTS, MESHES)
    p = b.main
    W = lambda a, r, x=0: Vector((x, math.cos(a) * r, math.sin(a) * r))
    AXF = frame((0, 0, 0), Y, Z)  # x of the frame is y, y is z, and it grows along +x

    def rx(q, ch, prof, n=72):
        q.loft(ch, FLAT, [[(x, math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r) for i in range(n)] for x, r in prof + prof[:1]], False)

    w = b.node("wheel", (0, 0, 0), None, 0.05)
    fine = b.node("fine", (0, 0, 0), None, 0.05, ornament=True)
    # the drive hub: dark, with a ring of light that the rays come out of
    rx(w, "Hardware", [(-2.6, 0.3), (-2.6, 2.9), (-2.2, 3.3), (2.0, 3.3), (2.4, 2.9), (2.4, 0.3)])
    rx(w, "Hardware", [(-2.9, 6.6), (-2.9, 7.5), (-2.5, 7.9), (2.5, 7.9), (2.9, 7.5), (2.9, 6.6), (2.4, 6.3), (-2.4, 6.3)])
    for x in (-1, 1):
        rx(w, "Accent", [(x * 2.75, 6.5), (x * 2.75, 7.75), (x * 3.05, 7.6), (x * 3.15, 7.1), (x * 3.05, 6.6)])
        rx(w, "Accent", [(x * 2.2, 2.7), (x * 2.2, 3.5), (x * 2.6, 3.55), (x * 2.85, 3.3), (x * 2.85, 2.9), (x * 2.6, 2.6)])
    rx(b.node("rimlight", (0, 0, 0), None, 0), "Glow", [(-2.3, 7.8), (-2.3, 8.0), (2.3, 8.0), (2.3, 7.8)])
    sun = b.node("sun", (0, 0, 0), None, 0)
    rx(
        sun,
        "Glow",
        [(-0.55, 3.2), (-0.35, 6.4), (0.35, 6.4), (0.55, 3.2)],
    )
    # sixteen rays as spokes on each side: big ones are double-edged blades, the small ones between them wave like flames, as on old sun reliefs
    for s in (1, -1):
        for i in range(16):
            a = TAU * i / 16
            e = W(a, 1)
            t = W(a + math.pi / 2, 1)
            if i % 2 == 0:
                w.horn(
                    "Accent",
                    [
                        e * 3.1 + Vector((s * 2.35, 0, 0)),
                        e * 4.6 + Vector((s * 2.45, 0, 0)),
                        e * 6.0 + Vector((s * 2.4, 0, 0)),
                        e * 6.9 + Vector((s * 2.35, 0, 0)),
                    ],
                    [0.62, 0.78, 0.5, 0.28],
                    4,
                    0.42,
                    t,
                )
                w.horn(
                    "Primary",
                    [e * 3.4 + Vector((s * 2.62, 0, 0)), e * 4.6 + Vector((s * 2.76, 0, 0)), e * 5.7 + Vector((s * 2.62, 0, 0))],
                    [0.2, 0.32, 0.06],
                    4,
                    0.5,
                    t,
                )
            else:
                w.horn(
                    "Accent",
                    [
                        e * 3.2 + Vector((s * 2.3, 0, 0)),
                        e * 4.1 + t * 0.3 + Vector((s * 2.35, 0, 0)),
                        e * 5.0 - t * 0.3 + Vector((s * 2.35, 0, 0)),
                        e * 5.9 + t * 0.15 + Vector((s * 2.3, 0, 0)),
                        e * 6.7 + Vector((s * 2.3, 0, 0)),
                    ],
                    [0.42, 0.4, 0.34, 0.26, 0.16],
                    6,
                    0.5,
                    t,
                )
        # the gold cap: rings of ornament around a boss, after the gilded disc of Trundholm
        rx(
            w,
            "Accent",
            [
                (s * 2.3, 0.2),
                (s * 2.3, 2.5),
                (s * 2.7, 2.55),
                (s * 2.95, 2.3),
                (s * 2.95, 1.9),
                (s * 2.85, 1.8),
                (s * 3.05, 1.6),
                (s * 3.2, 1.1),
                (s * 3.5, 0.85),
                (s * 3.62, 0.2),
            ],
            56,
        )
        for i in range(16):
            c = W(TAU * i / 16, 2.13, s * 2.88)
            spun(fine, "Detail", c, c + Vector((s * 0.22, 0, 0)), [(0, 0.2), (0.5, 0.2), (1, 0.09)], 10)
        for i in range(24):
            c = W(TAU * i / 24, 7.1, s * 3.05)
            arc(fine, "Detail", frame(c, Y, Z) if s > 0 else frame(c, Z, Y), 0.16, 0.33, 0, TAU, 0, 0.16, 0.04, 10)
        # the zigzag band and the rings of small suns, as on the Trundholm disc, with rubies between the rays
        pipe(fine, "Gold", [W(TAU * i / 96, 7.52 if i % 2 else 6.72, s * 3.10) for i in range(97)], 0.085, 6, 1)
        pipe(fine, "Gold", [W(TAU * i / 48, 6.52, s * 2.98) for i in range(49)], 0.11, 6, 1)
        pipe(fine, "Gold", [W(TAU * i / 48, 3.62, s * 2.52) for i in range(49)], 0.13, 6, 1)
        for i in range(16):
            c = W(TAU * (i + 0.5) / 16, 6.15, s * 2.42)
            spun(fine, "Red" if i % 2 else "Gold", c, c + Vector((s * 0.42, 0, 0)), [(0, 0.3), (0.5, 0.28), (1, 0.1)], 8)
        for i in range(12):
            a = TAU * i / 12
            f = face(W(a, 1.0, s * 3.18), W(a + math.pi / 2, 1), (W(a, 1) + Vector((-s * 0.28, 0, 0))).normalized(), Vector((s, 0, 0)))
            scale(fine, "Gold" if i % 2 else "Accent", f, 0.52, 0.95, 0.12, None, False)
        spun(w, "Red", Vector((s * 3.55, 0, 0)), Vector((s * 3.95, 0, 0)), [(0, 0.5), (0.5, 0.42), (1, 0.16)], 12)
    # the tire: twelve white stones, each cut like a keystone, with a black tread block set into it and gold on its shoulders
    N = 12
    for i in range(N):
        a = TAU * i / N
        q = b.node(f"st{i}", (0, 0, 0), (0, 0, 0), 0.09)
        hw = TAU / N / 2 - 0.045
        rings = []
        for x, r1, r0, k in (
            (-4.05, 9.9, 8.5, 0.82),
            (-3.75, 10.6, 8.45, 0.95),
            (-2.2, 11.2, 8.4, 1),
            (0, 11.35, 8.4, 1),
            (2.2, 11.2, 8.4, 1),
            (3.75, 10.6, 8.45, 0.95),
            (4.05, 9.9, 8.5, 0.82),
        ):
            g = []
            for j in range(7):
                u = -1 + 2 * j / 6
                g.append(W(a + u * hw * k, r1 - (0.14 if abs(u) == 1 else 0), x))
            for j in range(6, -1, -1):
                u = -1 + 2 * j / 6
                g.append(W(a + u * hw * k * 0.94, r0, x))
            rings.append([tuple(v) for v in g])
        q.loft("Primary", FLAT, rings)
        for s in (1, -1):  # a chevron of tread on both halves, that drives into the ground
            for d in (-0.33, 0.33):
                A_ = a + d * hw * 1.0
                q.horn(
                    "Hardware",
                    [
                        W(A_ - 0.02 * 1, 11.1, s * 0.25),
                        W(A_ + 0.035, 11.12, s * 1.6),
                        W(A_ + 0.075, 10.85, s * 3.0),
                        W(A_ + 0.09, 10.4, s * 3.75),
                    ],
                    [0.42, 0.44, 0.42, 0.3],
                    6,
                    0.8,
                    X,
                )
            f = face(W(a, 9.35, s * 3.98), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            q.slab("Accent", f, [(-0.95, -0.55), (0.95, -0.55), (1.1, 0.5), (0, 0.95), (-1.1, 0.5)], 0.26, 0.08)
            q.slab("Detail", f, [(-0.35, -0.25), (0.35, -0.25), (0.35, 0.2), (0, 0.45), (-0.35, 0.2)], 0.36, 0.05)
        for s in (1, -1):  # each stone: a gold frame on its shoulder, a ruby, and lines cut into the tread
            f = face(W(a, 9.35, s * 3.98), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            q.band("Gold", f, [(-1.75, -0.8), (1.75, -0.8), (2.0, 0.95), (-2.0, 0.95)], 0, 0.2, 0, 0.24)
            spun(q, "Red", f @ Vector((0, 0.02, 0.3)), f @ Vector((0, 0.02, 0.75)), [(0, 0.34), (0.5, 0.30), (1, 0.14)], 6)
            [
                fine.horn(
                    "Gold",
                    [f @ Vector((x * 1.1, -0.35, 0.1)), f @ Vector((x * 1.35, 0.1, 0.16)), f @ Vector((x * 1.15, 0.55, 0.1))],
                    [0.05, 0.12, 0.04],
                    5,
                )
                for x in (1, -1)
            ]
            for u in (-0.78, 0.78):
                pipe(
                    fine,
                    "Gold",
                    [W(a + u * hw, 11.22 - 0.0, s * 0.5), W(a + u * hw, 11.12, s * 2.2), W(a + u * hw * 0.97, 10.62, s * 3.6)],
                    0.13,
                    6,
                    2,
                )
        q.slab(
            "Accent",
            face(W(a, 11.25), W(a + math.pi / 2, 1), Vector((1, 0, 0)), W(a, 1)),
            [(-0.42, 0), (0, -0.75), (0.42, 0), (0, 0.75)],
            0.2,
            0.05,
        )
        q.slab("Hardware", face(W(a, 8.45), W(a + math.pi / 2, 1), Vector((1, 0, 0)), -W(a, 1)), box(-1.3, -2.6, 1.3, 2.6, 0.4), 0.35, 0.1)
    # what floats outside the wheel and doesn't turn: a thin gold halo with small rays, on the outer side
    for s, nm in ((1, "halo"),):
        q = b.node(nm, (5.6, 0, 0), None, 0.03)
        f = lambda prof, ch, n=72: q.loft(
            ch, FLAT, [[(x, math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r) for i in range(n)] for x, r in prof + prof[:1]], False
        )
        f([(-0.16, 4.6), (-0.05, 5.05), (0.12, 5.05), (0.2, 4.85), (0.12, 4.6)], "Accent")
        for i in range(24):
            a = TAU * i / 24
            L = 1.35 if i % 6 == 0 else 0.75 if i % 2 == 0 else 0.4
            e = W(a, 1)
            q.horn("Accent", [e * 5.0, e * (5.1 + L * 0.5), e * (5.1 + L)], [0.2, 0.16, 0.03], 4, 0.6, W(a + math.pi / 2, 1))
            if i % 6 == 0:
                q.horn("Accent", [e * 4.7, e * 4.2, e * 3.7], [0.2, 0.15, 0.03], 4, 0.6, W(a + math.pi / 2, 1))
    # twelve small gold blades that hang outside the gaps between the stones
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        e, t = W(a, 1), W(a + math.pi / 2, 1)
        q = b.node(f"kite{i}", (0, 0, 0), None, 0.03)
        for x in (4.75,):
            q.slab(
                "Gold",
                face(e * 9.6 + Vector((x, 0, 0)), t, e, Vector((1, 0, 0))),
                [(0, -1.5), (0.42, -0.2), (0, 1.55), (-0.42, -0.2)],
                0.26,
                0.09,
            )
            q.slab(
                "Red",
                face(e * 9.45 + Vector((x + 0.2, 0, 0)), t, e, Vector((1, 0, 0))),
                [(0, -0.4), (0.16, 0), (0, 0.4), (-0.16, 0)],
                0.16,
                0.04,
            )
    # the arm on the inner side, from the axle up to the mech: a black forging under two white shells
    spun(p, "Hardware", (-6.0, 0, 0), (-2.8, 0, 0), [(0, 2.0), (0.1, 2.6), (0.5, 2.7), (0.55, 2.2), (1, 2.0)], 36)
    spun(p, "Accent", (-8.1, 0, 0.3), (-7.2, 0, 0.3), [(0, 0.8), (0.25, 1.35), (0.45, 1.4), (0.5, 1.75), (1, 1.95)], 32)
    [
        p.bolt(face((-7.62, math.cos(TAU * i / 8) * 1.62, 0.3 + math.sin(TAU * i / 8) * 1.62), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.15)
        for i in range(8)
    ]
    p.horn(
        "Hardware",
        [(-5.4, 0, -1.2), (-5.6, 0, 1.5), (-5.8, 0, 4.5), (-5.7, 0, 9.0), (-3.4, 0, 11.4), (0, 0, 12.0)],
        [1.5, 1.6, 1.6, 1.5, 1.3, 1.1],
        10,
        0.7,
        Y,
    )
    AR = [(-6.25, 0, -2.4), (-6.7, 0, 1.6), (-6.65, 0, 5.4), (-6.2, 0, 9.0), (-4.6, 0, 11.6)]
    shell(p, "Primary", AR, [(1.5, 0.6), (2.75, 1.0), (2.4, 1.0), (2.4, 0.95), (1.7, 0.7)], (-1, 0, 0), 0.0, 0.50, Y, KEEL)
    shell(p, "Primary", AR, [(1.5, 0.6), (2.75, 1.0), (2.4, 1.0), (2.4, 0.95), (1.7, 0.7)], (-1, 0, 0), 0.53, 1, Y, KEEL)
    shell(p, "Accent", AR, [(1.5, 0.6), (2.8, 1.04), (2.45, 1.04), (2.45, 0.99), (1.7, 0.7)], (-1, 0, 0), 0.505, 0.535, Y, KEEL)
    # gold vines and a sun on the arm, a strut on each side of it, and a light line up its middle
    for s_ in (1, -1):
        pipe(
            p,
            "Gold",
            [
                (-7.35, s_ * 0.5, -0.6),
                (-7.72, s_ * 1.5, 2.2),
                (-7.72, s_ * 0.5, 4.0),
                (-7.62, s_ * 1.45, 6.0),
                (-7.25, s_ * 0.5, 8.0),
                (-6.75, s_ * 1.2, 9.4),
                (-5.8, s_ * 0.4, 10.8),
            ],
            0.13,
            7,
            6,
        )
        p.piston((-5.2, s_ * 2.0, 1.0), (-3.6, s_ * 2.3, 10.6), 0.5)
        pipe(p, "Copper", [(-5.4, s_ * 1.2, 1.5), (-5.0, s_ * 1.9, 4.0), (-5.0, s_ * 1.6, 7.0), (-3.6, s_ * 1.4, 10.8)], 0.17, 8, 5)
    for i in range(12):
        a = TAU * i / 12
        f = face(
            (-7.75, math.cos(a) * 1.95, 0.3 + math.sin(a) * 1.95), (0, -math.sin(a), math.cos(a)), (0, math.cos(a), math.sin(a)), (-1, 0, 0)
        )
        scale(p, "Gold", f, 0.62, 1.15 if i % 2 else 0.8, 0.14, None, False)
    spun(p, "Red", (-8.05, 0, 0.3), (-8.5, 0, 0.3), [(0, 0.7), (0.5, 0.62), (1, 0.25)], 16)
    b.shine = dict(
        Primary=(0.05, 0.34),
        Secondary=(0.4, 0.4),
        Accent=(0.95, 0.26),
        Gold=(1, 0.2),
        Red=(0.3, 0.15),
        Copper=(0.95, 0.3),
        Detail=(0.9, 0.35),
    )
    p.slab("Hardware", frame((0, 0, 11.4), X, Y), box(-4.6, -3.2, 3.6, 3.2, 0.9), 0.55, 0.12)
    # The block is only 10 wide. The parts above are as deep as they were drawn first, so this makes the wheel narrower and moves it
    # to the outer side, and lays the arm flat against its inner side. From the side it stays the same.
    for name, node, at, _ in b.nodes:
        for mesh in node.mesh.values():
            for v in mesh.verts:
                x = v.co.x + at.x
                if name == "main":
                    v.co.z = min(v.co.z, 12)
                    x = -1.85 + (x + 2.8) * (0.55 if x < -2.8 else 0.85)
                elif name == "halo" or name.startswith("kite"):
                    x = 4.6 + (x - 5.6) * 0.9 if name == "halo" else 4.45 + (x - 4.75) * 0.8
                else:
                    x = 0.85 + x * 0.73
                v.co.x = x - at.x
    return b
