"""Military track, "Tank Tread". The running gear of a main battle tank (the Leopard 2 and M1 Abrams kind): double-pin links with
rubber pads, five paired road wheels on torsion arms, heavy skirt armor, and a gas turbine whose blue fire shows in a round port on
each side. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#6f8030",
    Secondary="#c8a058",
    Accent="#e2681c",
    Hardware="#262624",
    Detail="#b2b0a6",
    Red="#b8281e",
    Ivory="#e8e4d4",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Ivory", "Accent", "Red"))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#9a969a"
JETS, TURBINE = [(1, 0.4, 0.08), (1, 0.7, 0.3)], [(0.02, 0.16, 0.5), (0.06, 0.5, 0.95), (0.6, 0.9, 1)]
SHADES = {"Glow": lit(GLOW, lambda at: (JETS if abs(at.y) > 12 else TURBINE, flicker(at, 0.9)))}
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.5, 41, 4.775, 18.125, -4.3
ROAD_R = 2.65
ROAD_Z = ZC - R + 0.5 + ROAD_R
ROAD_YS = (-11.0, -5.5, 0.0, 5.5, 11.0)
# the turbine port: its middle and size
PORT_Y, PORT_Z, PORT_R = -1.0, 4.55, 2.45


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
    """A double-pin tank link: two rubber pads outside, a guide horn inside and end connectors with their wedge bolts."""
    h = PITCH / 2
    prism(q, "Hardware", -4.3, 4.3, [(-h + 0.3, -0.3), (h - 0.3, -0.3), (h - 0.1, 0.0), (h - 0.1, 0.25), (-h + 0.1, 0.25), (-h + 0.1, 0.0)])
    for x0, x1 in ((-4.15, -0.45), (0.45, 4.15)):
        prism(q, "Hardware", x0, x1, [(-h + 0.22, 0.22), (h - 0.22, 0.22), (h - 0.45, 0.82), (-h + 0.45, 0.82)])
        prism(q, "Detail", x0 + 0.25, x1 - 0.25, [(-0.18, 0.8), (0.18, 0.8), (0.12, 0.9), (-0.12, 0.9)])
    for s in (-1, 1):  # rubber path for the wheels, and the end connector that holds two pins
        prism(q, "Hardware", s * 0.75, s * 3.2, [(-h + 0.35, -0.5), (h - 0.35, -0.5), (h - 0.3, -0.25), (-h + 0.3, -0.25)])
        prism(
            q,
            "Detail",
            s * 4.3,
            s * 5.0,
            [(h - 0.75, -0.42), (h + 0.55, -0.42), (h + 0.75, 0.0), (h + 0.55, 0.42), (h - 0.75, 0.42), (h - 0.95, 0.0)],
        )
        spun(q, "Detail", (s * 5.0, h - 0.1, 0.0), (s * 5.22, h - 0.1, 0.0), [(0, 0.24), (1, 0.16)], 6)
    q.loft(
        "Detail",
        FLAT,
        [[(x, y, z) for x, y in box(-0.28 * k, -0.6 * k, 0.28 * k, 0.6 * k, 0.1 * k)] for z, k in ((-0.25, 1.0), (-0.6, 0.55))],
    )


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.3, [(-h + 0.1, -0.35), (h - 0.1, -0.35), (h - 0.1, 0.25), (-h + 0.1, 0.25)])
    for s in (-1, 1):
        slab(q, "Hardware", 1.85, [(-h + 0.22, 0.22), (h - 0.22, 0.22), (h - 0.45, 0.85), (-h + 0.45, 0.85)], s * 2.3)
        slab(q, "Detail", 0.35, [(h - 0.85, -0.42), (h + 0.65, -0.42), (h + 0.65, 0.42), (h - 0.85, 0.42)], s * 4.65)


def sprocket(q):
    """Two toothed rings bolted to a domed final drive, at the back."""
    w = R - 0.55
    cyl(q, "Hardware", -3.2, 3.2, 0, 0, 2.6)
    teeth = round(TAU * R / PITCH)
    for s in (-1, 1):
        rim(q, "Primary", s * 2.9, s * 3.75, 2.4, w - 0.35, sides=36)
        rim(q, "Detail", s * 3.2, s * 3.8, w - 0.8, w, sides=36, c=0.1)
        for i in range(teeth):
            radial(q, "Detail", s * 3.3, s * 3.75, TAU * i / teeth, w - 0.2, R - 0.05, 0.42, 0.14)
        for i in range(6):
            a = TAU * i / 6 + 0.25
            rim(q, "Hardware", s * 3.5, s * 3.9, 0.3, 0.62, math.sin(a) * 2.75, math.cos(a) * 2.75, 12, 0.08)
        xs(q, "Secondary", s * 3.5, s * 4.95, 0, 0, [(0, 2.1), (0.45, 1.95), (0.75, 1.35), (1, 0.55)], 24)
        hexes(q, s * 4.0, s, 0, 0, 1.6, 10, 0.19)
        radial(q, "Accent", s * 4.7, s * 5.05, 0.6, -0.55, 0.55, 0.14, 0.14)


def idler(q):
    """The front idler: a spoked double wheel with a steel rim."""
    w = R - 0.55
    for s in (-1, 1):
        rim(q, "Detail", s * 0.8, s * 3.4, w - 0.55, w, sides=36)
        rim(q, "Primary", s * 2.6, s * 3.55, w - 1.0, w - 0.4, sides=36, c=0.1)
        for i in range(8):
            radial(q, "Primary", s * 2.7, s * 3.3, TAU * i / 8, 1.0, w - 0.7, 0.28, 0.45)
        xs(q, "Secondary", s * 2.5, s * 4.6, 0, 0, [(0, 1.5), (0.55, 1.45), (0.7, 0.95), (1, 0.6)], 20)
        hexes(q, s * 3.7, s, 0, 0, 1.15, 8, 0.15)
    cyl(q, "Hardware", -1.0, 1.0, 0, 0, 1.2)


def road(q):
    """A pair of road wheels: fat rubber tyres on dished discs with a ring of bolts."""
    for s in (-1, 1):
        x0 = 0.75
        xs(q, "Hardware", s * x0, s * 3.5, 0, 0, [(0, ROAD_R - 0.3), (0.12, ROAD_R), (0.88, ROAD_R), (1, ROAD_R - 0.3)], 32)
        rim(q, "Secondary", s * 3.3, s * 3.72, 1.55, 1.98, sides=28, c=0.1)
        xs(q, "Primary", s * 3.4, s * 3.62, 0, 0, [(0, 1.62), (1, 1.6)], 28)
        hexes(q, s * 3.6, s, 0, 0, 1.25, 8, 0.17)
        xs(q, "Secondary", s * 3.55, s * 4.55, 0, 0, [(0, 0.85), (0.55, 0.8), (0.7, 0.5), (1, 0.3)], 14)
        for i in range(5):
            a = TAU * i / 5 + 0.5
            xs(q, "Hardware", s * 3.6, s * 3.68, math.sin(a) * 2.15, math.cos(a) * 2.15, [(0, 0.16), (1, 0.16)], 6)
    cyl(q, "Detail", -0.8, 0.8, 0, 0, 0.9)


def chassis(p):
    """The lower hull inside the belt: the torsion arms, dampers and the mounts of the two end wheels."""
    prism(p, "Hardware", -0.55, 0.55, [(-17.0, -3.9), (-14.0, -2.2), (15.0, -2.2), (17.5, -3.9), (13.0, -4.6), (-13.0, -4.6)])
    for y in ROAD_YS:
        # the swing arm from its torsion bar down to the wheel, on both outer sides
        for s in (-1, 1):
            a, c = (y + 2.6, -2.15), (y, ROAD_Z)
            d = Vector((c[0] - a[0], c[1] - a[1])).normalized()
            n = Vector((-d.y, d.x))
            pts = [
                (a[0] + n.x * 0.8, a[1] + n.y * 0.8),
                (a[0] - n.x * 0.8, a[1] - n.y * 0.8),
                (c[0] - n.x * 0.5, c[1] - n.y * 0.5),
                (c[0] + n.x * 0.5, c[1] + n.y * 0.5),
            ]
            side(p, "Primary", s * 4.6, s, pts, 0.4, 0.08)
            cyl(p, "Secondary", s * 4.4, s * 5.3, a[0], a[1], 0.85, 14)
            hexes(p, s * 5.3, s, a[0], a[1], 0.01, 1, 0.4)
        cyl(p, "Hardware", -4.9, 4.9, y + 2.6, -2.15, 0.4, 10)
        cyl(p, "Detail", -4.9, 4.9, y, ROAD_Z, 0.35, 10)
    for y in (-Y0, Y0):
        back = -1 if y < 0 else 1
        cyl(p, "Detail", -4.0, 4.0, y, ZC, 0.45, 10)
        for s in (-1, 1):
            arm = [(y - back * 4.2, -2.6), (y, ZC - 0.7), (y + back * 0.7, ZC), (y, ZC + 0.7), (y - back * 4.2, -1.0)]
            if back < 0:
                arm.reverse()
            side(p, "Hardware", s * 0.6, s, arm, 0.5, 0.1)
    for s in (-1, 1):  # dampers on the first and last wheel
        for y, k in ((ROAD_YS[0], 1), (ROAD_YS[-1], -1)):
            p.piston((s * 5.0, y + k * 0.6, ROAD_Z + 0.8), (s * 5.2, y + k * 3.4, -0.6), 0.42, 0.45)


def skirts(p):
    """The armor on the flanks: thick angled blocks in front, thinner plates with lifting eyes behind, over the upper run."""
    for s in (-1, 1):
        # the hanger rail
        prism(p, "Hardware", s * 5.35, s * 5.9, [(-18.5, 1.6), (19.0, 1.6), (19.0, 2.3), (-18.5, 2.3)])
        # heavy blocks at the front
        for i, y in enumerate((4.2, 9.3, 14.4)):
            block = [(y, -3.0), (y + 0.7, -3.6), (y + 4.0, -3.6), (y + 4.8, -2.6), (y + 4.8, 2.0), (y, 2.0)]
            side(p, "Primary", s * 5.6, s, block, 1.05, 0.34)
            side(
                p,
                "Secondary" if i == 1 else "Primary",
                s * 6.6,
                s,
                [(y + 0.7, -2.4), (y + 4.1, -2.4), (y + 4.1, 0.9), (y + 0.7, 0.9)],
                0.32,
                0.12,
            )
            for yy in (y + 1.0, y + 3.8):
                hexes(p, s * 6.9, s, yy, -2.0, 0.01, 1, 0.27)
                hexes(p, s * 6.9, s, yy, 0.5, 0.01, 1, 0.27)
            pipe(
                p,
                "Detail",
                [(s * 6.45, y + 1.5, 1.45), (s * 6.95, y + 1.8, 1.75), (s * 6.95, y + 3.0, 1.75), (s * 6.45, y + 3.3, 1.45)],
                0.16,
                6,
                3,
            )
        # lighter plates behind, hanging on hinges
        for i, y in ((0, -16.2), (2, -6.0), (3, -0.9)):  # the second plate is off, for work on the suspension
            plate = [(y, -1.3), (y + 1.0, -2.5), (y + 3.9, -2.5), (y + 4.9, -1.3), (y + 4.9, 1.6), (y, 1.6)]
            side(p, "Secondary" if i == 2 else "Primary", s * 5.7, s, plate, 0.45, 0.13)
            side(p, "Hardware", s * 6.12, s, [(y + 0.5, -0.7), (y + 4.4, -0.7), (y + 4.4, -0.2), (y + 0.5, -0.2)], 0.14, 0.04)
            for yy in (y + 1.1, y + 3.8):
                cyl(p, "Detail", s * 5.9, s * 6.45, yy, 1.45, 0.3, 8, 0.05)
                hexes(p, s * 6.1, s, yy, -1.6, 0.01, 1, 0.22)
        suspension(p, s)
        stowage_box(p, s)
        spare_links(p, s)
        stripes(p, wall(s, 7.0, 16.6, -1.2), 2.8, 1.2, 5, "Accent")
        # front and rear mud guards
        prism(p, "Primary", s * 1.6, s * 6.3, [(19.2, 2.3), (21.6, 1.7), (23.3, -0.2), (22.8, -0.4), (21.2, 1.0), (19.2, 1.5)])
        prism(p, "Hardware", s * 2.0, s * 6.0, [(-19.0, 2.2), (-22.6, 1.4), (-23.7, -1.8), (-23.3, -1.9), (-22.2, 0.8), (-19.0, 1.5)])


def suspension(p, s):
    """What shows where a skirt plate is off: two coil springs on their dampers, from the hull rail down to the swing arms."""
    for y, lean in ((-9.9, -0.5), (-7.4, 0.5)):
        top, foot = Vector((s * 6.0, y, 1.55)), Vector((s * 5.75, y + lean, -3.0))
        coil(p, "Red", foot.lerp(top, 0.14), foot.lerp(top, 0.86), 0.78, 5, 0.22, 8, 14)
        pipe(p, "Detail", [foot, top], 0.3, 10, 1)
        for c in (top, foot):
            spun(
                p,
                "Secondary",
                c - Vector((s * 0.6, 0, 0)),
                c + Vector((s * 0.55, 0, 0)),
                [(0, 0.55), (0.3, 0.75), (0.8, 0.7), (1, 0.4)],
                14,
            )
            hexes(p, c.x + s * 0.55, s, c.y, c.z, 0.01, 1, 0.28)
    # the empty hinges of the plate that is off
    for y in (-10.0, -7.3):
        cyl(p, "Detail", s * 5.8, s * 6.4, y, 1.95, 0.3, 8, 0.05)


def stowage_box(p, s):
    """A bin on the skirt, with its lid, two latches and a strap."""
    side(p, "Secondary", s * 6.1, s, [(-5.5, -2.1), (-1.7, -2.1), (-1.7, 0.5), (-5.5, 0.5)], 0.75, 0.2)
    side(p, "Primary", s * 6.1, s, [(-5.7, 0.4), (-1.5, 0.4), (-1.7, 1.05), (-5.5, 1.05)], 0.9, 0.16)
    for y in (-4.7, -2.5):
        side(p, "Detail", s * 6.85, s, [(y - 0.25, -0.1), (y + 0.25, -0.1), (y + 0.25, 0.75), (y - 0.25, 0.75)], 0.3, 0.07)
        hexes(p, s * 7.0, s, y, 0.05, 0.01, 1, 0.14, ch="Hardware")
    side(p, "Hardware", s * 6.85, s, [(-3.85, -2.15), (-3.35, -2.15), (-3.35, 0.45), (-3.85, 0.45)], 0.12, 0.03)


def spare_links(p, s):
    """Three spare track links hung on the rear plate under a clamp bar."""
    for y in (-15.3, -13.8, -12.3):
        side(p, "Hardware", s * 6.15, s, [(y, -2.0), (y + 1.2, -2.0), (y + 1.2, 0.7), (y, 0.7)], 0.4, 0.14)
        for z in (-1.5, 0.2):
            side(
                p, "Detail", s * 6.55, s, [(y + 0.2, z - 0.28), (y + 1.0, z - 0.28), (y + 0.85, z + 0.28), (y + 0.35, z + 0.28)], 0.28, 0.08
            )
        side(p, "Hardware", s * 6.55, s, [(y + 0.45, -1.0), (y + 0.75, -1.0), (y + 0.6, -0.25)], 0.4, 0.06)
    side(p, "Accent", s * 6.5, s, [(-15.6, -0.75), (-10.8, -0.75), (-10.8, -0.4), (-15.6, -0.4)], 0.45, 0.1)
    for y in (-15.4, -11.0):
        hexes(p, s * 6.95, s, y, -0.57, 0.01, 1, 0.24)


def hull(p, b):
    """The sponson over the track: sloped armor nose, engine deck with louvres, and the mounting ring on top."""
    outline = [(-20.0, 2.0), (19.5, 2.0), (21.6, 2.9), (15.6, 7.0), (-17.5, 7.0), (-20.0, 5.6)]
    prism(p, "Primary", -5.0, 5.0, outline)
    for s in (-1, 1):
        side(p, "Primary", s * 5.0, s, [(-19.4, 2.4), (19.0, 2.4), (20.4, 3.0), (15.4, 6.5), (-17.2, 6.5), (-19.4, 5.3)], 0.5, 0.2)
        # bolted add-on armor on the flank, leaving room for the turbine port
        for y0, y1, ch in ((-16.6, -11.2, "Secondary"), (-10.7, -5.3, "Primary"), (3.4, 8.8, "Primary"), (9.3, 14.4, "Secondary")):
            side(p, ch, s * 5.5, s, [(y0, 2.8), (y1, 2.8), (y1, 5.3), (y1 - 0.9, 6.2), (y0 + 0.9, 6.2), (y0, 5.3)], 0.45, 0.18)
            for y in (y0 + 0.7, y1 - 0.7):
                for z in (3.4, 5.0):
                    hexes(p, s * 5.93, s, y, z, 0.01, 1, 0.25)
        # the tow cable: thick, sagging between its clamps, with an eye at each end
        clamps = (-16.5, -9.0, -1.0, 7.0, 15.5)
        way = [(s * 6.0, -17.5, 3.4)]
        for y0, y1 in zip(clamps, clamps[1:]):
            way += [(s * 6.45, y0, 2.75), (s * 6.6, (y0 + y1) / 2, 1.75)]
        way += [(s * 6.45, clamps[-1], 2.75), (s * 6.0, 17.5, 3.2)]
        pipe(p, "Detail", way, 0.34, 8, 5)
        for y in clamps:
            side(p, "Hardware", s * 6.0, s, [(y - 0.35, 2.25), (y + 0.35, 2.25), (y + 0.35, 3.3), (y - 0.35, 3.3)], 0.95, 0.12)
            hexes(p, s * 6.95, s, y, 2.8, 0.01, 1, 0.2)
        for y, z, d in ((-17.5, 3.4, -1), (17.5, 3.2, 1)):
            rim(p, "Accent", s * 5.6, s * 6.4, 0.35, 0.8, y + d * 0.5, z, 14, 0.1)
    # the turbine port on each side: a heavy bolted ring, the fire behind it, and three louvre bars over it
    for s in (-1, 1):
        rim(p, "Secondary", s * 5.3, s * 6.55, PORT_R - 0.1, PORT_R + 0.65, PORT_Y, PORT_Z, 40, 0.22)
        rim(p, "Hardware", s * 5.35, s * 6.85, PORT_R - 0.5, PORT_R, PORT_Y, PORT_Z, 40, 0.15)
        hexes(p, s * 6.55, s, PORT_Y, PORT_Z, PORT_R + 0.3, 12, 0.19)
        xs(p, "Glow", s * 5.45, s * 5.62, PORT_Y, PORT_Z, [(0, PORT_R - 0.45), (1, PORT_R - 0.45)], 32)
        for i in range(11):  # turbine blades over the fire, standing still in the model
            a = TAU * i / 11
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            pts = [d * 0.6 - t * 0.12, d * (PORT_R - 0.45) - t * 0.2, d * (PORT_R - 0.45) + t * 0.55, d * 0.6 + t * 0.22]
            p.loft("Detail", FLAT, [[tuple(v + Vector((s * x, PORT_Y, PORT_Z))) for v in pts] for x in (5.95, 6.3)])
        xs(p, "Secondary", s * 5.6, s * 6.75, PORT_Y, PORT_Z, [(0, 0.9), (0.7, 0.75), (1, 0.2)], 18)
        stripes(p, wall(s, 5.55, 2.2, 2.55), 1.8, 0.55, 4, "Accent")
    b.spots["port"] = [6.0, PORT_Y, PORT_Z, PORT_R]
    # engine deck: louvred hatches
    for y in (-14.6, -9.6):
        for x in (-2.5, 2.5):
            p.vent(frame((x, y, 7.0), (1, 0, 0), (0, 1, 0)), 4.2, 4.2, 6)
    # the mounting ring
    for zz, r, h, ch in ((6.9, 5.0, 1.2, "Secondary"), (8.1, 4.4, 0.9, "Hardware"), (9.0, 5.6, 1.0, "Primary")):
        spun(p, ch, (0, -0.5, zz), (0, -0.5, zz + h), [(0, r - 0.25), (0.25, r), (0.75, r), (1, r - 0.25)], 40)
    for i in range(16):
        a = TAU * i / 16
        x, y = math.cos(a) * 4.7, -0.5 + math.sin(a) * 4.7
        spun(p, "Detail", (x, y, 8.05), (x, y, 8.4), [(0, 0.28), (1, 0.24)], 6)
    # driver's hatch with vision blocks on the glacis deck
    spun(p, "Secondary", (-1.9, 10.6, 6.9), (-1.9, 10.6, 7.7), [(0, 2.0), (0.6, 2.0), (1, 1.6)], 24)
    for i in (-1, 0, 1):
        a = i * 0.6 + math.pi / 2
        x, y = -1.9 + math.cos(a) * 1.7, 10.6 + math.sin(a) * 1.7
        p.loft("Hardware", FLAT, [poly_at(z, box(x - 0.45, y - 0.3, x + 0.45, y + 0.3, 0.1)) for z in (7.6, 8.2)])
    # smoke grenade launchers: two banks of tubes that lean out
    for s in (-1, 1):
        prism(p, "Hardware", s * 2.6, s * 5.2, [(11.4, 6.9), (14.0, 6.9), (13.6, 7.5), (11.8, 7.5)])
        for i in range(2):
            for j in range(3):
                a = Vector((s * (2.9 + j * 0.95), 11.8 + i * 1.1, 7.3))
                d = Vector((s * (0.15 + j * 0.12), 0.55, 0.75)).normalized()
                spun(p, "Primary", a, a + d * 2.0, [(0, 0.5), (0.1, 0.42), (0.85, 0.42), (0.86, 0.55), (1, 0.55)], 12)
                spun(p, "Accent", a + d * 2.0, a + d * 2.2, [(0, 0.38), (1, 0.2)], 10)
        # headlamps in a guard on the glacis
        y, z = 19.0, 5.6
        prism(p, "Hardware", s * 2.7, s * 4.9, [(17.0, 5.6), (19.0, 4.4), (19.3, 4.9), (17.4, 6.1)])
        for x in (3.3, 4.4):
            spun(p, "Secondary", (s * x, y - 0.8, z), (s * x, y + 0.5, z), [(0, 0.3), (0.35, 0.62), (1, 0.66)], 16)
            spun(p, "Glow", (s * x, y + 0.45, z), (s * x, y + 0.66, z), [(0, 0.48), (1, 0.3)], 14)
        pipe(
            p,
            "Detail",
            [(s * 2.6, 18.6, 4.7), (s * 2.6, 19.9, 5.9), (s * 3.9, 19.9, 6.55), (s * 5.1, 19.9, 5.9), (s * 5.1, 18.6, 4.7)],
            0.17,
            6,
            3,
        )
    b.spots["lamps"] = [[s * 3.85, 19.7, 5.6] for s in (-1, 1)]
    # the exhaust: two armored louvred outlets at the back, glowing inside
    for s in (-1, 1):
        prism(p, "Hardware", s * 0.5, s * 4.5, [(-20.9, 2.6), (-19.6, 2.6), (-19.6, 6.0), (-20.9, 5.4)])
        for z in (2.9, 3.7, 4.5, 5.3):
            prism(p, "Glow", s * 0.9, s * 4.1, [(-21.0, z), (-20.85, z), (-20.85, z + 0.25), (-21.0, z + 0.25)])
            prism(p, "Detail", s * 0.7, s * 4.3, [(-21.7, z + 0.28), (-20.8, z + 0.6), (-20.8, z + 0.75), (-21.7, z + 0.43)])
        for x in (0.6, 4.4):
            prism(p, "Secondary", s * (x - 0.3), s * (x + 0.3), [(-21.9, 2.5), (-20.0, 2.5), (-20.0, 6.3), (-21.9, 5.2)])
    b.spots["exhaust"] = [[s * 2.5, -21.9, 4.2] for s in (-1, 1)]
    # stowage: jerry cans at the back of the deck, a shovel and an axe, and two radio whips
    for x in (-3.4, -1.7):
        p.loft(
            "Secondary",
            FLAT,
            [poly_at(z, box(x - 0.7, -19.4 + d, x + 0.7, -17.6 - d, 0.3)) for z, d in ((6.6, 0.15), (6.9, 0), (8.6, 0), (8.9, 0.25))],
        )
        pipe(p, "Hardware", [(x, -19.0, 8.85), (x, -18.9, 9.35), (x, -18.1, 9.35), (x, -18.0, 8.85)], 0.14, 6, 2)
        for z in (7.2, 8.2):
            p.loft("Hardware", FLAT, [poly_at(zz, box(x - 0.76, -19.46, x + 0.76, -17.54, 0.3)) for zz in (z, z + 0.22)])
    pipe(p, "Detail", [(3.8, -18.5, 7.25), (3.8, -12.0, 7.3)], 0.18, 8, 1)
    prism(p, "Hardware", 3.1, 4.5, [(-19.3, 7.05), (-18.0, 7.05), (-18.2, 7.45), (-19.0, 7.4)])
    for s in (-1, 1):
        spun(p, "Hardware", (s * 4.3, -6.6, 7.0), (s * 4.3, -6.6, 7.9), [(0, 0.55), (0.6, 0.4), (1, 0.25)], 10)
        pipe(p, "Detail", [(s * 4.3, -6.6, 7.8), (s * 4.4, -7.2, 8.9), (s * 4.5, -8.6, 9.8)], 0.1, 6, 3)
        spun(p, "Red", (s * 4.5, -8.5, 9.7), (s * 4.52, -8.9, 9.95), [(0, 0.22), (1, 0.14)], 8)


def build():
    b = Remake("MilitaryTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    chassis(p)
    skirts(p)
    hull(p, b)
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", sprocket, (0, -Y0, ZC), R), ("roller1", idler, (0, Y0, ZC), R)]
    wheels += [(f"roller{2 + i}", road, (0, y, ROAD_Z), ROAD_R) for i, y in enumerate(ROAD_YS)]
    for name, make, at, _ in wheels:
        make(b.node(name, at, soft=0))
    chips(p, 90, 3, "Primary", 1.1)
    chips(p, 40, 4, "Secondary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r in wheels]
    b.shine = dict(
        Primary=(0.3, 0.42),
        Secondary=(0.3, 0.45),
        Accent=(0.3, 0.4),
        Hardware=(0.55, 0.45),
        Detail=(0.85, 0.3),
        Red=(0.25, 0.4),
        Ivory=(0, 0.5),
    )
    return b
