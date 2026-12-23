"""Missile of grade 4, Riot: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (1.6, 12, 1.3)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Tier 4 Riot missile launcher: a missile in an open cradle, ram bar round the nose, mesh cage over the machinery, shield plates
    b = Remake("RiotMissile", (16, 24, 14), COL, MESHES)
    p = b.main
    MX, MZ, R = 1.6, 1.3, 2.05
    M = V3(MX, 0, MZ)

    def lathe(ch, prof, sides=36):
        p.loft(
            ch,
            F,
            [[(MX + math.cos(TAU * i / sides) * r, y, MZ + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof],
            True,
        )

    # ---- missile: white body, black nose, yellow bands, black fins
    lathe("Secondary", [(-9.3, 1.6), (-8.8, R), (6.4, R)])
    lathe("Primary", [(6.35, R + 0.08), (7.6, 1.95), (9.0, 1.45), (10.0, 0.85), (10.6, 0.2)])
    lathe("Detail", [(10.45, 0.3), (10.9, 0.18), (11.0, 0.04)], 12)
    lathe("Hardware", [(-10.3, 1.55), (-10.0, 1.2), (-9.25, 1.35)], 24)
    for y, ch, w in ((5.5, "Accent", 0.8), (-7.3, "Accent", 0.5), (2.0, "Primary", 1.5), (6.3, "Detail", 0.25)):
        lathe(ch, [(y, R), (y + 0.05, R + 0.12), (y + w - 0.05, R + 0.12), (y + w, R)])
    for i in range(4):
        e = V3(math.cos(math.pi / 4 + i * math.pi / 2), 0, math.sin(math.pi / 4 + i * math.pi / 2))
        fr = face(M + e * (R - 0.15), Y, e, Y if False else e.cross(V3(0, 1, 0)))
        t = fr.to_3x3() @ V3(0, 0, 1)
        fr.translation = M + e * (R - 0.15) - t * 0.16
        sx = 1 if (fr.to_3x3() @ V3(1, 0, 0)).y > 0 else -1
        pts = [(-8.9, 0), (-4.6, 0), (-7.4, 2.6), (-9.3, 2.6)]
        o = [(sx * u, v) for u, v in pts]
        o = o if sx > 0 else o[::-1]
        p.slab("Primary", fr, o, 0.32, 0.08)
        pipe(p, "Accent", [M + e * (R - 0.2 + v) + V3(0, u, 0) for u, v in ((-4.7, 0.1), (-7.4, 2.65), (-9.3, 2.65))], 0.2, 6, 1)

    # ---- cradle rail under the missile: black beam, warning edge on the outer side and below
    def beam(ch, x0, x1, z0, z1, y0, y1, c=0.3):
        o = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    beam("Primary", -0.2, 3.4, -2.55, -1.15, -9.6, 7.6)
    beam("Detail", 0.5, 0.9, -1.2, -0.75, -9.0, 7.0, 0.1)
    beam("Detail", 2.3, 2.7, -1.2, -0.75, -9.0, 7.0, 0.1)
    edge(p, face((3.42, -1.0, -1.85), Y, Z, X), 16.6, 0.95, 0.02)
    hexrow(p, face((1.6, -1.0, -2.57), Y, X, (0, 0, -1)), (-8, -1.1), (8, -1.1), 10)
    hexrow(p, face((1.6, -1.0, -2.57), Y, X, (0, 0, -1)), (-8, 1.1), (8, 1.1), 10)
    # ---- two holding rings, hinged, white with a yellow hex bolt row
    for y in (-3.4, 3.4):
        m = Matrix.Translation((MX, y, MZ))
        hoop(p, "Hardware", -0.65, 0.65, R + 0.08, R + 0.55, 0.15, 40, m)
        hoop(p, "Secondary", -0.42, 0.42, R + 0.5, R + 0.78, 0.1, 40, m)
        for i in range(10):
            a = TAU * i / 10 + 0.2
            e = V3(math.cos(a), 0, math.sin(a))
            at = M + V3(0, y, 0) + e * (R + 0.75)
            spun(p, "Detail", at, at + e * 0.3, [(0, 0.27), (0.7, 0.27), (1, 0.18)], 6)
        for s in (-1, 1):
            p.slab("Hardware", face((MX + s * 2.3, y, -0.55), Y, Z, (s, 0, 0)), box(-0.8, -0.9, 0.8, 0.9, 0.25), 0.35, 0.1)
        hinge(p, face((MX + 2.65, y, -0.3), Y, Z, X), 0, 0.4, 1.5, 0.36, 0.15)
    # ---- machinery box behind and below, with a mesh cage on the outer side and underneath
    beam("Hardware", -4.6, -0.1, -5.6, -1.4, -9.4, 2.6, 0.7)
    for y in (-9.1, -3.5, 2.2):
        beam("Primary", -4.8, 0.12, -5.8, -1.3, y - 0.35, y + 0.35, 0.7)
    # inside the cage: cylinders, hoses, fittings
    for z, r in ((-2.6, 0.75), (-4.4, 0.75)):
        spun(p, "Detail", (0.2, -8.3, z), (0.2, -4.4, z), [(0, r * 0.5), (0.08, r), (0.92, r), (1, r * 0.5)], 16)
        for y in (-7.6, -5.2):
            spun(p, "Accent", (0.2, y, z), (0.2, y + 0.4, z), [(0, r), (0.2, r * 1.14), (0.8, r * 1.14), (1, r)], 16)
    for k in range(5):
        spun(p, "Detail", (0.05, -2.6 + k * 0.9, -3.5), (0.05, -2.15 + k * 0.9, -3.5), [(0, 1.2), (0.2, 1.45), (0.8, 1.45), (1, 1.2)], 20)
    pipe(p, "Accent", [(0.2, -4.3, -2.6), (0.55, -3.4, -2.2), (0.3, -2.4, -2.4)], 0.22, 8, 4)
    pipe(p, "Detail", [(0.2, -4.3, -4.4), (0.55, -3.4, -4.9), (0.3, -2.4, -4.6)], 0.22, 8, 4)
    cage(p, face((0.3, -3.4, -3.5), Y, Z, X), 11.2, 4.1, 0.95, 1.0)
    cage(p, face((-2.35, -3.4, -5.75), Y, X, (0, 0, -1)), 10.6, 3.6, 0.7, 1.0)
    # ---- shield plates: a slanted one over the mech side on top, one under the front of the rail
    tilt = math.radians(35)
    shield(p, face((-3.2, -3.0, 1.5), Y, (math.cos(tilt), 0, math.sin(tilt)), (-math.sin(tilt), 0, math.cos(tilt))), 9.5, 3.4)
    shield(p, face((-3.0, -3.0, 0.0), Y, (0, 0, 1), (-1, 0, 0)), 7.0, 2.4, "Primary", "Secondary", 0.4, False, False)
    for y in (-6.6, 0.6):
        pipe(p, "Hardware", [(-0.1, y, -1.8), (-2.2, y, -0.6), (-3.3, y, 1.1)], 0.42, 8, 1)
        spun(p, "Detail", (-2.2, y - 0.55, -0.6), (-2.2, y + 0.55, -0.6), [(0, 0.5), (0.2, 0.65), (0.8, 0.65), (1, 0.5)], 12)
    shield(p, face((3.0, 5.0, -4.0), Y, (math.sin(0.45), 0, math.cos(0.45)), (math.cos(0.45), 0, -math.sin(0.45))), 5.6, 3.6)
    for y in (3.2, 6.6):
        pipe(p, "Hardware", [(1.4, y, -2.4), (2.7, y, -3.8)], 0.4, 8, 1)
    # ---- blast plate at the back: a thick slanted shield behind the tail
    beam("Hardware", -4.0, 3.0, -3.0, -0.9, -10.3, -9.4, 0.3)
    fr = face((-0.4, -10.45, 0.0), X, (0, -0.08, 1), (0, -1, -0.08))
    shield(p, fr, 7.4, 7.0, "Secondary", "Primary", 0.6, False, True)
    cage(p, fr @ Matrix.Translation((0, 1.9, 0.55)), 4.6, 2.0, 0.35, 0.75, 0.09, 0.18)
    # ---- ram bar round the nose
    for z in (-3.7, 4.6):
        rambar(p, [(-0.6, 5.6, -1.9), (-1.6, 9.0, z), (-1.0, 11.4, z), (4.6, 11.4, z), (5.2, 9.0, z), (3.2, 6.2, -1.9)], 0.42, (2,))
    for x in (-1.0, 4.6):
        rambar(p, [(x, 11.4, -3.7), (x, 11.4, 4.6)], 0.42, (0,) if x > 0 else ())
        for z in (-3.7, 4.6):
            spun(p, "Detail", (x, 11.4, z - 0.55), (x, 11.4, z + 0.55), [(0, 0.45), (0.2, 0.65), (0.8, 0.65), (1, 0.45)], 10)
    beam("Primary", -1.3, 3.0, -3.0, -1.6, 6.2, 7.9, 0.3)
    # ---- bearing on the mech side, carried into the box
    lug(p, (-7.6, -3.0, -2.6), (-4.9, -3.0, -2.6), 3.1)
    spun(p, "Primary", (-5.4, -3.0, -2.6), (-4.2, -3.0, -2.6), [(0, 2.3), (0.3, 2.5), (1, 2.5)], 8)
    chips(p, 16, 4, "Secondary", 0.5)
    look(b, **LOOK)
    return b
