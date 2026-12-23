"""Drone of grade 5, Military: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.95, -3.6)
MESHES = {"Hardware.Fan": [("fan", None)], **meshes()}
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 10000


def build():
    # Military drone: a faceted army-steel body hung under one flat rotor in a segmented guard ring, a short gun under the nose, two skids
    b = Remake("MilitaryDrone", (12, 12, 12), dict(COL), MESHES)
    p = b.main
    D = math.pi / 180
    UP = Matrix.Rotation(math.pi / 2, 4, "X")  # turns a ring around y into a ring around z
    P = lambda a, r, z: V(math.cos(a) * r, math.sin(a) * r, z)

    def arcplate(ch, a0, a1, r0, r1, z0, z1, c=0.14):
        def sec(a):
            return [
                tuple(P(a, r, z))
                for r, z in ((r0 + c, z0), (r1 - c, z0), (r1, z0 + c), (r1, z1 - c), (r1 - c, z1), (r0 + c, z1), (r0, z1 - c), (r0, z0 + c))
            ]

        p.loft(ch, F, [sec(a0 + (a1 - a0) * i / 4) for i in range(5)], True)

    # ---- the guard ring: a dark inner hoop, eight olive armor segments with exact gaps, bolt rows, latches at the joints
    RZ = 3.7
    hoop(p, "Hardware", RZ - 0.55, RZ + 0.55, 4.95, 5.4, 0.12, 32, UP)
    for i in range(8):
        a = i * 45 * D
        arcplate("Primary", a - 20 * D, a + 20 * D, 5.25, 5.82, RZ - 0.72, RZ + 0.72, 0.18)
        for da in (-15, 15):
            flush(p, FR(P(a + da * D, 5.82, RZ), P(a + da * D, 1, 0), Z), 0, 0, 0, 0.17)
        arcplate("Accent", a - 8 * D, a + 8 * D, 5.8, 5.9, RZ - 0.22, RZ + 0.22, 0.03)
        j = a + 22.5 * D
        p.slab("Detail", FR(P(j, 5.45, RZ), P(j, 1, 0), Z), box(-0.3, -0.42, 0.3, 0.42, 0.1), 0.25, 0.06)
    # ---- the struts that hold the ring, under the blades
    for i in range(4):
        a = (45 + i * 90) * D
        pipe(p, "Secondary", [P(a, 1.9, 0.5), P(a, 3.6, 1.9), P(a, 5.15, RZ - 0.5)], 0.32, 14, 1)
        spun(p, "Hardware", P(a, 4.7, 2.72), P(a, 5.35, 3.35), [(0, 0.42), (0.2, 0.55), (1, 0.55)], 12)
        eye(p, P(a, 5.35, RZ + 0.55), Z, 0.6, P(a + 90 * D, 1, 0))
    # ---- mast and gearbox
    spun(p, "Hardware", (0, 0, 1.0), (0, 0, 4.0), [(0, 1.2), (0.25, 1.0), (0.3, 0.55), (0.9, 0.45), (1, 0.35)], 20)
    for z in (2.1, 2.45, 2.8):
        hoop(p, "Detail", z, z + 0.18, 0.4, 0.95, 0.05, 20, UP)
    p.slab("Secondary", FR((0, -0.2, 1.25), Z, Y), box(-1.7, -2.0, 1.7, 2.0, 0.7), 0.55, 0.2)
    for s in (-1, 1):
        row(p, FR((0, -0.2, 1.8), Z, Y), (s * 1.3, -1.3), (s * 1.3, 1.3), 0, 4, 0.15)

    # ---- the body: olive faceted shell over a dark core, dark olive belly
    def hull(ch, y0, y1, w, zb, zt, c=0.7, e=0.25):
        p.loft(
            ch,
            F,
            [[(x, y, z) for x, z in box(-w + i, zb + i, w - i, zt - i, c)] for y, i in ((y0, e), (y0 + e, 0), (y1 - e, 0), (y1, e))],
            True,
        )

    hull("Hardware", -3.9, 3.3, 2.0, -2.5, 0.9, 0.8)
    hull("Primary", -3.4, -0.35, 2.45, -0.75, 1.25, 0.75, 0.3)
    hull("Primary", -0.1, 2.95, 2.45, -0.75, 1.25, 0.75, 0.3)
    hull("Secondary", -3.1, 2.7, 2.25, -2.85, -1.05, 0.9, 0.3)
    for y in (-1.9, 1.4):
        for x in (-1.45, 1.45):
            row(p, FR((x, y, 1.26), Z, Y), (0, -1.0), (0, 1.0), 0, 3, 0.16)
    k = b.node("keepsides", soft=0)
    for s in (-1, 1):
        n = V(s, 0, 0)
        plate(p, FR((s * 2.4, -0.2, -0.25), n, Z), 4.6, 2.0, "Primary", 0.28, 0.45, False, False)
        f = FR((s * 2.68, -0.2, -0.25), n, Z)
        p.slab("Secondary", f, box(-1.38, -0.96, 1.38, 0.96, 0.28), 0.14, 0.05)
        stencil(p, f, "05", 1.62, 0.14)
        for u in (-1.85, 1.85):
            row(p, f, (u, -0.55), (u, 0.55), 0, 3, 0.16)
        # Small latches and ribs lose their shape when the model gets reduced, so these stay whole.
        for u in (-1.2, 0.9):
            latch(k, FR((s * 2.34, u * s, 0.9), n, Z), 0.55)
        ribbed(k, FR((s * 2.2, -0.2, -2.0), n, Z), 3.6, 1.2, "Secondary", 0.3, 4)
    # nose: a slanted plate and a small sighting lens, dark glass in a bright rim
    p.slab("Primary", FR((0, 3.2, -0.2), Y, Z), box(-1.85, -1.3, 1.85, 1.3, 0.6), 0.5, 0.22)
    for s in (-1, 1):
        row(p, FR((s * 1.45, 3.7, -0.2), Y, Z), (0, -0.7), (0, 0.7), 0, 3, 0.15)
    spun(p, "Secondary", (0, 3.6, -0.05), (0, 4.25, -0.05), [(0, 0.95), (0.7, 0.95), (1, 0.82)], 16)
    spun(k, "Detail", (0, 4.15, -0.05), (0, 4.45, -0.05), [(0, 0.75), (0.6, 0.75), (1, 0.62)], 18)
    spun(k, "Hardware", (0, 4.4, -0.05), (0, 4.52, -0.05), [(0, 0.55), (0.5, 0.45), (1, 0.2)], 18)
    # tail: cooling fins and an end plate with a lifting eye
    for k in range(5):
        p.slab("Detail", FR((0, -3.9 - k * 0.32, -0.4), (0, -1, 0), Z), box(-1.7, -1.3, 1.7, 1.3, 0.5), 0.16, 0.04)
    p.slab("Secondary", FR((0, -5.45, -0.4), (0, -1, 0), Z), box(-1.85, -1.45, 1.85, 1.45, 0.6), 0.3, 0.1)
    for s in (-1, 1):
        row(p, FR((0, -5.75, -0.4), (0, -1, 0), Z), (s * 1.4, -0.85), (s * 1.4, 0.85), 0, 3, 0.17)
    chevrons(p, FR((0, -5.76, -0.4), (0, -1, 0), Z), 2, 0.9)
    # ---- the gun under the nose
    GZ = -3.65
    p.slab("Hardware", FR((0, 1.0, -2.95), Z, Y), box(-0.8, -1.0, 0.8, 1.0, 0.25), 0.4, 0.08)
    p.loft(
        "Secondary",
        F,
        [
            [(x, y, z) for x, z in box(-0.85 + i, GZ - 0.7 + i, 0.85 - i, GZ + 0.65 - i, 0.3)]
            for y, i in ((-0.4, 0.15), (-0.25, 0), (2.7, 0), (2.85, 0.15))
        ],
        True,
    )
    for s in (-1, 1):
        row(p, FR((s * 0.85, 1.2, GZ), (s, 0, 0), Z), (-1.2, 0), (1.2, 0), 0, 4, 0.14)
    spun(p, "Hardware", (0, 2.8, GZ), (0, 4.0, GZ), [(0, 0.55), (1, 0.5)], 14)
    for y in (3.0, 3.35, 3.7):
        spun(p, "Detail", (0, y, GZ), (0, y + 0.18, GZ), [(0, 0.68), (1, 0.68)], 14)
    spun(p, "Detail", (0, 3.9, GZ), (0, 5.5, GZ), [(0, 0.34), (1, 0.32)], 14)
    spun(p, "Secondary", (0, 5.2, GZ), (0, 5.98, GZ), [(0, 0.42), (0.15, 0.55), (0.85, 0.55), (1, 0.42)], 14)
    spun(p, "Hardware", (0, 5.9, GZ), (0, 6.0, GZ), [(0, 0.27), (1, 0.25)], 12)
    # ammunition box behind the gun, with its belt chute
    ribbed(p, FR((1.0, -1.7, GZ + 0.05), X, Z), 2.2, 1.5, "Primary", 0.45, 3)
    p.loft("Secondary", F, [[(x, y, z) for x, z in box(-1.1, GZ - 0.75, 1.05, GZ + 0.75, 0.25)] for y in (-2.85, -0.55)], True)
    braid(p, [(-0.6, -1.0, GZ + 0.5), (-1.45, -0.3, GZ + 0.6), (-1.4, 0.7, GZ + 0.3), (-0.8, 1.0, GZ)], 0.24, "Hardware")
    # ---- two landing skids
    for s in (-1, 1):
        x = s * 3.3
        pipe(p, "Secondary", [(x, -4.2, -5.25), (x, -3.6, -5.58), (x, 2.8, -5.58), (x, 3.8, -5.35), (x, 4.4, -4.6)], 0.34, 14, 4)
        for y in (-4.2, 4.4):
            spun(p, "Accent", (x, y - 0.15, -5.25 if y < 0 else -4.6), (x, y + 0.15, -5.25 if y < 0 else -4.6), [(0, 0.42), (1, 0.42)], 14)
        for y in (-2.2, 1.7):
            pipe(p, "Primary", [(s * 1.5, y, -2.3), (s * 2.75, y, -3.5), (x, y, -5.5)], 0.3, 14, 2)
            spun(p, "Detail", (x, y - 0.45, -5.58), (x, y + 0.45, -5.58), [(0, 0.4), (0.2, 0.48), (0.8, 0.48), (1, 0.4)], 14)
            flush(p, FR((s * 2.2, y, -2.7), (s, 0, 0.4), Y), 0, 0, 0.15, 0.2)
        braid(p, [(s * 1.9, -3.2, -1.6), (s * 2.6, -3.0, -2.4), (s * 1.6, -2.2, -2.9)], 0.18, "Hardware")
    # ---- the rotor: a flat four-blade rotor, its own node, turning around the vertical axis
    q = b.node("fan", (0, 0, RZ + 0.15))
    spun(q, "Detail", (0, 0, -0.35), (0, 0, 0.5), [(0, 0.95), (0.5, 0.95), (0.75, 0.7), (1, 0.4)], 16)
    spun(q, "Accent", (0, 0, 0.45), (0, 0, 0.85), [(0, 0.45), (0.6, 0.3), (1, 0.08)], 14)
    for i in range(4):
        a = i * 90 * D
        f = frame((0, 0, 0), P(a, 1, 0), P(a + 90 * D, 1, 0))
        q.slab("Hardware", f, [(0.7, -0.35), (1.8, -0.85), (4.55, -0.72), (4.55, 0.72), (1.8, 0.85), (0.7, 0.35)], 0.16, 0.04)
        q.slab("Accent", f, [(4.55, -0.72), (4.78, -0.55), (4.78, 0.55), (4.55, 0.72)], 0.16, 0.04)
        q.slab("Detail", f @ Matrix.Translation((1.15, 0, 0.12)), box(-0.45, -0.26, 0.45, 0.26, 0.1), 0.16, 0.04)
    look(b, Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    return b
