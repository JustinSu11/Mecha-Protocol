"""Missile of grade 2, Salvage: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (1.2, 12, 2.05)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    b = Remake("SalvageMissile", (16, 24, 14), PAINT, MESHES)
    p = b.main
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)
    CX, CZ = 1.2, 2.05
    M = lambda y, a=0.0, r=0.0: V(CX + math.cos(a) * r, y, CZ + math.sin(a) * r)

    # ---- the missile: three donor sections joined by bolted flanges
    def lathe(ch, prof, sides=40):
        p.loft(ch, F, [[tuple(M(y, TAU * i / sides, r)) for i in range(sides)] for y, r in prof], True)

    lathe("Secondary", [(-4.0, 1.8), (-3.75, 2.0), (4.9, 2.0), (5.1, 1.85)])  # body: truck white
    lathe(
        "Primary", [(5.2, 2.1), (5.5, 2.3), (7.3, 2.3), (8.2, 2.08), (9.7, 1.55), (10.9, 0.9), (11.6, 0.5)]
    )  # nose: orange, a size bigger
    lathe("Ivory", [(11.4, 0.7), (11.75, 0.55), (12.0, 0.12)], 16)
    lathe("Accent", [(-10.0, 1.25), (-9.7, 1.5), (-5.2, 1.55), (-4.1, 1.55)])  # tail: sea green, a size smaller
    lathe("Hardware", [(-10.9, 1.3), (-10.6, 1.05), (-9.9, 1.55)], 24)
    flange(p, M(5.1), Y, 1.6, 2.6, 0.6, 12)
    flange(p, M(-4.2), Y, 1.3, 2.35, 0.7, 10)
    for y, r, ch in ((-9.4, 1.65, "Ivory"), (-5.6, 1.7, "Ivory"), (-0.2, 2.12, "Primary"), (8.0, 2.28, "Hardware")):
        tube(
            p,
            ch,
            [(y, r - 0.4), (y, r), (y + 0.1, r + 0.08), (y + 0.42, r + 0.08), (y + 0.5, r), (y + 0.5, r - 0.4)],
            40,
            Matrix.Translation((CX, 0, CZ)),
        )

    # fins: two orange off one missile, two white off another, each on a bolted root shoe
    def fin(a, ch, y0, sweep, span, tip):
        e, t = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
        o = V(CX, 0, CZ)
        fr = face_(o + e * 1.4 - t * 0.14, Y, e, t)
        if Vector(fr.col[0][:3]).y > 0:
            p.slab(ch, fr, [(y0, 0), (y0 + 3.9, 0), (y0 + sweep, span), (y0 - 0.4, span), (y0 - 0.4, span * 0.55)][:], 0.28, 0.07)
        else:
            fr = face_(o + e * 1.4 + t * 0.14, Y, e, -t)
            p.slab(ch, fr, [(y0, 0), (y0 + 3.9, 0), (y0 + sweep, span), (y0 - 0.4, span), (y0 - 0.4, span * 0.55)], 0.28, 0.07)
        for s in (1, -1):
            g = face_(o + e * 1.45 + t * s * 0.2, Y, e, t * s)
            p.slab("Ivory", g, box(y0 + 0.2, -0.05, y0 + 3.4, 0.65, 0.2), 0.2, 0.05)
            for u in (0.7, 1.8, 2.9):
                p.bolt(g, y0 + u, 0.32, 0.17, 0.17, "Detail")
        p.bent("Hardware", [o + e * (1.4 + span) + V(0, y0 - 0.4, 0), o + e * (1.4 + span) + V(0, y0 + tip, 0)], [0.42, 0.42], 0.34, t)

    for i, a in enumerate((45, 135, 225, 315)):
        fin(math.radians(a), "Primary" if i % 2 == 0 else "Secondary", -10.1, 1.8, 3.6, 2.0)
    # numbers from the old owners
    number(p, frame((CX + 2.07, -0.35, CZ), Y, Z), "47", 2.0, "Hardware", 12)
    number(p, frame((CX - 2.07, 0.55, CZ), (0, -1, 0), Z), "08", 1.6, "Hardware", 9)
    number(p, frame((CX + 1.54, -5.3, CZ), Y, Z), "3", 1.5, "Secondary", 2)
    # a riveted access hatch on top and on the side
    for a, y in ((math.pi / 2, -1.4), (math.pi / 2, 6.6), (0, 3.6)):
        e = V(math.cos(a), 0, math.sin(a))
        rr_ = 2.3 if y > 5 else 2.0
        t = e.cross(V(0, 1, 0))
        adapter(p, face_(M(y, a, rr_ - 0.12), Y, t, e), 1.7, 1.3, 0.26, 0.3, 0.15)
    # ---- the rail: a sea green beam off a crane, with a steel wear strip
    RZ = -1.55
    p.slab("Accent", frame((CX, -10.6, RZ), X, Y), box(-1.5, 0, 1.5, 18.0, 0.3), 0.34, 0.1)
    p.slab("Accent", frame((CX, -10.2, RZ - 0.95), X, Y), box(-0.6, 0, 0.6, 17.2), 0.98, 0.08)
    p.slab("Accent", frame((CX, -10.6, RZ - 1.3), X, Y), box(-1.35, 0, 1.35, 18.0, 0.3), 0.36, 0.1)
    for s in (1, -1):
        for i in range(10):
            y = -9.3 + i * 1.75
            p.bolt(face_((CX + s * 1.05, y, RZ + 0.3), Y, X, Z), 0, 0, 0, 0.17, "Detail")
            if i % 2:
                p.slab("Accent", face_((CX + s * 0.55, y, RZ - 0.5), Y, Z, (s, 0, 0)), box(-0.18, -0.45, 0.18, 0.45), 0.5, 0.06)
    adapter(p, frame((CX, 7.55, RZ - 0.5), X, Z), 3.4, 2.0, 0.4, 0.4, 0.22)

    # ---- two holding rings, from two different machines
    def holder(y, ch, ch2):
        n = 40
        prof = [(-0.7, 2.05), (-0.7, 2.55), (-0.52, 2.72), (0.52, 2.72), (0.7, 2.55), (0.7, 2.05)]
        for a0, a1 in ((math.radians(-58), math.radians(84)), (math.radians(96), math.radians(238))):
            p.loft(ch if a0 < 1 else ch2, F, [[tuple(M(y + dy, a0 + (a1 - a0) * i / 20, r)) for dy, r in prof] for i in range(21)], True)
            for i in range(1, 6):
                a = a0 + (a1 - a0) * i / 6
                e = V(math.cos(a), 0, math.sin(a))
                p.bolt(face_(M(y, a, 2.67), Y, e.cross(V(0, 1, 0)), e), 0, 0, 0, 0.23, "Detail")
        for s in (1, -1):  # ears of the split clamp with a draw bolt
            p.slab("Ivory", frame(M(y - 0.7, math.pi / 2, 0) + V(s * 0.42 - 0.14, 0, 2.3), Y, Z), box(0, 0, 1.4, 1.25, 0.35), 0.28, 0.07)
        spun(p, "Hardware", V(CX - 1.0, y, CZ + 3.1), V(CX + 1.0, y, CZ + 3.1), [(0, 0.24), (1, 0.24)], 10)
        for s in (1, -1):
            spun(p, "Detail", V(CX + s * 0.7, y, CZ + 3.1), V(CX + s * 1.15, y, CZ + 3.1), [(0, 0.42), (0.7, 0.4), (1, 0.25)], 6)
        p.slab("Hardware", frame((CX, y - 0.85, RZ - 0.05), X, Y), box(-2.0, 0, 2.0, 1.7, 0.3), 0.5, 0.12)
        for s in (1, -1):
            p.bolt(face_((CX + s * 1.65, y, RZ + 0.45), X, Y, Z), 0, 0, 0, 0.25, "Detail")

    holder(-2.3, "Primary", "Primary")
    holder(3.9, "Secondary", "Secondary")
    # ratchet strap over the missile and under the rail
    loop = [M(1.9, a, 2.12) for a in [math.radians(-40 + 26 * i) for i in range(11)]] + [
        V(CX - 1.7, 1.9, RZ - 1.4),
        V(CX + 1.7, 1.9, RZ - 1.4),
    ]
    strap(p, loop, Y, 0.85, 0.18)
    ratchet(
        p,
        M(1.9, math.radians(32), 2.18),
        (-math.sin(math.radians(32)), 0, math.cos(math.radians(32))),
        (math.cos(math.radians(32)), 0, math.sin(math.radians(32))),
    )

    # ---- the machinery box under and behind: a core of dark machinery, clad in three donors
    def block(ch, x0, x1, y0, y1, z0, z1, c=0.4):
        p.slab(
            ch,
            frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y),
            box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c),
            z1 - z0,
            min(0.18, c / 2),
        )

    block("Hardware", -2.6, 3.4, -9.6, 1.8, -5.9, -2.8)
    # outer side: orange engine cover with louvres behind, white truck door panel in front
    f = frame((3.4, -6.6, -4.35), Y, Z)
    donor(p, "Primary", f, box(-3.1, -2.05, 3.0, 1.75, 0.5), 0.55, 0, holes=((-2.55, 1.2), (-2.55, -1.45), (2.5, -1.45)))
    for i in range(5):
        g = f @ Matrix.Translation((-1.9 + i * 0.82, -0.15, 0.5))
        p.slab("Hardware", g, box(-0.27, -1.3, 0.27, 1.3, 0.2), 0.14, 0.04)
        p.slab(
            "Primary",
            g @ Matrix.Translation((0.16, 0, 0.06)) @ Matrix.Rotation(math.radians(-28), 4, "Y"),
            box(-0.27, -1.3, 0.2, 1.3, 0.15),
            0.14,
            0.04,
        )
    f = frame((3.55, -1.25, -4.45), Y, Z)
    donor(
        p, "Secondary", f, [(-2.1, -1.9), (2.3, -1.9), (3.05, -0.9), (3.05, 1.75), (-2.1, 1.75)], 0.55, holes=((-1.55, 1.25), (2.45, 1.25))
    )
    number(p, f @ Matrix.Translation((0.55, -0.1, 0.57)), "16", 2.2, "Hardware", 12, 0.05)
    adapter(p, frame((3.95, -3.6, -4.5), Y, Z), 1.7, 3.0, 0.42, 0.35, 0.23, (2, 3))
    # inner side
    donor(
        p, "Accent", frame((-2.6, -6.3, -4.35), (0, -1, 0), Z), box(-2.9, -1.8, 2.9, 1.7, 0.6), 0.5, 3, 4.4, 0.9, ((-2.4, 1.2), (2.4, -1.3))
    )
    donor(p, "Primary", frame((-2.6, -0.8, -4.35), (0, -1, 0), Z), box(-2.2, -1.8, 2.2, 1.7, 0.4), 0.5, holes=((-1.6, 1.1), (1.6, -1.1)))
    # belly: a green sump guard and a white plate, joined by an adapter
    donor(p, "Accent", frame((0.4, -6.6, -5.9), X, (0, -1, 0)), box(-3.2, -3.0, 3.2, 3.0, 0.8), 0.55, 4, 4.6, 1.2)
    donor(p, "Secondary", frame((0.4, -1.2, -5.9), X, (0, -1, 0)), box(-2.9, -2.6, 2.9, 2.6, 0.5), 0.5, holes=((-2.2, 1.9), (2.2, -1.9)))
    adapter(p, frame((0.4, -3.75, -6.3), X, (0, -1, 0)), 5.0, 1.5, 0.4, 0.4, 0.26, (5, 2))
    for s in (1, -1):
        braid(
            p,
            [(0.4 + s * 1.8, -0.2, -6.4), (0.4 + s * 2.1, 1.2, -6.55), (0.4 + s * 1.5, 2.6, -5.4), (0.4 + s * 0.9, 2.0, -4.0)],
            0.27,
            "Ivory",
            "Hardware",
        )
    # front of the box: a flange and the end of a green hydraulic ram up to the rail
    flange(p, (0.6, 2.1, -4.2), Y, 0.5, 1.6, 0.55, 8)
    spun(p, "Primary", (0.6, 2.3, -4.2), (0.6, 3.4, -4.2), [(0, 1.0), (0.8, 1.0), (1, 0.7)], 24)
    p.piston((0.6, 3.2, -4.2), (CX, 6.6, RZ - 1.2), 0.55, 0.42)
    twin_bracket(p, (3.0, 1.4, -3.0), (CX + 0.9, 5.6, RZ - 1.1), 0.55, X, 0.24, "Ivory", "Secondary")
    twin_bracket(p, (-2.0, 1.4, -3.0), (CX - 0.9, 5.6, RZ - 1.1), 0.55, X, 0.24, "Ivory", "Primary")
    for y in (-8.3, -5.6, -0.6):  # posts that carry the rail
        block("Hardware", CX - 0.9, CX + 0.9, y - 0.5, y + 0.5, -2.95, RZ - 1.2, 0.2)
        for s in (1, -1):
            adapter(p, face_((CX + s * 1.05, y, -2.75), Y, Z, (s, 0, 0)), 1.5, 1.25, 0.25, 0.25, 0.17, (2, 2))
    # straps round the box
    for y in (-8.5, 1.35):
        strap(
            p,
            [
                (-3.3, y, -2.7),
                (-3.3, y, -5.5),
                (-2.3, y, -6.6),
                (2.9, y, -6.6),
                (4.2, y, -5.6),
                (4.2, y, -2.85),
                (2.6, y, -2.55),
                (-1.7, y, -2.55),
            ],
            Y,
            0.75,
            0.2,
        )
        ratchet(p, (4.3, y, -3.4), Z, X, 0.8)
    # ---- blast plate at the back: a white tailgate on top of an orange bucket side, leaned back
    tilt = math.radians(12)
    up = V(0, -math.sin(tilt), math.cos(tilt))
    base = V(CX, -10.15, -3.0)
    g = frame(base, X, up)
    donor(p, "Accent", g, box(-3.9, -1.9, 3.9, 2.7, 0.9), 0.55, holes=((-3.1, -1.2), (3.1, -1.2)))
    donor(
        p,
        "Secondary",
        frame(base + up * 4.4, X, up),
        [(-4.2, -1.7), (4.2, -1.7), (4.2, 0.8), (2.6, 2.1), (-2.6, 2.1), (-4.2, 0.8)],
        0.5,
        holes=((-3.4, 0.4), (3.4, 0.4)),
    )
    adapter(p, frame(base + up * 3.0 + V(0, 0.5, 0), X, up), 6.6, 1.5, 0.4, 0.4, 0.27, (5, 2))
    back = frame(base - V(0, 0.05, 0), (-1, 0, 0), up)
    p.slab("Hardware", back, box(-3.2, -1.2, 3.2, 6.0, 0.8), 0.25, 0.08)
    donor(p, "Primary", back @ Matrix.Translation((0, 4.5, 0.2)), box(-3.4, -1.3, 3.4, 1.5, 0.5), 0.35, 2, 5.2, 1.0)
    donor(p, "Accent", back @ Matrix.Translation((-0.2, 0.5, 0.2)), box(-2.8, -1.7, 2.8, 1.8, 0.5), 0.35, holes=((-2.0, 1.1), (2.0, -1.1)))
    adapter(p, back @ Matrix.Translation((0, 2.6, 0.45)), 3.0, 1.6, 0.35, 0.3, 0.22, (3, 2))
    for s in (1, -1):
        twin_bracket(p, (CX + s * 2.3, -10.2, 1.2), (CX + s * 1.3, -8.4, RZ + 0.1), 0.5, X, 0.25, "Ivory", "Primary")
    # ---- the bearing at the mech side, on an adapter that never belonged to it
    lug(p, (-7.6, -4.6, -3.2), (-5.4, -4.6, -3.2), 2.55)
    flange(p, (-5.2, -4.6, -3.2), X, 1.5, 3.15, 0.65, 10)
    p.slab(
        "Primary",
        frame((-4.9, -4.6, -3.95), (0, -1, 0), Z) if False else face_((-4.9, -4.6, -3.55), Y, Z, X),
        box(-2.6, -2.5, 2.6, 2.7, 0.7),
        1.0,
        0.2,
    )
    adapter(p, face_((-3.95, -4.6, -3.55), Y, Z, X), 6.6, 4.2, 0.9, 0.8, 0.3, (4, 3))
    for y in (-7.0, -2.2):
        braid(p, [(-4.6, y, -1.0), (-4.2, y, 0.1), (-2.6, y, -1.0), (-1.6, y, -2.6)], 0.25, "Ivory", "Hardware")
    for ch, n, s in (("Primary", 40, 3), ("Secondary", 30, 5), ("Accent", 30, 8)):
        chips(p, n, s, ch, 0.8)
    look(b, **MAT)
    return b
