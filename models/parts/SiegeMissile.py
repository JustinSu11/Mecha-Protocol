"""Missile of grade 6, Siege: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (1.7, 12, 1.35)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Siege missile: one thick bunker-busting missile in an open launcher of layered slabs. Mech at -x, nose at +y
    b = Remake("SiegeMissile", (16, 24, 14), PAINT, MESHES)
    p = b.main
    p.bevel = 0  # slabs carry their own chamfer
    MX, MZ = 1.7, 1.3
    O = V(MX, 0, MZ)

    def lathe(ch, prof, sides=36):
        p.loft(
            ch,
            F,
            [[(MX + math.cos(TAU * i / sides) * r, y, MZ + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof],
            True,
        )

    # ---- the missile: thick, with an armored warhead
    lathe("Hardware", [(-9.6, 1.2), (-9.2, 0.9), (-8.4, 1.55)])
    lathe("Primary", [(-8.5, 1.75), (-8.0, 2.05), (4.9, 2.05)])
    lathe("Hardware", [(4.85, 1.9), (5.4, 1.9)])
    lathe("Secondary", [(5.35, 2.35), (5.6, 2.55), (8.3, 2.5), (9.7, 1.95), (10.6, 1.35)])
    lathe("Primary", [(10.55, 1.5), (11.0, 1.28), (11.6, 0.7), (11.95, 0.25)])
    for y, w, r, ch in (
        (5.35, 0.75, 2.75, "Accent"),
        (8.2, 0.55, 2.7, "Primary"),
        (10.35, 0.45, 1.66, "Accent"),
        (-8.2, 0.9, 2.3, "Accent"),
        (-5.0, 0.35, 2.2, "Detail"),
    ):
        hoop(p, ch, y, y + w, 1.6 if r > 2 else 1.2, r, 0.14, 40, Matrix.Translation((MX, 0, MZ)))
    for i in range(12):
        e, t = E2(TAU * (i + 0.5) / 12)
        hugerivet(p, O + e * 2.66 + yv(5.72), e, 0.25, "Detail")
        hugerivet(p, O + e * 2.22 + yv(-7.75), e, 0.25, "Detail")
    for i in range(8):
        e, t = E2(TAU * i / 8)
        hugerivet(p, O + e * 2.5 + yv(7.35), e, 0.3, "Accent")
    for i in range(4):  # thick fins with an iron leading edge
        e, t = E2(math.pi / 4 + i * math.pi / 2)
        fr = frame(O + e * 1.9, yv(1), e)
        n = fr.to_3x3() @ V(0, 0, 1)
        fr.translation -= n * 0.24
        p.slab("Secondary", fr, [(-8.4, 0), (-3.6, 0), (-6.8, 3.3), (-9.5, 3.3)], 0.48, 0.12)
        pipe(p, "Primary", [O + e * 1.95 + yv(-3.5), O + e * 5.18 + yv(-6.75), O + e * 5.18 + yv(-9.5)], 0.36, 8, 1)
        for s in (-1, 1):
            hugerivet(p, O + e * 3.0 + yv(-7.4) + n * s * 0.24, n * s, 0.27)
    # ---- two thick holding rings, open clamps with keys
    for y in (-2.1, 2.8):
        keyring(p, (MX, y, MZ), Y, 2.85, 1.25, 0.8, 8, "Primary", TAU / 16)
        hoop(p, "Secondary", y - 0.8, y - 0.6, 2.0, 2.65, 0.06, 40, Matrix.Translation((MX, 0, MZ)))
        hoop(p, "Secondary", y + 0.6, y + 0.8, 2.0, 2.65, 0.06, 40, Matrix.Translation((MX, 0, MZ)))
        p.slab("Primary", frame((MX - 1.6, y + 0.7, -2.55), X, Z), box(0, 0, 3.2, 1.75, 0.4), 1.4, 0.18)
    # ---- the rail: a deep iron trough with two rails
    for x in (MX - 1.75, MX + 1.75):
        p.slab("Primary", face((x - 0.55, -0.2, -2.05), Y, X, Z), box(-9.3, 0, 6.6, 1.1, 0.3), 0.8, 0.18)
        for k in range(8):
            hugerivet(p, (x, -8.6 + k * 2.0, -1.25), Z, 0.24, "Detail")
    p.slab(
        "Hardware",
        frame((-1.6, -0.4, -2.7), Y, X) if Vector(Y).cross(Vector(X)).z > 0 else frame((-1.6, -0.4, -2.7), X, Y),
        box(0, -9.4, 6.4, 8.4, 0.5) if False else [(0, -9.2), (6.4, -9.2), (6.4, 6.6), (0, 6.6)],
        0.7,
        0.15,
    )
    # ---- the wall on the mech side: three layers of slab, stepped, taller than the missile's middle
    for y0, y1, top, sd in ((-8.6, -2.3, 2.2, 3), (-1.9, 3.4, 4.6, 5), (3.8, 6.2, 2.6, 9)):
        fr = face((-1.15, (y0 + y1) / 2, 0), Y, Z, X)
        L = (y1 - y0) / 2
        p.slab("Primary", fr @ Matrix.Translation((0, 0, -1.25)), box(-L, -2.6, L, top + 0.25, 0.7), 0.8, 0.2)
        o = [(-L + 0.1, -2.5), (L - 0.1, -2.5), (L - 0.1, top - 1.0), (L - 1.2, top), (-L + 1.2, top), (-L + 0.1, top - 1.0)]
        z = stack(p, fr @ Matrix.Translation((0, 0, -0.5)), o, ("Primary", "Secondary"), 0.55, 0.5, 0)
        for u in (-L + 1.15, L - 1.15):
            for v in (-1.5, top - 1.05):
                hugerivet(p, fr @ V(u, v, z - 0.5), X, 0.36)
        scars(p, fr @ Matrix.Translation((0, 0, -0.5)), 2, L - 1.4, 0.8, z, sd)
        # the same armor faces the mech side, where the machinery is seen from above and behind
        bk = face((-2.4, (y0 + y1) / 2, 0), Y, Z, (-1, 0, 0))
        stack(p, bk, box(-L + 0.5, 0.9, L - 0.5, top - 0.2, 0.6), ("Secondary",), 0.4, 0.4, 0.3)
    for y in (-2.1, 3.8):  # key blocks that lock the wall slabs
        keyblock(p, face((-1.0, y, 1.9), Y, Z, X), 1.5, 1.3, 0.9)
        keyblock(p, face((-1.0, y, -0.7), Y, Z, X), 1.5, 1.3, 0.9)
    # ---- the blast plate at the back: a thick shield, three layers, faces the tail
    bf = face((MX - 0.55, -10.2, 0.55), X, Z, (0, -1, 0))
    p.slab(
        "Primary",
        face((MX - 0.55, -10.2, 0.55), X, Z, Y),
        [(-4.0, -4.0), (4.0, -4.0), (4.6, -2.6), (4.6, 1.2), (3.0, 2.8), (-3.0, 2.8), (-4.6, 1.2), (-4.6, -2.6)],
        0.45,
        0.14,
    )
    stack(
        p,
        bf,
        [(-4.6, -2.6), (-3.2, -4.0), (3.2, -4.0), (4.6, -2.6), (4.6, 1.2), (3.0, 2.8), (-3.0, 2.8), (-4.6, 1.2)],
        ("Primary", "Secondary"),
        0.5,
        0.55,
        0.4,
    )
    # a locking cross of iron bands on the back of the blast plate
    for u, v, w, h in ((0, -0.6, 8.6, 1.0), (0, -0.6, 1.2, 6.0)):
        p.slab("Primary", bf @ Matrix.Translation((u, v, 1.12)), box(-w / 2, -h / 2, w / 2, h / 2, 0.25), 0.35, 0.1)
    for u, v in ((-3.5, -0.6), (-2.0, -0.6), (2.0, -0.6), (3.5, -0.6), (0, -3.0), (0, 1.8)):
        hugerivet(p, bf @ V(u, v, 1.47), (0, -1, 0), 0.3)
    keyring(p, (MX - 0.55, -10.9, -0.05), Y, 1.55, 0.45, 0.6, 6, "Accent")
    for s in (-1, 1):
        buttress(p, (MX + s * 2.9, -10.1, -2.2), (MX + s * 2.9, -5.2, -2.2), Z, 3.4, 0.85)
    # ---- the machinery box, behind and below
    p.slab("Hardware", frame((-3.6, -8.6, -5.6), X, Y), box(0, 0, 6.6, 11.8, 0.9), 2.9, 0.3)
    for y in (-7.0, -4.4, -1.8, 0.8):
        p.slab("Primary", frame((-3.85, y, -5.75), X, Y), box(0, 0, 7.1, 0.7, 0.2), 0.5, 0.12)
        spun(p, "Primary", (-3.5, y + 0.35, -3.0), (2.9, y + 0.35, -3.0), [(0, 0.45), (0.1, 0.6), (0.9, 0.6), (1, 0.45)], 14)
    for y, r in ((-6.2, 0.34), (-0.6, 0.3)):
        braid(p, [(-3.0, y, -3.2), (-4.3, y + 1.0, -2.3), (-4.3, y + 3.0, -1.2), (-2.6, y + 3.6, -0.4)], r, "Accent")
    for z, r in ((-3.3, 0.42), (-4.55, 0.34)):
        pipe(p, "Detail", [(2.4, -8.4, z), (3.5, -7.4, z), (3.5, 2.4, z), (2.4, 3.6, z)], r, 10, 3)
        for y in (-6.0, -2.6, 0.8):
            spun(p, "Accent", (3.5, y, z), (3.5, y + 0.45, z), [(0, r * 1.45), (1, r * 1.45)], 12)
    for y in (-4.6, 1.2):
        absorber(p, (4.4, y - 1.9, -5.2), (4.0, y + 1.7, -2.0), 0.66)
    # drum of the hoist at the front of the box
    spun(
        p,
        "Primary",
        (-3.4, 3.9, -4.0),
        (2.6, 3.9, -4.0),
        [(0, 1.0), (0.08, 1.5), (0.2, 1.5), (0.22, 1.15), (0.78, 1.15), (0.8, 1.5), (0.92, 1.5), (1, 1.0)],
        24,
    )
    coil(p, "Detail", (-1.9, 3.9, -4.0), (1.1, 3.9, -4.0), 1.22, 9, 0.14)
    for x, s in ((-3.4, -1), (2.6, 1)):
        hugerivet(p, (x, 3.9, -4.0), (s, 0, 0), 0.62)
    absorber(p, (MX, 6.4, -4.4), (MX, 3.6, -2.4), 0.5)
    p.slab("Primary", face((MX, 5.0, -3.6), X, Z, Y), box(-2.3, -2.2, 2.3, 1.6, 0.7), 0.9, 0.24)
    stack(p, face((MX, 5.9, -3.6), X, Z, Y), box(-2.1, -2.0, 2.1, 1.35, 0.6), ("Secondary",), 0.45, 0.4, 0.34)
    # ---- the belly: two layers of slab below
    for y0, y1 in ((-8.8, -3.9), (-3.5, 1.4), (1.8, 4.2)):
        fr = face((-0.3, (y0 + y1) / 2, -5.5), X, Y, (0, 0, -1))
        L = (y1 - y0) / 2
        stack(p, fr, box(-3.6, -L, 3.6, L, 0.7), ("Primary", "Secondary"), 0.5, 0.45, 0.34)
    # ---- the outer apron: short thick slabs below the missile, so the missile stays in view
    for y0, y1, sd in ((-8.9, -5.9, 21), (-3.3, -0.3, 22), (1.6, 4.4, 23)):
        fr = face((4.25, (y0 + y1) / 2, -3.9), Y, Z, X)
        L = (y1 - y0) / 2
        z = stack(
            p,
            fr,
            [(-L, -1.5), (-L + 0.7, -2.2), (L - 0.7, -2.2), (L, -1.5), (L, 1.7), (L - 0.6, 2.3), (-L + 0.6, 2.3), (-L, 1.7)],
            ("Primary", "Secondary"),
            0.55,
            0.42,
            0.36,
            [(-L + 0.95, -1.15), (L - 0.95, -1.15), (-L + 0.95, 1.25), (L - 0.95, 1.25)],
        )
        scars(p, fr, 2, L - 1.0, 0.7, z, sd)
    # ---- the bearing to the mech
    lug(p, (-7.6, -1.6, -0.6), (-5.4, -1.6, -0.6), 2.7)
    keyring(p, (-5.5, -1.6, -0.6), X, 3.3, 0.8, 1.0, 8, "Primary")
    p.slab("Hardware", face((-5.3, -1.6, -0.6), Y, Z, X), box(-2.6, -2.6, 2.6, 2.6, 1.0), 1.0, 0.25)
    stack(p, face((-4.5, -1.6, -0.6), Y, Z, X), box(-3.4, -2.8, 3.4, 2.8, 1.1), ("Primary",), 0.9, 0.4, 0.36)
    absorber(p, (-4.6, -6.4, -3.6), (-3.0, -2.2, -4.4), 0.55)
    chips(p, 30, 6, "Secondary", 0.8)
    chips(p, 16, 3, "Primary", 0.6)
    look(b, **LOOK)
    return b
