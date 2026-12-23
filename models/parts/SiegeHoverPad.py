"""Siege hover pad, "Storm Fan". A storm engine: a wide nine-bladed lift fan in an armored square duct, four dynamo towers on its corners,
and a coil with a ring electrode hung in its mouth that charges the air it throws down. The mech is at +z"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#14756c",
    Secondary="#48525f",
    Accent="#e0a12c",
    Hardware="#15181b",
    Detail="#b5bdc2",
    Copper="#d27a3c",
    Red="#c43a28",
    Ivory="#ebe5d4",
)
MESHES = {
    "Detail.Fan": [("fan", None)],
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary", "Ivory", "Detail"))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8affe0"
PLAIN = 9000
FAN_Z = -0.9
# where the four towers stand
CORNER = 7.55


def charge(point, _facing):
    """The coil burns white, the towers' crowns are bright and the ports in the walls are a calmer teal."""
    if point.xy.length < 2:
        return 1
    return (0.9, 0.6, 0.65) if point.z > -0.2 else (0.55, 0.32, 0.36)


SHADES = {"Glow": charge}


def around(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def disc(q, ch, prof, sides=48, at=(0, 0)):
    """A lathed piece around an upright axis, from (z, radius) points."""
    z0, z1 = prof[0][0], prof[-1][0]
    q.turned(ch, (at[0], at[1], z0), (at[0], at[1], z1), [((z - z0) / (z1 - z0), r) for z, r in prof], sides)


def band(q, ch, z0, z1, r0, r1, sides=64, c=0.12, at=(0, 0)):
    q.turned(ch, (at[0], at[1], z0), (at[0], at[1], z1), ring(r0, r1, z1 - z0, c), sides)


def torus(q, ch, z, R, r, sides=48, around_it=12):
    rings = []
    for j in range(around_it):
        a = TAU * j / around_it
        rings.append([tuple(around(TAU * i / sides, R + math.cos(a) * r, z + math.sin(a) * r)) for i in range(sides)])
    q.loft(ch, FLAT, rings, False)


def build():
    b = Remake("SiegeHoverPad", (20, 20, 8), PAINTS, MESHES)
    p = b.main

    # the mount and the drive housing under it: a finned motor, a gauge and two valve wheels
    p.slab("Hardware", Matrix.Translation((0, 0, 3.1)), box(-4.2, -4.2, 4.2, 4.2, 1.2), 0.7, 0.18)
    for x in (-3.2, 3.2):
        for y in (-3.2, 3.2):
            p.bolt(frame((x, y, 3.72), X, Y), 0, 0, 0, 0.32)
    disc(p, "Secondary", [(3.15, 2.8), (2.9, 3.3), (1.3, 3.35), (1.0, 2.9)], 40)
    for k in range(5):
        band(p, "Hardware" if k % 2 else "Detail", 1.25 + k * 0.34, 1.44 + k * 0.34, 3.0, 3.85 - 0.04 * k, 40, 0.05)
    disc(p, "Hardware", [(1.0, 1.5), (-0.4, 1.5)], 20)

    # a black baffle plate inside the duct, above the fan: the bright blades stand out against it
    band(p, "Hardware", 0.2, 0.45, 2.4, 7.1, 72, 0.06)

    # the duct: four armored walls between the towers, a lip below and a rim above
    band(p, "Hardware", -3.0, 0.55, 7.0, 7.45, 72, 0.08)
    band(p, "Accent", 0.45, 0.95, 6.95, 7.95, 72, 0.14)
    band(p, "Secondary", -3.75, -2.95, 6.95, 7.9, 72, 0.2)
    band(p, "Accent", -4.0, -3.7, 7.05, 7.55, 72, 0.07)
    boltring(p, (0, 0, -3.72), X, -Vector(Y), 7.72, 24, 0.17)
    for i in range(4):
        a = TAU * i / 4
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        front = lambda out, x, z: face(e * out + t * x + Vector((0, 0, z)), t, Z, e)
        # a teal siege plate, bolted, with a louvred port that shows the light inside
        p.slab("Primary", front(7.55, 0, -1.2), box(-3.5, -1.75, 3.5, 1.75, 0.55), 1.1, 0.22)
        p.slab("Hardware", front(8.55, 0, -1.2), box(-2.15, -1.15, 2.15, 1.15, 0.45), 0.35, 0.1)
        glow = b.node(f"port{i}", (0, 0, 0), None, 0)
        glow.slab("Glow", front(8.82, 0, -1.2), box(-1.75, -0.82, 1.75, 0.82, 0.3), 0.12, 0.03)
        for z in (-0.5, 0.0, 0.5):
            p.slab("Secondary", front(8.95, 0, -1.2 + z), box(-1.85, -0.1, 1.85, 0.1), 0.32, 0.04)
        for x in (-0.62, 0.62):
            p.slab("Hardware", front(9.0, x, -1.2), box(-0.12, -1.0, 0.12, 1.0), 0.34, 0.05)
        for x in (-2.85, 2.85):
            p.slab("Secondary", front(8.55, x, -1.2), box(-0.38, -1.55, 0.38, 1.55, 0.2), 0.38, 0.1)
            for z in (-1.1, 0, 1.1):
                p.bolt(front(8.93, x, -1.2 + z), 0, 0, 0, 0.19)
        # a heavy hinge rail over each plate, and a rating plate or stripes under it
        pipe(p, "Detail", [e * 8.55 + t * -3.2 + Vector((0, 0, 0.75)), e * 8.55 + t * 3.2 + Vector((0, 0, 0.75))], 0.24, 10, 1)
        for x in (-2.4, 0, 2.4):
            spun(
                p,
                "Hardware",
                e * 8.55 + t * (x - 0.4) + Vector((0, 0, 0.75)),
                e * 8.55 + t * (x + 0.4) + Vector((0, 0, 0.75)),
                [(0, 0.34), (0.15, 0.42), (0.85, 0.42), (1, 0.34)],
                12,
            )
            p.slab("Hardware", front(7.9, x, 0.4), box(-0.3, -0.2, 0.3, 0.35), 0.7, 0.08)
        # the drive shaft from the motor to the wall, with a gear box and a pipe
        pipe(p, "Detail", [e * 3.2 + Vector((0, 0, 1.9)), e * 7.4 + Vector((0, 0, 1.0))], 0.42, 12, 1)
        for r in (4.2, 5.4):
            m = e * r + Vector((0, 0, 1.9 - 0.9 * (r - 3.2) / 4.2))
            spun(p, "Accent", m - e * 0.25, m + e * 0.25, ring(0.3, 0.72, 0.5, 0.08), 16)
        p.slab("Secondary", front(6.6, 0, 1.05), box(-0.9, -0.55, 0.9, 0.55, 0.2), 1.0, 0.15)
    label(p, face(around(0, 9.0, -2.55), Y, Z, X), 2.2, 0.7, "Accent", 2, 3)
    label(p, face(around(math.pi, 9.0, -2.55), -Vector(Y), Z, -Vector(X)), 2.2, 0.7, "Accent", 2, 9)
    for i in (1, 3):
        a = TAU * i / 4
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        stripes(p, face(e * 8.66 + Vector((0, 0, -2.62)), t, Z, e), 3.6, 0.55, 6, "Accent")

    # four dynamo towers: an armored foot, a wound copper coil, a porcelain insulator and a brass cap
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        at = (around(a, 1).x * CORNER * 1.4142, around(a, 1).y * CORNER * 1.4142)
        e = around(a, 1)
        disc(p, "Hardware", [(-3.55, 1.2), (-3.35, 1.9), (-2.75, 2.05), (-2.55, 1.6)], 28, at)
        band(p, "Accent", -2.8, -2.5, 1.2, 2.2, 28, 0.08, at)
        disc(p, "Secondary", [(-2.6, 1.35), (0.7, 1.35)], 24, at)
        coil(p, "Copper", (at[0], at[1], -2.4), (at[0], at[1], 0.45), 1.55, 9, 0.16, 6, 18)
        for k in range(4):  # clamp bars over the winding, with bolts
            u = around(a + TAU * k / 4, 1.82)
            pipe(p, "Detail", [(at[0] + u.x, at[1] + u.y, -2.6), (at[0] + u.x, at[1] + u.y, 0.7)], 0.13, 8, 1)
        band(p, "Primary", 0.55, 1.15, 0.9, 2.15, 28, 0.15, at)
        boltring(p, (at[0], at[1], 1.15), X, Y, 1.72, 8, 0.16)
        for k in range(4):
            disc(p, "Ivory", [(1.15 + k * 0.42, 0.55), (1.27 + k * 0.42, 1.15 - 0.14 * k), (1.42 + k * 0.42, 0.55)], 20, at)
        disc(p, "Accent", [(2.8, 0.55), (2.95, 0.85), (3.4, 0.82), (3.75, 0.45), (3.85, 0.1)], 20, at)
        lamp = b.node(f"crown{i}", (0, 0, 0), None, 0)
        band(lamp, "Glow", 0.3, 0.52, 1.2, 1.78, 28, 0.04, at)
        # the underside of the foot: a brass plate in a ring of bolts and an earthing stud
        disc(p, "Accent", [(-3.72, 0.55), (-3.62, 1.05), (-3.5, 1.05)], 24, at)
        boltring(p, (at[0], at[1], -3.52), X, -Vector(Y), 1.45, 8, 0.17)
        disc(p, "Copper", [(-3.98, 0.18), (-3.9, 0.36), (-3.68, 0.42)], 16, at)
        # a thick cable over the top to the motor
        braid(
            p,
            [
                Vector((at[0], at[1], 3.0)) - e * 0.7,
                e * 7.6 + Vector((0, 0, 3.3)),
                e * 5.0 + Vector((0, 0, 2.9)),
                e * 3.1 + Vector((0, 0, 2.4)),
            ],
            0.24,
            "Red",
        )
    for s in (1, -1):
        gauge(p, face((s * 1.6, -4.25, 2.3), (1, 0, 0), Z, (0, -1, 0)), 0.8, "Accent", turn=0.5 + s)
        at = Vector((s * 1.7, 4.0, 2.2))
        spun(p, "Hardware", at - Vector((0, 0.8, 0)), at + Vector((0, 0.3, 0)), [(0, 0.3), (1, 0.3)], 10)
        pipe(p, "Red", [at + Vector((math.cos(TAU * k / 20) * 0.85, 0.25, math.sin(TAU * k / 20) * 0.85)) for k in range(21)], 0.14, 6, 1)
        for k in range(3):
            u = Vector((math.cos(TAU * k / 3), 0, math.sin(TAU * k / 3))) * 0.85
            pipe(p, "Detail", [at + Vector((0, 0.25, 0)), at + u + Vector((0, 0.25, 0))], 0.09, 6, 1)

    # the coil in the mouth: held by three thin spokes, wound copper around a core, a ring electrode at the bottom
    disc(p, "Hardware", [(-0.4, 1.5), (-1.7, 1.5), (-2.0, 1.05)], 24)
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        p.bent(
            "Secondary",
            [e * 1.3 + Vector((0, 0, -2.3)), e * 4 + Vector((0, 0, -2.75)), e * 7.1 + Vector((0, 0, -2.75))],
            [0.34, 0.24, 0.36],
            0.2,
            t,
        )
    band(p, "Accent", -2.55, -1.95, 0.55, 1.25, 28, 0.12)
    disc(p, "Ivory", [(-2.0, 0.75), (-3.3, 0.75)], 16)
    coil(p, "Copper", (0, 0, -3.2), (0, 0, -2.55), 0.82, 4, 0.12, 6, 20)
    torus(p, "Accent", -3.45, 1.2, 0.3, 40, 12)
    disc(p, "Hardware", [(-3.1, 0.85), (-3.6, 0.7), (-3.95, 0.2)], 20)
    core = b.node("core", (0, 0, 0), None, 0)
    band(core, "Glow", -3.62, -3.42, 0.55, 0.88, 40, 0.04)
    disc(core, "Glow", [(-3.93, 0.1), (-3.96, 0.45), (-3.75, 0.55)], 20)
    for i in range(3):
        a = TAU * i / 3
        pipe(p, "Detail", [around(a, 0.8, -3.2), around(a, 1.2, -3.45)], 0.12, 8, 1)

    # the fan: nine broad swept blades on a big hub with a tail cone
    f = b.node("fan", (0, 0, 0), None, 0.04)
    disc(f, "Accent", [(0.45, 1.6), (0.35, 2.35), (-0.9, 2.45), (-1.4, 2.0), (-1.6, 1.5)], 36)
    band(f, "Hardware", -0.75, -0.35, 2.2, 2.65, 36, 0.08)
    boltring(f, (0, 0, -1.42), X, -Vector(Y), 1.8, 9, 0.17)
    for i in range(9):
        a0 = TAU * i / 9
        pts, wd = [], []
        for k in range(6):
            u = k / 5
            r = 2.2 + 4.55 * u
            a = a0 + 0.42 * u**1.6
            pts.append(around(a, r, FAN_Z + 0.1 * u))
            pitch = math.radians(34 - 12 * u)
            t = around(a + math.pi / 2, 1)
            wd.append(t * math.cos(pitch) + Vector(Z) * math.sin(pitch))
        f.bent("Ivory", pts, [1.25, 1.75, 2.15, 2.45, 2.45, 1.95], 0.24, wd, 0.08)
        # a brass leading edge and two rivets at the root
        f.bent(
            "Copper", [q + w * (s / 2 - 0.12) for q, w, s in zip(pts, wd, [1.25, 1.75, 2.15, 2.45, 2.45, 1.95])], [0.3] * 6, 0.34, wd, 0.08
        )
        f.bent("Red", [pts[4] + (pts[5] - pts[4]) * 0.15, pts[5]], [2.4, 1.95], 0.32, [wd[4], wd[5]], 0.08)
        disc(f, "Hardware", [(FAN_Z - 0.35, 0.3), (FAN_Z + 0.35, 0.3)], 8, (around(a0, 2.75).x, around(a0, 2.75).y))
    chips(p, 26, 5, "Primary")
    chips(p, 12, 8, "Secondary", 0.7)
    b.shine = dict(
        Primary=(0.55, 0.34),
        Secondary=(0.75, 0.36),
        Accent=(0.85, 0.3),
        Detail=(0.9, 0.26),
        Hardware=(0.6, 0.42),
        Copper=(0.95, 0.28),
        Red=(0.4, 0.3),
        Ivory=(0.1, 0.55),
    )
    return b
