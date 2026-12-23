"""Siege track, "Fortress Tread". An armored train on its own belt: two riveted casemates with firing slits, the red boiler and its
firebox between them, and three locomotive drivers in the low belt that one coupling rod turns. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#44617a",
    Secondary="#2c3b4a",
    Red="#c03322",
    Gold="#e8b23a",
    Hardware="#2b2725",
    Detail="#bdb9ae",
    Ivory="#e9e2cc",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Red", "Ivory"))],
    "Accent": [("main", ("Gold",))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None), ("keeproller0", None)],
    "Detail.Roller1": [("roller1", None), ("keeproller1", None)],
}
GLOW = "#9a8a62"
FIRE = [(0.6, 0.07, 0.01), (1, 0.38, 0.05), (1, 0.82, 0.34)]


def lights(at):
    # The fireboxes are hot at the bottom. Everything else is calm lamp light.
    if abs(at.y) < 3 and at.z < 4.6 and abs(at.x) > 4:
        return FIRE, 1.05 - (at.z - 0.3) / 4.6 + 0.5 * (flicker(at, 0.9) - 0.5)
    return [(0.95, 0.42, 0.06), (1, 0.62, 0.18)], flicker(at, 0.5)


SHADES = {"Glow": lit(GLOW, lights)}
PLAIN = 11800

# A low, flat belt: the fortress stands on top of it.
PITCH, LINKS, R, Y0, ZC = 2.4, 41, 3.55, 19.3, -5.35
DRIVE_R = 2.95
DRIVE_Z = ZC - R + 0.55 + DRIVE_R
DRIVE_YS = (-9.6, 0.0, 9.6)
CRANK = 1.25


def prism(p, ch, x0, x1, pts):
    """A solid with the outline `pts` in the y, z plane, from x0 to x1."""
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def block(p, ch, levels, cut=0.6):
    """A solid from outlines stacked up z: (z, half width, back, front)."""
    p.loft(ch, FLAT, [poly_at(z, box(-w, y0, w, y1, cut)) for z, w, y0, y1 in levels])


def wall(s, x, y, z):
    """A frame on a side wall that looks out."""
    return face((s * x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))


def xs(p, ch, x0, x1, y, z, prof, sides=28):
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def cyl(p, ch, x0, x1, y, z, r, sides=20, c=0.12):
    t = min(0.45, c / abs(x1 - x0))
    xs(p, ch, x0, x1, y, z, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.14):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    xs(p, ch, x0, x1, y, z, prof, sides)


def hexes(p, x, out, y, z, size, ch="Detail"):
    xs(p, ch, x, x + out * size * 1.2, y, z, [(0, size), (0.7, size), (1, size * 0.7)], 6)


def radial(p, ch, x0, x1, a, r0, r1, w0, w1):
    d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
    pts = [d * r0 + t * w0, d * r1 + t * w1, d * r1 - t * w1, d * r0 - t * w0]
    p.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (x0, x1)])


TRIMS, KEEP = [], []  # the nodes for small trims, and for the plain model's clean shapes


def nail(f, x, y, r):
    """A rivet of four triangles."""
    m = KEEP[0].mesh["Detail"]
    base = [m.verts.new(f @ Vector((x + dx * r, y + dy * r, 0.02))) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    tip = m.verts.new(f @ Vector((x, y, r * 0.9)))
    for u, v in zip(base, base[1:] + base[:1]):
        m.faces.new((u, v, tip))


def rivet_line(p, f, a, b, n, r=0.2):
    for i in range((n + 1) // 2):
        t = i / max((n + 1) // 2 - 1, 1)
        nail(f, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.3)
    p = TRIMS[0]
    for i in range(n):
        t = i / max(n - 1, 1)
        p.rivet(f, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0, r)


def link(q):
    """A heavy cast shoe in dark iron: a wide pad with a chevron grouser whose edge is worn bright, a knuckle round the hinge and a
    gold pin at each end."""
    h = PITCH / 2
    prism(q, "Hardware", -5.35, 5.35, [(-h + 0.03, -0.35), (h - 0.03, -0.35), (h - 0.03, 0.42), (-h + 0.03, 0.42)])
    cyl(q, "Hardware", -5.45, 5.45, h, 0.02, 0.48, 10, 0.08)  # the knuckle that closes the gap on the end wheels
    for s in (-1, 1):  # the chevron, its point forward
        rings = [
            [(x, y + lift, z) for y, z in ((-0.62, 0.38), (0.32, 0.38), (0.1, 0.95), (-0.4, 0.95))]
            for x, lift in ((0.0, 0.42), (s * 4.6, -0.28))
        ]
        q.loft("Hardware", FLAT, rings)
        rings = [
            [(x, y + lift, z) for y, z in ((-0.24, 0.93), (0.0, 0.93), (-0.03, 1.0), (-0.21, 1.0))]
            for x, lift in ((s * 0.3, 0.37), (s * 4.4, -0.25))
        ]
        q.loft("Detail", FLAT, rings)
        # the end of the shoe: a raised iron cheek with its outer edge worn bright
        cheek = [(-h + 0.06, -0.5), (h - 0.06, -0.5), (h - 0.06, 0.4), (h - 0.3, 0.66), (-h + 0.3, 0.66), (-h + 0.06, 0.4)]
        prism(q, "Hardware", s * 4.7, s * 5.55, cheek)
        prism(q, "Detail", s * 5.0, s * 5.66, [(-h + 0.22, 0.4), (h - 0.22, 0.4), (h - 0.34, 0.74), (-h + 0.34, 0.74)])
        cyl(q, "Gold", s * 5.4, s * 5.85, h, 0.02, 0.34, 8, 0.08)
        prism(q, "Hardware", s * 1.5, s * 2.5, [(-h + 0.3, -0.6), (h - 0.3, -0.6), (h - 0.1, -0.3), (-h + 0.1, -0.3)])


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.45, [(-h + 0.03, -0.4), (h - 0.03, -0.4), (h - 0.03, 0.55), (-h + 0.03, 0.55)])
    slab(q, "Hardware", 4.5, [(-0.62, 0.5), (0.32, 0.5), (0.1, 1.0), (-0.4, 1.0)])
    for s in (-1, 1):
        slab(q, "Detail", 0.28, [(-h + 0.22, 0.4), (h - 0.22, 0.4), (h - 0.34, 0.74), (-h + 0.34, 0.74)], s * 5.35)
        slab(q, "Gold", 0.22, [(h - 0.34, -0.28), (h + 0.28, -0.28), (h + 0.28, 0.34), (h - 0.34, 0.34)], s * 5.62)


def end_wheel(q, teeth):
    """An end wheel: a thick red disc wheel with cast ribs; the rear one has teeth."""
    w = R - 0.55
    rim(q, "Hardware", -3.4, 3.4, w - 0.6, w, sides=36)
    cyl(q, "Hardware", -1.5, 1.5, 0, 0, 1.0)
    for s in (-1, 1):
        rim(q, "Red", s * 3.0, s * 3.8, w - 0.75, w - 0.05, sides=36)
        rim(q, "Detail", s * 3.75, s * 3.95, w - 0.55, w - 0.3, sides=36, c=0.05)
        for i in range(6):
            radial(q, "Red", s * 3.0, s * 3.55, TAU * i / 6, 0.8, w - 0.6, 0.26, 0.5)
            hexes(q, s * 3.9, s, math.sin(TAU * i / 6 + 0.5) * (w - 0.45), math.cos(TAU * i / 6 + 0.5) * (w - 0.45), 0.2)
        xs(q, "Gold", s * 2.8, s * 4.7, 0, 0, [(0, 1.15), (0.6, 1.05), (0.75, 0.65), (1, 0.45)], 18)
        hexes(q, s * 4.65, s, 0, 0, 0.3, "Hardware")
        if teeth:
            for i in range(10):
                radial(q, "Detail", s * 3.2, s * 3.6, TAU * i / 10, w - 0.15, R - 0.08, 0.4, 0.14)


def disc(q, ch, x0, x1, y, z, r0, r1, sides):
    """A clean flat ring, or a whole disc with r0 = 0, of few faces."""
    if r0:
        spun(q, ch, (x0, y, z), (x1, y, z), [(0, r0), (0, r1), (1, r1), (1, r0), (0, r0)], sides)
    else:
        spun(q, ch, (x0, y, z), (x1, y, z), [(0, r1), (1, r1)], sides)


def plain_wheel(q, r, deep, pin):
    """A round wheel with whole spokes, inside the detailed one."""
    for s in (-1, 1):
        disc(q, "Detail", s * (deep - 0.45), s * (deep - 0.02), 0, 0, r - 0.45, r - 0.06, 20)
        disc(q, "Red", s * (deep - 0.6), s * (deep - 0.06), 0, 0, r - 0.85, r - 0.4, 20)
        for i in range(6):
            radial(q, "Red", s * (deep - 0.6), s * (deep - 0.2), TAU * i / 6, 0.5, r - 0.6, 0.34, 0.3)
        disc(q, "Gold", s * (deep - 0.7), s * (deep + 0.15), 0, 0, 0, 0.9, 10)
        if pin:
            prism(q, "Red", s * 3.9, s * 4.5, [(-0.6, 0.2), (0.6, 0.2), (0.45, CRANK + 0.4), (-0.45, CRANK + 0.4)])
            disc(q, "Detail", s * 4.3, s * 6.3, 0, CRANK, 0, 0.34, 8)


def plain_gauge(q, f, r):
    """A big gold ring, an ivory face and one black needle."""
    for ch, radius, z in (("Gold", r * 1.15, 0.25), ("Ivory", r * 0.85, 0.34)):
        q.slab(ch, f, [(math.cos(TAU * i / 12) * radius, math.sin(TAU * i / 12) * radius) for i in range(12)], z, 0.02)
    q.slab("Hardware", f @ Matrix.Translation((0, 0, 0.34)) @ Matrix.Rotation(-0.8, 4, "Z"), box(-0.09, -0.1, 0.09, r * 0.75), 0.1, 0.01)


def plain_stripes(q, f, w, h):
    """A gold plate with four broad black slants."""
    q.slab("Gold", f, box(-w / 2, -h / 2, w / 2, h / 2), 0.14, 0.02)
    s = w / 4
    for i in range(4):
        x = -w / 2 + s * i
        q.slab("Hardware", f, [(x, -h / 2), (x + s * 0.45, -h / 2), (x + s * 0.9, h / 2), (x + s * 0.45, h / 2)], 0.18, 0.01)


def driver(q):
    """A locomotive driving wheel: steel tyre, red spokes, a counterweight and the crank pin that the rod rides on."""
    for s in (-1, 1):
        rim(q, "Detail", s * 3.3, s * 4.3, DRIVE_R - 0.35, DRIVE_R, sides=40, c=0.1)
        rim(q, "Red", s * 3.4, s * 4.15, DRIVE_R - 0.75, DRIVE_R - 0.3, sides=40, c=0.1)
        for i in range(10):
            radial(q, "Red", s * 3.55, s * 4.0, TAU * i / 10, 0.7, DRIVE_R - 0.7, 0.2, 0.17)
        # the counterweight: a half moon across from the pin
        arc_pts = [(math.sin(a) * (DRIVE_R - 0.6), math.cos(a) * (DRIVE_R - 0.6)) for a in [math.pi - 1.0 + 2.0 * i / 8 for i in range(9)]]
        prism(q, "Red", s * 3.6, s * 4.25, arc_pts)
        xs(q, "Gold", s * 3.4, s * 4.5, 0, 0, [(0, 0.95), (0.7, 0.9), (1, 0.6)], 18)
        hexes(q, s * 4.45, s, 0, 0, 0.3, "Hardware")
        # the crank boss and pin, which reach out to the rod
        prism(q, "Red", s * 3.9, s * 4.55, [(-0.75, 0.2), (0.75, 0.2), (0.55, CRANK + 0.45), (-0.55, CRANK + 0.45)])
        cyl(q, "Detail", s * 4.3, s * 6.3, 0, CRANK, 0.36, 10)
    cyl(q, "Hardware", -3.6, 3.6, 0, 0, 0.6, 10)


def rod(q):
    """The coupling rods of both sides: fluted bars with brass bearings on the pins, and the piston rod that runs into the cylinder."""
    for s in (-1, 1):
        x0, x1 = s * 5.45, s * 6.05
        prism(q, "Detail", x0, x1, [(DRIVE_YS[0], -0.34), (DRIVE_YS[-1], -0.34), (DRIVE_YS[-1], 0.34), (DRIVE_YS[0], 0.34)])
        prism(
            q,
            "Red",
            x1 - s * 0.05,
            x1 + s * 0.1,
            [(DRIVE_YS[0] + 1, -0.12), (DRIVE_YS[-1] - 1, -0.12), (DRIVE_YS[-1] - 1, 0.12), (DRIVE_YS[0] + 1, 0.12)],
        )
        for y in DRIVE_YS:
            cyl(q, "Gold", s * 5.35, s * 6.35, y, 0, 0.72, 16)
            cyl(q, "Detail", s * 6.3, s * 6.6, y, 0, 0.36, 8, 0.08)
            spun(q, "Gold", (s * 5.75, y, 0.6), (s * 5.75, y, 1.15), [(0, 0.2), (0.6, 0.18), (0.62, 0.3), (1, 0.22)], 8)  # oiler
        spun(q, "Detail", (s * 5.75, DRIVE_YS[-1], 0), (s * 5.75, 14.6, 0), [(0, 0.34), (1, 0.3)], 12)


def running_gear(p, b):
    """The frame inside the belt, the axle boxes, the two steam cylinders in front and the sand boxes at the back."""
    for s in (-1, 1):
        prism(p, "Secondary", s * 1.6, s * 2.4, [(-20.0, -6.0), (-17.5, -3.4), (17.5, -3.4), (20.0, -6.0), (16.0, -6.6), (-16.0, -6.6)])
        for y in DRIVE_YS:  # leaf springs over each driver's axle
            for i in range(4):
                L = 2.6 - i * 0.45
                prism(
                    p,
                    "Hardware",
                    s * 2.4,
                    s * 3.0,
                    [(y - L, -3.75 - i * 0.24), (y + L, -3.75 - i * 0.24), (y + L, -3.55 - i * 0.24), (y - L, -3.55 - i * 0.24)],
                )
        for y in (-Y0, Y0):
            cyl(p, "Detail", s * 1.6, s * 3.2, y, ZC, 0.55, 10)
        # the cylinder: a lagged drum with brass bands and a valve chest on top
        y0, y1, x = 13.2, 17.2, s * 5.95
        spun(p, "Primary", (x, y0, DRIVE_Z), (x, y1, DRIVE_Z), [(0, 0.8), (0.06, 1.0), (0.94, 1.0), (1, 0.8)], 24)
        for y in (y0 + 0.3, (y0 + y1) / 2, y1 - 0.3):
            spun(p, "Gold", (x, y - 0.18, DRIVE_Z), (x, y + 0.18, DRIVE_Z), [(0, 1.0), (0.5, 1.1), (1, 1.0)], 24)
        spun(p, "Detail", (x, y0 - 0.5, DRIVE_Z), (x, y0 + 0.1, DRIVE_Z), [(0, 0.45), (0.5, 0.7), (1, 0.7)], 12)
        spun(p, "Gold", (x, y1, DRIVE_Z), (x, y1 + 0.7, DRIVE_Z), [(0, 0.75), (0.7, 0.55), (1, 0.2)], 14)
        prism(p, "Hardware", s * 2.4, s * 5.6, [(14.2, -5.9), (16.2, -5.9), (16.2, -5.0), (14.2, -5.0)])
        pipe(p, "Gold", [(x, 15.2, DRIVE_Z + 0.9), (x, 15.2, -2.6), (s * 6.4, 15.4, -1.0), (s * 6.4, 15.4, 0.4)], 0.34, 8, 3)
        b.spots.setdefault("cocks", []).append([s * 6.2, 17.2, DRIVE_Z - 1.1])
        # sand box at the back, with its pipe down to the belt
        spun(p, "Primary", (s * 5.9, -14.6, -5.0), (s * 5.9, -14.6, -2.2), [(0, 0.7), (0.1, 0.95), (0.75, 0.95), (0.9, 0.75), (1, 0.3)], 20)
        for z in (-4.5, -3.0):
            spun(p, "Gold", (s * 5.9, -14.6, z - 0.16), (s * 5.9, -14.6, z + 0.16), [(0, 0.95), (0.5, 1.06), (1, 0.95)], 20)
        spun(p, "Red", (s * 5.9, -14.6, -2.3), (s * 5.9, -14.6, -1.8), [(0, 0.3), (0.5, 0.45), (1, 0.3)], 10)
        pipe(p, "Detail", [(s * 5.9, -14.6, -4.9), (s * 6.0, -13.4, -6.6), (s * 5.8, -12.6, -8.0)], 0.22, 6, 3)
        prism(p, "Hardware", s * 2.4, s * 5.4, [(-16.4, -3.8), (-14.6, -3.8), (-14.6, -3.0), (-16.4, -3.0)])


def casemate(p, b, y0, y1, front):
    """One armored house: sloped riveted walls, a row of firing slits with sliding shutters, and a hatched roof."""
    mid = (y0 + y1) / 2
    block(p, "Hardware", [(-0.55, 6.0, y0 - 0.1, y1 + 0.1), (0.3, 6.5, y0 - 0.25, y1 + 0.25), (0.75, 6.2, y0, y1)], 0.9)
    block(
        p,
        "Primary",
        [
            (0.6, 6.0, y0 + 0.15, y1 - 0.15),
            (4.9, 6.0, y0 + 0.15, y1 - 0.15),
            (6.9, 4.5, y0 + 1.2, y1 - 1.2),
            (7.1, 4.1, y0 + 1.6, y1 - 1.6),
        ],
        1.0,
    )
    # the thick belt of dark steel that the slits are cut into
    for s in (-1, 1):
        f = wall(s, 5.9, mid, 2.95)
        p.slab("Secondary", f, box(-5.0, -1.3, 5.0, 1.3, 0.45), 0.45, 0.14)
        rivet_line(p, f @ Matrix.Translation((0, 0, 0.45)), (-4.6, 1.0), (4.6, 1.0), 11, 0.19)
        rivet_line(p, f @ Matrix.Translation((0, 0, 0.45)), (-4.6, -1.0), (4.6, -1.0), 11, 0.19)
        for i, y in enumerate((-3.1, 0.0, 3.1)):
            g = f @ Matrix.Translation((y, 0, 0.45))
            p.band("Hardware", g, box(-1.3, -0.7, 1.3, 0.7, 0.35), 0, 0.42, 0, 0.42)
            p.band("Gold", g @ Matrix.Translation((0, 0, 0.4)), box(-1.3, -0.7, 1.3, 0.7, 0.35), 0.06, 0.24, 0, 0.14)
            p.slab("Glow", g @ Matrix.Translation((0, 0, -0.04)), box(-1.0, -0.17, 1.0, 0.17, 0.08), 0.1, 0.02)
            p.slab("Hardware", g @ Matrix.Translation((0, 0, 0.0)), box(-0.07, -0.3, 0.07, 0.3), 0.16, 0.02)
            # the shutter, slid partly up, with its knob
            p.slab("Primary", g @ Matrix.Translation((0, 0.72 + 0.14 * (i % 2), 0.2)), box(-1.1, -0.25, 1.1, 0.36, 0.14), 0.34, 0.08)
            p.bolt(g @ Matrix.Translation((0, 0.8 + 0.14 * (i % 2), 0.55)), 0, 0, 0, 0.16, "Gold")
            b.spots.setdefault("slits", []).append([s * 6.55, mid + s * y, 2.95])
        # plates above and below, held by rivets
        for u, w, ch in ((-2.6, 4.4, "Primary"), (2.4, 4.6, "Primary")):
            g = wall(s, 6.0, mid + s * u, 4.6)
            p.slab(ch, g, box(-w / 2, -0.28, w / 2, 0.28, 0.1), 0.22, 0.06)
            rivet_line(p, g @ Matrix.Translation((0, 0, 0.22)), (-w / 2 + 0.35, 0), (w / 2 - 0.35, 0), 6, 0.15)
        g = wall(s, 6.0, mid, 1.15)
        p.slab("Primary", g, box(-5.2, -0.4, 5.2, 0.4, 0.15), 0.25, 0.07)
        rivet_line(p, g @ Matrix.Translation((0, 0, 0.25)), (-4.8, 0), (4.8, 0), 9, 0.17)
        # ribs on the sloped roof
        for y in (y0 + 2.0, mid, y1 - 2.0):
            prism(p, "Secondary", s * 4.3, s * 6.2, [(y - 0.3, 6.95), (y + 0.3, 6.95), (y + 0.3, 7.2), (y - 0.3, 7.2)])
            p.loft(
                "Secondary",
                FLAT,
                [
                    [(s * x, yy, z) for yy in (y - 0.3, y + 0.3)] + [(s * x, yy, z + 0.25) for yy in (y + 0.3, y - 0.3)]
                    for x, z in ((6.02, 4.85), (4.5, 6.9))
                ],
            )
    # the upper gallery with its battlements: steel merlons with gold caps along both edges
    block(p, "Secondary", [(7.0, 3.7, y0 + 1.9, y1 - 1.9), (8.0, 3.5, y0 + 2.1, y1 - 2.1)], 0.7)
    for s in (-1, 1):
        for y in (y0 + 2.7, mid - 1.4, mid + 1.4, y1 - 2.7):
            block_at = [
                poly_at(z, box(s * 3.35 - 0.45, y - 0.7 + d, s * 3.35 + 0.45, y + 0.7 - d, 0.2)) for z, d in ((7.9, 0.0), (8.75, 0.08))
            ]
            p.loft("Primary", FLAT, block_at)
            p.loft(
                "Gold",
                FLAT,
                [poly_at(z, box(s * 3.35 - 0.52, y - 0.66 + d, s * 3.35 + 0.52, y + 0.66 - d, 0.2)) for z, d in ((8.72, 0), (8.95, 0.14))],
            )
        g = wall(s, 3.55, mid, 7.5)
        rivet_line(p, g, (-3.2, 0), (3.2, 0), 9, 0.13)
    # corner posts
    for y in (y0 + 0.55, y1 - 0.55):
        for s in (-1, 1):
            spun(p, "Secondary", (s * 5.7, y, 0.6), (s * 5.7, y, 5.2), [(0, 0.55), (0.9, 0.55), (1, 0.4)], 12)
            for z in (1.1, 2.6, 4.1):
                spun(p, "Gold", (s * 5.7, y, z), (s * 5.7, y, z + 0.3), [(0, 0.66), (1, 0.66)], 12)
            spun(p, "Gold", (s * 5.7, y, 5.2), (s * 5.7, y, 5.9), [(0, 0.45), (0.5, 0.5), (1, 0.08)], 12)
    # the end wall that faces out: a sloped nose plate with two lamps or buffers
    e = y1 if front else y0
    out = 1 if front else -1
    f = face((0, e - out * 0.05, 2.9), (-out, 0, 0), (0, 0, 1), (0, out, 0))
    p.slab("Secondary", f, box(-4.2, -1.7, 4.2, 1.7, 0.7), 0.4, 0.14)
    p.band("Gold", f @ Matrix.Translation((0, 0, 0.4)), box(-4.2, -1.7, 4.2, 1.7, 0.7), 0.15, 0.4, 0, 0.18)
    for x in (-3.0, 3.0):
        rivet_line(p, f @ Matrix.Translation((0, 0, 0.4)), (x, -1.0), (x, 1.0), 4, 0.18)
    if front:
        p.slab("Glow", f @ Matrix.Translation((0, 0.25, 0.36)), box(-1.8, -0.3, 1.8, 0.3), 0.14, 0.03)
        p.band("Hardware", f @ Matrix.Translation((0, 0.25, 0.4)), box(-2.0, -0.5, 2.0, 0.5, 0.2), 0, 0.22, 0, 0.4)
        # the head lamp on the roof edge
        spun(p, "Gold", (0, e - 1.9, 7.8), (0, e - 0.2, 7.8), [(0, 0.45), (0.4, 0.9), (0.85, 1.05), (1, 1.05)], 20)
        spun(p, "Glow", (0, e - 0.25, 7.8), (0, e - 0.05, 7.8), [(0, 0.82), (1, 0.45)], 16)
        spun(p, "Hardware", (0, e - 1.2, 6.9), (0, e - 1.2, 7.4), [(0, 0.55), (1, 0.4)], 10)
        b.spots["lamp"] = [0, e + 0.2, 7.8]
    else:
        stripes(TRIMS[0], f @ Matrix.Translation((0, -0.9, 0.46)), 4.6, 0.9, 7, "Gold")
        plain_stripes(KEEP[0], f @ Matrix.Translation((0, -0.9, 0.36)), 4.6, 0.9)
        for x in (-2.0, 2.0):
            spun(p, "Glow", (x, e - 0.3, 3.8), (x, e - 0.55, 3.8), [(0, 0.55), (1, 0.3)], 14)
            rim_y = [(0, 0.75), (0.5, 0.9), (1, 0.7)]
            spun(p, "Gold", (x, e - 0.1, 3.8), (x, e - 0.4, 3.8), rim_y, 18)
    # buffers, low on the end
    for x in (-3.8, 3.8):
        spun(p, "Red", (x, e - out * 0.2, 0.3), (x, e + out * 2.0, 0.3), [(0, 0.8), (0.3, 0.6), (1, 0.5)], 14)
        spun(p, "Detail", (x, e + out * 2.0, 0.3), (x, e + out * 2.9, 0.3), [(0, 0.4), (0.4, 0.4), (0.45, 1.15), (0.8, 1.15), (1, 0.7)], 20)
    prism(p, "Red", -4.6, 4.6, [(e - out * 0.2, -0.45), (e + out * 0.7, -0.45), (e + out * 0.7, 0.95), (e - out * 0.2, 0.95)])
    for x in (-2.2, 0, 2.2):
        spun(p, "Gold", (x, e + out * 0.65, 0.25), (x, e + out * 0.95, 0.25), [(0, 0.28), (1, 0.18)], 6)


def boiler(p, b):
    """Between the houses: the boiler with its brass bands, the domes, and the firebox with a round barred door on each side."""
    z = 3.4
    spun(p, "Red", (0, -8.4, z), (0, 8.4, z), [(0, 2.9), (0.02, 3.15), (0.98, 3.15), (1, 2.9)], 40)
    for y in (-7.4, -5.4, 5.4, 7.4):
        spun(p, "Gold", (0, y - 0.25, z), (0, y + 0.25, z), [(0, 3.15), (0.3, 3.35), (0.7, 3.35), (1, 3.15)], 40)
    for y in (-6.4, 6.4):
        for i in range(14):
            a = TAU * i / 14
            d = Vector((math.cos(a), 0, math.sin(a)))
            spun(p, "Detail", Vector((0, y, z)) + d * 3.05, Vector((0, y, z)) + d * 3.35, [(0, 0.2), (1, 0.13)], 6)
    # the two main girders under it
    for s in (-1, 1):
        prism(p, "Secondary", s * 3.3, s * 4.6, [(-8.6, -0.55), (8.6, -0.55), (8.6, 0.55), (-8.6, 0.55)])
        for y in (-7.0, -5.0, 5.0, 7.0):
            hexes(p, s * 4.6, s, y, 0.0, 0.3)
    # the firebox saddle
    p.loft("Secondary", FLAT, [[(x, y, h) for x, h in box(-4.7, -0.5, 4.7, 5.0, 1.3)] for y in (-3.9, 3.9)])
    for y in (-3.9, 3.9):
        p.loft("Gold", FLAT, [[(x, yy, h) for x, h in box(-4.9, -0.55, 4.9, 5.2, 1.4)] for yy in (y - 0.25, y + 0.25)])
    for s in (-1, 1):
        rim(p, "Hardware", s * 4.6, s * 5.5, 2.0, 2.65, 0, 2.3, 40, 0.18)
        rim(p, "Gold", s * 4.7, s * 5.75, 1.9, 2.2, 0, 2.3, 40, 0.08)
        xs(p, "Glow", s * 4.68, s * 4.82, 0, 2.3, [(0, 1.98), (1, 1.98)], 32)
        for y in (-1.15, -0.38, 0.38, 1.15):  # grate bars
            h = math.sqrt(2.0**2 - y * y)
            pipe(p, "Hardware", [(s * 5.1, y, 2.3 - h), (s * 5.35, y, 2.3), (s * 5.1, y, 2.3 + h)], 0.17, 8, 4)
        for i in range(10):
            a = TAU * i / 10 + 0.2
            hexes(p, s * 5.5, s, math.sin(a) * 2.42, 2.3 + math.cos(a) * 2.42, 0.19)
        # hinge of the fire door and a gauge above
        for dz in (-1.0, 1.0):
            prism(
                p,
                "Hardware",
                s * 4.7,
                s * 5.7,
                [(-3.4, 2.3 + dz - 0.3), (-2.3, 2.3 + dz - 0.3), (-2.3, 2.3 + dz + 0.3), (-3.4, 2.3 + dz + 0.3)],
            )
        gauge(TRIMS[0], wall(s, 5.05, s * 3.0, 4.3), 0.85, "Gold", turn=1.3)
        plain_gauge(KEEP[0], wall(s, 4.9, s * 3.0, 4.3), 0.85)
        # steam pipes along the boiler, one into each house
        pipe(
            p, "Gold", [(s * 2.3, -8.4, 5.9), (s * 3.3, -5.0, 6.0), (s * 3.5, 0, 5.6), (s * 3.3, 5.0, 6.0), (s * 2.3, 8.4, 5.9)], 0.24, 8, 4
        )
        for y in (-5.0, 5.0):
            spun(p, "Red", (s * 3.3, y, 6.0), (s * 3.3, y, 7.0), [(0, 0.25), (0.6, 0.2), (0.62, 0.55), (1, 0.55)], 10)
    b.spots["fire"] = [5.0, 0, 2.3]


def roof(p, b):
    """On top: the stack on the front house, the lookout cupola on the back one, and the mounting bridge over the boiler."""
    y = 13.6
    spun(p, "Hardware", (0, y, 7.95), (0, y, 8.5), [(0, 1.9), (0.5, 1.6), (1, 1.3)], 24)
    spun(p, "Secondary", (0, y, 8.4), (0, y, 9.9), [(0, 1.15), (0.55, 1.05), (0.8, 1.5), (0.95, 1.75), (1, 1.6)], 28)
    for z, r in ((8.6, 1.3), (9.55, 1.82)):
        spun(p, "Gold", (0, y, z), (0, y, z + 0.28), [(0, r - 0.06), (0.5, r + 0.05), (1, r - 0.06)], 28)
    spun(p, "Glow", (0, y, 9.86), (0, y, 9.93), [(0, 1.1), (1, 1.1)], 18)
    b.spots["stack"] = [0, y, 10.0]
    # cupola with slits all around
    y = -14.0
    spun(p, "Secondary", (0, y, 7.9), (0, y, 9.1), [(0, 2.6), (0.12, 2.45), (1, 2.3)], 8)
    spun(p, "Gold", (0, y, 9.05), (0, y, 9.3), [(0, 2.55), (0.5, 2.65), (1, 2.5)], 24)
    spun(p, "Primary", (0, y, 9.25), (0, y, 9.95), [(0, 2.3), (0.55, 1.9), (1, 0.7)], 24)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        f = face(Vector((0, y, 8.5)) + d * 2.17, t, (0, 0, 1), d)
        p.slab("Glow", f, box(-0.55, -0.22, 0.55, 0.22), 0.18, 0.03)
        p.band("Hardware", f, box(-0.68, -0.36, 0.68, 0.36, 0.12), 0, 0.14, 0, 0.3)
    # safety valves on the boiler
    for x in (-1.0, 1.0):
        spun(p, "Gold", (x, -6.4, 6.4), (x, -6.4, 8.0), [(0, 0.65), (0.25, 0.4), (0.7, 0.35), (0.75, 0.6), (1, 0.3)], 14)
    b.spots["valve"] = [0, -6.4, 8.1]
    # the whistle
    spun(p, "Detail", (0, 6.4, 6.4), (0, 6.4, 7.6), [(0, 0.25), (1, 0.2)], 8)
    spun(p, "Gold", (0, 6.4, 7.5), (0, 6.4, 8.7), [(0, 0.3), (0.15, 0.6), (0.8, 0.55), (1, 0.15)], 14)
    # the mounting bridge: a plate on four braced legs that stand on the girders
    p.loft(
        "Hardware",
        FLAT,
        [poly_at(z, box(-5.0 + d, -5.0 + d, 5.0 - d, 5.0 - d, 1.1)) for z, d in ((8.75, 0.25), (9.05, 0), (9.75, 0), (10.0, 0.2))],
    )
    for s in (-1, 1):
        for y in (-4.2, 4.2):
            pipe(p, "Secondary", [(s * 4.4, y, 4.6), (s * 4.7, y, 6.6), (s * 4.0, y, 8.9)], 0.55, 8, 3)
            hexes(p, s * 5.05, s, y, 6.6, 0.3, "Gold")
        stripes(TRIMS[0], wall(s, 5.05, 0, 9.4), 6.4, 0.55, 9, "Gold")
        plain_stripes(KEEP[0], wall(s, 4.93, 0, 9.4), 6.4, 0.55)
        pipe(p, "Hardware", [(s * 4.55, -4.2, 6.0), (s * 4.3, 4.2, 8.7)], 0.24, 6, 1)


def build():
    b = Remake("SiegeTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    TRIMS[:] = [b.node("fine", soft=0.02, ornament=True)]
    KEEP[:] = [b.node("keep", soft=0)]
    running_gear(p, b)
    casemate(p, b, 8.6, 19.6, True)
    casemate(p, b, -19.6, -8.6, False)
    boiler(p, b)
    roof(p, b)
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", (0, -Y0, ZC), R), ("roller1", (0, Y0, ZC), R)]
    wheels += [(f"roller{2 + i}", (0, y, DRIVE_Z), DRIVE_R) for i, y in enumerate(DRIVE_YS)]
    for i, (name, at, _) in enumerate(wheels[:2]):
        end_wheel(b.node(name, at, soft=0, ornament=True), i == 0)
        plain_wheel(b.node(f"keep{name}", at, soft=0), R - 0.55, 3.8, False)
    for name, at, _ in wheels[2:]:
        driver(b.node(name, at, soft=0, ornament=True))
        plain_wheel(b.node(f"keep{name}", at, soft=0), DRIVE_R, 4.25, True)
    rod(b.node("rod", (0, 0, DRIVE_Z), soft=0))
    chips(TRIMS[0], 90, 3, "Primary", 1.0)
    chips(TRIMS[0], 40, 4, "Secondary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, r in wheels]
    b.spots["crank"] = CRANK
    # Its pins ahead of the axles, so that the piston points into the cylinder.
    b.poses = {"rod": ((0, CRANK, 0), 0), **{pre + name: ((0, 0, 0), -math.pi / 2) for name, _, _ in wheels[2:] for pre in ("", "keep")}}
    b.shine = dict(
        Primary=(0.45, 0.4),
        Secondary=(0.5, 0.42),
        Red=(0.3, 0.35),
        Gold=(0.85, 0.28),
        Hardware=(0.6, 0.45),
        Detail=(0.9, 0.28),
        Ivory=(0, 0.5),
    )
    return b
