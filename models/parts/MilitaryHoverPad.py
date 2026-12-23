"""Military hover pad, "Lift Fan". A landing hovercraft cut down to its lift unit: a black rubber skirt with fingers, a sea-blue
deck around one round duct, two fans on one shaft that turn against each other and show from below, louvred doors over the duct,
and green deck lights."""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#2f7894",
    Secondary="#5a93a8",
    Accent="#f28a14",
    Hardware="#17191c",
    Detail="#d5d9da",
    Ivory="#ece8da",
    Red="#c8291f",
    Gold="#f4c020",
)
# Both fans have an even number of blades, so that the middle of each mesh is its shaft.
MESHES = {
    "Detail.Fan": [("fan", ("Detail",))],
    "Accent.LawA": [("upper", ("Accent",))],
    "Primary": [("*", ("Primary", "Secondary", "Detail"))],
    "Accent": [("*", ("Accent", "Red", "Ivory", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#4dff9a"
PLAIN = 9000
SHADES = {"Glow": lit(GLOW, lambda at: ([(0.0, 0.35, 0.18), (0.1, 0.9, 0.45), (0.65, 1.0, 0.8)], flicker(at, 0.7)))}


def pol(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def squircle(a, half, power=5):
    """A square with round corners, as seen from the middle at an angle."""
    c, s = math.cos(a), math.sin(a)
    r = half / (abs(c) ** power + abs(s) ** power) ** (1 / power)
    return c * r, s * r


def build():
    b = Remake("MilitaryHoverPad", (20, 20, 8), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    zz = Vector(Z)
    zup = lambda at: frame(at, X, Y)
    n = 96

    def band(q, ch, profile):
        """A band around the craft. Each point is (kind, size, z): "in" is round, "out" follows the square hull."""
        rings = []
        for kind, size, z in profile:
            rings.append([(*(squircle(TAU * i / n, size) if kind == "out" else pol(TAU * i / n, size, 0)[:2]), z) for i in range(n)])
        q.loft(ch, FLAT, rings + rings[:1], False)

    # the skirt: a fat rubber bag around the bottom edge
    band(p, "Hardware", [("out", 8.3, -1.0), ("out", 9.45, -1.25), ("out", 9.9, -2.05), ("out", 9.55, -2.85), ("out", 8.6, -3.05), ("out", 8.2, -2.3)])
    # its fingers: a row of open rubber pouches below, each a little apart from the next
    count = 36
    for i in range(count):
        a = TAU * (i + 0.5) / count
        here = Vector((*squircle(a, 1), 0))
        t = (Vector((*squircle(a + 0.02, 1), 0)) - Vector((*squircle(a - 0.02, 1), 0))).normalized()
        out = t.cross(zz).normalized()
        wide = 0.52 * here.length
        rows = []
        for size, z, w, deep in ((9.25, -2.55, 1.0, 0.8), (9.35, -3.2, 0.9, 0.85), (8.9, -3.85, 0.55, 0.55)):
            c = Vector((*squircle(a, size), z))
            rows.append([tuple(c + t * (x * wide * w) + out * (y * deep)) for x, y in box(-1, -0.6, 1, 0.6, 0.35)])
        p.loft("Hardware", FLAT, rows)
    # the rubbing strake and the clamp strip that holds the skirt, with its bolts
    band(p, "Accent", [("out", 9.1, -1.15), ("out", 9.6, -1.1), ("out", 9.65, -0.75), ("out", 9.2, -0.6), ("out", 8.9, -0.85)])
    for i in range(32):
        a = TAU * (i + 0.5) / 32
        p.bolt(zup(Vector((*squircle(a, 9.3), -0.66))), 0, 0, 0, 0.2)

    # the deck: hull plating round the one big duct
    band(p, "Primary", [("in", 6.9, -1.6), ("out", 8.7, -1.5), ("out", 9.15, -0.9), ("out", 9.1, 0.35), ("out", 8.7, 0.75), ("in", 7.4, 0.75), ("in", 6.9, 0.35)])
    # the duct's lips: bright steel below, hull color above
    for r, z, t, ch in ((7.05, -1.65, 0.3, "Detail"), (7.15, 0.85, 0.34, "Secondary")):
        pipe(p, ch, [pol(TAU * i / 64, r, z) for i in range(65)], t, 8, 1)
    for i in range(20):
        p.bolt(zup(pol(TAU * i / 20 + 0.08, 7.75, 0.77)), 0, 0, 0, 0.2)
    # green lamps inside the duct wall, between the two fans
    lamps = b.node("duct", (0, 0, 0), None, 0)
    for i in range(16):
        a = TAU * i / 16 + 0.1
        arc(lamps, "Glow", FLAT, 6.68, 6.93, a, a + 0.24, -1.35, -0.95, 0.08, 4)

    # two fans on one shaft: four paddle blades below, eight narrow ones above
    def rotor(q, ch, count, chord, lean, reach, hub, phase):
        for i in range(count):
            a = TAU * i / count + phase
            pts, turn, wide = [], [], []
            for k in range(6):
                u = k / 5
                at = a + lean * u * u
                pts.append(pol(at, 1.0 + (reach - 1.0) * u, 0))
                tang = pol(at + math.pi / 2, 1, 0)
                turn.append((tang * 0.85 + zz * 0.52).normalized())
                wide.append(chord * (0.6 + 0.55 * math.sin(math.pi * (0.15 + 0.7 * u))))
            q.bent(ch, pts, wide, 0.16, turn, 0.04)
        spun(q, ch, (0, 0, 0.45), (0, 0, -0.45), [(0, hub), (0.8, hub), (1, hub * 0.8)], 24)

    fan = b.node("fan", (0, 0, -2.3), None, 0.02)
    rotor(fan, "Detail", 6, 1.75, 0.45, 6.4, 1.8, 0)
    spun(fan, "Detail", (0, 0, -0.4), (0, 0, -1.6), [(0, 1.35), (0.4, 1.15), (0.75, 0.7), (1, 0.1)], 20)
    for i in range(6):
        fan.bolt(frame(pol(TAU * (i + 0.5) / 6, 1.55, -0.47), X, -Vector(Y)), 0, 0, 0, 0.2)
    upper = b.node("upper", (0, 0, -0.35), None, 0.02)
    rotor(upper, "Accent", 8, 1.25, -0.4, 6.45, 1.6, 0.25)
    # the shaft and the gearbox spider above the fans
    spun(p, "Hardware", (0, 0, -2.0), (0, 0, 1.5), [(0, 0.6), (1, 0.6)], 12)
    spun(p, "Hardware", (0, 0, 0.55), (0, 0, 1.9), [(0, 1.2), (0.2, 1.7), (0.8, 1.7), (1, 1.2)], 20)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        p.bent("Hardware", [pol(a, 1.5, 0.95), pol(a, 4.2, 0.75), pol(a, 7.0, 0.5)], [0.7] * 3, 0.4, pol(a + math.pi / 2, 1, 0), 0.08)

    # the louvred doors over the duct: two leaves, fore and aft, with a walkway between
    for side in (1, -1):
        for k in range(5):
            y = side * (1.7 + 1.12 * k)
            half = math.sqrt(max(0, 7.0**2 - y * y))
            f = Matrix.Translation((0, y, 1.3)) @ Matrix.Rotation(side * 0.5, 4, "X")
            p.slab("Secondary", f, box(-half, -0.36, half, 0.36, 0.1), 0.16, 0.05)
            for x in (-half + 0.4, half - 0.4):
                p.bolt(zup(Vector((x, y, 1.5))), 0, 0, 0, 0.2)
        for x in (-5.2, 0, 5.2):
            far = math.sqrt(7.3**2 - x * x)
            p.bent("Hardware", [(x, side * 1.2, 1.15), (x, side * far, 1.15)], [0.4] * 2, 0.22, Vector(X), 0.05)
    # the mount: a beam across, on four legs to the deck
    p.slab("Primary", zup(Vector((0, 0, 3.15))), box(-3.3, -2.5, 3.3, 2.5, 0.9), 0.65, 0.18)
    boltring(p, Vector((0, 0, 3.83)), X, Y, 1.9, 8, 0.24)
    stripes(p, face(Vector((0, 2.52, 3.47)), -Vector(X), zz, Vector(Y)), 4.6, 0.55, 8)
    stripes(p, face(Vector((0, -2.52, 3.47)), Vector(X), zz, -Vector(Y)), 4.6, 0.55, 8)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        p.bent("Hardware", [pol(a, 10.0, 0.7), pol(a, 7.4, 2.9), pol(a, 3.2, 3.35)], [1.0] * 3, 0.5, pol(a + math.pi / 2, 1, 0), 0.1)
        spun(p, "Accent", pol(a, 9.9, 0.6), pol(a, 9.9, 1.15), [(0, 0.85), (0.5, 0.85), (1, 0.5)], 10)

    # deck gear in the corners and along the sides
    for x in (-1, 1):  # engine intakes with grilles and their exhaust stacks, aft
        c = Vector((x * 6.6, -6.6, 0.75))
        f = frame(c, pol(math.atan2(-6.6, x * 6.6) + math.pi / 2, 1, 0), pol(math.atan2(-6.6, x * 6.6), 1, 0))
        p.slab("Secondary", f, box(-1.6, -1.05, 1.6, 1.05, 0.45), 1.35, 0.2)
        p.vent(f @ Matrix.Translation((0, 0, 1.36)), 2.6, 1.4, 5)
        for s in (-0.8, 0.8):
            e = f @ Vector((s, 1.35, 0.2))
            spun(p, "Hardware", e, e + zz * 2.0, [(0, 0.45), (0.8, 0.45), (0.85, 0.6), (1, 0.55)], 10)
    # fore: the driver's cab with green windows
    c = Vector((6.3, 6.3, 0.7))
    a = math.pi / 4
    f = frame(c, pol(a - math.pi / 2, 1, 0), pol(a, 1, 0))
    p.slab("Secondary", f, box(-1.7, -1.1, 1.7, 1.1, 0.6), 1.7, 0.3)
    for x in (-0.95, 0, 0.95):
        p.slab("Glow", face(f @ Vector((x, 1.12, 1.05)), pol(a - math.pi / 2, 1, 0), zz, pol(a, 1, 0)), box(-0.38, -0.34, 0.38, 0.34, 0.12), 0.08, 0.02)
    p.slab("Accent", f @ Matrix.Translation((0, 0, 1.72)), box(-1.8, -1.15, 1.8, 1.15, 0.6), 0.22, 0.06)
    whip = f @ Vector((-1.0, -0.4, 1.9))
    pipe(p, "Hardware", [whip, whip + zz * 0.8, whip + zz * 1.3], 0.09, 5, 1)
    # the other fore corner: a life ring in its bracket
    c = Vector((-6.55, 6.55, 1.1))
    ringpts = [c + pol(TAU * i / 32, 1.25, 0) for i in range(33)]
    pipe(p, "Accent", ringpts, 0.45, 10, 1)
    for i in range(4):
        q = TAU * i / 4
        spun(p, "Ivory", c + pol(q - 0.18, 1.25, 0), c + pol(q + 0.18, 1.25, 0), [(0, 0.5), (1, 0.5)], 12)
    p.slab("Hardware", zup(c - zz * 0.45), box(-1.0, -1.0, 1.0, 1.0, 0.4), 0.2, 0.05)
    # hatches, plates and a red fire bottle on the side decks
    for k in range(4):
        a = TAU * k / 4
        out, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        f = face(Vector((*squircle(a, 9.14), -0.15)), t, zz, out)
        label(p, f @ Matrix.Translation((-3.2, 0, 0)), 2.4, 0.85, "Ivory", 3, 4 + k)
        p.vent(f @ Matrix.Translation((0.3, 0, 0)), 2.8, 0.85, 6)
        for x in (3.0, 4.4):
            spun(p, "Hardware", f @ Vector((x, 0, -0.1)), f @ Vector((x, 0, 0.35)), [(0, 0.55), (0.7, 0.55), (1, 0.45)], 12)
        for x in (-5.6, 5.6):
            p.slab("Hardware", f @ Matrix.Translation((x, 0, 0)), box(-0.3, -0.55, 0.3, 0.55, 0.12), 0.3, 0.06)
        # handrail posts and rail
        posts = [Vector((*squircle(a + s, 8.85), 0.7)) for s in (-0.38, -0.19, 0, 0.19, 0.38)]
        for q in posts:
            spun(p, "Detail", q, q + zz * 1.0, [(0, 0.14), (0.85, 0.14), (0.9, 0.2), (1, 0.2)], 6)
        pipe(p, "Detail", [q + zz * 0.95 for q in posts], 0.1, 6, 1)
    # green deck lights in cages on the skirt clamp
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        c = Vector((*squircle(a, 9.55), -0.62))
        spun(p, "Hardware", c, c + zz * 0.3, [(0, 0.55), (1, 0.45)], 10)
        lamps.ball("Glow", c + zz * 0.45, 0.34, 10)
    for x, ch in ((-2.6, "Red"), (2.6, "Red")):
        c = Vector((x, -8.1, 0.75))
        spun(p, ch, c, c + zz * 1.2, [(0, 0.45), (0.1, 0.55), (0.8, 0.55), (1, 0.2)], 12)
    chips(p, 16, 2, "Primary")

    b.shine = dict(
        Primary=(0.45, 0.35), Secondary=(0.5, 0.35), Accent=(0.3, 0.33), Detail=(0.85, 0.25), Ivory=(0.1, 0.5), Red=(0.4, 0.3)
    )
    return b
