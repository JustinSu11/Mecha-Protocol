"""Riot thruster, "Sprint Burner". A valveless pulse jet: one long pipe bent into a U that glows from its own heat, on a riot
truck's armored cradle. The long leg ends in a great flared mouth, the short one is the intake. The mech is at +y, the flame goes
to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#24489a",
    Secondary="#d9dde2",
    Accent="#f0b41e",
    Hardware="#1d1d22",
    Detail="#a9adb6",
    Copper="#b86a42",
    Red="#d0261f",
    Gold="#f0b41e",
    Ivory="#efe8d6",
)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff7a5a"
PLAIN = 9000
LOW, HIGH = -0.6, 3.5  # the middle of the long leg and of the short one
BEND = 4.8  # where the pipe turns round


def heat(point, _facing):
    """Pale yellow in the combustion chamber, orange round the bend, dark cherry toward both mouths. Soft patches, as hot steel has."""
    far = math.dist((point.y, point.z), (3.2, HIGH))
    if point.y < -6 and point.z < 2.5:  # the lining of the mouth: white-hot deep inside
        hot = min(1, max(0, (point.y + 10) / 3.6))
        return (0.32 + 0.68 * hot, 0.03 + 0.92 * hot**1.7, 0.07 + 0.65 * hot**3)
    cool = min(1, max(0, far / 9 + 0.22 * (flicker(point, 0.7) - 0.5)))
    return (1 - 0.6 * cool, max(0.06, 0.9 - 1.25 * cool), max(0.08, 0.55 - 1.3 * cool))


SHADES = {"Glow": heat}


def way():
    """The middle of the pipe, from the intake's mouth round the bend to the exhaust, with its radius at each point."""
    mid, turn = (LOW + HIGH) / 2, (HIGH - LOW) / 2
    pts = [(y, HIGH, r) for y, r in ((-4.6, 1.75), (-4.1, 1.35), (-3.0, 1.15), (-1.2, 1.3), (0.2, 2.0), (1.0, 2.25), (3.0, 2.3))]
    pts += [(BEND, HIGH, 2.05)]
    for i in range(1, 12):
        a = math.pi * i / 12
        pts.append((BEND + math.sin(a) * turn, mid + math.cos(a) * turn, 2.0 - 0.3 * math.sin(a / 2)))
    pts += [(y, LOW, r) for y, r in ((BEND, 1.6), (2.0, 1.65), (-1.5, 1.85), (-4.5, 2.1), (-6.4, 2.45))]
    return [(Vector((0, y, z)), r) for y, z, r in pts]


def sleeve(q, ch, pts, grow=0.0):
    """The pipe through a run of points of `way`, a little thicker by `grow`."""
    rings = []
    for i, (c, r) in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
        u = Vector((1, 0, 0))
        v = t.cross(u)
        rings.append([tuple(c + (u * math.cos(TAU * k / 28) + v * math.sin(TAU * k / 28)) * (r + grow)) for k in range(28)])
    q.loft(ch, FLAT, rings)


def collar(p, ch, y, z, r, long=0.5, grow=0.3):
    hoop(p, ch, y - long / 2, y + long / 2, r - 0.1, r + grow, 0.08, 32, Matrix.Translation((0, 0, z)))


