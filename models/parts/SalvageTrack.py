"""Salvage track, "Tractor Tread". A junked hot-bulb farm crawler (the Lanz Bulldog kind): a blowlamp keeps the iron bulb on the
nose of its one big cylinder glowing, the flywheels turn, and the stack blows smoke rings. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#d8601c",
    Secondary="#2f7a68",
    Accent="#e6ab1e",
    Hardware="#2a2522",
    Detail="#aaa49a",
    Copper="#cc7038",
    Red="#c02a1e",
    Gold="#f2bc2c",
    Ivory="#efe6cf",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Ivory"))],
    "Accent": [("main", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller2": [("flywheel", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#9a9076"
SHADES = {"Glow": lit(GLOW, lambda at: ([(0.62, 0.1, 0.02), (1, 0.4, 0.06), (1, 0.8, 0.36)], flicker(at, 0.8)))}
PLAIN = 9000

# The belt: LINKS links of PITCH studs run around two end wheels, Y0 in front of and behind the middle, at height ZC.
PITCH, LINKS, R, Y0, ZC = 2.5, 42, 6.366, 16.25, -2.6
ROAD_R, ROAD_Y = 2.75, 4.7
ROAD_Z = ZC - R + 0.6 + ROAD_R
TOP_R = 1.5
TOP_Z = ZC + R - 0.6 - TOP_R
TOP_Y = 9.6
# the engine: its axis height, and where the flywheel shaft is
EZ, FLY_Y = 1.1, -7.3


def side(p, ch, x, out, pts, depth, chamfer=0.12):
    """A plate in the y, z plane whose back is at x and which grows towards `out` (1 or -1)."""
    flipped = [(y * out, z) for y, z in pts]
    if out < 0:
        flipped.reverse()
    p.slab(ch, frame((x, 0, 0), (0, out, 0), (0, 0, 1)), flipped, depth, chamfer)


def xs(p, ch, x0, x1, y, z, prof, sides=28):
    """A turned piece along x. prof: (part of the way, radius)."""
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.15):
    """A thick ring around the x axis."""
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    xs(p, ch, x0, x1, y, z, prof, sides)


def cyl(p, ch, x0, x1, y, z, r, sides=20, c=0.12):
    """A drum along x with cut edges."""
    t = min(0.45, c / abs(x1 - x0))
    xs(p, ch, x0, x1, y, z, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def hexes(p, x, out, y, z, r, n, size, turn=0.0, ch="Detail"):
    for i in range(n):
        a = TAU * i / n + turn
        c = (y + math.sin(a) * r, z + math.cos(a) * r)
        xs(p, ch, x, x + out * size * 1.2, c[0], c[1], [(0, size), (0.7, size), (1, size * 0.7)], 6)


def radial(p, ch, x0, x1, a, r0, r1, w0, w1):
    """A flat spoke in the y, z plane, from radius r0 to r1 at angle a (from +z towards +y)."""
    d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
    pts = [d * r0 + t * w0, d * r1 + t * w1, d * r1 - t * w1, d * r0 - t * w0]
    p.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (x0, x1)])


def link(q):
    """A track shoe: a plate with a tall grouser bar, two chain rails below and the pin that joins it to the next link."""
    h = PITCH / 2
    outline = [(-h + 0.09, 0.02), (h - 0.09, 0.02), (h - 0.14, 0.45), (-h + 0.14, 0.45)]
    for x0, x1 in ((-5.0, -1.7), (-1.6, 1.6), (1.7, 5.0)):
        q.loft("Hardware", FLAT, [[(x, y, z) for y, z in outline] for x in (x0, x1)])
    # the grouser, which bites the ground: a bright worn edge
    bar = [(-0.55, 0.4), (0.3, 0.4), (0.08, 1.0), (-0.3, 1.0)]
    q.loft("Hardware", FLAT, [[(x, y, z) for y, z in bar] for x in (-4.85, 4.85)])
    q.loft("Detail", FLAT, [[(x, y, z) for y, z in ((-0.3, 0.98), (0.08, 0.98), (0.03, 1.1), (-0.25, 1.1))] for x in (-4.8, 4.8)])
    for x in (-2.2, 2.2):  # the chain rails
        rail = [(-h + 0.25, -0.55), (h - 0.25, -0.55), (h - 0.05, -0.3), (h - 0.05, 0.1), (-h + 0.05, 0.1), (-h + 0.05, -0.3)]
        q.loft("Hardware", FLAT, [[(x + dx, y, z) for y, z in rail] for dx in (-0.32, 0.32)])
    cyl(q, "Hardware", -2.75, 2.75, h, -0.18, 0.34, 8, 0.08)
    for s in (-1, 1):
        cyl(q, "Detail", s * 2.7, s * 2.98, h, -0.18, 0.24, 8, 0.05)
        for x in (s * 3.4, s * 4.4):
            spun(q, "Detail", (x, 0.55, 0.42), (x, 0.55, 0.64), [(0, 0.2), (1, 0.13)], 6)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.0, [(-h + 0.09, -0.3), (h - 0.09, -0.3), (h - 0.14, 0.45), (-h + 0.14, 0.45)])
    slab(q, "Hardware", 4.85, [(-0.5, 0.4), (0.3, 0.4), (0.08, 1.1), (-0.3, 1.1)])
    for s in (-1, 1):
        slab(q, "Detail", 0.6, [(-0.3, 0.44), (0.9, 0.44), (0.8, 0.6), (-0.2, 0.6)], s * 4.3)


def sprocket(q):
    """The driving wheel at the back: a toothed ring on five cast spokes, the same on both faces."""
    rim(q, "Primary", -3.25, 3.25, 4.35, 5.45, sides=40)
    teeth = round(TAU * R / PITCH)
    for s in (-1, 1):
        rim(q, "Hardware", s * 3.05, s * 3.75, 4.75, 5.72, sides=40, c=0.12)
        for i in range(teeth):
            radial(q, "Detail", s * 3.2, s * 3.65, TAU * i / teeth, 5.5, 6.22, 0.55, 0.2)
        for i in range(5):
            a = TAU * i / 5
            radial(q, "Primary", s * 1.6, s * 2.7, a, 1.6, 4.5, 0.75, 1.15)
            radial(q, "Primary", s * 2.6, s * 3.05, a, 1.6, 4.5, 0.22, 0.35)
        hexes(q, s * 3.75, s, 0, 0, 5.15, 10, 0.24, TAU / 20)
        xs(q, "Accent", s * 2.4, s * 4.55, 0, 0, [(0, 2.2), (0.45, 2.2), (0.55, 1.55), (0.85, 1.4), (1, 0.9)], 24)
        hexes(q, s * 3.55, s, 0, 0, 1.82, 8, 0.2)
        hexes(q, s * 4.5, s, 0, 0, 0.01, 1, 0.5)
    cyl(q, "Hardware", -2.4, 2.4, 0, 0, 1.7)


def idler(q):
    """The front wheel: a plain flanged rim on a dished disc with round holes."""
    rim(q, "Primary", -3.25, 3.25, 4.45, 5.55, sides=40)
    for s in (-1, 1):
        rim(q, "Hardware", s * 2.95, s * 3.6, 4.9, 5.74, sides=40, c=0.12)
        rim(q, "Accent", s * 3.0, s * 3.4, 4.0, 4.6, sides=40)
        for i in range(6):
            a = TAU * i / 6 + 0.26
            radial(q, "Primary", s * 1.7, s * 2.6, a, 1.5, 4.55, 0.45, 0.8)
            rim(q, "Hardware", s * 2.1, s * 2.75, 0.45, 0.85, math.sin(a + TAU / 12) * 3.0, math.cos(a + TAU / 12) * 3.0, 14, 0.1)
        hexes(q, s * 3.55, s, 0, 0, 5.2, 12, 0.2)
        xs(q, "Primary", s * 2.2, s * 3.9, 0, 0, [(0, 1.9), (0.5, 1.85), (0.6, 1.3), (1, 1.1)], 22)
        xs(q, "Accent", s * 3.8, s * 4.55, 0, 0, [(0, 0.95), (0.6, 0.85), (1, 0.4)], 16)
        hexes(q, s * 3.85, s, 0, 0, 1.45, 6, 0.18)
    cyl(q, "Hardware", -2.3, 2.3, 0, 0, 1.6)


def road(q):
    """A bottom roller: two flanges on a drum."""
    for s in (-1, 1):
        cyl(q, "Hardware", s * 1.75, s * 3.1, 0, 0, ROAD_R, 30, 0.22)
        rim(q, "Primary", s * 3.0, s * 3.45, 1.5, 2.25, sides=28, c=0.1)
        hexes(q, s * 3.4, s, 0, 0, 1.88, 6, 0.21)
        xs(q, "Accent", s * 3.0, s * 4.2, 0, 0, [(0, 1.05), (0.5, 1.0), (0.6, 0.7), (1, 0.45)], 16)
        radial(q, "Detail", s * 4.1, s * 4.3, 0.4, -0.6, 0.6, 0.13, 0.13)  # a grease nipple bar, which shows the turning
    cyl(q, "Detail", -1.8, 1.8, 0, 0, 1.3)


def carrier(q):
    """The small roller that holds up the top run."""
    for s in (-1, 1):
        cyl(q, "Hardware", s * 1.6, s * 3.0, 0, 0, TOP_R, 24, 0.18)
        xs(q, "Accent", s * 2.9, s * 3.6, 0, 0, [(0, 0.7), (0.6, 0.6), (1, 0.35)], 14)
        hexes(q, s * 3.0, s, 0, 0, 0.98, 4, 0.16)
    cyl(q, "Detail", -1.7, 1.7, 0, 0, 0.7)


def flywheels(q):
    """Two heavy flywheels with curved spokes and a counterweight, on one shaft through the crankcase."""
    for s in (-1, 1):
        rim(q, "Red", s * 3.55, s * 4.75, 1.45, 2.05, sides=36, c=0.18)
        rim(q, "Detail", s * 4.72, s * 4.9, 1.56, 1.82, sides=36, c=0.05)
        for i in range(5):
            a = TAU * i / 5
            radial(q, "Red", s * 3.9, s * 4.45, a, 0.5, 1.55, 0.2, 0.3)
        radial(q, "Hardware", s * 3.75, s * 4.6, 0.63, 0.6, 1.5, 0.3, 0.7)
        xs(q, "Accent", s * 3.7, s * 5.2, 0, 0, [(0, 0.65), (0.65, 0.6), (0.7, 0.34), (1, 0.3)], 14)
    cyl(q, "Detail", -3.6, 3.6, 0, 0, 0.32, 10)


def frame_and_springs(p):
    """The roller frame on both sides: a box beam with bearing blocks, the big recoil spring and the braces."""
    for s in (-1, 1):
        beam = [(-12.0, -4.9), (10.0, -4.9), (11.6, -3.9), (11.6, -2.0), (9.0, -0.9), (-10.0, -0.9), (-12.6, -2.6), (-12.6, -4.3)]
        side(p, "Primary", s * 4.15, s, beam, 0.95, 0.22)
        side(p, "Secondary", s * 5.05, s, [(-9.6, -4.3), (-2.2, -4.3), (-1.4, -3.2), (-1.4, -1.5), (-8.8, -1.5), (-9.6, -2.6)], 0.35, 0.1)
        for y, z in ((-8.8, -3.8), (-6.6, -3.8), (-4.4, -3.8), (-2.4, -3.8), (-8.2, -2.0), (-5.4, -2.0), (-2.4, -2.0)):
            hexes(p, s * 5.35, s, y, z, 0.01, 1, 0.24)
        # a riveted repair strap over a crack
        side(p, "Accent", s * 5.05, s, [(0.0, -4.5), (1.3, -4.5), (2.6, -1.3), (1.3, -1.3)], 0.22, 0.07)
        for k in range(4):
            hexes(p, s * 5.25, s, 0.75 + k * 0.38, -4.1 + k * 0.85, 0.01, 1, 0.17)
        # lightening holes with a raised lip
        for y in (4.6, 7.8):
            rim(p, "Hardware", s * 4.9, s * 5.35, 0.62, 1.05, y, -2.9, 18, 0.1)
        # end bearings: clamps around the axles of the big wheels
        for y, z0 in ((-Y0, -2.6), (Y0, -3.0)):
            back = -1 if y < 0 else 1
            arm = [(y - back * 4.6, z0 - 1.3), (y, ZC - 1.0), (y + back * 0.9, ZC), (y, ZC + 1.0), (y - back * 4.6, z0 + 1.0)]
            if back < 0:
                arm.reverse()
            side(p, "Hardware", s * 4.55, s, arm, 0.5, 0.12)
        # the recoil spring that keeps the belt tight, on top of the beam in front
        spring(p, (s * 5.6, 3.6, -1.7), (s * 5.6, 11.6, -1.9), 0.62, 7, 0.22, "Accent", "Detail")
        cyl(p, "Hardware", s * 4.6, s * 6.3, 3.3, -1.7, 0.8, 14)
        spun(p, "Detail", (s * 5.6, 11.5, -1.9), (s * 4.6, 14.4, -2.4), [(0, 0.45), (0.7, 0.45), (0.72, 0.65), (1, 0.65)], 12)
        # roller brackets
        for y in (-ROAD_Y, ROAD_Y):
            side(p, "Hardware", s * 4.25, s, [(y - 1.3, -4.8), (y - 0.7, ROAD_Z - 0.3), (y + 0.7, ROAD_Z - 0.3), (y + 1.3, -4.8)], 0.45)
            cyl(p, "Hardware", s * 3.9, s * 4.75, y, ROAD_Z, 0.75, 14)
    for y in (-2.0, 1.6):  # cross members through the belt
        cyl(p, "Hardware", -4.2, 4.2, y, -2.4, 0.8, 16)
        for s in (-1, 1):
            rim(p, "Detail", s * 3.55, s * 3.85, 0.75, 1.1, y, -2.4, 16, 0.08)
    # the post of the carrier roller
    cyl(p, "Detail", -1.5, 1.5, TOP_Y, TOP_Z, 0.4, 10)
    spun(p, "Hardware", (0, TOP_Y, -0.9), (0, TOP_Y, TOP_Z - 0.2), [(0, 0.95), (0.3, 0.7), (1, 0.6)], 14)
    for s in (-1, 1):
        pipe(p, "Hardware", [(s * 4.5, TOP_Y, -1.4), (s * 2.5, TOP_Y, -1.0), (0, TOP_Y, -0.9)], 0.45, 8, 1)


def deck(p):
    """The patched fender over the belt, on arms outside of it, and the mounting plate on two stout posts."""
    z = 5.05
    run = [(-18.6, 3.9), (-17.0, z), (14.6, z), (16.8, 4.2), (18.4, 2.4)]
    for x0, x1, ch in ((-6.3, -2.1, "Primary"), (-2.05, 2.05, "Secondary"), (2.1, 6.3, "Primary")):
        rings = [[(x, y, h) for x, h in ((x0, at), (x1, at), (x1, at + 0.4), (x0, at + 0.4))] for y, at in run]
        p.loft(ch, FLAT, rings)
    for s in (-1, 1):
        pipe(p, "Accent", [(s * 6.3, y, h + 0.25) for y, h in run], 0.28, 8, 1)
        for y in range(-15, 15, 3):
            spun(p, "Detail", (s * 5.6, y, z + 0.35), (s * 5.6, y, z + 0.6), [(0, 0.22), (1, 0.14)], 6)
        # arms from the beam up to the fender
        for y in (-8.0, 9.4):
            pipe(p, "Hardware", [(s * 4.9, y, -1.8), (s * 6.0, y, -1.2), (s * 6.1, y, 2.5), (s * 5.6, y, 5.1)], 0.5, 8, 3)
            cyl(p, "Accent", s * 4.7, s * 5.7, y, -1.8, 0.8, 12)
            hexes(p, s * 5.7, s, y, -1.8, 0.01, 1, 0.42)
        # mud flap at the back with warning stripes
        stripes(p, face((s * 3.9, -18.75, 3.4), (1, 0, 0), (0, 0.6, 1), (0, -1, 0)), 3.6, 1.2, 5, "Gold")
    # mounting plate
    for x0, x1 in ((-6.0, 6.0),):
        p.loft(
            "Hardware", FLAT, [poly_at(zz, box(x0, -7.0 + d, x1, 3.6 - d, 1.1)) for zz, d in ((8.85, 0.2), (9.1, 0), (9.8, 0), (10.0, 0.2))]
        )
    for s in (-1, 1):
        stripes(p, face((s * 6.02, -1.7, 9.45), (0, s, 0), (0, 0, 1), (s, 0, 0)), 8.0, 0.75, 9, "Gold")
    for x in (-5.0, -1.7, 1.7, 5.0):
        for y in (-6.0, 2.6):
            spun(p, "Detail", (x, y, 8.95), (x, y, 8.6), [(0, 0.38), (1, 0.38)], 6)
    for s in (-1, 1):
        side(p, "Primary", s * 3.3, s, [(-7.0 + 0.6, 5.4), (2.6, 5.4), (1.4, 8.9), (-5.2, 8.9)], 0.8, 0.18)
        rim(p, "Secondary", s * 4.0, s * 4.5, 0.6, 1.05, -2.0, 7.1, 16, 0.08)
        for y in (-4.6, 0.6):
            hexes(p, s * 4.1, s, y, 6.1, 0.01, 1, 0.3)


def engine(p, b):
    """The heart, in the open middle of the belt where both sides see it: one big lying cylinder with cooling fins, the glowing
    hot bulb on its nose and the blowlamp that heats it. The exhaust leaves sideways and climbs past the belt to the stack."""
    z = EZ
    # crankcase around the flywheel shaft, on two feet
    p.loft("Secondary", FLAT, [[(x, y, h) for x, h in box(-2.3, z - 1.9, 2.3, z + 1.7, 0.8)] for y in (-8.9, -4.8)])
    for y in (-8.9, -4.8):
        p.loft("Hardware", FLAT, [[(x, yy, h) for x, h in box(-2.45, z - 1.95, 2.45, z + 1.85, 0.85)] for yy in (y - 0.22, y + 0.22)])
    for s in (-1, 1):
        label(p, face((s * 2.33, -5.9, z + 0.2), (0, s, 0), (0, 0, 1), (s, 0, 0)), 1.4, 1.4, "Gold", 3, 4)
        cyl(p, "Hardware", s * 2.2, s * 3.5, FLY_Y, z, 0.85, 14)
    # finned cylinder
    spun(p, "Hardware", (0, -4.8, z), (0, 0.6, z), [(0, 1.3), (1, 1.3)], 24)
    for i in range(8):
        y = -4.35 + i * 0.6
        spun(p, "Primary" if i % 2 else "Red", (0, y, z), (0, y + 0.3, z), [(0, 1.55), (0.3, 1.95), (0.7, 1.95), (1, 1.55)], 28)
    for x in (-1.2, 1.2):
        pipe(p, "Detail", [(x, -4.6, z + 1.45), (x, 0.6, z + 1.45)], 0.16, 6, 1)
    spun(p, "Gold", (0, 0.6, z), (0, 1.5, z), [(0, 1.8), (0.15, 2.0), (0.85, 2.0), (1, 1.6)], 10)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        spun(
            p,
            "Detail",
            (math.cos(a) * 1.65, 1.4, z + math.sin(a) * 1.65),
            (math.cos(a) * 1.65, 1.75, z + math.sin(a) * 1.65),
            [(0, 0.2), (1, 0.16)],
            6,
        )
    # the hot bulb: an iron ball that glows through, in a guard of six bars
    spun(p, "Glow", (0, 1.5, z), (0, 5.6, z), [(0, 0.9), (0.12, 1.3), (0.38, 1.85), (0.62, 1.82), (0.85, 1.35), (1, 0.45)], 28)
    for y, r in ((2.1, 1.66), (3.6, 1.93), (5.0, 1.55)):
        spun(p, "Hardware", (0, y - 0.12, z), (0, y + 0.12, z), [(0, r - 0.05), (0.3, r + 0.1), (0.7, r + 0.1), (1, r - 0.05)], 28)
    for i in range(6):
        e = Vector((math.cos(TAU * i / 6 + 0.52), 0, math.sin(TAU * i / 6 + 0.52)))
        pts = [Vector((0, y, z)) + e * r for y, r in ((1.6, 1.6), (2.5, 2.0), (3.8, 2.03), (5.1, 1.62), (5.9, 0.5))]
        pipe(p, "Hardware", pts, 0.13, 6, 3)
    spun(p, "Gold", (0, 5.6, z), (0, 6.3, z), [(0, 0.6), (0.6, 0.6), (1, 0.3)], 10)
    b.spots["bulb"] = [0, 3.6, z]
    # the blowlamp: a brass tank with a pump and a burner that points back at the bulb
    spun(p, "Copper", (0, 8.4, -0.85), (0, 8.4, 1.0), [(0, 0.85), (0.1, 1.05), (0.85, 1.05), (1, 0.5)], 20)
    spun(p, "Gold", (0, 8.4, 1.0), (0, 8.4, 1.7), [(0, 0.3), (0.6, 0.3), (0.62, 0.48), (1, 0.4)], 10)
    nozzle, aim = (0, 6.95, 0.35), (0, 6.0, 0.6)
    pipe(p, "Copper", [(0, 8.4, 0.9), (0, 7.9, 0.45), nozzle], 0.24, 8, 3)
    spun(p, "Hardware", (0, 7.2, 0.3), (0, 6.65, 0.43), [(0, 0.42), (0.8, 0.5), (1, 0.4)], 12)
    b.spots["flame"], b.spots["aim"] = [0, 6.65, 0.43], list(aim)
    # exhaust: one pipe out of each side of the cylinder's back end, past the belt and along the deck to the stack
    for x, ch, r in ((1, "Hardware", 0.45), (-1, "Copper", 0.34)):
        way = [
            (x * 0.9, -3.4, z + 0.8),
            (x * 4.0, -3.6, z + 1.5),
            (x * 6.45, -3.0, 3.6),
            (x * 6.5, -1.4, 5.9),
            (x * 6.2, 4.0, 6.3),
            (x * 4.6, 10.6, 6.5),
            (x * 0.9, 11.9, 6.3),
        ]
        pipe(p, ch, way, r, 10, 5)
        spun(p, "Accent", (x * 4.1, -3.55, z + 1.55), (x * 4.6, -3.5, z + 1.8), [(0, r + 0.25), (1, r + 0.25)], 12)
        for y in (0.6, 7.0):
            at = x * (6.45 if y < 5 else 5.6)
            spun(
                p,
                "Accent",
                (at, y - 0.25, 6.2 if y < 5 else 6.4),
                (at - x * 0.05 * (y > 5), y + 0.25, 6.2 if y < 5 else 6.42),
                [(0, r + 0.2), (1, r + 0.2)],
                12,
            )


def topside(p, b):
    """On the fender: the water hopper that cools the cylinder, and the stack."""
    p.loft(
        "Secondary",
        FLAT,
        [poly_at(zz, box(-2.7 + d, 4.6 + d, 2.7 - d, 9.6 - d, 0.9)) for zz, d in ((5.4, 0.15), (5.7, 0), (8.0, 0), (8.5, 0.45))],
    )
    for y in (5.6, 7.1, 8.6):
        for s in (-1, 1):
            side(p, "Primary", s * 2.68, s, [(y - 0.28, 5.7), (y + 0.28, 5.7), (y + 0.28, 7.9), (y - 0.28, 7.9)], 0.24, 0.07)
    for zz in (5.75, 7.75):
        p.loft("Hardware", FLAT, [poly_at(h, box(-2.82, 4.48, 2.82, 9.72, 0.95)) for h in (zz, zz + 0.3)])
    spun(p, "Gold", (0, 6.3, 8.4), (0, 6.3, 9.4), [(0, 0.9), (0.4, 0.7), (0.45, 1.05), (0.75, 1.05), (1, 0.5)], 16)
    gauge(p, face((0, 9.66, 7.0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0.85, "Gold", turn=2.0)
    # the stack, with a spark catcher ring
    spun(p, "Hardware", (0, 11.9, 5.4), (0, 11.9, 7.0), [(0, 1.15), (0.2, 0.95), (1, 0.85)], 16)
    spun(p, "Secondary", (0, 11.9, 7.0), (0, 11.9, 10.0), [(0, 0.85), (0.4, 0.75), (0.7, 0.95), (0.85, 1.25), (1, 1.25)], 22)
    for zz, r in ((7.2, 1.0), (8.7, 1.0), (9.75, 1.36)):
        spun(p, "Accent", (0, 11.9, zz), (0, 11.9, zz + 0.22), [(0, r), (1, r)], 22)
    spun(p, "Hardware", (0, 11.9, 9.93), (0, 11.9, 9.99), [(0, 0.9), (1, 0.9)], 18)
    b.spots["stack"] = [0, 11.9, 10.0]


def rear(p, b):
    """A red fuel drum in two straps, the iron pan seat on its leaf spring, levers, and two work lamps."""
    cyl(p, "Red", -3.9, 3.9, -12.2, 7.1, 1.55, 28, 0.35)
    for x in (-2.6, 0, 2.6):
        rim(p, "Ivory" if x == 0 else "Hardware", x - 0.22, x + 0.22, 1.45, 1.68, -12.2, 7.1, 28, 0.05)
    for s in (-1, 1):
        side(p, "Hardware", s * 2.3, s, [(-13.9, 5.4), (-10.5, 5.4), (-11.2, 6.2), (-13.2, 6.2)], 0.55)
    spun(p, "Gold", (2.0, -12.2, 8.5), (2.0, -12.2, 9.1), [(0, 0.45), (0.5, 0.45), (0.55, 0.62), (1, 0.55)], 10)
    pipe(p, "Copper", [(-3.8, -12.2, 6.2), (-4.5, -9.0, 6.0), (-4.4, 1.0, 5.8), (-3.0, 4.6, 6.4)], 0.22, 8, 4)
    # the seat
    pipe(p, "Hardware", [(0, -13.8, 5.4), (0, -15.4, 6.5), (0, -17.0, 7.3)], 0.35, 8, 3)
    pan = [(math.cos(TAU * i / 14) * 2.0, -17.6 + math.sin(TAU * i / 14) * 1.6) for i in range(14)]
    p.loft("Accent", FLAT, [[(x, y, h + 0.05 * x * x) for x, y in pan] for h in (7.3, 7.65)])
    pipe(
        p,
        "Accent",
        [(x, -17.6 - math.cos(a) * 1.6, 8.0 + 0.9 * math.cos(a)) for a, x in ((-1.2, -1.9), (-0.6, -1.2), (0, 0), (0.6, 1.2), (1.2, 1.9))],
        0.34,
        8,
        4,
    )
    for x in (-0.8, 0, 0.8):
        spun(p, "Hardware", (x, -17.4, 7.6), (x, -17.4, 7.75), [(0, 0.22), (1, 0.18)], 8)
    for x, lean in ((-4.6, -0.7), (-3.5, 0.5)):  # steering levers
        pipe(p, "Detail", [(x, -8.6, 5.4), (x, -8.6 + lean * 0.4, 7.0), (x, -8.6 + lean, 8.6)], 0.2, 8, 3)
        spun(p, "Red", (x, -8.6 + lean, 8.5), (x, -8.6 + lean * 1.2, 9.4), [(0, 0.25), (0.3, 0.42), (0.85, 0.42), (1, 0.2)], 10)
    gauge(p, face((4.2, -7.8, 7.3), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 1.15, "Gold", turn=1.1)
    pipe(p, "Hardware", [(4.0, -7.8, 5.4), (4.0, -7.8, 6.4)], 0.3, 8, 1)
    for s in (-1, 1):  # work lamps
        y = 14.6
        pipe(p, "Hardware", [(s * 5.2, y - 1.0, 5.4), (s * 5.4, y - 0.4, 6.6), (s * 5.4, y, 7.3)], 0.26, 8, 3)
        spun(p, "Primary", (s * 5.4, y - 0.7, 7.4), (s * 5.4, y + 0.8, 7.4), [(0, 0.35), (0.3, 0.9), (0.7, 1.15), (1, 1.15)], 20)
        spun(p, "Detail", (s * 5.4, y + 0.75, 7.4), (s * 5.4, y + 1.0, 7.4), [(0, 1.28), (0.5, 1.28), (1, 1.1)], 20)
        spun(p, "Glow", (s * 5.4, y + 0.9, 7.4), (s * 5.4, y + 1.14, 7.4), [(0, 0.85), (1, 0.5)], 18)
    b.spots["lamps"] = [[s * 5.4, 15.8, 7.4] for s in (-1, 1)]


def build():
    b = Remake("SalvageTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    frame_and_springs(p)
    deck(p)
    engine(p, b)
    topside(p, b)
    rear(p, b)
    belt(b, LINKS, link, plain_link)
    for name, make, at in (
        ("roller0", sprocket, (0, -Y0, ZC)),
        ("roller1", idler, (0, Y0, ZC)),
        ("roller2", road, (0, -ROAD_Y, ROAD_Z)),
        ("roller3", road, (0, ROAD_Y, ROAD_Z)),
        ("roller4", carrier, (0, TOP_Y, TOP_Z)),
        ("flywheel", flywheels, (0, FLY_Y, EZ)),
    ):
        make(b.node(name, at, soft=0))
    chips(p, 140, 3, "Primary", 1.2)
    chips(p, 70, 4, "Secondary", 1.1)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [["roller0", R], ["roller1", R], ["roller2", ROAD_R], ["roller3", ROAD_R], ["roller4", TOP_R]]
    b.shine = dict(
        Primary=(0.25, 0.45),
        Secondary=(0.25, 0.5),
        Accent=(0.45, 0.4),
        Hardware=(0.6, 0.45),
        Detail=(0.85, 0.32),
        Copper=(0.95, 0.28),
        Red=(0.25, 0.38),
        Gold=(0.3, 0.45),
        Ivory=(0, 0.5),
    )
    return b
