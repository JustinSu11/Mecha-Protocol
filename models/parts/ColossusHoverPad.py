"""Colossus hover pad, "Cyclone Pad". A thundercloud held in a cage of porcelain insulators: dark lumpy cloud turns around a lit
heart, a copper-wound ring below spins it up, and inside the ring a nine-bladed steel turbine throws the air down. The mech is at +z"""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#1f4f9e",
    Secondary="#3d4a6b",
    Accent="#e08a3c",
    Hardware="#14171d",
    Detail="#c2cad6",
    Copper="#c46c30",
    Ivory="#c9c6ba",
    Rock="#7d8db0",
)
MESHES = {
    "Detail.Fan": [("fan", None)],
    "Secondary.HaloA": [("keepcloud", None), ("cloud", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Detail": [("*", ("Detail", "Ivory", "Hardware", "Secondary", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#7ab4ff"
PLAIN = 9000


def storm(point, _facing):
    """Inside the cloud the light is mottled, white where it is strongest; the ring's lamps are one blue."""
    if point.xy.length < 6 and point.z > -1.6:
        return lit(GLOW, lambda at: (((0.05, 0.12, 0.55), (0.22, 0.52, 1.0), (0.86, 0.95, 1.0)), flicker(at, 0.75) * 1.15 - 0.1))(point, _facing)
    return (0.9, 0.95, 1.0)


SHADES = {"Glow": storm}


def around(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def disc(q, ch, prof, sides=40, at=(0, 0)):
    z0, z1 = prof[0][0], prof[-1][0]
    q.turned(ch, (at[0], at[1], z0), (at[0], at[1], z1), [((z - z0) / (z1 - z0), r) for z, r in prof], sides)


def band(q, ch, z0, z1, r0, r1, sides=64, c=0.12, at=(0, 0)):
    q.turned(ch, (at[0], at[1], z0), (at[0], at[1], z1), ring(r0, r1, z1 - z0, c), sides)


def torus(q, ch, z, R, r, sides=48, round_=10, at=(0, 0)):
    rings = []
    for j in range(round_):
        a = TAU * j / round_
        rings.append([(at[0] + math.cos(TAU * i / sides) * (R + math.cos(a) * r), at[1] + math.sin(TAU * i / sides) * (R + math.cos(a) * r), z + math.sin(a) * r) for i in range(sides)])
    q.loft(ch, FLAT, rings, False)


def puff(q, ch, at, r, flat=0.85, seed=0, core=None, fine=2):
    """A lump of cloud: a round ball with smaller round bumps over its top and sides, as a cumulus grows."""
    pick = random.Random(seed)
    at = Vector(at)
    balls = [(at, r, fine if core else 3)]
    for k in range(9):
        a, up = TAU * (k + pick.random() * 0.5) / 9 * (2 if k > 5 else 1), pick.uniform(-0.15, 0.95)
        d = Vector((math.cos(a) * (1 - up * up) ** 0.5, math.sin(a) * (1 - up * up) ** 0.5, up))
        balls.append((at + Vector((d.x, d.y, d.z * flat)) * r * 0.68, r * pick.uniform(0.45, 0.62), 2))
    for n, (center, size, fine) in enumerate(balls):
        to = core if core and n == 0 else q
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=size)
        for v in bm.verts:
            v.co.z *= flat if v.co.z > 0 else flat * 0.8
            v.co += center
        mesh = bpy.data.meshes.new("t")
        bm.to_mesh(mesh)
        to.mesh[ch].from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
        bm.free()


def build():
    b = Remake("ColossusHoverPad", (20, 20, 8), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    p.bevel = 0.05
    pick = random.Random(4)

    # the mount and the spider that carries the six insulator strings
    p.slab("Primary", Matrix.Translation((0, 0, 3.25)), poly(6, 2.9), 0.65, 0.18)
    boltring(p, (0, 0, 3.93), X, Y, 2.1, 6, 0.24, 0.0, "Copper")
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        p.bent("Primary", [e * 2.2 + Vector((0, 0, 3.55)), e * 6.0 + Vector((0, 0, 3.65)), e * 9.55 + Vector((0, 0, 3.2))], [1.3, 0.8, 1.0], 0.34, t)
        pipe(p, "Copper", [e * 2.0 + Vector((0, 0, 3.85)), e * 6.0 + Vector((0, 0, 3.95)), e * 9.3 + Vector((0, 0, 3.55))], 0.16, 6, 2)
        # the insulator: porcelain sheds on a steel pin, brass caps, a corona ring at the top
        at = (e.x * 9.6, e.y * 9.6)
        p.bent("Primary", [e * 8.2 + Vector((0, 0, -2.6)), e * 9.6 + Vector((0, 0, -2.0))], [2.0, 1.4], 0.5, t)
        disc(p, "Accent", [(3.45, 0.3), (3.25, 0.65), (2.75, 0.65), (2.6, 0.4)], 16, at)
        disc(p, "Hardware", [(2.7, 0.3), (-1.6, 0.3)], 10, at)
        for k in range(5):
            z = 1.95 - k * 0.72
            disc(p, "Ivory", [(z + 0.34, 0.36), (z + 0.2, 0.62), (z - 0.1, 1.0 if k % 2 == 0 else 0.86), (z - 0.2, 0.84), (z - 0.16, 0.36)], 20, at)
        disc(p, "Accent", [(-1.5, 0.45), (-1.65, 0.7), (-2.05, 0.7)], 16, at)
        torus(p, "Copper", 2.55, 1.02, 0.17, 24, 8, at)

    # the lit heart: a knot of light that shows between the lumps
    heart = b.node("heart", soft=0)
    puff(heart, "Glow", (0, 0, 0.9), 3.2, 0.72, 31)
    for k in range(5):
        puff(heart, "Glow", around(TAU * k / 5 + 0.3, 3.1, 0.5), 1.35, 0.8, 40 + k)
    disc(p, "Hardware", [(3.3, 1.5), (2.4, 0.9), (-1.9, 0.7), (-2.3, 1.3)], 20)

    # the cloud: five towers of lumps with gaps between them, a flat dark base, pale tops and an anvil that leans
    big = b.node("keepcloud", soft=0)
    c = b.node("cloud", soft=0, ornament=True)
    for i in range(5):
        a = TAU * i / 5
        lift = (0.25, -0.2, 0.1, -0.3, 0.3)[i]
        puff(c, "Secondary", around(a, 5.7, 0.1 + lift * 0.4), 1.9, 0.8, i, big)
        puff(c, "Secondary", around(a + 0.36, 6.4, -0.35), 1.35, 0.8, i + 7, big)
        puff(c, "Secondary", around(a - 0.34, 6.5, 0.15 + lift), 1.15, 0.95, i + 13, big)
        puff(c, "Rock", around(a - 0.05, 4.6, 1.75 + lift * 0.6), 1.45, 0.8, i + 19, big)
        puff(c, "Rock", around(a + 0.25, 6.6, 1.0 + lift), 0.85, 0.95, i + 23)
        # hanging pouches under the base, as a thundercloud has
        puff(c, "Secondary", around(a + pick.uniform(-0.2, 0.2), 3.9, -1.0), 0.75, 1.2, i + 51)
    for i in range(5):
        a = TAU * (i + 0.5) / 5
        puff(c, "Rock", around(a, 2.6, 2.45), 1.15, 0.6, i + 61, big)
    puff(c, "Rock", (0.6, 0.3, 2.65), 1.6, 0.55, 71, big)

    # the ring below: blue armor segments, two copper windings around it, lamps between the segments
    band(p, "Hardware", -3.25, -1.9, 7.35, 8.15, 72, 0.1)
    for z in (-1.95, -3.22):
        torus(p, "Copper", z, 8.0, 0.27, 72, 10)
    lamps = b.node("lamps", soft=0)
    for i in range(12):
        a = TAU * i / 12
        arc(p, "Primary", FLAT, 8.0, 8.75, a + 0.06, a + TAU / 12 - 0.14, -3.0, -2.15, 0.18, 6)
        for k in (0.2, 0.36):
            u = around(a + k * TAU / 12 + 0.04, 8.78, -2.58)
            spun(p, "Detail", u - around(a, 0.15), u + around(a + k * TAU / 12, 0.12), [(0, 0.2), (1, 0.16)], 6)
        # a copper coil clamp and a lamp in the gap
        m = a - 0.04
        u = around(m, 1)
        for d in (-0.075, 0.035):
            arc(p, "Accent", FLAT, 7.25, 8.55, m + d, m + d + 0.04, -3.42, -1.72, 0.08, 1)
        spun(lamps, "Glow", u * 8.3 + Vector((0, 0, -2.58)), u * 8.82 + Vector((0, 0, -2.58)), [(0, 0.4), (0.6, 0.34), (1, 0.1)], 10)
    band(p, "Accent", -3.45, -3.2, 7.25, 7.7, 72, 0.07)

    # three arms from the axle to the ring, above the turbine, and the electrode under its hub
    for i in range(3):
        a = TAU * i / 3 + 0.5
        pipe(p, "Detail", [around(a, 0.8, -1.75), around(a, 7.5, -1.9)], 0.24, 8, 1)
    tip = b.node("tip", soft=0)
    disc(tip, "Glow", [(-3.55, 0.75), (-3.75, 0.62), (-3.9, 0.15)], 16)
    torus(p, "Copper", -3.55, 1.05, 0.2, 28, 8)

    # the turbine: nine swept steel blades with copper leading edges on a blue hub
    f = b.node("fan", soft=0.03)
    disc(f, "Accent", [(-1.95, 1.7), (-2.1, 2.15), (-3.1, 2.15), (-3.45, 1.5), (-3.55, 0.7)], 32)
    boltring(f, (0, 0, -3.42), X, -Vector(Y), 1.6, 9, 0.16)
    for i in range(9):
        a0 = TAU * i / 9
        pts, wide, sizes = [], [], [1.05, 1.5, 2.0, 2.3, 2.3, 1.7]
        for k in range(6):
            u = k / 5
            a = a0 + 0.55 * u**1.5
            pts.append(around(a, 2.0 + 4.85 * u, -2.55))
            pitch = math.radians(30 - 10 * u)
            wide.append(around(a + math.pi / 2, 1) * math.cos(pitch) + Vector(Z) * math.sin(pitch))
        f.bent("Detail", pts, sizes, 0.2, wide, 0.07)
        f.bent("Copper", [q + w * (s / 2 - 0.1) for q, w, s in zip(pts, wide, sizes)], [0.32] * 6, 0.32, wide, 0.08)
        f.bent("Primary", [pts[4] + (pts[5] - pts[4]) * 0.2, pts[5]], [2.3, 1.7], 0.28, [wide[4], wide[5]], 0.08)
    b.shine = dict(
        Primary=(0.55, 0.3),
        Secondary=(0.0, 0.85),
        Rock=(0.0, 0.85),
        Accent=(0.9, 0.28),
        Copper=(0.95, 0.28),
        Detail=(0.9, 0.24),
        Hardware=(0.6, 0.4),
        Ivory=(0.1, 0.3),
    )
    return b
