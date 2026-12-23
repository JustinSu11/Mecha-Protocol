"""Junk track, "Dozer Tread". The undercarriage of a scrapped bulldozer with its diesel still bolted between the wheels: the
valve covers are gone, so the rocker arms nod in the open over six finned cylinders, each with a lit fire port, two bent stacks
smoke black, and a yellow beacon turns on the radiator. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#eeb011",
    Secondary="#2d8a92",
    Accent="#c4501c",
    Hardware="#2b2624",
    Detail="#bdb8ac",
    Red="#c8281c",
    Ivory="#e6dcc4",
    Rock="#94522c",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Ivory"))],
    "Accent": [("main", ("Accent", "Red"))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
    # One mesh for all the rocker arms: a track may have 12, and two groups would make 13.
    "Detail.Slide": [("rock*", None)],
}
GLOW = "#9a9076"
FIRE, AMBER = [(0.6, 0.08, 0.0), (1, 0.36, 0.03), (1, 0.82, 0.4)], [(0.8, 0.4, 0.0), (1, 0.66, 0.02), (1, 0.93, 0.45)]
SHADES = {"Glow": lit(GLOW, lambda at: (AMBER if at.z > 5 else FIRE, flicker(at, 0.9)))}
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.6, 39, 5.0, 17.4, -4.0
ROAD_R = 1.8
ROAD_Z = ZC - R + 0.55 + ROAD_R
ROAD_YS = (-9.6, -3.2, 3.2, 9.6)
# the six cylinders along the engine, and where their rocker arms pivot
CYLS = [-7.5 + 2.6 * i for i in range(6)]
ROCK_X, ROCK_Z = 6.15, 0.85


def side(p, ch, x, out, pts, depth, chamfer=0.12):
    """A plate in the y, z plane whose back is at x and which grows towards `out` (1 or -1)."""
    flipped = [(y * out, z) for y, z in pts]
    if out < 0:
        flipped.reverse()
    p.slab(ch, frame((x, 0, 0), (0, out, 0), (0, 0, 1)), flipped, depth, chamfer)


def wall(s, x, y, z):
    """A frame on a side wall that looks out, to put things on it."""
    return face((s * x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))


def xs(p, ch, x0, x1, y, z, prof, sides=28):
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.15):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    xs(p, ch, x0, x1, y, z, prof, sides)


def cyl(p, ch, x0, x1, y, z, r, sides=20, c=0.12):
    t = min(0.45, c / abs(x1 - x0))
    xs(p, ch, x0, x1, y, z, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def hexes(p, x, out, y, z, r, n, size, turn=0.0, ch="Detail"):
    for i in range(n):
        a = TAU * i / n + turn
        c = (y + math.sin(a) * r, z + math.cos(a) * r)
        xs(p, ch, x, x + out * size * 1.2, c[0], c[1], [(0, size), (0.7, size), (1, size * 0.7)], 6)


def radial(p, ch, x0, x1, a, r0, r1, w0, w1):
    d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
    pts = [d * r0 + t * w0, d * r1 + t * w1, d * r1 - t * w1, d * r0 - t * w0]
    p.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (x0, x1)])


def prism(p, ch, x0, x1, pts):
    """A solid with the outline `pts` in the y, z plane, from x0 to x1."""
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def link(q):
    """A wide bulldozer shoe: a plate with one tall grouser bar, the two chain rails under it and four bolts."""
    h = PITCH / 2
    prism(q, "Hardware", -5.6, 5.6, [(-h + 0.08, 0.0), (h - 0.08, 0.0), (h - 0.08, 0.3), (-h + 0.5, 0.45), (-h + 0.08, 0.3)])
    prism(q, "Rock", -5.5, 5.5, [(0.1, 0.3), (0.95, 0.3), (0.68, 0.92), (0.34, 0.92)])
    prism(q, "Detail", -5.42, 5.42, [(0.32, 0.9), (0.7, 0.9), (0.62, 1.0), (0.4, 1.0)])
    for x in (-2.7, 2.7):
        prism(
            q,
            "Detail",
            x - 0.35,
            x + 0.35,
            [(-h + 0.25, -0.55), (h - 0.25, -0.55), (h - 0.02, -0.28), (h - 0.02, 0.05), (-h + 0.02, 0.05), (-h + 0.02, -0.28)],
        )
    cyl(q, "Hardware", -3.3, 3.3, h, -0.2, 0.32, 8, 0.06)
    for x in (-4.6, -1.4, 1.4, 4.6):
        spun(q, "Detail", (x, -0.55, 0.34), (x, -0.55, 0.62), [(0, 0.24), (1, 0.16)], 6)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.6, [(-h + 0.08, -0.3), (h - 0.08, -0.3), (h - 0.08, 0.35), (-h + 0.08, 0.35)])
    slab(q, "Rock", 5.5, [(0.1, 0.3), (0.95, 0.3), (0.68, 1.0), (0.34, 1.0)])
    for s in (-1, 1):
        slab(q, "Detail", 0.6, [(-0.9, 0.36), (-0.2, 0.36), (-0.3, 0.6), (-0.8, 0.6)], s * 4.3)


def sprocket(q):
    """The segmented drive sprocket at the back: bolted tooth segments on a dished final drive."""
    teeth = round(TAU * R / PITCH)
    for s in (-1, 1):
        rim(q, "Primary", s * 2.0, s * 3.2, 3.0, 4.0, sides=40)
        rim(q, "Hardware", s * 2.3, s * 3.5, 3.75, 4.4, sides=40, c=0.12)
        for i in range(teeth):
            radial(q, "Detail", s * 2.55, s * 3.25, TAU * i / teeth, 4.25, 4.95, 0.62, 0.22)
        for i in range(5):
            a = TAU * i / 5 + 0.1
            radial(q, "Hardware", s * 2.2, s * 3.3, a + TAU / 10, 4.3, 4.45, 0.1, 0.1)  # the joint between two segments
            radial(q, "Primary", s * 2.2, s * 3.0, a, 1.6, 3.2, 0.6, 0.95)
        hexes(q, s * 3.2, s, 0, 0, 3.5, 15, 0.22)
        xs(q, "Accent", s * 2.2, s * 6.3, 0, 0, [(0, 2.3), (0.5, 2.3), (0.6, 1.7), (0.85, 1.5), (1, 0.8)], 24)
        hexes(q, s * 4.2, s, 0, 0, 2.0, 10, 0.2)
        hexes(q, s * 6.3, s, 0, 0, 0.01, 1, 0.55)
        radial(q, "Ivory", s * 6.2, s * 6.55, 0.5, -0.7, 0.7, 0.14, 0.14)
    cyl(q, "Hardware", -2.3, 2.3, 0, 0, 1.8)


def idler(q):
    """The front idler: a thick rim on six fat spokes, with a flange that guides the chain."""
    for s in (-1, 1):
        rim(q, "Primary", s * 2.0, s * 3.4, 3.6, 4.5, sides=40)
        rim(q, "Detail", s * 2.2, s * 2.9, 4.2, 4.9, sides=40, c=0.2)
        for i in range(6):
            a = TAU * i / 6
            radial(q, "Primary", s * 2.2, s * 3.0, a, 1.4, 3.75, 0.42, 0.62)
            radial(q, "Hardware", s * 3.0, s * 3.2, a, 1.7, 3.5, 0.12, 0.12)
        hexes(q, s * 3.4, s, 0, 0, 4.05, 12, 0.2)
        xs(q, "Accent", s * 2.2, s * 6.2, 0, 0, [(0, 1.75), (0.45, 1.7), (0.55, 1.1), (0.85, 1.0), (1, 0.5)], 20)
        hexes(q, s * 4.1, s, 0, 0, 1.4, 6, 0.2)
    cyl(q, "Hardware", -2.2, 2.2, 0, 0, 1.5)


def road(q):
    """A bottom roller: two flanges on a drum, with a hub cap that shows its turning."""
    for s in (-1, 1):
        cyl(q, "Hardware", s * 2.0, s * 3.7, 0, 0, ROAD_R, 28, 0.2)
        rim(q, "Primary", s * 3.6, s * 3.95, 0.8, 1.35, sides=24, c=0.08)
        hexes(q, s * 3.7, s, 0, 0, 0.55, 3, 0.2)
    cyl(q, "Detail", -2.1, 2.1, 0, 0, 1.1)


def track_frame(p):
    """The roller frame on both sides with the roller bearings, and the big recoil spring that pushes the idler."""
    for s in (-1, 1):
        beam = [(-13.2, -7.2), (-12.2, -7.8), (8.2, -7.8), (9.4, -6.6), (9.4, -5.6), (-12.2, -5.6), (-13.2, -6.2)]
        side(p, "Primary", s * 4.9, s, beam, 1.0, 0.22)
        for y in ROAD_YS:
            side(p, "Hardware", s * 5.85, s, [(y - 1.0, -7.6), (y + 1.0, -7.6), (y + 0.7, -5.9), (y - 0.7, -5.9)], 0.45, 0.12)
            xs(p, "Accent", s * 6.2, s * 6.75, y, ROAD_Z, [(0, 0.55), (0.6, 0.5), (1, 0.25)], 14)
            hexes(p, s * 6.25, s, y - 0.75, -7.2, 0.01, 1, 0.2)
            hexes(p, s * 6.25, s, y + 0.75, -7.2, 0.01, 1, 0.2)
        for y in (-6.4, 0.0, 6.4):
            stripes(p, wall(s, 5.93, y, -6.7), 2.0, 1.1, 3, "Primary")
        # the recoil spring and the yoke that holds the idler's axle
        coil(p, "Red", (s * 5.9, 9.4, -4.6), (s * 5.9, 13.6, -4.15), 0.85, 6, 0.24, 8, 14)
        pipe(p, "Detail", [(s * 5.9, 8.8, -4.65), (s * 5.9, 14.4, -4.05)], 0.36, 12, 1)
        for y, z in ((9.2, -4.62), (13.9, -4.1)):
            side(p, "Hardware", s * 5.0, s, [(y - 0.3, z - 1.1), (y + 0.3, z - 1.1), (y + 0.3, z + 1.1), (y - 0.3, z + 1.1)], 1.5, 0.15)
        side(p, "Primary", s * 4.6, s, [(14.0, -5.2), (17.4, -5.0), (18.2, -4.0), (17.4, -3.0), (14.0, -3.3)], 0.5, 0.15)
        side(p, "Hardware", s * 4.6, s, [(-17.4, -5.0), (-13.0, -6.6), (-12.4, -5.4), (-17.0, -3.0), (-18.2, -4.0)], 0.5, 0.15)
    for y in ROAD_YS:
        cyl(p, "Detail", -6.1, 6.1, y, ROAD_Z, 0.45, 10)
    for y in (-Y0, Y0):
        cyl(p, "Detail", -5.0, 5.0, y, ZC, 0.5, 10)


def engine(p):
    """The diesel between the wheels: oil pan, crankcase, six finned cylinders with fire ports, pushrods and valve springs."""
    prism(p, "Hardware", -4.2, 4.2, [(-8.0, -6.0), (-6.5, -7.0), (5.0, -7.0), (6.8, -6.0), (6.8, -5.2), (-8.0, -5.2)])
    prism(p, "Secondary", -5.45, 5.45, [(-9.2, -5.5), (7.6, -5.5), (8.3, -4.6), (8.3, -2.9), (-9.2, -2.9)])
    for y in (-9.0, -6.2, -3.6, -1.0, 1.6, 4.2, 7.8):
        for s in (-1, 1):
            side(p, "Secondary", s * 5.4, s, [(y - 0.22, -5.4), (y + 0.22, -5.4), (y + 0.22, -3.0), (y - 0.22, -3.0)], 0.3, 0.08)
    for y in CYLS:
        for s in (-1, 1):
            # the finned barrel and its head
            x = s * 4.9
            for k in range(5):
                spun(
                    p,
                    "Detail" if k % 2 else "Secondary",
                    (x, y, -2.9 + k * 0.34),
                    (x, y, -2.66 + k * 0.34),
                    [(0, 1.02), (0.5, 1.14), (1, 1.02)],
                    18,
                )
            spun(p, "Secondary", (x, y, -2.95), (x, y, -1.1), [(0, 0.85), (1, 0.85)], 16)
            p.slab("Accent", frame((x, y, -1.25), X, Y), box(-1.0, -1.05, 1.0, 1.05, 0.3), 0.55, 0.14)
            for dx, dy in ((-0.6, -0.65), (0.6, -0.65), (-0.6, 0.65), (0.6, 0.65)):
                p.bolt(frame((x + dx, y + dy, -0.7), X, Y), 0, 0, 0, 0.16)
            # the fire port in the crankcase, with its bolted ring
            spun(p, "Glow", (s * 5.4, y, -4.2), (s * 5.62, y, -4.2), [(0, 0.66), (1, 0.62)], 18)
            rim(p, "Hardware", s * 5.45, s * 5.9, 0.62, 0.98, y, -4.2, 20, 0.1)
            for k in range(6):
                a = TAU * k / 6
                xs(p, "Detail", s * 5.85, s * 6.05, y + math.cos(a) * 0.8, -4.2 + math.sin(a) * 0.8, [(0, 0.13), (1, 0.09)], 6)
            for dz in (-0.3, 0.0, 0.3):
                pipe(p, "Hardware", [(s * 5.72, y - 0.6, -4.2 + dz), (s * 5.72, y + 0.6, -4.2 + dz)], 0.055, 5, 1)
            # the pushrod behind, the valve with its spring in front, the post that carries the rocker shaft
            pipe(p, "Detail", [(s * ROCK_X, y - 0.85, -3.0), (s * ROCK_X, y - 0.85, ROCK_Z - 0.3)], 0.17, 8, 1)
            spun(p, "Hardware", (s * ROCK_X, y - 0.85, -3.2), (s * ROCK_X, y - 0.85, -2.6), [(0, 0.38), (1, 0.3)], 10)
            spring(p, (s * ROCK_X, y + 0.85, -1.4), (s * ROCK_X, y + 0.85, ROCK_Z - 0.25), 0.4, 5, 0.12, "Red", "Detail")
            p.horn("Hardware", [(s * 5.4, y, -1.0), (s * 5.95, y, ROCK_Z - 0.1)], [0.42, 0.34], 8)
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 5.75, CYLS[0] - 1.3, ROCK_Z), (s * 5.75, CYLS[-1] + 1.3, ROCK_Z)], 0.24, 10, 1)
        # the exhaust manifold up to the bent stack at the back
        way = [(s * 5.9, 6.0, -1.9), (s * 6.25, 3.0, -1.75), (s * 6.25, -8.8, -1.6), (s * 6.25, -10.3, -0.4), (s * 6.25, -10.5, 2.5)]
        pipe(p, "Hardware", way, 0.5, 12, 5)
        for y in (CYLS[1], CYLS[3]):
            spun(p, "Accent", (s * 6.25, y - 0.2, -1.74), (s * 6.25, y + 0.2, -1.74), [(0, 0.64), (1, 0.64)], 12)
        spun(p, "Detail", (s * 6.2, -10.5, 2.0), (s * 6.2, -10.5, 6.2), [(0, 0.72), (0.06, 0.8), (0.94, 0.8), (1, 0.72)], 18)
        for z in (2.4, 3.4, 4.4, 5.4):
            spun(p, "Hardware", (s * 6.2, -10.5, z), (s * 6.2, -10.5, z + 0.3), [(0, 0.9), (1, 0.9)], 18)
        pipe(p, "Hardware", [(s * 6.2, -10.5, 6.0), (s * 6.2, -10.55, 7.4), (s * 6.3, -11.5, 8.7)], 0.55, 14, 5)
        spun(p, "Accent", (s * 6.29, -11.3, 8.45), (s * 6.32, -11.8, 9.1), [(0, 0.68), (1, 0.72)], 16)


def topside(p, b):
    """Over the belt: the deck, the radiator with its lamps and beacon, the fuel tank, the air cleaner and the mounting plate."""
    prism(p, "Primary", -5.6, 5.6, [(-13.6, 2.3), (12.6, 2.3), (13.4, 2.9), (-13.6, 2.9)])
    for s in (-1, 1):
        for y in (-11.5, -7.0, -2.5, 2.0, 6.5, 10.8):
            hexes(p, s * 5.55, s, y, 2.6, 0.01, 1, 0.2)
        stripes(p, wall(s, 5.62, -0.2, 2.6), 5.0, 0.5, 7, "Primary")
    # the radiator: a yellow tank with a slatted grille, a filler cap and two work lamps
    prism(p, "Primary", -4.6, 4.6, [(8.0, 2.9), (13.0, 2.9), (13.0, 6.6), (12.2, 7.4), (8.8, 7.4), (8.0, 6.6)])
    p.slab("Hardware", face((0, 13.0, 4.9), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-3.6, -1.7, 3.6, 1.7, 0.4), 0.25, 0.08)
    for k in range(9):
        x = -3.2 + 0.8 * k
        pipe(p, "Detail", [(x, 13.3, 3.4), (x, 13.3, 6.4)], 0.13, 6, 1)
    for s in (-1, 1):
        for k in range(5):  # side louvres
            side(
                p,
                "Hardware",
                s * 4.6,
                s,
                [(8.9 + k * 0.75, 3.6), (9.3 + k * 0.75, 3.6), (9.7 + k * 0.75, 6.2), (9.3 + k * 0.75, 6.2)],
                0.2,
                0.05,
            )
        spun(p, "Hardware", (s * 3.9, 12.8, 7.4), (s * 3.9, 13.6, 7.4), [(0, 0.55), (0.3, 0.8), (1, 0.85)], 16)
        spun(p, "Glow", (s * 3.9, 13.55, 7.4), (s * 3.9, 13.75, 7.4), [(0, 0.66), (1, 0.55)], 16)
        pipe(p, "Detail", [(s * 3.9, 13.75, 6.75), (s * 3.9, 13.75, 8.05)], 0.08, 5, 1)
        p.hose([(s * 3.6, 8.2, 5.8), (s * 4.3, 6.0, 6.6), (s * 3.4, 3.6, 5.6), (s * 3.0, 3.0, 3.0)], 0.4, "Hardware")
    spun(p, "Detail", (-2.6, 11.0, 7.3), (-2.6, 11.0, 8.1), [(0, 0.55), (0.5, 0.55), (0.6, 0.75), (1, 0.55)], 12)
    # the beacon in its cage
    spun(p, "Hardware", (1.2, 10.6, 7.3), (1.2, 10.6, 7.9), [(0, 1.05), (0.6, 1.0), (1, 0.85)], 18)
    spun(p, "Glow", (1.2, 10.6, 7.85), (1.2, 10.6, 9.35), [(0, 0.75), (0.6, 0.68), (0.85, 0.45), (1, 0.15)], 18)
    for k in range(4):
        a = TAU * k / 4 + 0.4
        d = Vector((math.cos(a), math.sin(a), 0))
        c = Vector((1.2, 10.6, 0))
        pipe(p, "Detail", [c + d * 0.95 + Vector((0, 0, 7.8)), c + d * 0.9 + Vector((0, 0, 9.0)), c + Vector((0, 0, 9.75))], 0.08, 5, 3)
    b.spots["beacon"] = [1.2, 10.6, 8.6]
    b.spots["lamps"] = [[s * 3.9, 13.9, 7.4] for s in (-1, 1)]
    # the red fuel tank across the back, strapped down
    spun(p, "Accent", (-5.3, -5.8, 5.0), (5.3, -5.8, 5.0), [(0, 1.3), (0.04, 2.0), (0.1, 2.15), (0.9, 2.15), (0.96, 2.0), (1, 1.3)], 30)
    for x in (-3.4, 3.4):
        spun(p, "Hardware", (x - 0.3, -5.8, 5.0), (x + 0.3, -5.8, 5.0), [(0, 2.28), (1, 2.28)], 30)
        p.slab("Hardware", frame((x, -5.8, 2.85), X, Y), box(-0.45, -1.6, 0.45, 1.6, 0.15), 0.5, 0.1)
    for s in (-1, 1):
        boltring(p, Vector((s * 5.32, -5.8, 5.0)), (0, s, 0), (0, 0, 1), 1.0, 6, 0.18)
        gauge(p, frame((s * 5.5, -5.8, 5.0), (0, s, 0), (0, 0, 1)), 0.62, "Hardware")
    spun(p, "Detail", (1.8, -5.8, 7.0), (1.8, -5.8, 7.8), [(0, 0.5), (0.5, 0.5), (0.6, 0.72), (1, 0.6)], 8)
    # air cleaner drum on its pipe, and a battery box with cables
    spun(p, "Secondary", (-4.6, 2.2, 5.3), (4.6, 2.2, 5.3), [(0, 0.9), (0.08, 1.45), (0.92, 1.45), (1, 0.9)], 24)
    for x in (-2.6, -1.3, 0, 1.3, 2.6):
        spun(p, "Detail", (x - 0.12, 2.2, 5.3), (x + 0.12, 2.2, 5.3), [(0, 1.56), (1, 1.56)], 24)
    for s in (-1, 1):
        spun(p, "Accent", (s * 4.5, 2.2, 5.3), (s * 5.5, 2.2, 5.3), [(0, 0.95), (0.4, 1.1), (1, 0.4)], 16)
        pipe(p, "Hardware", [(s * 2.4, 2.2, 4.0), (s * 2.4, 2.2, 2.8)], 0.55, 10, 1)
        side(p, "Hardware", s * 3.6, s, [(-12.6, 2.9), (-9.2, 2.9), (-9.2, 5.6), (-12.6, 5.6)], 1.5, 0.3)
        side(p, "Primary", s * 5.05, s, [(-12.2, 3.4), (-9.6, 3.4), (-9.6, 5.0), (-12.2, 5.0)], 0.2, 0.06)
        for y, ch in ((-11.7, "Red"), (-10.1, "Detail")):
            spun(p, ch, (s * 4.4, y, 5.55), (s * 4.4, y, 6.1), [(0, 0.28), (1, 0.22)], 8)
        p.hose([(s * 4.4, -11.7, 6.0), (s * 5.2, -10.0, 7.0), (s * 4.0, -8.4, 4.0), (s * 3.0, -8.0, 3.0)], 0.18, "Accent")
        # the four posts up to the mounting plate, with a brace
        for y in (-9.0, 6.6):
            pipe(p, "Primary", [(s * 5.0, y, 2.6), (s * 5.0, y, 8.3), (s * 4.4, y, 9.2)], 0.45, 8, 2)
            p.slab("Hardware", frame((s * 5.0, y, 2.85), X, Y), box(-0.7, -0.7, 0.7, 0.7, 0.2), 0.3, 0.08)
        pipe(p, "Hardware", [(s * 5.0, -8.8, 3.4), (s * 5.0, -0.8, 8.8), (s * 5.0, 6.4, 3.4)], 0.2, 6, 1)
    p.slab("Hardware", frame((0, -1.2, 9.0), X, Y), box(-5.6, -9.0, 5.6, 9.0, 1.2), 1.0, 0.18)
    for s in (-1, 1):
        stripes(p, wall(s, 5.62, -1.2, 9.5), 12.0, 0.7, 11, "Primary")


def rocker(q, s):
    """A rocker arm around its pivot: a forged beam with a roller end, an adjusting screw and a boss."""
    f = wall(s, ROCK_X - 0.28, 0, 0)
    beam = [
        (-1.12, -0.12),
        (-0.4, -0.34),
        (0.0, -0.52),
        (0.4, -0.34),
        (1.12, -0.3),
        (1.2, 0.12),
        (0.45, 0.3),
        (0.0, 0.52),
        (-0.45, 0.3),
        (-1.1, 0.34),
    ]
    q.slab("Detail", f, beam, 0.56, 0.12)
    xs(q, "Accent", s * (ROCK_X - 0.42), s * (ROCK_X + 0.55), 0, 0, [(0, 0.36), (0.75, 0.36), (1, 0.22)], 12)
    hexes(q, s * (ROCK_X + 0.55), s, 0, 0, 0.01, 1, 0.18)
    spun(q, "Hardware", (s * ROCK_X, -0.9, 0.2), (s * ROCK_X, -0.9, 0.85), [(0, 0.24), (0.5, 0.24), (0.55, 0.12), (1, 0.1)], 8)


def build():
    b = Remake("JunkTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    track_frame(p)
    engine(p)
    topside(p, b)
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", sprocket, (0, -Y0, ZC), R), ("roller1", idler, (0, Y0, ZC), R)]
    wheels += [(f"roller{2 + i}", road, (0, y, ROAD_Z), ROAD_R) for i, y in enumerate(ROAD_YS)]
    for name, make, at, _ in wheels:
        make(b.node(name, at, soft=0))
    rocks = []
    for s, tag in ((1, "r"), (-1, "l")):
        for i, y in enumerate(CYLS):
            name = f"rock{'a' if i % 2 == 0 else 'b'}{tag}{i}"
            rocker(b.node(name, (0, y, ROCK_Z), None, 0.04), s)
            rocks.append([name, i, s])
    chips(p, 150, 3, "Primary", 1.3)
    chips(p, 80, 4, "Secondary", 1.0)
    chips(p, 40, 5, "Accent", 1.1)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r in wheels]
    b.spots["rocks"] = rocks
    b.spots["ports"] = [[s * 6.2, y, -4.2] for s in (1, -1) for y in CYLS]
    b.spots["stacks"] = [[s * 6.3, -11.7, 9.2] for s in (-1, 1)]
    b.shine = dict(
        Primary=(0.3, 0.45),
        Secondary=(0.4, 0.45),
        Accent=(0.35, 0.5),
        Hardware=(0.45, 0.55),
        Detail=(0.85, 0.35),
        Rock=(0.6, 0.55),
        Red=(0.25, 0.4),
        Ivory=(0, 0.6),
    )
    return b
