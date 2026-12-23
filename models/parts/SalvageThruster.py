"""Salvage thruster. An engine from three machines, joined with bare steel adapter plates. The mech is at +y, the flame goes to -y."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
MESHES = meshes()
MESHES.pop("Glow")


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    b = Remake("SalvageThruster", (12, 20, 12), PAINT, MESHES)
    look(b, **MAT)
    p = b.main
    marks = b.node("keep", soft=0)  # painted numbers, which the game model keeps as they are
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)
    E = lambda a: Vector((math.cos(a), 0, math.sin(a)))

    def lathe(ch, prof, sides=48, closed=False):
        p.loft(
            ch,
            F,
            [
                [(math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)]
                for y, r in prof + (prof[:1] if closed else [])
            ],
            not closed,
        )

    # ---- mount: a bare adapter plate on the mech side, the old engine's orange flange bolted to it
    adapter(p, frame((0, 10, 0), X, Z), 11.2, 11.2, 0.7, 1.6, 0.42, (4, 4))
    p.slab("Primary", frame((0, 9.3, 0), X, Z), box(-4.4, -4.4, 4.4, 4.4, 2.0), 0.85, 0.2)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        p.bolt(face_((math.cos(a) * 4.5, 8.45, math.sin(a) * 4.5), X, Z, (0, -1, 0)), 0, 0, 0, 0.34, "Detail")
    flange(p, (0, 8.1, 0), Y, 2.4, 4.0, 0.7, 12)
    # ---- engine core: dark machinery with ribs
    lathe("Hardware", [(-1.8, 2.8), (-1.4, 3.3), (6.6, 3.3), (7.0, 2.8), (8.4, 2.8)])
    for y in (-0.9, 0.5, 1.9, 3.3, 4.7, 6.1):
        tube(p, "Hardware", [(y, 3.1), (y, 3.7), (y + 0.12, 3.85), (y + 0.5, 3.85), (y + 0.62, 3.7), (y + 0.62, 3.1)], 40)

    # ---- the collar: four plates off four machines
    def side(a, ch):
        e = E(a)
        t = Vector((0, 1, 0)).cross(e)  # across the plate
        return face_(e * 4.35 + Vector((0, 2.0, 0)), Y, t, e), e

    W = 2.75
    # top: an orange engine cover with louvres
    f, e = side(math.pi / 2, "Primary")
    donor(p, "Primary", f, box(-4.1, -W, 4.6, W, 0.9), 0.6, holes=((-3.4, 2.0), (-3.4, -2.0), (3.9, -2.0)))
    for i in range(4):
        g = f @ Matrix.Translation((-2.4 + i * 0.8, 0, 0.55))
        p.slab("Hardware", g, box(-0.26, -1.7, 0.26, 1.7, 0.2), 0.14, 0.04)
    adapter(p, f @ Matrix.Translation((2.7, 0, 0.55)), 1.9, 4.0, 0.35, 0.35, 0.23, (2, 3))
    # outer side: a truck white door skin with its old number
    f, e = side(0, "Secondary")
    donor(
        p,
        "Secondary",
        f,
        [(-4.4, -W), (3.0, -W), (4.6, -1.3), (4.6, 1.3), (3.0, W), (-4.4, W)],
        0.6,
        holes=((-3.8, 2.1), (-3.8, -2.1), (3.6, -1.1), (3.6, 1.1)),
    )
    number(marks, face_((4.98, 2.1, 0.05), Y, Z, X), "52", 2.5, "Hardware", 12, 0.05)
    # other side: orange, cut short, on a steel adapter
    f, e = side(math.pi, "Primary")
    donor(p, "Primary", f, box(-4.4, -W, 4.4, W, 0.6), 0.6, 3, 6.2, 1.55, ((-3.7, 2.1), (3.7, -2.1)))
    # bottom: a sea green ribbed guard
    f, e = side(-math.pi / 2, "Accent")
    donor(p, "Accent", f, box(-4.5, -W, 4.5, W, 1.2), 0.6, 4, 7.0, 1.2, ((-3.8, 2.0), (3.8, 2.0)))
    # end lips: every plate is held to the core by two clamps
    for i in range(4):
        e = E(i * math.pi / 2)
        t = Vector((0, 1, 0)).cross(e)
        for y in (-1.3, 5.6):
            p.bent("Ivory", [e * 3.6 + Vector((0, y, 0)), e * 4.55 + Vector((0, y, 0))], [2.2, 1.8], 0.55, t)
            for s in (1, -1):
                p.bolt(face_(e * 4.9 + t * s * 1.75 + Vector((0, y - 0.05, 0)), Y, t, e), 0, 0, 0, 0.24, "Detail")
    # ---- ratchet straps round the collar
    for y in (-0.1, 4.3):
        loop = []
        for i in range(4):
            e = E(i * math.pi / 2)
            t = Vector((-e.z, 0, e.x))
            loop += [e * 5.27 - t * 2.75 + Vector((0, y, 0)), e * 5.27 + t * 2.75 + Vector((0, y, 0))]
        strap(p, loop, Y, 0.85, 0.2)
    ratchet(p, (-1.0, 4.3, 5.4), X, Z, 0.85)
    ratchet(p, (1.0, -0.1, -5.2), (-1, 0, 0), (0, 0, -1), 0.6)
    ratchet(p, (5.4, 4.3, -1.6), Z, X, 0.7)
    # ---- two pipes on opposite corners, from two different engines
    for a, ch in ((math.radians(45), "Accent"), (math.radians(225), "Secondary")):
        e = E(a)
        P = lambda y, r: tuple(e * r + Vector((0, y, 0)))
        pipe(p, "Ivory", [P(8.9, 4.7), P(7.0, 5.7), P(3.0, 5.8), P(-1.5, 5.7), P(-3.1, 5.0), P(-3.4, 3.4)], 0.62, 14, 4)
        spun(p, ch, P(0.2, 5.8), P(3.9, 5.8), [(0, 0.75), (0.08, 1.05), (0.92, 1.05), (1, 0.75)], 20)
        for y in (0.75, 3.35):
            spun(p, "Hardware", P(y - 0.2, 5.8), P(y + 0.2, 5.8), [(0, 1.05), (0.2, 1.18), (0.8, 1.18), (1, 1.05)], 20)
        for y in (-1.5, 6.3):
            spun(p, "Hardware", P(y - 0.25, 5.72), P(y + 0.25, 5.72), [(0, 0.7), (0.2, 0.9), (0.8, 0.9), (1, 0.7)], 14)
        spun(p, "Primary", P(8.4, 4.9), P(9.4, 4.6), [(0, 0.8), (0.3, 1.0), (1, 1.0)], 14)
    # the other two corners: doubled brackets, one strut from each donor
    for a, c in ((math.radians(135), "Primary"), (math.radians(-45), "Accent")):
        e = E(a)
        t = Vector((-e.z, 0, e.x))
        twin_bracket(p, e * 6.2 + Vector((0, 9.0, 0)), e * 4.6 + Vector((0, 4.3, 0)), 0.7, t, 0.28, "Ivory", c)
        twin_bracket(p, e * 4.6 + Vector((0, 4.0, 0)), e * 4.9 + Vector((0, -2.6, 0)), 0.7, t, 0.26, c, "Ivory")
        braid(
            p,
            [e * 3.6 + Vector((0, 7.4, 0)), e * 5.0 + Vector((0, 6.4, 0)), e * 4.9 + Vector((0, 3.0, 0)), e * 3.7 + Vector((0, 1.6, 0))],
            0.3,
            "Ivory",
            "Hardware",
        )
    # ---- the nozzle: off a bigger machine, joined by a stepped adapter and a thick flange
    flange(p, (0, -2.7, 0), Y, 2.6, 4.6, 0.9, 14)
    lathe("Ivory", [(-2.3, 4.0), (-1.9, 3.8), (-1.6, 3.3)], 48)
    lathe(
        "Hardware",
        [
            (-3.0, 3.9),
            (-4.4, 4.1),
            (-7.0, 4.75),
            (-9.6, 5.0),
            (-9.8, 4.9),
            (-9.8, 3.65),
            (-9.4, 3.5),
            (-6.5, 3.35),
            (-3.8, 2.9),
            (-3.6, 2.6),
            (-3.0, 2.6),
        ],
        56,
        True,
    )
    tube(p, "Ivory", [(-10.0, 4.55), (-10.0, 5.2), (-9.9, 5.4), (-9.2, 5.4), (-9.05, 5.2), (-9.05, 4.55)], 56)
    # outer skin: replacement plates in two paints, bolted round the bell
    R = lambda y: 4.1 + (y + 4.4) / -2.6 * 0.65 if y > -7 else 4.75 + (y + 7) / -2.6 * 0.45
    for i in range(8):
        a0 = TAU * i / 8 + 0.06
        a1 = TAU * (i + 1) / 8 - 0.06
        ch = ("Accent", "Primary", "Secondary", "Primary", "Accent", "Accent", "Primary", "Secondary")[i]
        ys = [-4.0, -5.5, -7.0, -8.6]
        p.loft(
            ch,
            F,
            [
                [
                    tuple(E(a0 + (a1 - a0) * k / 7) * (R(y) + d) + Vector((0, y, 0)))
                    for y, d in (
                        (ys[0], -0.05),
                        (ys[0], 0.24),
                        (ys[1], 0.34),
                        (ys[2], 0.34),
                        (ys[3], 0.34),
                        (ys[3], -0.05),
                        (ys[2], -0.05),
                        (ys[1], -0.05),
                    )
                ]
                for k in range(8)
            ],
            True,
        )
        for a in (a0 + 0.11, a1 - 0.11):
            for y in (-4.5, -8.1):
                e = E(a)
                p.bolt(face_(e * (R(y) + 0.3) + Vector((0, y, 0)), Y, e.cross(Vector((0, 1, 0))), e), 0, 0, 0, 0.2, "Detail")
    for i in range(8):  # steel straps over the seams
        a = TAU * i / 8
        p.bent(
            "Ivory",
            [E(a) * (R(y) + 0.14) + Vector((0, y, 0)) for y in (-3.3, -4.4, -7.0, -9.2)],
            [0.42] * 4,
            0.2,
            Vector((-math.sin(a), 0, math.cos(a))),
        )
    # inside: dark petals, two rings and a burner with a ring of jets
    for i in range(16):
        a = TAU * i / 16
        t = Vector((-math.sin(a), 0, math.cos(a)))
        p.bent("Hardware", [E(a) * r + Vector((0, y, 0)) for y, r in ((-9.6, 3.55), (-7.0, 3.3), (-4.6, 2.85))], [1.15, 1.0, 0.75], 0.18, t)
    for y, r in ((-7.4, 3.2), (-5.4, 2.9)):
        p.loop("Ivory", [E(TAU * i / 40) * r + Vector((0, y, 0)) for i in range(40)], 0.15, 8)
    lathe("Hardware", [(-4.0, 2.7), (-3.4, 2.7)], 40)
    spun(p, "Ivory", (0, -5.0, 0), (0, -3.9, 0), [(0, 0.15), (0.35, 0.6), (0.8, 0.95), (1, 1.1)], 24)
    for i in range(10):
        e = E(TAU * i / 10)
        spun(p, "Ivory", e * 1.9 + Vector((0, -4.55, 0)), e * 1.9 + Vector((0, -3.9, 0)), [(0, 0.28), (0.3, 0.36), (1, 0.36)], 10)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        p.bent("Ivory", [E(a) * 0.6 + Vector((0, -4.5, 0)), E(a) * 3.0 + Vector((0, -4.5, 0))], [0.34, 0.34], 0.22, (0, 1, 0))
    for ch, n, s in (("Primary", 46, 3), ("Secondary", 24, 5), ("Accent", 24, 8)):
        chips(p, n, s, ch, 0.8)
    return b
