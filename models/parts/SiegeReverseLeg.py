"""Siege reverse-joint leg: slab armor in stepped layers over dark machinery, big round knee, twin shock absorbers and a broad two-toed foot.
The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg. y is forward, z is up."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
PLAIN = 9000
MESHES = {
    f"{mesh}.{piece.title()}": [(piece, colors)]
    for piece in ("thigh", "shin", "foot")
    for mesh, colors in (
        ("Primary", ("Primary",)),
        ("Secondary", ("Secondary",)),
        ("Accent", ("Accent",)),
        ("Hardware", ("Hardware", "Detail")),
    )
}

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, 0, 20.7)), Vector((0, -8, 3)), Vector((0, 4, -17))


def segment(a, b):
    """The direction from a to b, the way to its front, and a function for points along it."""
    d = (b - a).normalized()
    n = Vector((0, -d.z, d.y))
    n = n if n.y > 0 else -n
    return d, n, (b - a).length, lambda s, f=0.0, x=0.0: a + d * s + n * f + X * x


def drum(p, at, r, half):
    """A round joint across the leg: dark core, a thick keyed band and a riveted cap on each side."""
    spun(p, "Hardware", at - X * half, at + X * half, [(0, r * 0.8), (0.06, r), (0.94, r), (1, r * 0.8)], 24)
    for s in (-1, 1):
        keyring(p, at + X * s * (half - 0.55), X, r + 0.05, 0.9, r * 0.4, 6, "Secondary", 0.3, 24)
        end = at + X * s * half
        spun(p, "Primary", end - X * s * 0.1, end + X * s * 0.55, [(0, r * 0.68), (0.6, r * 0.68), (1, r * 0.55)], 20)
        hugerivet(p, end + X * s * 0.55, X * s, r * 0.28)
        for i in range(6):
            t = TAU * i / 6 + 0.5
            hugerivet(p, end + X * s * 0.55 + (Y * math.cos(t) + Z * math.sin(t)) * r * 0.44, X * s, r * 0.1, "Detail")
    spun(p, "Secondary", at - X * (half * 0.35), at + X * (half * 0.35), [(0, r), (0.08, r * 1.08), (0.92, r * 1.08), (1, r)], 24)


def bands(p, pt, d, n, s, wide, deep):
    """A thick band around the dark core, with a rivet at each end."""
    p.slab("Secondary", frame(pt(s - 0.45, 0), X, n), box(-wide, -deep, wide, deep, 0.5), 0.9, 0.18)


def thigh(p):
    d, n, L, pt = segment(HIP, KNEE)
    # mount plate and yoke
    p.slab("Primary", frame(Vector((0, 0, 23.75)), X, Y), box(-5.6, -5.0, 5.6, 5.0, 1.4), 1.25, 0.28)
    for x in (-4.4, 4.4):
        for y in (-3.6, 3.6):
            hugerivet(p, (x, y, 25.0 - 0.3), Z, 0.36)
    for s in (-1, 1):
        p.slab(
            "Secondary",
            frame(Vector((s * 4.75 - 0.4, 0, 0)), Y, Z),
            [(-3.2, 23.8), (-2.0, 20.0), (0, 19.2), (2.0, 20.0), (3.2, 23.8)],
            0.8,
            0.2,
        )
        hugerivet(p, (s * 5.15, 0, 20.7), X * s, 0.62)
        for y in (-1.8, 1.8):
            hugerivet(p, (s * 5.15, y, 22.8), X * s, 0.3)
    drum(p, HIP, 2.9, 4.3)
    # dark machinery core
    p.slab("Hardware", face(pt(0, -1.6), X, d, n), box(-2.3, 1.5, 2.3, L - 1.5, 0.6), 3.0, 0.25)
    # its neck ends inside the knee: while the leg walks, the game pulls the two up to 1.4 studs apart
    p.slab("Hardware", face(pt(0, -1.2), X, d, n), box(-2.9, L - 5.0, 2.9, L + 0.7, 0.3), 2.2, 0.2)
    for x in (-1.3, 0, 1.3):
        pipe(p, "Detail", [pt(2.0, -1.3, x), pt(6, -2.2, x), pt(L - 6, -2.2, x), pt(L - 2, -1.2, x)], 0.36, 8, 3)
    # front armor: three layers
    o = [
        (-3.8, 4.2),
        (-2.2, 3.0),
        (2.2, 3.0),
        (3.8, 4.2),
        (5.0, 8.0),
        (4.8, L - 5.2),
        (3.0, L - 2.8),
        (-3.0, L - 2.8),
        (-4.8, L - 5.2),
        (-5.0, 8.0),
    ]
    fr = face(pt(0, 1.35), X, d, n)
    z = stack(p, fr, o, ("Primary", "Secondary"), 0.75, 0.55, 0)
    for u in (-3.5, 3.5):
        for v in (5.0, 8.6, L - 5.6):
            hugerivet(p, fr @ Vector((u, v, 0.75)), n, 0.34)
    z2 = stack(p, fr @ Matrix.Translation((0, 0, z - 0.05)), box(-2.1, 5.0, 2.1, L - 4.6, 0.9), ("Primary",), 0.6, 0.3, 0)
    for v in (6.2, 8.6, 11.0, 13.4):
        hugerivet(p, fr @ Vector((0, v, z + z2 - 0.05)), n, 0.42)
    for v in (4.2, L - 3.8):
        p.slab("Accent", fr @ Matrix.Translation((0, 0, z - 0.1)), box(-2.7, v - 0.32, 2.7, v + 0.32, 0.15), 0.22, 0.06)
    scars(p, fr @ Matrix.Translation((-1.9, 10, 0)), 2, 0.2, 2.5, z, 3)
    # side armor: two layers on each flank, with a buttress rib at the top
    for s in (-1, 1):
        side = face(pt(0, 0, s * 3.55), n, d, X * s)
        flip = (side.to_3x3() @ X).dot(n)
        o = [
            (u * flip, v)
            for u, v in [(-2.6, 4.0), (1.7, 3.4), (2.3, 6.0), (2.0, L - 4.6), (0.6, L - 2.8), (-2.0, L - 3.4), (-3.1, L - 7.0), (-3.1, 6.0)]
        ]
        if flip < 0:
            o = o[::-1]
        z = stack(p, side, o, ("Primary", "Secondary"), 0.65, 0.5, 0)
        for v in (5.6, 9.0, 12.4):
            hugerivet(p, side @ Vector((-0.55 * flip, v, z)), X * s, 0.45)
        for u, v in ((-2.4, 5.0), (-2.4, 9.0), (-2.4, 12.8), (1.4, 5.2), (1.3, L - 4.8)):
            hugerivet(p, side @ Vector((u * flip, v, 0.65)), X * s, 0.28, "Detail")
        p.slab("Accent", side @ Matrix.Translation((0, 0, z - 0.08)), box(-1.9, 7.2, 1.3, 7.75), 0.2, 0.05)
        p.slab("Accent", side @ Matrix.Translation((0, 0, z - 0.08)), box(-1.9, 10.6, 1.3, 11.15), 0.2, 0.05)
    # shock absorber behind
    absorber(p, pt(2.2, -3.0), pt(L - 3.4, -2.8), 0.82)
    for s_ in (2.2, L - 3.4):
        for x in (-1.25, 1.25):
            p.slab(
                "Secondary",
                face(pt(0, 0, x - 0.3), n, d, X),
                box(-3.6, s_ - 0.8, -1.2, s_ + 0.8, 0.4)
                if face(pt(0, 0, 0), n, d, X).to_3x3().col[0].dot(n) > 0
                else box(1.2, s_ - 0.8, 3.6, s_ + 0.8, 0.4),
                0.6,
                0.14,
            )


def shin(p):
    d, n, L, pt = segment(KNEE, ANKLE)
    drum(p, KNEE, 2.02, 4.35)
    # the backbone: a dark core with bands, so machinery shows between armor and pistons
    p.slab("Hardware", face(pt(0, -0.8), X, d, n), box(-1.3, 1.0, 1.3, L - 1.0, 0.4), 1.7, 0.2)
    for s_ in (3.2, 9.0, 15.0, L - 3.0):
        bands(p, pt, d, n, s_, 2.3, 1.2)
    for x in (-1.75, 1.75):
        pipe(p, "Detail", [pt(2.0, 0, x * 0.8), pt(6, 0.1, x), pt(14, 0.1, x), pt(L - 2, 0, x * 0.8)], 0.34, 8, 3)
    for s_ in (6.1, 12.0, 17.8):
        spun(p, "Secondary", pt(s_, -0.1, -2.1), pt(s_, -0.1, 2.1), [(0, 0.5), (0.08, 0.75), (0.92, 0.75), (1, 0.5)], 14)
        for x in (-1, 1):
            hugerivet(p, pt(s_, -0.1, x * 2.1), X * x, 0.4)
    # the front plate: wider toward the ankle
    fr = face(pt(0, 1.3), X, d, n)
    o = [
        (-2.8, 3.6),
        (-1.6, 2.8),
        (1.6, 2.8),
        (2.8, 3.6),
        (4.5, L - 7.5),
        (4.5, L - 3.6),
        (2.4, L - 2.4),
        (-2.4, L - 2.4),
        (-4.5, L - 3.6),
        (-4.5, L - 7.5),
    ]
    z = stack(p, fr, o, ("Primary", "Secondary"), 0.75, 0.5, 0)
    for u, v in ((-1.35, 4.4), (1.35, 4.4), (-3.7, L - 4.6), (3.7, L - 4.6), (-2.8, 11.0), (2.8, 11.0)):
        hugerivet(p, fr @ Vector((u, v, 0.65)), n, 0.36)
    z2 = stack(
        p, fr @ Matrix.Translation((0, 0, z - 0.05)), [(-1.1, 6.0), (1.1, 6.0), (2.1, L - 4.6), (-2.1, L - 4.6)], ("Primary",), 0.45, 0.3, 0
    )
    for v in (7.2, 10.4, 13.6, 16.8):
        hugerivet(p, fr @ Vector((0, v, z + z2 - 0.05)), n, 0.34)
    p.slab("Accent", fr @ Matrix.Translation((0, 0, z - 0.1)), box(-2.4, 4.9, 2.4, 5.55), 0.22, 0.05)
    scars(p, fr @ Matrix.Translation((1.5, 14, 0)), 2, 0.2, 2.0, z, 8)
    # thick slabs on both flanks of the lower shin
    for s in (-1, 1):
        side = face(pt(0, 0, s * 2.1), n, d, X * s)
        flip = 1 if (side.to_3x3() @ X).dot(n) > 0 else -1
        o = [(u * flip, v) for u, v in [(-1.2, 10.0), (0.9, 9.2), (1.5, 11.0), (1.5, L - 3.8), (0.2, L - 2.6), (-1.4, L - 4.0)]]
        z = stack(p, side, o if flip > 0 else o[::-1], ("Primary", "Secondary"), 0.55, 0.3, 0)
        for v in (11.0, 14.2, 17.4):
            hugerivet(p, side @ Vector((0, v, z)), X * s, 0.42)
        p.slab("Accent", side @ Matrix.Translation((0, 0, z - 0.08)), box(-0.85, 12.4, 0.85, 12.95), 0.2, 0.05)
    # twin shock absorbers behind
    for x in (-1.75, 1.75):
        absorber(p, pt(2.0, -2.2, x * 1.15), pt(L - 2.0, -2.2, x * 1.15), 0.85)
    for s_ in (2.0, L - 2.0):
        p.slab("Secondary", face(pt(s_, -2.4), X, d, n), box(-1.0, -0.75, 1.0, 0.75, 0.25), 1.8, 0.16)


def foot(p):
    drum(p, ANKLE, 2.0, 3.5)
    # cheeks that hold the ankle
    for s in (-1, 1):
        x0 = 3.6 if s > 0 else -4.5
        p.slab(
            "Primary",
            frame(Vector((x0, 0, 0)), Y, Z),
            [(0.6, -23.6), (7.4, -23.6), (6.4, -20.0), (5.4, -16.4), (4.0, -15.4), (2.6, -16.4), (1.6, -20.0)],
            0.9,
            0.24,
        )
        hugerivet(p, (s * 4.5, 4.0, -17.0), X * s, 0.7)
        for y in (2.4, 5.8):
            hugerivet(p, (s * 4.5, y, -22.3), X * s, 0.4)
        p.slab("Accent", frame(Vector((s * 4.5 - 0.1, 0, 0)), Y, Z), box(2.4, -20.6, 5.8, -20.0), 0.2, 0.05)
    p.slab("Hardware", frame(Vector((0, 0, -22.8)), X, Y), box(-3.8, 1.0, 3.8, 7.0, 0.8), 3.6, 0.2)
    # the broad sole block
    p.slab("Secondary", frame(Vector((0, 0, -24.7)), X, Y), box(-4.6, -0.2, 4.6, 6.8, 1.2), 2.0, 0.35)
    for x in (-1, 0, 1):
        hugerivet(p, (x * 1.6, 6.8, -23.6), Y, 0.45)
    # two thick toes, each with its own stepped armor cap
    for s in (-1, 1):
        x = s * 3.35
        p.slab(
            "Primary",
            frame(Vector((x - 1.7, 0, 0)), Y, Z),
            [(4.2, -25.0), (9.4, -25.0), (9.95, -24.2), (9.3, -23.0), (7.0, -22.2), (4.2, -22.2)],
            3.4,
            0.3,
        )
        p.slab("Hardware", frame(Vector((x - 1.85, 0, 0)), Y, Z), box(5.6, -25.0, 6.3, -22.4), 3.7, 0.1)
        # cap on top, sloping down to the tip
        a, b = Vector((x, 5.0, -21.9)), Vector((x, 9.4, -23.2))
        u = (b - a).normalized()
        cap = face(a, X, u, Vector((0, -u.z, u.y)))
        z = stack(p, cap, box(-1.75, 0, 1.75, (b - a).length, 0.6), ("Secondary", "Primary"), 0.45, 0.35, 0)
        for v in (1.1, 2.3, 3.5):
            hugerivet(p, cap @ Vector((0, v, z)), cap.to_3x3() @ Z, 0.38)
        for y in (5.0, 8.2):
            hugerivet(p, (x + s * 1.7, y, -23.8), X * s, 0.4)
    # the heel spur
    p.slab(
        "Primary",
        frame(Vector((-1.5, 0, 0)), Y, Z),
        [(-6.6, -25.0), (-4.8, -25.0), (1.6, -23.6), (1.6, -20.8), (-0.6, -20.8), (-4.6, -23.0)],
        3.0,
        0.3,
    )
    u = Vector((0, 4.0, 2.2)).normalized()
    cap = face(Vector((0, -4.9, -23.0)), X, u, Vector((0, -u.z, u.y)))
    z = stack(p, cap, box(-1.75, 0, 1.75, 4.6, 0.5), ("Secondary",), 0.55, 0.3, 0)
    for v in (1.2, 3.3):
        hugerivet(p, cap @ Vector((0, v, z)), cap.to_3x3() @ Z, 0.4)
    # struts from the heel to the ankle
    for x in (-2.2, 2.2):
        absorber(p, Vector((x, -1.6, -22.6)), Vector((x, 2.8, -17.6)), 0.55)


def build():
    b = Remake("SiegeReverseLeg", (12, 20, 50), PAINT, MESHES)
    look(b, **LOOK)
    for name, make, at in (("thigh", thigh, HIP), ("shin", shin, KNEE), ("foot", foot, ANKLE)):
        node = b.node(name)
        node.bevel = 0
        make(node)
    return b
