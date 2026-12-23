"""Missile of grade 5, Military: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (1.6, 12, 2.3)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 10000


def build():
    # Military missile launcher: an olive anti-armor missile on an open rail, box behind and below, blast plate at the back. Mech at -x
    b = Remake("MilitaryMissile", (16, 24, 14), dict(COL), MESHES)
    p = b.main
    MX, MZ = 1.6, 2.3
    A = V(MX, 0, MZ)

    def lathe(ch, prof, sides=28):
        p.loft(
            ch,
            F,
            [[(MX + math.cos(TAU * i / sides) * r, y, MZ + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof],
            True,
        )

    E = lambda a: V(math.cos(a), 0, math.sin(a))
    # ---- the missile
    lathe("Primary", [(-8.0, 1.55), (-7.6, 1.85), (6.6, 1.85), (6.9, 1.7)])
    lathe("Hardware", [(6.8, 1.6), (7.25, 1.6)])
    lathe("Accent", [(7.2, 1.82), (7.6, 1.85), (9.2, 1.55), (10.5, 1.0), (11.35, 0.5)], 16)
    lathe("Hardware", [(-8.9, 1.5), (-8.5, 1.05), (-7.95, 1.3)], 20)
    for y0, y1, ch, r in (
        (4.5, 5.2, "Accent", 1.9),
        (5.55, 5.8, "Accent", 1.9),
        (-5.4, -5.0, "Secondary", 1.93),
        (-7.6, -7.2, "Detail", 1.9),
    ):
        lathe(ch, [(y0, r - 0.08), (y0 + 0.06, r), (y1 - 0.06, r), (y1, r - 0.08)])
    for y in (-4.6, 6.2):
        for i in range(12):
            e = E(TAU * (i + 0.5) / 12)
            flush(p, FR(A + e * 1.84 + V(0, y, 0), e, Y), 0, 0, 0, 0.12)
    # stencils along the flank that shows, and on top
    k = b.node("keep", soft=0)  # stencils and the black tip stay whole in the game model
    k.loft(
        "Hardware",
        F,
        [
            [(MX + math.cos(TAU * i / 12) * r, y, MZ + math.sin(TAU * i / 12) * r) for i in range(12)]
            for y, r in [(11.3, 0.58), (11.55, 0.52), (11.95, 0.16)]
        ],
        True,
    )
    stencil(k, FR((MX + 1.86, 0.1, MZ), X, Z), "5-07", 0.95)
    stencil(k, FR((MX, 0.1, MZ + 1.86), Z, -Vector(X)), "5-07", 0.9)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        e = E(a)
        t = E(a + math.pi / 2)
        fr = FR(A + e * 1.6 + V(0, -6.3, 0) - t * 0.14, t, e)  # u runs along y
        s = 1 if (fr.to_3x3() @ V(1, 0, 0)).y > 0 else -1
        if s < 0:
            fr = frame(A + e * 1.6 + V(0, -6.3, 0) + t * 0.14, Y, e)
        P = lambda y, r: (y, r)
        p.slab("Secondary", fr, [P(-1.9, 0), P(2.6, 0), P(0.1, 3.5), P(-1.9, 3.5)], 0.28, 0.09)
        for du in (-0.06, 0.3):
            p.slab("Accent", fr @ Matrix.Translation((0, 0, du)), [(-1.75, 2.75), (0.5, 2.75), (0.16, 3.25), (-1.75, 3.25)], 0.04, 0.01)
        a2 = a
        fr2 = frame(A + e * 1.7 + V(0, 3.2, 0) + t * (0.1 if t.cross(e).y < 0 else -0.1), Y, e)
        p.slab("Secondary", fr2, [(-0.7, 0), (0.9, 0), (-0.1, 0.9), (-0.7, 0.9)], 0.2, 0.06)

    # ---- the rail under the missile: a dark beam with olive cheeks
    def beam(ch, y0, y1, x0, x1, z0, z1, c=0.25):
        p.slab(ch, frame((0, y0, 0), X, Z), box(x0, z0, x1, z1, c), 1, 0.0001) if False else p.loft(
            ch,
            F,
            [
                [(x, y, z) for x, z in box(x0 + i, z0 + i, x1 - i, z1 - i, c)]
                for y, i in ((y0, 0.14), (y0 + 0.14, 0), (y1 - 0.14, 0), (y1, 0.14))
            ],
            True,
        )

    beam("Hardware", -8.0, 7.6, 0.3, 2.9, -1.5, -0.5)
    for s in (0, 1):
        x = (0.3, 2.65)[s]
        beam("Detail", -7.6, 7.2, x, x + 0.25, -0.6, -0.25, 0.06)
    for y0, y1 in ((3.1, 5.0), (5.2, 7.1)):
        plate(p, FR((2.9, (y0 + y1) / 2, -1.0), X, Z), y1 - y0, 1.25, "Primary", 0.28, 0.28, False, False)
        row(p, FR((3.18, (y0 + y1) / 2, -1.0), X, Z), (-0.6, 0), (0.6, 0), 0, 3, 0.15)
    chevrons(p, FR((1.6, 7.62, -1.0), Y, Z), 1, 0.7)

    # ---- two holding rings: faceted clamps with a hinge, a latch and a lifting eye
    def clamp(y, w=1.15):
        def octr(r, yy):
            return [tuple(A + E(TAU * (i + 0.5) / 8) * r + V(0, yy, 0)) for i in range(8)]

        p.loft(
            "Secondary",
            F,
            [
                octr(2.2, y - w / 2),
                octr(2.65, y - w / 2 + 0.18),
                octr(2.65, y + w / 2 - 0.18),
                octr(2.2, y + w / 2),
                octr(1.9, y + w / 2),
                octr(1.9, y - w / 2),
            ],
            False,
        )
        for i in range(8):
            e = E(TAU * i / 8)
            r = 2.65 * math.cos(math.pi / 8)
            if i in (0, 5, 6, 7):
                continue
            for dy in (-0.28, 0.28):
                flush(p, FR(A + e * r + V(0, y + dy, 0), e, Y), 0, 0, 0, 0.15)
        # On the flat side of the ring: on a corner its feet would stand in the air.
        latch(k, FR(A + E(0) * (2.65 * math.cos(math.pi / 8) - 0.03) + V(0, y, 0), E(0), E(math.pi / 2)), 0.8)
        eye(p, A + E(math.radians(112.5)) * 2.55 + V(0, y, 0), E(math.radians(112.5)), 0.8, Y)
        beam("Hardware", y - 0.75, y + 0.75, 0.5, 2.7, -1.2, -0.35)

    clamp(-3.1)
    clamp(3.0)
    for y in (-3.1, 3.0):
        p.loft(
            "Secondary",
            F,
            [
                [(x, y + d, -0.5) for x, d in ((0.5, -0.75), (2.7, -0.75), (2.7, 0.75), (0.5, 0.75))],
                [(x, y + d, MZ - 2.3) for x, d in ((0.8, -0.5), (2.4, -0.5), (2.4, 0.5), (0.8, 0.5))],
            ],
            True,
        )
        for d in (-0.3, 0.3):
            flush(p, FR((2.62, y + d, -0.1), X, Z), 0, 0, 0, 0.14)
    # ---- the back wall on the mech side of the rail, with faceted plates
    beam("Hardware", -8.0, 4.4, -2.2, -0.9, -2.0, 2.4, 0.35)
    for y0, y1 in ((-7.8, -4.1), (-3.8, -0.1), (0.2, 4.2)):
        plate(p, FR((-0.9, (y0 + y1) / 2, 1.0), X, Z), y1 - y0, 2.5, "Primary", 0.3, 0.55, True, False)
        plate(p, FR((-2.2, (y0 + y1) / 2, 0.8), (-1, 0, 0), Z), y1 - y0, 2.9, "Secondary", 0.35, 0.55)
    for y in (-6.0, -1.9, 2.2):
        p.slab("Secondary", FR((-1.55, y, 2.35), Z, -Vector(X)), box(-1.6, -0.75, 1.6, 0.75, 0.3), 0.35, 0.12)
        for u in (-1.1, 0, 1.1):
            flush(p, FR((-1.55, y, 2.7), Z, -Vector(X)), u, 0, 0, 0.16)
    # ---- the machinery box below and behind the rail
    beam("Hardware", -8.6, 2.6, -2.9, 3.4, -5.6, -1.6, 0.8)
    for y0, y1 in ((-8.3, -3.1), (-2.8, 2.4)):
        ribbed(p, FR((3.4, (y0 + y1) / 2, -3.6), X, Z), y1 - y0, 3.3, "Primary" if y0 < -5 else "Secondary", 0.5, 2 if y0 < -5 else 4)
        ribbed(p, FR((0.25, (y0 + y1) / 2, -5.6), (0, 0, -1), X), y1 - y0, 5.0, "Secondary" if y0 < -5 else "Primary", 0.5, 4)
        ribbed(p, FR((-2.9, (y0 + y1) / 2, -3.6), (-1, 0, 0), Z), y1 - y0, 3.3, "Primary", 0.4, 3)
    # a bone data plate and a stencil on the clean cover, latches on the lid edges
    p.slab("Hardware", FR((3.9, -5.7, -3.6), X, Z), box(-1.9, -0.85, 1.9, 0.85, 0.2), 0.36, 0.06)
    stencil(k, FR((4.27, -5.7, -3.6), X, Z), "705", 1.15)
    for y in (-7.0, -4.3, -1.4, 1.2):
        latch(k, FR((3.72, y, -2.05), X, Z), 0.65)
    # front of the box: a slanted nose plate
    p.slab("Primary", FR((0.25, 2.75, -3.6), (0, 1, -0.0), Z), box(-2.7, -1.75, 2.7, 1.75, 0.7), 0.55, 0.25)
    for x in (-1, 1):
        row(p, FR((0.25, 3.3, -3.6), Y, Z), (x * 2.2, -1.1), (x * 2.2, 1.1), 0, 3)
    chevrons(p, FR((0.25, 3.32, -3.6), Y, (1, 0, 0)), 3, 1.3)
    # elevation piston and hoses from the box up to the rail
    p.piston((2.6, 2.7, -2.8), (2.2, 6.4, -1.3), 0.48, 0.45)
    p.piston((0.3, 2.7, -2.8), (0.8, 6.4, -1.3), 0.48, 0.45)
    for x, r in ((2.4, 0.24), (1.5, 0.2)):
        braid(p, [(x, 2.9, -4.6 - (x - 2) * 0.4), (x + 0.2, 4.6, -4.4), (x + 0.1, 5.6, -2.8), (x - 0.2, 5.6, -1.45)], r, "Hardware")
    # ---- the blast plate: faceted, ribbed, tilted, behind the tail
    q = p
    beam("Hardware", -9.8, -8.3, -1.0, 3.6, -3.6, -0.8, 0.4)
    BF = FR((1.1, -10.5, 0.4), (0, -1, 0), Z)
    p.slab("Hardware", FR((1.1, -10.1, 0.4), (0, -1, 0), Z), box(-3.8, -4.45, 3.8, 4.45, 1.6), 0.45, 0.12)
    p.slab("Primary", BF, box(-4.1, -4.7, 4.1, 4.7, 1.8), 0.7, 0.28)
    for z in (-2.7, -0.9, 0.9, 2.7):
        p.slab("Secondary", BF @ Matrix.Translation((0, z, 0.65)), box(-2.6, -0.42, 2.6, 0.42, 0.3), 0.4, 0.18)
    for s in (-1, 1):
        row(p, BF, (s * 3.5, -2.9), (s * 3.5, 2.9), 0.7, 6, 0.2)
        row(p, BF, (-2.1, s * 4.0), (2.1, s * 4.0), 0.7, 4, 0.2)
        eye(p, (1.1 + s * 2.2, -10.7, 5.1), Z, 0.7, X)
    # inner face of the blast plate: scorch liner and struts to the rail
    p.slab("Secondary", FR((1.1, -10.1, 0.4), (0, 1, 0), Z), box(-3.3, -3.9, 3.3, 3.9, 1.4), 0.3, 0.1)
    for x in (-0.4, 3.4):
        p.piston((x, -10.0, -3.8), (x * 0.9 + 0.2, -7.0, -1.6), 0.36, 0.45)
    # ---- the bearing on the mech side
    lug(p, (-7.6, -2.0, -1.2), (-5.2, -2.0, -1.2), 2.7)
    spun(p, "Secondary", (-5.4, -2.0, -1.2), (-4.4, -2.0, -1.2), [(0, 3.0), (0.2, 3.3), (0.75, 3.3), (1, 3.0)], 8)
    boltring(p, (-5.42, -2.0, -1.2), Z, Y, 2.95, 8, 0.2, TAU / 16)
    spun(p, "Hardware", (-4.5, -2.0, -1.2), (-2.0, -2.0, -1.2), [(0, 2.3), (0.3, 1.9), (0.7, 1.9), (1, 2.4)], 16)
    for z in (1.0, -3.4):
        p.loft(
            "Primary",
            F,
            [
                [(-4.6, y, z + d) for y, d in ((-3.3, -0.35), (-0.7, -0.35), (-0.7, 0.35), (-3.3, 0.35))],
                [(-2.2, y, z * 0.7 - 0.35 + d) for y, d in ((-4.6, -0.45), (0.6, -0.45), (0.6, 0.45), (-4.6, 0.45))],
            ],
            True,
        )
    for y in (-5.0, 1.0):
        braid(p, [(-2.3, y, -2.6), (-3.8, y * 1.1 - 0.2, -4.4), (-2.9, y * 0.8, -4.9)], 0.28, "Hardware")
    look(b, Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    return b
