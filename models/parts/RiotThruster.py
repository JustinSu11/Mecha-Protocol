"""Riot thruster. Four hinged shield plates round the engine, mesh cages between them, a ram hoop guards the nozzle. The mech is at +y, the flame goes to -y."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
MESHES = meshes()
MESHES.pop("Glow")


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    # Tier 4 Riot thruster: four hinged shield plates round the engine, mesh cages and pipes between them, a tube ram hoop guarding the nozzle
    b = Remake("RiotThruster", (12, 20, 12), COL, MESHES)
    look(b, **LOOK)
    p = b.main
    E = lambda a: (Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))))

    # ---- square mount plate at the front, warning edge on all four sides, rows of hex bolts
    def plate(ch, s, y0, y1, c):
        o = [(-s + c, -s), (s - c, -s), (s, -s + c), (s, s - c), (s - c, s), (-s + c, s), (-s, s - c), (-s, -s + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    plate("Primary", 5.2, 8.6, 10.0, 1.1)
    plate("Hardware", 4.5, 7.9, 8.7, 0.9)
    for k in range(4):
        e, t = E(k * math.pi / 2)
        edge(p, face(e * 5.22 + Vector((0, 9.3, 0)), t, Y, e), 7.8, 1.0, 0.02)
        fr = face(Vector((0, 8.6, 0)), X, Z, (0, -1, 0))
        hexrow(p, fr, (4.5 * e.x - 2.7 * t.x, 4.5 * e.z - 2.7 * t.z), (4.5 * e.x + 2.7 * t.x, 4.5 * e.z + 2.7 * t.z), 4, 0.02, 0.3)
    # ---- engine body: dark, stepped, with steel bands and bolt rings
    tube(
        p,
        "Hardware",
        [(-3.0, 1.5), (-3.0, 3.5), (-2.2, 3.5), (-1.9, 3.0), (3.6, 3.0), (4.0, 3.5), (6.4, 3.5), (6.8, 3.0), (8.2, 3.0), (8.2, 1.5)],
        40,
    )
    for y in (-1.2, 0.8, 2.8):
        hoop(p, "Detail", y, y + 0.55, 2.9, 3.3, 0.12, 40)
    hoop(p, "Secondary", 4.4, 6.0, 3.4, 3.72, 0.12, 40)
    hoop(p, "Accent", 3.95, 4.4, 3.4, 3.8, 0.1, 40)
    for y in (-2.6, 5.2):
        for i in range(18):
            e, t = E(TAU * i / 18)
            r = 3.45 if y < 0 else 3.68
            spun(p, "Detail", e * r + Vector((0, y, 0)), e * (r + 0.32) + Vector((0, y, 0)), [(0, 0.25), (0.7, 0.25), (1, 0.16)], 6)
    # ---- four shield plates, flaring a little to the rear
    tl = math.radians(6)
    for k in range(4):
        e, t = E(k * math.pi / 2)
        up = Vector((0, math.cos(tl), 0)) - e * math.sin(tl)
        f = face(e * 4.45 + Vector((0, 1.7, 0)), t, up, e)
        shield(p, f, 5.2, 9.4, "Secondary" if k % 2 == 0 else "Primary", "Primary" if k % 2 == 0 else "Secondary", 0.45)
        cage(p, f @ Matrix.Translation((0, 1.0, 0.55)), 3.0, 2.6, 0.42, 0.7, 0.09, 0.17)
        for y in (-2.2, 4.6):
            pipe(p, "Hardware", [e * 2.9 + Vector((0, y, 0)), e * 4.3 + Vector((0, y, 0))], 0.5, 8, 1)
    # ---- between the plates: two fuel pipes with clamps, two caged turbine blocks
    for k, a in enumerate((math.pi / 4, 5 * math.pi / 4)):
        e, t = E(a)
        for s in (-0.6, 0.6):
            pts = [
                e * 2.8 + t * s + Vector((0, 7.2, 0)),
                e * 4.4 + t * s + Vector((0, 6.0, 0)),
                e * 4.4 + t * s + Vector((0, -1.6, 0)),
                e * 3.2 + t * s + Vector((0, -3.0, 0)),
            ]
            pipe(p, "Detail", pts, 0.42, 10, 1)
            for i in (1, 2):
                spun(
                    p,
                    "Detail",
                    pts[i] - Vector((0, 0.4, 0)),
                    pts[i] + Vector((0, 0.4, 0)),
                    [(0, 0.42), (0.2, 0.58), (0.8, 0.58), (1, 0.42)],
                    12,
                )
            for y, ch in ((3.6, "Accent"), (0.6, "Accent")):
                spun(
                    p,
                    ch,
                    e * 4.4 + t * s + Vector((0, y, 0)),
                    e * 4.4 + t * s + Vector((0, y + 0.5, 0)),
                    [(0, 0.45), (0.15, 0.54), (0.85, 0.54), (1, 0.45)],
                    12,
                )
        for y in (-0.6, 2.0, 4.8):
            p.slab("Hardware", face(e * 3.9 + Vector((0, y, 0)), t, Y, e), box(-1.35, -0.35, 1.35, 0.35, 0.15), 0.25, 0.06)
    for a in (3 * math.pi / 4, 7 * math.pi / 4):
        e, t = E(a)
        for y in (-0.6, 1.3, 3.2, 5.1):
            p.slab("Detail", face(e * 2.9 + Vector((0, y, 0)), t, Y, e), box(-1.3, -0.55, 1.3, 0.55, 0.3), 0.8, 0.15)
        spun(p, "Accent", e * 3.7 + Vector((0, 2.25, 0)), e * 4.15 + Vector((0, 2.25, 0)), [(0, 0.8), (0.6, 0.8), (1, 0.5)], 8)
        cage(p, face(e * 3.55 + Vector((0, 2.2, 0)), t, Y, e), 2.6, 7.6, 0.95, 0.75, 0.1, 0.2)
    # ---- nozzle: one big bell, dark inside, petals and burner
    tube(p, "Primary", [(-2.9, 3.0), (-2.9, 3.8), (-4.2, 3.7), (-8.6, 4.35), (-9.3, 4.45), (-9.3, 3.8), (-7.0, 3.55), (-4.0, 2.6)], 56)
    hoop(p, "Detail", -10.0, -9.2, 3.5, 4.55, 0.2, 56)
    hoop(p, "Secondary", -6.3, -4.9, 3.75, 4.32, 0.12, 56)
    hoop(p, "Accent", -4.9, -4.3, 3.65, 4.3, 0.12, 56)
    hoop(p, "Hardware", -8.0, -7.3, 3.9, 4.55, 0.15, 56)
    for i in range(16):
        e, t = E(TAU * i / 16)
        fr = face(e * 3.35 + Vector((0, -7.2, 0)), t, (e * 0.12 - Vector((0, 1, 0))), -e)
        p.slab("Hardware", fr, box(-0.55, -2.3, 0.55, 2.3, 0.2), 0.18, 0.05)
        spun(p, "Detail", e * 4.45 + Vector((0, -9.6, 0)), e * 4.72 + Vector((0, -9.6, 0)), [(0, 0.24), (0.7, 0.24), (1, 0.15)], 6)
    tube(p, "Hardware", [(-3.6, 0.05), (-3.6, 2.9), (-2.8, 3.1), (-2.8, 0.05)], 40)
    hoop(p, "Detail", -4.0, -3.6, 1.7, 2.2, 0.1, 40)
    hoop(p, "Detail", -4.0, -3.6, 0.6, 1.0, 0.1, 40)
    spun(p, "Accent", (0, -3.5, 0), (0, -5.0, 0), [(0, 0.6), (0.5, 0.45), (1, 0.06)], 16)
    for i in range(8):
        e, t = E(TAU * i / 8)
        pipe(p, "Detail", [e * 0.6 + Vector((0, -3.9, 0)), e * 2.8 + Vector((0, -3.9, 0))], 0.14, 6, 1)
    # ---- ram hoop round the nozzle, striped, on four struts
    RR = 5.15
    ring_pts = [E(TAU * i / 8 + math.pi / 8)[0] * RR + Vector((0, -8.7, 0)) for i in range(9)]
    rambar(p, ring_pts, 0.42, (0, 2, 4, 6))
    for k in range(4):
        e, t = E(math.pi / 4 + k * math.pi / 2)
        for s in (-1, 1):
            a = TAU * (2 * k + 1 + s * 0.5) / 16 * 1.0
        e * (RR * math.cos(math.pi / 8))
        for s in (-1, 1):
            pipe(
                p,
                "Hardware",
                [
                    e * 3.2 + t * s * 0.9 + Vector((0, -2.6, 0)),
                    e * 4.9 + t * s * 1.2 + Vector((0, -5.0, 0)),
                    e * 4.82 + t * s * 1.45 + Vector((0, -8.7, 0)),
                ],
                0.33,
                10,
                1,
            )
            clampblock(p, e * 4.82 + t * s * 1.45 + Vector((0, -8.7, 0)), t, 0.42)
    chips(p, 16, 4, "Secondary", 0.45)
    return b