def build():
    b = Remake("RiotThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    path = way()

    # The pipe: the chamber and the bend are bare hot steel that glows, the two thin ends are plated
    g = b.node("hot", (0, 0, 0))
    sleeve(g, "Glow", path[4:23])
    sleeve(p, "Detail", path[:5])
    sleeve(p, "Detail", path[22:])
    # cooling fins round the chamber, flanges with bolts where the pieces meet, and clamps round the bend
    for y in (0.9, 1.65, 2.4, 3.15, 3.9):
        collar(p, "Hardware", y, HIGH, 2.3, 0.24, 0.3)
    for y, z, r in ((0.2, HIGH, 2.0), (4.75, HIGH, 2.1), (4.75, LOW, 1.65), (-1.5, LOW, 1.85)):
        collar(p, "Detail", y, z, r, 0.55, 0.4)
        for i in range(8):
            a = TAU * i / 8 + 0.2
            at = Vector((math.cos(a) * (r + 0.22), y - 0.28, z + math.sin(a) * (r + 0.22)))
            p.bolt(face(at, (1, 0, 0), (0, 0, 1), (0, -1, 0)), 0, 0, 0, 0.17)
    for i in (13, 17):
        c, r = path[i]
        t = (path[i + 1][0] - path[i - 1][0]).normalized()
        spun(p, "Hardware", c - t * 0.25, c + t * 0.25, [(0, r + 0.1), (0.2, r + 0.28), (0.8, r + 0.28), (1, r + 0.1)], 32)
    for y, r in ((2.6, 1.65), (0.6, 1.72), (-3.0, 1.98), (-4.6, 2.12)):
        collar(p, "Copper", y, LOW, r, 0.4, 0.14)
    # the intake's flared mouth, hollow and dark inside
    hoop(p, "Secondary", -4.95, -4.45, 1.45, 2.05, 0.16, 32, Matrix.Translation((0, 0, HIGH)))
    spun(p, "Hardware", (0, -4.6, HIGH), (0, -4.0, HIGH), [(0, 1.45), (1, 1.1)], 24)
    spun(p, "Accent", (0, -4.3, HIGH), (0, -5.3, HIGH), [(0, 0.5), (0.6, 0.4), (1, 0.1)], 16)

    # The exhaust mouth, the widest thing by far: a long flared bell with ribs, two stiffening rings and a striped white lip
    low = Matrix.Translation((0, 0, LOW))
    outer = [(-6.0, 2.5), (-7.0, 2.95), (-8.0, 3.75), (-8.9, 4.6), (-9.7, 5.15)]
    tube(p, "Detail", outer + [(-9.75, 4.85)] + [(y, r - 0.35) for y, r in reversed(outer[:-1])] + [(-6.0, 2.1)], 48, low)
    hoop(p, "Hardware", -6.35, -5.75, 2.3, 3.05, 0.12, 40, low)
    hoop(p, "Primary", -8.1, -7.55, 3.2, 3.9, 0.12, 48, low)
    hoop(p, "Secondary", -10.0, -9.4, 4.8, 5.45, 0.14, 48, low)
    off = Vector((0, 0, LOW))
    for i in range(12):
        a = TAU * i / 12 + 0.26
        e, t = across(a)
        p.horn("Copper", [e * (r + 0.03) + yv(y) + off for y, r in outer], [0.12, 0.17, 0.2, 0.17, 0.12], 6)
        e, t = across(a + 0.26)
        p.slab("Accent" if i % 2 else "Red", face(e * 5.42 + yv(-9.7) + off, t, yv(1), e), box(-0.6, -0.26, 0.6, 0.26, 0.08), 0.16, 0.03)
    q = b.node("liner")
    tube(q, "Glow", [(y, r - 0.55) for y, r in outer[:-1]] + [(y, r - 0.63) for y, r in reversed(outer[:-1])], 40, low)
    spun(p, "Hardware", (0, -5.6, LOW), (0, -6.3, LOW), [(0, 2.1), (1, 1.6)], 24)
    for i in range(3):
        e, t = across(TAU * i / 3 + 0.5)
        p.horn("Hardware", [e * 0.3 + yv(-7.0) + off, e * 2.6 + yv(-6.7) + off], [0.24, 0.24], 6)
    spun(p, "Copper", (0, -6.3, LOW), (0, -7.6, LOW), [(0, 0.8), (0.5, 0.6), (1, 0.12)], 16)

    # The mount: a navy plate against the mech with a steel boss, and a riot truck's armored cradle under and beside the pipes
    p.slab("Primary", frame((0, 9.4, 0.8), (1, 0, 0), (0, 0, 1)), box(-3.8, -4.4, 3.8, 4.4, 1.3), 0.7, 0.15, True)
    p.slab("Hardware", frame((0, 8.8, 0.8), (1, 0, 0), (0, 0, 1)), box(-2.6, -3.2, 2.6, 3.2, 0.9), 0.55, 0.1, True)
    for x in (-3.1, 3.1):
        for z in (-2.5, 4.1):
            p.bolt(face((x, 9.05, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 0, 0, 0, 0.36)
    for s in (-1, 1):
        side = face((s * 3.05, 0, 0), (0, s, 0), (0, 0, 1), (s, 0, 0))
        S = lambda pts: [(s * y, z) for y, z in pts]
        p.slab(
            "Primary", side, S([(-3.2, -2.5), (6.6, -3.0), (8.9, -2.0), (8.9, -0.2), (4.0, -0.5), (-2.2, -0.6), (-3.6, -1.4)]), 0.5, 0.14
        )
        p.slab("Secondary", side @ Matrix.Translation((0, 0, 0.45)), S([(-2.6, -1.9), (5.8, -2.3), (5.8, -1.6), (-2.6, -1.2)]), 0.16, 0.05)
        stripes(p, side @ Matrix.Translation((s * 0.6, -0.9, 0.55)), 3.4, 0.7, 6)
        for y in (-2.8, 3.6, 6.2, 8.3):
            p.bolt(side, s * y, -2.3, 0.5, 0.24)
        label(p, side @ Matrix.Translation((s * 6.6, -1.3, 0.45)), 2.0, 1.4, "Secondary", 3, 4)
        # struts that hold both legs of the pipe
        for y in (-2.0, 2.6):
            pipe(p, "Hardware", [(s * 3.1, y, -0.9), (s * 2.4, y, 0.8), (s * 2.0, y, 2.6)], 0.3, 8, 4)
        pipe(p, "Detail", [(s * 3.3, 8.8, 3.6), (s * 3.2, 4.0, 3.4), (s * 2.6, 0.2, 3.5)], 0.3, 10, 4)
        # the fuel bottle and its braided line into the chamber
        a, c = Vector((s * 3.9, 7.6, 1.9)), Vector((s * 3.9, 3.0, 1.9))
        spun(p, "Red" if s > 0 else "Primary", a, c, [(0, 0.5), (0.08, 0.95), (0.9, 0.95), (1, 0.45)], 20)
        for y in (6.6, 4.2):
            spun(p, "Secondary", (s * 3.9, y + 0.22, 1.9), (s * 3.9, y - 0.22, 1.9), [(0, 1.0), (0.2, 1.08), (0.8, 1.08), (1, 1.0)], 20)
        braid(p, [c, c + Vector((0, -1.0, 0.2)), Vector((s * 3.4, 1.2, 3.0)), Vector((s * 2.3, 0.55, 3.6))], 0.2, "Accent", "Hardware")
    p.slab("Primary", face((0, 2.2, -3.05), (1, 0, 0), (0, 1, 0), (0, 0, -1)), box(-2.8, -4.6, 2.8, 6.4, 0.9), 0.45, 0.12)
    p.vent(face((0, 1.2, -3.5), (1, 0, 0), (0, 1, 0), (0, 0, -1)), 3.0, 4.0, 6)
    # a gauge and a spark plug on top of the chamber, and the blue and red lamps of the truck
    pipe(p, "Detail", [(0, 2.8, HIGH + 2.2), (0, 2.8, 6.0)], 0.3, 8, 1)
    spun(p, "Secondary", (0, 2.8, 5.85), (0, 2.8, 6.0), [(0, 0.5), (1, 0.3)], 8)
    gauge(p, face((0, -0.7, 5.0), (1, 0, 0), (0, 0.6, 0.8), (0, -0.8, 0.6)), 0.9, "Accent")
    for s, ch in ((-1, "Primary"), (1, "Red")):
        spun(p, "Hardware", (s * 2.6, 8.4, 4.6), (s * 2.6, 8.4, 5.2), [(0, 0.9), (1, 0.8)], 12)
        spun(p, ch, (s * 2.6, 8.4, 5.2), (s * 2.6, 8.4, 6.0), [(0, 0.65), (0.6, 0.55), (1, 0.15)], 16)

    b.spots["way"] = [list(c) + [r] for c, r in path]
    b.shine = dict(
        Primary=(0.4, 0.36),
        Secondary=(0.45, 0.4),
        Accent=(0.35, 0.4),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.3),
        Red=(0.45, 0.3),
    )
    chips(p, 60, 3, "Primary", 0.8)
    chips(p, 30, 4, "Secondary", 0.7)
    return b
