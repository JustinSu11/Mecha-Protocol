"""Military thruster, "Afterburner". A fighter jet's engine with its cowling off: fan case, a gearbox and its plumbing slung
underneath, the afterburner duct, and an iris nozzle of overlapping petals that open and close around the flame holder rings.
The mech is at +y, the flame goes to -y."""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#56702c",
    Secondary="#a9927a",
    Accent="#e25a14",
    Hardware="#211f21",
    Detail="#b4b6b8",
    Copper="#c98545",
    Red="#c3221c",
    Gold="#f3b51a",
    Ivory="#e8e2cc",
    # the colors that the heat left on the petals
    Foam="#a8936a",
    Rock="#857078",
    Void="#596482",
)
MESHES = {
    "Primary": [("*", ("Primary", "Ivory"))],
    "Secondary.Slide": [("petal*", None), ("ring", None)],
    "Accent": [("*", ("Accent", "Red", "Gold", "Copper", "Secondary"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff9a60"
PLAIN = 9000


def heat(point, _facing):
    """The fire is pale in its heart and deep orange at the wall of the duct, so the mouth doesn't turn into a flat yellow disc."""
    r = min(1, math.hypot(point.x, point.z) / 3.9)
    return (1 - 0.18 * r, 1 - 0.45 * r, 1 - 0.5 * r)


SHADES = {"Glow": heat}

PETALS = 15
HINGE_Y, HINGE_R = -4.9, 4.55


def around(a, r, y):
    """A point at an angle around the engine's axis."""
    return across(a)[0] * r + yv(y)


def outward(a, y, r):
    """A plane that lies on the engine's side, its second axis towards the mech."""
    e, t = across(a)
    return face(e * r + yv(y), t, yv(1), e)


def build():
    b = Remake("MilitaryThruster", (12, 20, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main

    # the mounting frame: an octagonal plate with a gimbal ring and two trunnion pins
    spun(p, "Hardware", yv(10), yv(9.15), [(0, 3.7), (0.15, 4.1), (0.85, 4.1), (1, 3.8)], 8)
    spun(p, "Hardware", yv(9.3), yv(8.3), [(0, 2.8), (1, 3.3)], 24)
    boltring(p, yv(9.98), X, Z, 3.3, 8, 0.3, 0.39)
    hoop(p, "Primary", 9.7, 10.0, 2.0, 2.75, 0.08, 24)
    for i in range(4):
        e, t = across(TAU * i / 4 + math.pi / 4)
        p.slab("Gold", frame(e * 0.6 + yv(9.95) + t * 0.22, e, -t), box(0, 0, 1.55, 0.44, 0.1), 0.05, 0.02)
    spun(p, "Detail", yv(10), yv(9.8), [(0, 0.75), (1, 0.75)], 10)
    for s in (1, -1):
        lug(p, Vector((s * 3.6, 9.0, 0)), Vector((s * 5.75, 9.0, 0)), 0.75)
        p.slab("Primary", frame((s * 4.7 - 0.3, 9.0, 0), Z, yv(-1)), [(-1.2, -0.3), (1.2, -0.3), (0.7, 2.3), (-0.7, 2.3)], 0.6, 0.12)

    # the fan case at the front: a fat olive drum between two bolted flanges, with stiffening ribs
    spun(p, "Primary", yv(8.5), yv(5.7), [(0, 3.6), (0.05, 4.65), (0.12, 4.75), (0.88, 4.75), (0.95, 4.65), (1, 4.1)], 44)
    for y0, y1 in ((8.0, 8.45), (5.75, 6.2)):
        hoop(p, "Detail", y0, y1, 4.6, 5.2, 0.1, 44)
        for i in range(24):
            a = TAU * i / 24 + 0.1
            spun(p, "Hardware", around(a, 4.98, y0 - 0.12), around(a, 4.98, y1 + 0.12), [(0, 0.13), (0.2, 0.17), (0.8, 0.17), (1, 0.13)], 6)
    hoop(p, "Gold", 6.95, 7.3, 4.6, 4.86, 0.06, 44)
    for a in (0.55, 2.55, 4.0):
        label(p, outward(a, 7.15, 4.82), 1.5, 1.2, "Ivory" if a < 3 else "Gold", 4, int(a * 7))
    stripes(p, outward(1.45, 7.15, 4.86), 2.4, 1.25, 5)

    # the core: a waisted case in three flanged steps, with the bleed duct and the stator actuators on it
    spun(p, "Hardware", yv(5.8), yv(0.8), [(0, 3.9), (0.12, 3.45), (0.45, 3.25), (0.75, 3.4), (1, 3.85)], 40)
    for y, r in ((4.9, 3.7), (3.55, 3.55), (2.2, 3.6), (1.15, 3.95)):
        hoop(p, "Primary", y - 0.22, y + 0.22, r - 0.45, r + 0.08, 0.08, 40)
        for i in range(18):
            p.rivet(outward(TAU * i / 18 + y, y, r + 0.05), 0, 0, 0, 0.13)
    for i in range(20):  # the levers of the variable stator blades, all tipped the same way, under one unison ring
        a = TAU * i / 20
        e, t = across(a)
        p.horn("Detail", [around(a, 3.4, 4.75), around(a + 0.09, 3.72, 4.25)], [0.14, 0.11], 6)
    hoop(p, "Detail", 4.12, 4.34, 3.55, 3.82, 0.04, 40)

    # the plumbing: orange fuel lines, copper air pipes and steel tubes that run from flange to flange
    for i, (a, ch, r, lift) in enumerate(
        (
            (0.25, "Accent", 0.27, 4.35),
            (0.85, "Detail", 0.17, 4.1),
            (1.5, "Copper", 0.36, 4.3),
            (2.25, "Accent", 0.22, 4.2),
            (2.95, "Detail", 0.17, 4.05),
            (3.6, "Copper", 0.3, 4.2),
        )
    ):
        way = [
            around(a, 4.0, 5.95),
            around(a + 0.05, lift + 0.15, 4.7),
            around(a + 0.3, lift, 3.0),
            around(a + 0.22, lift + 0.1, 1.7),
            around(a + 0.1, 3.7, 0.85),
        ]
        pipe(p, ch, way, r, 10, 5)
        fitting(p, way[0], way[1] - way[0], r, "Red" if i % 2 else "Gold", "Detail")
        fitting(p, way[-1], way[-2] - way[-1], r, "Red" if i % 2 else "Gold", "Detail")
        # a clamp that holds the line down
        e, t = across(a + 0.3)
        p.slab(
            "Hardware", face(e * (lift - 0.45) + yv(3.0), t, yv(1), e), box(-r - 0.22, -0.22, r + 0.22, 0.22, 0.08), 0.45 + r + 0.08, 0.05
        )

    # the accessory gearbox slung underneath, with its pumps, a generator, and the oil tank with a sight glass
    f = face(Vector((0, 3.2, -3.4)), X, yv(1), (0, 0, -1))
    p.slab("Detail", f, box(-2.6, -1.7, 2.6, 1.9, 0.7), 1.0, 0.18)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, 0.95)), box(-2.1, -1.3, 2.1, 1.5, 0.5), 0.35, 0.1)
    for x, y, r, ch in ((-1.5, -0.3, 0.75, "Accent"), (0.25, 0.5, 0.9, "Primary"), (1.8, -0.4, 0.65, "Gold")):
        o = f @ Vector((x, y, 1.2))
        spun(p, ch, o, o + Vector((0, 0, -0.85)), [(0, r), (0.55, r), (0.62, r * 0.82), (1, r * 0.66)], 18)
        boltring(p, o + Vector((0, 0, -0.86)), X, -Vector(Y), r * 0.4, 4, 0.13)
    for s, ch in ((-1, "Gold"), (1, "Primary")):  # a generator on the left, the oil tank on the right
        c = Vector((s * 3.6, 0, -2.75))
        spun(p, ch, c + yv(5.0), c + yv(1.4), [(0, 0.5), (0.06, 1.05), (0.12, 1.15), (0.88, 1.15), (0.94, 1.05), (1, 0.5)], 24)
        for y in (4.25, 2.15):
            hoop(p, "Hardware", y - 0.2, y + 0.2, 1.05, 1.32, 0.06, 24, Matrix.Translation(c))
        spun(p, "Detail", c + yv(1.45), c + yv(0.75), [(0, 0.45), (0.6, 0.45), (0.65, 0.62), (1, 0.55)], 8)
        pipe(
            p,
            "Accent",
            [c + yv(0.8), c + Vector((-s * 0.2, -0.6, -0.5)), Vector((s * 2.4, -0.9, -3.6)), Vector((s * 1.6, -2.2, -3.9))],
            0.2,
            8,
            5,
        )

    # the engine control box on the right with its plug sockets, a warning plate and a red flag tag
    f = outward(0.0, 3.0, 3.6)
    p.slab("Primary", f, box(-1.0, -1.7, 1.0, 1.7, 0.3), 1.35, 0.16)
    p.slab("Gold", f @ Matrix.Translation((0, 0.55, 1.3)), box(-0.7, -0.6, 0.7, 0.6, 0.1), 0.12, 0.03)
    stripes(p, f @ Matrix.Translation((0, -1.25, 1.35)), 1.5, 0.45, 4)
    for x in (-0.45, 0.45):
        o = f @ Vector((x, -0.45, 1.3))
        spun(p, "Detail", o, o + Vector((0.45, 0, 0)), [(0, 0.34), (0.7, 0.34), (0.75, 0.24), (1, 0.22)], 10)
        braid(
            p,
            [o + Vector((0.4, 0, 0)), o + Vector((0.75, -0.9, -0.2)), o + Vector((0.2, -2.0, -1.2)), Vector((3.2, 0.7, -1.6))],
            0.14,
            "Gold",
            "Hardware",
        )

    # the afterburner duct: dark heat-proof steel, olive stiffening bands, and louvres that leak the fire inside
    spun(p, "Hardware", yv(1.0), yv(-4.3), [(0, 3.85), (0.1, 4.15), (0.9, 4.15), (1, 3.95)], 44)
    hoop(p, "Primary", 0.05, 0.95, 3.9, 4.55, 0.12, 44)
    hoop(p, "Primary", -3.95, -3.15, 3.9, 4.55, 0.12, 44)
    hoop(p, "Gold", -1.75, -1.35, 4.0, 4.3, 0.06, 44)
    for i in range(30):
        a = TAU * i / 30
        p.rivet(outward(a, 0.5, 4.52), 0, 0, 0, 0.14)
        p.rivet(outward(a, -3.55, 4.52), 0, 0, 0, 0.14)
    lou = b.node("louvre")
    for i in range(10):
        a = TAU * i / 10 + 0.32
        e, t = across(a)
        f = outward(a, -2.45, 4.1)
        p.band("Detail", f, box(-0.62, -0.5, 0.62, 0.5, 0.2), 0, 0.17, 0, 0.3)
        for y in (-0.19, 0.19):
            lou.slab("Glow", f @ Matrix.Translation((0, y, 0.02)), box(-0.4, -0.09, 0.4, 0.09, 0.05), 0.08, 0.02)

    # the spray ring's feed: a manifold pipe around the duct, with a stub into it for each spray bar
    pipe(p, "Copper", [around(TAU * i / 36 + 0.2, 4.55, -0.55) for i in range(34)], 0.2, 8, 1)
    for i in range(11):
        a = TAU * i / 11 + 0.35
        spun(p, "Detail", around(a, 4.0, -0.55), around(a, 4.82, -0.55), [(0, 0.2), (0.7, 0.2), (0.72, 0.3), (1, 0.27)], 6)

    # the iris: five hydraulic rams from the duct to the unison ring that squeezes the petals
    ring_ = b.node("ring")
    hoop(ring_, "Secondary", -5.05, -4.35, 4.45, 5.05, 0.14, 45)
    for i in range(PETALS):
        a = TAU * (i + 0.5) / PETALS
        e, t = across(a)
        ring_.slab("Detail", face(e * 4.9 + yv(-4.95), t, yv(1), e), box(-0.3, -0.45, 0.3, 0.45, 0.1), 0.4, 0.07)
        ring_.bolt(face(e * 4.9 + yv(-4.95), t, yv(1), e), 0, 0, 0.4, 0.17)
    for i in range(5):
        a = TAU * i / 5 + math.pi / 2 + TAU / 10
        e, t = across(a)
        spun(p, "Accent", around(a, 5.05, -0.6), around(a, 5.15, -3.2), [(0, 0.3), (0.08, 0.52), (0.86, 0.52), (0.9, 0.62), (1, 0.44)], 14)
        spun(p, "Detail", around(a, 5.15, -3.1), around(a, 5.05, -4.5), [(0, 0.26), (1, 0.26)], 10)
        spun(
            p,
            "Hardware",
            around(a, 5.05, -4.3) - t * 0.4,
            around(a, 5.05, -4.3) + t * 0.4,
            [(0, 0.28), (0.2, 0.4), (0.8, 0.4), (1, 0.28)],
            10,
        )
        p.slab("Hardware", face(e * 4.4 + yv(-0.3), t, yv(1), e), box(-0.6, -0.55, 0.6, 0.55, 0.15), 0.9, 0.1)

    # the petals: hinged flaps with a raised spine, bare titanium that the heat has colored, and dark seals between them
    hoop(p, "Hardware", -5.25, -4.2, 3.9, 4.45, 0.12, 45)
    for i in range(PETALS):
        a = TAU * i / PETALS
        e, t = across(a)
        hinge = around(a, HINGE_R, HINGE_Y)
        q = b.node(f"petal{i}", hinge)
        at = lambda r, y: e * r + yv(y) - hinge
        path = [at(4.6, -4.95), at(4.62, -5.7), at(4.55, -7.0), at(4.72, -8.4), at(5.12, -9.55)]
        # titanium that the heat has colored, straw to violet to blue towards the tip
        for k, (ch, wide) in enumerate(zip(("Secondary", "Foam", "Rock", "Void"), ([1.86, 1.84], [1.84, 1.6], [1.6, 1.62], [1.62, 1.8]))):
            q.bent(ch, path[k : k + 2], wide, 0.3, t, 0.1)
        # the spine and the lip
        q.bent("Secondary", [v + e * 0.24 for v in path[:4]], [0.7, 0.66, 0.46, 0.3], 0.24, t, 0.09)
        q.bent("Hardware", [at(5.09, -9.42), at(5.33, -10.0)], [1.82, 1.2], 0.3, t, 0.1)
        for y, r in ((-5.45, 4.77), (-8.45, 4.89)):
            for k in (-0.55, 0.55):
                q.rivet(face(at(r, y) + t * k, t, yv(1), e), 0, 0, 0, 0.12)
        spun(q, "Detail", at(4.68, -5.02) - t * 0.62, at(4.68, -5.02) + t * 0.62, [(0, 0.24), (0.1, 0.3), (0.9, 0.3), (1, 0.24)], 8)
        # the seal behind the gap to the next petal stays still
        a2 = a + math.pi / PETALS
        e2, t2 = across(a2)
        p.bent(
            "Hardware",
            [e2 * r + yv(y) for r, y in ((4.3, -5.0), (4.2, -7.0), (4.35, -8.4), (4.65, -9.35))],
            [1.2, 1.15, 1.2, 1.3],
            0.16,
            t2,
        )

    # inside: the flame holders, two V shaped gutters on eight struts around the tail cone, and the spray bars
    for R in (1.75, 3.05):
        tube(p, "Detail", [(-5.3, R), (-6.15, R + 0.46), (-6.2, R + 0.3), (-5.6, R), (-6.2, R - 0.3), (-6.15, R - 0.46)], 40)
        g = b.node("hot" if R > 2 else "heart", (0, 0, 0))
        tube(g, "Glow", [(-5.62, R - 0.03), (-6.02, R + 0.19), (-6.02, R - 0.19)], 40)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        p.horn("Hardware", [around(a, 0.8, -5.2), around(a, 3.9, -5.0)], [0.26, 0.2], 6)
        p.horn("Detail", [around(a + TAU / 16, 1.1, -4.55), around(a + TAU / 16, 4.0, -4.45)], [0.1, 0.1], 6)
    spun(p, "Hardware", yv(-4.2), yv(-7.3), [(0, 1.3), (0.35, 1.2), (0.6, 0.85), (0.85, 0.45), (1, 0.12)], 28)
    hoop(p, "Detail", -5.05, -4.75, 1.0, 1.38, 0.06, 28)
    fire = b.node("fire")
    spun(fire, "Glow", yv(-4.3), yv(-4.45), [(0, 3.95), (1, 3.9)], 40)
    q = b.node("liner")
    tube(q, "Glow", [(-4.5, 3.93), (-4.5, 4.0), (-6.6, 3.98), (-6.6, 3.9)], 45)

    b.spots["petals"] = PETALS
    b.shine = dict(
        Primary=(0.3, 0.45),
        Secondary=(0.85, 0.34),
        Accent=(0.3, 0.4),
        Hardware=(0.6, 0.45),
        Detail=(0.85, 0.3),
        Copper=(0.95, 0.28),
        Gold=(0.25, 0.45),
        Ivory=(0, 0.5),
        Foam=(0.85, 0.34),
        Rock=(0.85, 0.34),
        Void=(0.85, 0.34),
    )
    chips(p, 60, 4, "Primary", 0.9)
    return b
