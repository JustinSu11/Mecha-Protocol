"""Siege thruster, "Siege Rocket". A black powder rocket as big as a house: a case of oak staves in riveted iron hoops, powder
choked in with tarred rope, and a flared clay nozzle that rides on four sprung tie rods. Heat leaks out between the staves.
The mech is at +y, the fire goes to -y."""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#9a561f",
    Secondary="#1f56a8",
    Accent="#c94a2c",
    Hardware="#211d1c",
    Detail="#aeb0b4",
    Copper="#8a3a22",
    Red="#d8261c",
    Gold="#efb126",
    Ivory="#b9955a",
)
MESHES = {
    # The clay nozzle comes first, or its colors would join the case's.
    "Accent.Slide": [("nozzle*", None)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffe2a0"
PLAIN = 9000


def powder(point, facing):
    """Burning powder: white-yellow in the drilled core, orange in the grooves of the clay, dark red at the lip."""
    r = math.hypot(point.x, point.z)
    if point.y > -5.5:  # the seams between the staves
        hot = flicker(point, 0.55)
        return (0.75 + 0.25 * hot, 0.18 + 0.42 * hot, 0.03)
    deep = min(1, max(0, (point.y + 9.6) / 2.8))
    groove = 0.5 + 0.5 * math.cos(8 * math.atan2(point.z, point.x))
    hot = min(1, max(0, deep * 0.75 + 0.35 * groove - 0.12 + 0.25 * (flicker(point, 0.9) - 0.5)))
    if r < 1.9 and point.y > -7.2:
        hot = max(0.0, 1.15 - r * 0.55)
    return (0.3 + 0.7 * min(1, hot * 1.8), 0.02 + 0.93 * hot**1.7, 0.55 * hot**4)


SHADES = {"Glow": powder}


def around(a, r, y):
    return across(a)[0] * r + yv(y)


def outward(a, r, y):
    """A plane on a round surface, its x around the axis and its y to the front."""
    e, t = across(a)
    return face(e * r + yv(y), t, yv(1), e)


# The barrel of staves: radius from the front (y = 7.6) to the choke.
BARREL = [(7.7, 3.35), (5.0, 3.95), (1.2, 4.3), (-2.4, 3.95), (-4.6, 3.35)]


def radius(y):
    for (y0, r0), (y1, r1) in zip(BARREL, BARREL[1:]):
        if y >= y1:
            return r0 + (r1 - r0) * (y0 - y) / (y0 - y1)
    return BARREL[-1][1]


def build():
    b = Remake("SiegeThruster", (12, 20, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    d = random.Random(6)

    # the mount: a forged plate, an iron cup that the butt of the case sits in, and six gussets
    spun(p, "Hardware", yv(10), yv(9.15), [(0, 3.9), (0.2, 4.3), (0.8, 4.3), (1, 3.9)], 8)
    boltring(p, yv(9.2), (1, 0, 0), (0, 0, -1), 3.75, 8, 0.32, TAU / 16)
    spun(p, "Accent", yv(9.2), yv(8.7), [(0, 3.2), (1, 3.0)], 32)
    spun(p, "Hardware", yv(8.75), yv(7.2), [(0, 2.9), (0.3, 3.55), (1, 3.75)], 32)
    spun(p, "Gold", yv(10), yv(9.6), [(0, 1.5), (1, 1.2)], 8)

    # the oak case: eighteen staves with a dark joint between them, each a shade of its own
    n = 18
    for i in range(n):
        a = TAU * (i + 0.5) / n
        half = math.pi / n * 0.86
        ch = "Primary"
        rings = []
        for y, r in BARREL:
            r += 0.0 if i % 2 else 0.1
            rings.append(
                [
                    tuple(around(a - half, r - 0.5, y)),
                    tuple(around(a - half, r - 0.08, y)),
                    tuple(around(a - half * 0.6, r + 0.08, y)),
                    tuple(around(a + half * 0.6, r + 0.08, y)),
                    tuple(around(a + half, r - 0.08, y)),
                    tuple(around(a + half, r - 0.5, y)),
                ]
            )
        p.loft(ch, FLAT, rings)
    # the burning charge behind the staves shows in every joint
    core = b.node("charge")
    tube(core, "Glow", [(y, r - 0.3) for y, r in BARREL if y < 5.5] + [(y, r - 0.45) for y, r in reversed(BARREL) if y < 5.5], 36)

    # four iron hoops, riveted, each with a bright edge and a bolted lock
    for k, y in enumerate((6.3, 3.3, -0.9, -3.6)):
        r = radius(y)
        hoop(p, "Hardware", y - 0.55, y + 0.55, r - 0.1, r + 0.45, 0.14, 36)
        for edge in (y - 0.55, y + 0.55):
            hoop(p, "Detail", edge - 0.06, edge + 0.06, r, r + 0.52, 0.03, 36)
        for i in range(18):
            a = TAU * i / 18
            p.rivet(outward(a, r + 0.45, y), 0, 0, 0, 0.2)
        a = 0.6 + k * math.pi / 2
        e, t = across(a)
        for s in (-0.45, 0.45):
            p.slab("Hardware", face(e * (r + 0.4) + t * s + yv(y), yv(1), e, t), box(-0.55, -0.1, 0.55, 0.6, 0.12), 0.25, 0.05)
        pin = e * (r + 0.72) + yv(y)
        spun(p, "Gold", pin - t * 0.95, pin + t * 0.95, [(0, 0.2), (0.15, 0.34), (0.25, 0.17), (0.75, 0.17), (0.85, 0.34), (1, 0.2)], 6)

    # the painted band with its brass plates, the battery's mark in the middle of the case
    for i in range(18):
        a = TAU * (i + 0.5) / 18
        for y0, y1 in ((0.0, 2.45),):
            arc(p, "Secondary", along(yv(y0), yv(y1)), radius(1.2) - 0.1, radius(1.2) + 0.3, -a - 0.15, -a + 0.15, 0, y1 - y0, 0.07, 2)
    for y in (0.0, 2.45):
        hoop(p, "Gold", y - 0.14, y + 0.14, radius(y) - 0.1, radius(y) + 0.5, 0.05, 36)
    for a in (0.0, math.pi):
        f = outward(a, radius(1.2) + 0.32, 1.25)
        label(p, f, 2.5, 1.7, "Gold", 3, 5)
    for a in (math.pi / 2, -math.pi / 2):
        f = outward(a, radius(1.2) + 0.3, 1.25)
        stripes(p, f, 2.6, 1.3, 4, "Ivory", "Red")

    # the choke: the neck of the case drawn in with turns of tarred rope
    q = b.node("rope", ornament=False)
    for i in range(5):
        y = -4.45 - i * 0.42
        r = 3.45 - 0.17 * min(i, 4 - i) - (0.1 if i > 2 else 0)
        hoop(q, "Ivory", y - 0.21, y + 0.21, r - 0.5, r + 0.12, 0.17, 30)
    pipe(p, "Ivory", [around(2.3, 3.5, -4.5), around(2.45, 4.6, -3.6), around(2.5, 4.9, -5.2), around(2.55, 4.4, -6.2)], 0.2, 8, 5)

    # the fuse: a red quick match that leaves a brass touch hole and winds back to the nozzle
    hole = 1.15
    spun(
        p,
        "Gold",
        around(hole, 3.9, 4.6),
        around(hole, 5.0, 4.6),
        [(0, 0.75), (0.3, 0.75), (0.45, 0.45), (0.85, 0.4), (0.9, 0.55), (1, 0.55)],
        8,
    )
    way = [around(hole, 4.9, 4.6)] + [around(hole + i * 0.34, 4.95 - 0.04 * i, 4.2 - i * 0.95) for i in range(1, 10)]
    pipe(p, "Red", way, 0.2, 8, 5)
    for i in (2, 4, 6):
        a = hole + i * 0.34
        spun(p, "Detail", around(a, radius(4.2 - i * 0.95), 4.2 - i * 0.95), way[i] + across(a)[0] * 0.25, [(0, 0.3), (1, 0.22)], 6)
    b.spots["fuse"] = list(way[-1])

    # four tie rods with springs, from the butt cup to the ring of the nozzle
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        pts = [around(a, 3.5, 8.2), around(a, 4.55, 6.3), around(a, 5.0, 1.2), around(a, 4.75, -3.6), around(a, 4.9, -8.4)]
        pipe(p, "Hardware", pts, 0.27, 8, 4)
        for y, r in ((6.3, 4.55), (-3.6, 4.75)):
            spun(p, "Hardware", around(a, radius(y), y), around(a, r + 0.3, y), [(0, 0.45), (0.6, 0.3), (1, 0.4)], 8)
            spun(p, "Gold", around(a, r, y - 0.4), around(a, r, y + 0.4), [(0, 0.35), (0.2, 0.5), (0.8, 0.5), (1, 0.35)], 8)
        coil(p, "Detail", around(a, 4.82, -5.3), around(a, 4.88, -7.9), 0.52, 6, 0.14, 6, 12)

    # the clay nozzle, thick and flared, in two iron rings: it is the widest thing of the rocket
    q = b.node("nozzle")
    outer = [(-6.0, 3.1), (-6.8, 3.0), (-7.8, 3.75), (-8.8, 4.75), (-9.6, 5.35)]
    tube(q, "Accent", outer + [(-10.0, 5.2), (-10.0, 4.75), (-9.6, 4.45), (-8.5, 3.45), (-7.4, 2.55), (-6.2, 2.3)], 48)
    hoop(q, "Hardware", -9.75, -8.85, 4.6, 5.95, 0.2, 48)
    hoop(q, "Detail", -9.95, -9.7, 5.0, 5.75, 0.07, 48)
    hoop(q, "Gold", -8.9, -8.65, 4.6, 5.7, 0.06, 48)
    for i in range(16):
        a = TAU * i / 16
        q.bolt(outward(a, 5.93, -9.3), 0, 0, 0, 0.27)
    for i in range(8):  # iron straps down the clay
        a = TAU * i / 8
        q.horn("Hardware", [around(a, r + 0.08, y) for y, r in outer], [0.28, 0.28, 0.3, 0.32, 0.32], 6)
        for y, r in outer[1:4]:
            q.rivet(outward(a, r + 0.36, y), 0, 0, 0, 0.16)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        e, t = across(a)
        q.slab("Hardware", face(e * 5.35 + yv(-8.75), t, yv(1), e), box(-0.6, -0.55, 0.6, 0.55, 0.18), 0.3, 0.06)
        spun(q, "Gold", around(a, 4.9, -8.0), around(a, 4.9, -8.55), [(0, 0.3), (0.3, 0.5), (1, 0.5)], 6)
    # eight ridges of baked clay inside, dark against the fire between them
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        q.horn("Copper", [around(a, r, y) for y, r in ((-6.7, 2.2), (-7.9, 2.8), (-9.0, 3.75), (-9.85, 4.55))], [0.2, 0.34, 0.45, 0.3], 6)

    # inside: the fire on the clay, and the face of the charge with its star shaped bore
    wall = b.node("throat")
    steps = [(-6.3, 2.22), (-7.4, 2.48), (-8.5, 3.36), (-9.6, 4.38), (-9.8, 4.55)]
    tube(wall, "Glow", [(y, r - 0.1) for y, r in steps] + [(y, r) for y, r in reversed(steps)], 48)
    disc = b.node("bore")
    spun(disc, "Glow", yv(-6.35), yv(-6.5), [(0, 1.55), (1, 1.5)], 30)
    for i in range(6):
        a = TAU * i / 6
        e, t = across(a)
        disc.slab("Glow", face(yv(-6.45), t, e, -yv(1)), [(-0.42, 1.2), (0.42, 1.2), (0, 2.25)], 0.12, 0.02)
    grain = b.node("grain")
    hoop(grain, "Hardware", -6.55, -6.2, 1.55, 1.75, 0.05, 30)
    for i in range(6):
        e, t = across(TAU * i / 6 + TAU / 12)
        grain.slab("Hardware", face(yv(-6.55), t, e, -yv(1)), [(-0.55, 2.3), (0, 1.35), (0.55, 2.3)], 0.2, 0.05)

    b.shine = dict(
        Primary=(0.0, 0.62),
        Secondary=(0.2, 0.45),
        Accent=(0.05, 0.6),
        Hardware=(0.7, 0.45),
        Detail=(0.85, 0.3),
        Copper=(0.05, 0.75),
        Red=(0.2, 0.45),
        Gold=(0.9, 0.3),
        Ivory=(0, 0.7),
    )
    chips(p, 30, 3, "Secondary", 0.6)
    return b
