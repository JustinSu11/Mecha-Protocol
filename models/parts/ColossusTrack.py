"""Colossus track, "Glacier Tread". An orange snow groomer that a glacier has swallowed: blue ice seracs pile up over its back and grow
through the frame, a great lit crystal shows deep inside, icicles hang over the belt and every cleat carries ice teeth. y is forward, z is up."""

from kit.remake import *  # noqa: F403
from mathutils.bvhtree import BVHTree

GRADE = "Colossus"
PAINTS = dict(
    Primary="#e4571c",
    Secondary="#1c66c8",
    Gold="#f2b01e",
    Hardware="#20252b",
    Detail="#bcc7d0",
    Foam="#eef7fc",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Foam"))],
    "Accent": [("main", ("Gold",))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#9a969a"
# The heart of the glacier, in the middle of each flank.
CORE_Y, CORE_Z = -3.9, 4.8


def lights(at):
    if at.z > 8.7 or at.y > 19.5:
        return [(1, 0.86, 0.6), (1, 0.95, 0.8)], 1
    if at.y > 4.6:  # the glass of the cab: dim, warm from the dashboard at the bottom, one pale reflection across it
        shine = max(0, 1 - abs((at.z - 0.75 * at.y) % 7 - 3.5) / 0.9)
        dash = max(0, 1 - (at.z - 4.4) / 2.0)
        if dash > shine:
            return [(0.01, 0.05, 0.09), (0.2, 0.13, 0.07), (0.62, 0.36, 0.1)], dash
        return [(0.01, 0.05, 0.09), (0.08, 0.2, 0.3), (0.34, 0.55, 0.68)], shine
    near = max(0, 1 - math.hypot((at.y - CORE_Y) / 10.0, (at.z - CORE_Z) / 5.0))
    return [(0.0, 0.05, 0.3), (0.03, 0.3, 0.95), (0.3, 0.75, 1), (0.94, 1.0, 1)], near * 1.25 + 0.45 * (flicker(at, 0.7) - 0.5)


SHADES = {"Glow": lit(GLOW, lights)}
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.5, 40, 4.5, 18.2, -4.3
ROAD_R = 3.15
ROAD_Z = ZC - R + 0.55 + ROAD_R
ROAD_YS = (-11.0, -3.7, 3.7, 11.0)
TOP = ZC + R + 1.0  # the outside of the belt's upper run


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def wall(s, x, y, z):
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


def serac(p, at, size, seed, lean=(0, 0), tip=0.62, snow=True):
    """A broken block of glacier ice standing at `at`: an uneven many-sided stack with a slanted top and a cap of snow."""
    d = random.Random(seed)
    n = d.choice((5, 6, 7))
    angles = [TAU * (i + d.uniform(-0.22, 0.22)) / n + seed for i in range(n)]
    reach = [d.uniform(0.82, 1.15) for _ in range(n)]
    x, y, z = at
    w, l, h = size
    tilt = (d.uniform(-0.16, 0.16), d.uniform(-0.16, 0.16))

    def ring(t, k):
        out = []
        for a, r in zip(angles, reach):
            dx, dy = math.cos(a) * w * r * k, math.sin(a) * l * r * k
            out.append((x + dx + lean[0] * t, y + dy + lean[1] * t, z + h * t + (dx * tilt[0] + dy * tilt[1]) * t))
        return out

    top = ring(1.0, tip)
    p.loft("Secondary", FLAT, [ring(0, 0.82), ring(0.3, 1.0), ring(0.72, 0.92), top])
    if snow:
        cx, cy, cz = (sum(c) / n for c in zip(*top))
        lip = [(cx + (a - cx) * 1.09, cy + (b - cy) * 1.09, c - d.uniform(0.3, 0.75)) for a, b, c in top]
        cap = [(cx + (a - cx) * 1.1, cy + (b - cy) * 1.1, c + 0.08) for a, b, c in top]
        p.loft("Foam", FLAT, [lip, cap, [(cx + (a - cx) * 0.7, cy + (b - cy) * 0.7, c + d.uniform(0.35, 0.6)) for a, b, c in top]])


def icicle(p, at, length, r, seed):
    d = random.Random(seed)
    x, y, z = at
    spun(
        p,
        "Secondary",
        (x, y, z),
        (x + d.uniform(-0.2, 0.2), y + d.uniform(-0.35, 0.2), z - length),
        [(0, r), (0.3, r * 0.6), (0.36, r * 0.7), (0.7, r * 0.3), (1, 0.02)],
        6,
    )


def link(q):
    """A rubber belt section with an aluminium cleat bolted across it, and ice teeth frozen onto the cleat."""
    h = PITCH / 2
    prism(q, "Hardware", -4.95, 4.95, [(-h + 0.06, -0.3), (h - 0.06, -0.3), (h - 0.1, 0.22), (-h + 0.1, 0.22)])
    prism(q, "Detail", -5.3, 5.3, [(-0.62, 0.18), (0.62, 0.18), (0.34, 0.66), (-0.34, 0.66)])
    for x, w, up in ((-4.2, 0.55, 0.75), (-1.55, 0.42, 0.5), (1.55, 0.42, 0.5), (4.2, 0.55, 0.75)):
        rings = [
            [(x + dx * w * k, 0.05 * (1 - k) + dy * 0.34 * k, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for z, k in ((0.62, 1.0), (0.66 + up, 0.12))
        ]
        q.loft("Foam", FLAT, rings)
    for x in (-5.0, -2.8, 0.0, 2.8, 5.0):
        spun(q, "Hardware", (x, 0, 0.62), (x, 0, 0.82), [(0, 0.2), (1, 0.13)], 6)
    for x in (-2.6, 2.6):  # drive lugs inside
        prism(q, "Hardware", x - 0.35, x + 0.35, [(-0.55, -0.28), (0.55, -0.28), (0.25, -0.6), (-0.25, -0.6)])


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.95, [(-h + 0.06, -0.3), (h - 0.06, -0.3), (h - 0.1, 0.22), (-h + 0.1, 0.22)])
    slab(q, "Detail", 5.3, [(-0.62, 0.18), (0.62, 0.18), (0.34, 0.66), (-0.34, 0.66)])
    for x in (-4.2, 4.2):
        root = [(x - 0.55, -0.34, 0.62), (x + 0.55, -0.34, 0.62), (x + 0.55, 0.34, 0.62), (x - 0.55, 0.34, 0.62)]
        q.loft("Foam", FLAT, [root, [(x - 0.07, -0.05, 1.4), (x + 0.07, -0.05, 1.4), (x + 0.07, 0.09, 1.4), (x - 0.07, 0.09, 1.4)]])


def end_wheel(q, teeth):
    w = R - 0.6
    cyl(q, "Hardware", -2.8, 2.8, 0, 0, 1.3)
    for s in (-1, 1):
        rim(q, "Detail", s * 2.9, s * 3.9, w - 0.75, w, sides=36)
        for i in range(6):
            a = TAU * i / 6
            radial(q, "Gold", s * 3.0, s * 3.55, a, 0.8, w - 0.6, 0.35, 0.7)
            hexes(q, s * 3.88, s, math.sin(a + 0.52) * (w - 0.4), math.cos(a + 0.52) * (w - 0.4), 0.22, "Hardware")
        xs(q, "Gold", s * 2.8, s * 4.5, 0, 0, [(0, 1.45), (0.55, 1.35), (0.75, 0.85), (1, 0.55)], 18)
        for i in range(6):
            hexes(q, s * 4.0, s, math.sin(TAU * i / 6) * 1.05, math.cos(TAU * i / 6) * 1.05, 0.18, "Hardware")
        if teeth:
            for i in range(12):
                radial(q, "Detail", s * 3.2, s * 3.7, TAU * i / 12, w - 0.2, R - 0.1, 0.45, 0.16)


def tyre(q):
    """A fat snow groomer road wheel: a treaded rubber tyre on a gold rim with five holes."""
    for s in (-1, 1):
        xs(q, "Hardware", s * 2.4, s * 4.5, 0, 0, [(0, ROAD_R - 0.45), (0.2, ROAD_R), (0.75, ROAD_R), (1, ROAD_R - 0.55)], 36)
        rim(q, "Detail", s * 4.35, s * 4.65, ROAD_R - 1.15, ROAD_R - 0.8, sides=36, c=0.08)
        xs(q, "Gold", s * 4.3, s * 4.75, 0, 0, [(0, ROAD_R - 1.15), (0.6, ROAD_R - 1.25), (1, ROAD_R - 1.7)], 28)
        for i in range(5):
            a = TAU * i / 5 + 0.3
            xs(q, "Hardware", s * 4.6, s * 4.8, math.sin(a) * 1.3, math.cos(a) * 1.3, [(0, 0.4), (1, 0.33)], 10)
            radial(q, "Detail", s * 4.55, s * 4.95, a + TAU / 10, 0.5, 1.75, 0.15, 0.22)
        xs(q, "Detail", s * 4.6, s * 5.5, 0, 0, [(0, 0.8), (0.55, 0.7), (1, 0.25)], 12)
        for i in range(14):
            radial(q, "Hardware", s * 4.48, s * 4.62, TAU * i / 14, ROAD_R - 0.65, ROAD_R - 0.2, 0.16, 0.28)
    cyl(q, "Detail", -2.5, 2.5, 0, 0, 0.55, 10)


def chassis(p):
    """The steel tub inside the belt with the axle arms; ice has grown through it between the wheels."""
    prism(p, "Hardware", -1.5, 1.5, [(-17.5, -4.6), (-15.0, -2.0), (15.0, -2.0), (17.5, -4.6), (14.0, -5.6), (-14.0, -5.6)])
    for y in ROAD_YS:
        cyl(p, "Detail", -3.0, 3.0, y, ROAD_Z, 0.5, 10)
        for s in (-1, 1):
            prism(p, "Primary", s * 1.5, s * 2.2, [(y - 0.7, ROAD_Z), (y + 0.7, ROAD_Z), (y + 2.4, -2.2), (y + 0.6, -2.2)])
    for y in (-Y0, Y0):
        cyl(p, "Detail", -3.0, 3.0, y, ZC, 0.6, 10)
        for s in (-1, 1):
            back = -1 if y < 0 else 1
            arm = [(y - back * 4.0, -3.4), (y, ZC - 0.7), (y + back * 0.6, ZC), (y, ZC + 0.7), (y - back * 4.0, -1.8)]
            prism(p, "Primary", s * 1.5, s * 2.3, arm if back > 0 else arm[::-1])
    # ice that bursts out sideways through the gaps between the wheels
    for i, (y, h, w) in enumerate(((-7.4, 5.0, 1.5), (0.0, 6.2, 1.9), (7.4, 4.2, 1.4))):
        for s in (-1, 1):
            serac(p, (s * 2.6, y + 0.4 * s, -6.6), (w, w * 0.9, h), 31 + i * 2 + s, lean=(s * 2.6, -0.8), tip=0.18, snow=False)
            serac(p, (s * 2.4, y - 1.2, -5.6), (w * 0.6, w * 0.7, h * 0.7), 47 + i * 2 + s, lean=(s * 2.0, -1.6), tip=0.1, snow=False)


def groomer(p, b):
    """What is still free of the ice: the orange deck along the belt, the cab at the front with its windows, lamps and beacon."""
    for s in (-1, 1):  # fenders over the belt
        prism(
            p,
            "Primary",
            s * 3.2,
            s * 6.3,
            [(3.0, TOP + 0.1), (19.0, TOP + 0.1), (22.6, TOP - 1.0), (22.9, TOP - 0.4), (19.4, TOP + 0.95), (3.0, TOP + 0.95)],
        )
        prism(p, "Hardware", s * 6.25, s * 6.75, [(3.0, TOP + 0.25), (19.2, TOP + 0.25), (19.2, TOP + 0.8), (3.0, TOP + 0.8)])
        for y in (5.0, 8.5, 12.0, 15.5):
            hexes(p, s * 6.75, s, y, TOP + 0.52, 0.22)
        stripes(p, wall(s, 6.34, 20.9, TOP + 0.02), 2.2, 0.6, 5, "Gold")
    prism(p, "Hardware", -4.6, 4.6, [(-16.0, TOP), (18.5, TOP), (18.5, TOP + 0.9), (-16.0, TOP + 0.9)])
    # the cab: a sloped nose, a glasshouse of framed panes and a thick roof with a loaded rack
    y0, y1, z0 = 5.0, 18.4, TOP + 0.8
    p.loft(
        "Primary",
        FLAT,
        [
            [(x, y, z) for x, y in box(-w, y0, w, f, 0.8)]
            for z, w, f in ((z0, 5.3, y1 + 1.6), (z0 + 1.5, 5.3, y1 + 1.0), (z0 + 2.3, 5.0, y1 - 0.3))
        ],
    )
    zg, zr = z0 + 2.2, 7.9
    p.loft(
        "Hardware", FLAT, [[(x, y, z) for x, y in box(-w, y0 + 0.3, w, f, 0.9)] for z, w, f in ((zg, 4.7, y1 - 0.6), (zr, 3.9, y1 - 2.8))]
    )

    def side_x(z, out=0.0):  # where the leaning side glass is at this height
        return 4.66 - 0.67 * (z - zg - 0.45) / (zr - zg - 0.95) + 0.1 + out

    def front_y(z, out=0.0):
        return y1 - 0.62 - 2.0 * (z - zg - 0.4) / (zr - zg - 0.8) + 0.16 + out

    def patch(pts, n, thick=0.07, ch="Foam"):
        """A thin crust lying on a surface, from an outline in space and the way it faces."""
        p.loft(ch, FLAT, [[tuple(Vector(q) + Vector(n) * t) for q in pts] for t in (-0.04, thick)])

    for s in (-1, 1):
        # side panes: dim glass in a dark rubber frame
        for a_, c, c2 in ((6.0, 9.4, 9.4), (10.2, 14.6, 13.6)):
            rows = []
            for i in range(7):
                k = i / 6
                z = zg + 0.45 + (zr - zg - 0.95) * k
                a2, e = a_ + 0.2 * k * (a_ < 8), c + (c2 - c) * k
                ys = [a2 + (e - a2) * j / 7 for j in range(8)]
                rows.append([(s * side_x(z), y, z) for y in ys] + [(s * side_x(z, -0.2), y, z) for y in reversed(ys)])
            p.loft("Glow", FLAT, rows)
            top = c2 + 0.12
            for a3, b3 in (
                ((a_, zg + 0.45), (c, zg + 0.45)),
                ((c, zg + 0.45), (top, zr - 0.5)),
                ((top, zr - 0.5), (a_ + 0.2, zr - 0.5)),
                ((a_ + 0.2, zr - 0.5), (a_, zg + 0.45)),
            ):
                pipe(p, "Hardware", [(s * side_x(z, 0.06), y, z) for y, z in (a3, b3)], 0.16, 6, 1)
        # what is inside: the driver on a high seat, and a shelf with bottles behind
        dark = [(10.7, zg + 0.45), (12.3, zg + 0.45), (12.1, zg + 2.1), (11.5, zg + 2.3), (10.9, zg + 2.0)]
        patch([(s * side_x(z, 0.02), y, z) for y, z in dark], (s, 0, 0), 0.03, "Hardware")
        head = [(11.75 + 0.45 * math.cos(TAU * i / 9), zg + 2.6 + 0.45 * math.sin(TAU * i / 9)) for i in range(9)]
        patch([(s * side_x(z, 0.02), y, z) for y, z in head], (s, 0, 0), 0.03, "Hardware")
        pipe(
            p,
            "Hardware",
            [
                (s * side_x(zg + 1.6, 0.05), 12.2, zg + 1.6),
                (s * side_x(zg + 1.3, 0.05), 13.5, zg + 1.3),
                (s * side_x(zg + 0.5, 0.05), 13.8, zg + 0.5),
            ],
            0.14,
            6,
            1,
        )
        pipe(p, "Hardware", [(s * side_x(zg + 2.3, 0.05), 6.3, zg + 2.3), (s * side_x(zg + 2.3, 0.05), 9.1, zg + 2.3)], 0.1, 6, 1)
        for y in (6.9, 7.7, 8.4):
            pipe(p, "Hardware", [(s * side_x(zg + 2.3, 0.05), y, zg + 2.3), (s * side_x(zg + 3.0, 0.05), y, zg + 3.0)], 0.2, 6, 1)
        # frost creeping over the glass from its corners
        for y, z, dy, dz in ((6.05, zg + 0.5, 1, 1), (14.45, zg + 0.5, -1, 1), (10.3, zr - 0.55, 1, -1), (6.3, zr - 0.55, 1, -1)):
            shape = [(0, 0), (1.9, 0), (0.75, 0.3), (1.0, 0.75), (0.45, 0.6), (0.4, 1.35), (0, 0.9)]
            patch([(s * side_x(z + dz * v, 0.08), y + dy * u, z + dz * v) for u, v in shape], (s, 0, 0), 0.05)
        for y, top_y in ((5.6, 5.8), (9.8, 9.8), (15.2, 13.8)):
            pipe(p, "Primary", [(s * 4.8, y, zg), (s * 4.0, top_y, zr)], 0.34, 8, 1)
        # panel lines, the door with its hinges and handle, and rows of rivets
        x = s * 5.34
        for y, lo, hi in ((9.9, 0.1, 1.5), (14.9, 0.1, 1.5), (7.3, 0.1, 1.5), (17.4, 0.1, 1.5)):
            prism(p, "Hardware", x - 0.07, x + 0.07, [(y - 0.08, z0 + lo), (y + 0.08, z0 + lo), (y + 0.08, z0 + hi), (y - 0.08, z0 + hi)])
        for z in (z0 + 0.12, z0 + 1.42):
            prism(p, "Hardware", x - 0.07, x + 0.07, [(5.8, z - 0.07), (19.1, z - 0.07), (19.1, z + 0.07), (5.8, z + 0.07)])
        for i in range(15):
            hexes(p, s * 5.3, s, 6.1 + i * 0.9, z0 + 0.34, 0.15)
            hexes(p, s * 5.3, s, 6.1 + i * 0.9, z0 + 1.18, 0.15)
        cyl(p, "Detail", s * 5.3, s * 5.65, 13.9, z0 + 0.78, 0.3, 10)
        prism(p, "Detail", s * 5.35, s * 5.6, [(12.9, z0 + 0.68), (13.9, z0 + 0.68), (13.9, z0 + 0.9), (12.9, z0 + 0.9)])
        for z in (z0 + 0.45, z0 + 1.1):
            prism(p, "Detail", s * 5.3, s * 5.55, [(9.9, z - 0.16), (10.5, z - 0.16), (10.5, z + 0.16), (9.9, z + 0.16)])
        for k in range(6):  # louvres of the heater
            y = 15.4 + k * 0.3
            prism(p, "Hardware", s * 5.25, s * 5.45, [(y, z0 + 0.45), (y + 0.16, z0 + 0.45), (y + 0.3, z0 + 1.05), (y + 0.14, z0 + 1.05)])
        # mirrors on stalks
        pipe(p, "Detail", [(s * 4.8, 15.8, zg + 0.4), (s * 6.3, 17.0, zg + 1.0), (s * 6.3, 17.0, zg + 2.2)], 0.16, 6, 3)
        prism(p, "Primary", s * 5.9, s * 6.8, [(16.8, zg + 1.6), (17.4, zg + 1.6), (17.4, zg + 3.3), (16.8, zg + 3.3)])
    # windscreen with its bar and big wipers
    rows = []
    for i in range(7):
        k = i / 6
        z, w = zg + 0.4 + (zr - zg - 0.8) * k, 4.3 - 0.75 * k
        xs_ = [-w + 2 * w * j / 10 for j in range(11)]
        rows.append([(x, front_y(z), z) for x in xs_] + [(x, front_y(z, -0.18), z) for x in reversed(xs_)])
    p.loft("Glow", FLAT, rows)
    for x, x2 in ((0, 0), (-4.5, -3.75), (4.5, 3.75)):
        pipe(p, "Primary", [(x, y1 - 0.5, zg + 0.1), (x2, y1 - 2.6, zr)], 0.28, 8, 1)
    for x in (-2.7, 1.7):
        z = zg + 0.35
        cyl(p, "Detail", x - 0.3, x + 0.3, front_y(z, 0.2), z, 0.3, 8)
        tip = (x + 1.7, front_y(zg + 2.0, 0.3), zg + 2.0)
        pipe(p, "Hardware", [(x, front_y(z, 0.3), z), tip], 0.13, 6, 1)
        pipe(
            p,
            "Hardware",
            [(tip[0] - 0.75, front_y(zg + 2.7, 0.22), zg + 2.7), (tip[0] + 0.55, front_y(zg + 1.0, 0.22), zg + 1.0)],
            0.19,
            6,
            1,
        )
    # the wheel and the seat backs seen through the windscreen
    wheel = [
        (
            -2.2 + 1.05 * math.cos(math.pi * i / 8),
            front_y(zg + 0.45 + 0.9 * math.sin(math.pi * i / 8), 0.04),
            zg + 0.45 + 0.9 * math.sin(math.pi * i / 8),
        )
        for i in range(9)
    ]
    pipe(p, "Hardware", wheel, 0.15, 6, 1)
    for x in (-2.2, 2.3):
        seat = [(x - 0.8, zg + 0.45), (x + 0.8, zg + 0.45), (x + 0.65, zg + 1.5), (x - 0.65, zg + 1.5)]
        patch([(u, front_y(v, -0.01), v) for u, v in seat], (0, 1, 0), 0.03, "Hardware")
    for x, w, dx in ((-4.0, 2.4, 1), (4.0, 2.0, -1)):  # frost in the lower corners of the screen
        shape = [(0, 0), (w, 0), (w * 0.45, 0.4), (w * 0.6, 0.95), (w * 0.22, 0.75), (0.1, 1.7)]
        patch([(x + dx * u, front_y(zg + 0.45 + v, 0.07), zg + 0.45 + v) for u, v in shape], (0, 1, 0), 0.06)
    p.loft(
        "Primary",
        FLAT,
        [
            [(x, y, z) for x, y in box(-w, y0, w, f, 1.2)]
            for z, w, f in ((zr, 4.4, y1 - 1.8), (zr + 0.55, 4.6, y1 - 1.6), (zr + 1.0, 3.8, y1 - 2.6))
        ],
    )
    for s in (-1, 1):
        for i in range(11):
            hexes(p, s * 4.55, s, 6.4 + i * 0.95, zr + 0.45, 0.16)
        for y in (9.2, 12.4):
            prism(
                p,
                "Hardware",
                s * 4.48,
                s * 4.66,
                [(y - 0.06, zr + 0.05), (y + 0.06, zr + 0.05), (y + 0.06, zr + 0.7), (y - 0.06, zr + 0.7)],
            )
        # the roof rack: two rails on short legs
        pipe(p, "Detail", [(s * 3.5, 6.0, zr + 1.55), (s * 3.5, 15.2, zr + 1.55)], 0.2, 8, 1)
        for y in (6.2, 9.2, 12.2, 15.0):
            pipe(p, "Hardware", [(s * 3.5, y, zr + 0.8), (s * 3.5, y, zr + 1.55)], 0.18, 6, 1)
    for y in (6.0, 10.6, 15.2):
        pipe(p, "Detail", [(-3.5, y, zr + 1.55), (3.5, y, zr + 1.55)], 0.17, 8, 1)
    # its load: a strapped tarp roll, a jerrycan and a spare sprocket
    cyl(p, "Gold", -1.2, 3.1, 11.6, zr + 1.55, 0.55, 12)
    for x in (-0.3, 2.2):
        rim(p, "Hardware", x - 0.14, x + 0.14, 0.45, 0.66, 11.6, zr + 1.55, 12, 0.03)
    block_ = [(z, box(0.8, 7.0, 3.0, 9.6, 0.35)) for z in (zr + 1.0, zr + 1.95)]
    p.loft("Primary", FLAT, [poly_at(z, q) for z, q in block_])
    p.loft("Hardware", FLAT, [poly_at(z, box(1.1, 7.8, 2.7, 8.8, 0.2)) for z in (zr + 1.9, zr + 2.08)])
    spun(p, "Hardware", (-2.0, 13.6, zr + 1.25), (-2.0, 13.6, zr + 1.75), [(0, 1.1), (1, 1.1)], 10)
    spun(p, "Detail", (-2.0, 13.6, zr + 1.7), (-2.0, 13.6, zr + 1.9), [(0, 0.55), (1, 0.4)], 8)
    for x in (-2.7, -0.9, 0.9, 2.7):  # roof lamps
        y = y1 - 2.0
        spun(p, "Gold", (x, y - 0.6, zr + 1.15), (x, y + 0.5, zr + 1.15), [(0, 0.3), (0.5, 0.7), (1, 0.75)], 14)
        spun(p, "Glow", (x, y + 0.45, zr + 1.15), (x, y + 0.66, zr + 1.15), [(0, 0.58), (1, 0.3)], 12)
        for dz in (-0.28, 0.28):  # stone guards
            pipe(p, "Hardware", [(x - 0.7, y + 0.8, zr + 1.15 + dz), (x + 0.7, y + 0.8, zr + 1.15 + dz)], 0.07, 4, 1)
    # the glacier has started on the cab: frost over its back half, crystals on the fenders and roof, icicles off the eaves
    for s in (-1, 1):
        finger = [(5.2, 0.0), (10.4, 0.0), (8.6, 0.5), (11.2, 0.95), (8.4, 1.1), (9.4, 1.75), (7.5, 1.6), (8.0, 2.3), (5.2, 2.3)]
        patch([(s * (5.36 if v <= 1.5 else 5.36 - 0.37 * (v - 1.5)), u, z0 + v) for u, v in finger], (s, 0, 0), 0.16)
        for i, (y, h, w) in enumerate(((5.6, 3.6, 1.05), (7.0, 2.3, 0.8), (8.3, 1.3, 0.6))):
            serac(p, (s * 5.2, y, TOP + 0.6), (w, w, h), 61 + i * 2 + s, lean=(-s * 0.4, -0.3), tip=0.2, snow=False)
        serac(p, (s * 3.4, 5.6, zr + 0.5), (1.3, 1.4, 1.2), 71 + s, tip=0.4)
        eave = [(5.0, 0.15), (10.0, 0.15), (8.6, 0.55), (9.0, 0.95), (7.0, 0.8), (6.8, 1.05), (5.0, 1.05)]
        patch([(s * (4.42 + 0.2 * min(v, 0.55) / 0.55), u, zr + v) for u, v in eave], (s, 0, 0), 0.18)
        for i, y in enumerate((5.6, 6.3, 7.3, 8.1, 9.3, 11.0)):
            icicle(p, (s * 4.55, y, zr + 0.2), (1.9, 1.0, 1.4, 0.8, 1.1, 0.6)[i], 0.26, 80 + i * s)
    roofed = [(-4.2, 5.2), (4.2, 5.2), (3.6, 7.6), (2.0, 6.8), (1.0, 8.9), (-0.6, 7.0), (-2.4, 8.2), (-3.9, 7.0)]
    patch([(x, y, zr + 1.0) for x, y in roofed], (0, 0, 1), 0.22)
    spun(p, "Hardware", (-2.6, 9.0, zr + 0.9), (-2.6, 9.0, zr + 1.35), [(0, 0.8), (1, 0.7)], 12)
    spun(p, "Gold", (-2.6, 9.0, zr + 1.3), (-2.6, 9.0, zr + 1.95), [(0, 0.55), (0.6, 0.5), (1, 0.15)], 14)
    b.spots["beacon"] = [-2.6, 9.0, zr + 1.55]
    b.spots["lamps"] = [[x, y1 - 1.2, zr + 1.15] for x in (-1.8, 1.8)]
    # nose: grille, headlamps, a winch drum
    for k in range(5):
        prism(
            p,
            "Hardware",
            -2.6,
            2.6,
            [
                (y1 + 1.35, z0 + 0.25 + k * 0.27),
                (y1 + 1.75 - k * 0.09, z0 + 0.3 + k * 0.27),
                (y1 + 1.7 - k * 0.09, z0 + 0.4 + k * 0.27),
                (y1 + 1.35, z0 + 0.38 + k * 0.27),
            ],
        )
    for s in (-1, 1):
        spun(p, "Gold", (s * 3.9, y1 + 0.8, z0 + 0.9), (s * 3.9, y1 + 1.8, z0 + 0.9), [(0, 0.5), (0.4, 0.8), (1, 0.85)], 16)
        spun(p, "Glow", (s * 3.9, y1 + 1.75, z0 + 0.9), (s * 3.9, y1 + 1.95, z0 + 0.9), [(0, 0.65), (1, 0.3)], 14)
    cyl(p, "Detail", -3.0, 3.0, y1 + 1.6, TOP - 0.1, 0.55, 14)
    for x in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        cyl(p, "Hardware", x - 0.25, x + 0.25, y1 + 1.6, TOP - 0.1, 0.68, 14)


def cracks(p):
    """Cracks in the ice, pale where the frost has got into them: a crooked line that runs out from the heart, with short forks."""
    bm = p.mesh["Secondary"]
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    d = random.Random(23)
    for s in (-1, 1):
        for y, z, dy, dz, n in (
            (-7.4, 5.2, -1.0, 0.35, 8),
            (-7.0, 3.2, -1.0, -0.15, 7),
            (-0.6, 5.6, 1.0, 0.4, 6),
            (-0.4, 3.0, 1.0, -0.05, 6),
            (-12.4, 7.0, -0.45, -1.0, 6),
            (-15.6, 3.6, -1.0, 0.45, 5),
            (2.6, 6.4, 0.1, -1.0, 5),
        ):
            line = []
            for i in range(n):
                hit = tree.ray_cast(Vector((s * 12, y, z)), Vector((-s, 0, 0)))[0]
                if hit is None or abs(hit.x) < 2.0:
                    break
                line.append(tuple(hit + Vector((s * 0.02, 0, 0))))
                if i in (2, 4):
                    fork_ = tree.ray_cast(Vector((s * 12, y - dz * 0.9, z + dy * 0.9 * (1 if i == 2 else -1))), Vector((-s, 0, 0)))[0]
                    if fork_ is not None:
                        pipe(p, "Foam", [line[-1], tuple(fork_)], 0.035, 4, 1)
                y += dy * 0.85 + d.uniform(-0.3, 0.3)
                z += dz * 0.85 + d.uniform(-0.35, 0.35)
            for i, (a, c) in enumerate(zip(line, line[1:])):
                if math.dist(a, c) < 2.6:
                    pipe(p, "Foam", [a, c], 0.065 * (1 - i / (len(line) + 1)) + 0.015, 4, 1)


def glacier(p, b):
    """The ice: seracs that step up from the tail to the mount and spill into the cab's back, with a lit crevasse on each side."""
    base = TOP + 0.5
    # a floor of low ice over the whole back half
    for i, (y, w, h) in enumerate(((-16.5, 4.8, 2.6), (-10.0, 5.0, 2.4), (-3.5, 5.0, 2.2), (2.5, 4.6, 2.4))):
        serac(p, (0, y, base - 0.4), (w, 4.2, h), 3 + i, tip=0.85, snow=False)
    # the tail: an overhanging snout
    serac(p, (0, -17.5, base), (3.6, 4.0, 4.4), 11, lean=(0, -2.4), tip=0.4)
    serac(p, (-3.2, -15.0, base), (2.0, 2.6, 6.0), 12, lean=(-0.6, -1.8), tip=0.45)
    serac(p, (3.4, -13.6, base), (2.2, 2.4, 4.6), 13, lean=(0.5, -1.0), tip=0.5)
    # the two high shoulders, before and behind the crevasse
    for s in (-1, 1):
        serac(p, (s * 3.3, -10.6, base), (2.7, 2.6, 6.7), 20 + s, lean=(-s * 0.4, -0.9), tip=0.6)
        serac(p, (s * 3.4, 2.4, base), (2.5, 2.4, 6.0), 24 + s, lean=(-s * 0.5, 0.9), tip=0.55)
        serac(p, (s * 4.3, 5.2, base), (1.5, 2.0, 3.6), 28 + s, lean=(s * 0.3, 1.2), tip=0.35)
        # the lintel over the crevasse and the sill below it
        serac(p, (s * 3.6, -4.1, base + 5.6), (2.3, 5.0, 1.7), 40 + s, tip=0.8)
        serac(p, (s * 4.2, -4.0, base - 0.3), (1.7, 3.6, 1.3), 44 + s, tip=0.8, snow=False)
        # the heart: a great faceted crystal in the split, with shards standing out around it
        at = Vector((s * 3.2, CORE_Y, CORE_Z))
        spun(p, "Glow", at, at + Vector((s * 2.3, 0, 0)), [(0, 2.5), (0.3, 2.2), (0.65, 1.35), (1, 0.15)], 7)
        for i in range(9):
            a = TAU * i / 9 + 0.2
            way = Vector((s * 0.55, math.sin(a), math.cos(a) * 0.85))
            reach = 3.4 + 0.9 * (i % 3 == 0) - 0.5 * (abs(math.cos(a)) > 0.7)
            spun(p, "Glow", at + way * 1.0, at + way * reach, [(0, 0.45), (0.35, 0.7), (0.75, 0.45), (1, 0.02)], 5)
    # the lit body of the glacier, which shows in every gap between the blocks
    spine = [(-16.5, 2.6, 2.2), (-13.0, 3.6, 3.6), (-8.0, 3.9, 4.4), (-3.9, 4.2, 4.8), (1.0, 3.7, 4.2), (4.2, 3.0, 3.0)]
    p.loft(
        "Glow",
        FLAT,
        [[(math.cos(TAU * i / 10) * w, y, base + 0.3 + max(0, math.sin(TAU * i / 10)) * h) for i in range(10)] for y, w, h in spine],
    )
    serac(p, (0, -8.8, base), (2.8, 2.6, 6.8), 50, tip=0.55)
    serac(p, (0, 0.4, base), (2.6, 2.4, 6.4), 51, tip=0.6)
    # icicles over the belt, from the snout and along the flanks
    d = random.Random(5)
    for s in (-1, 1):
        for y in (-18.2, -17.0, -16.0, -12.6, -11.2, -9.8, -7.2, -1.2, 0.2, 3.6, 4.6):
            x = s * d.uniform(5.5, 6.3)
            L, r = d.choice((0.9, 1.4, 2.0, 3.8, 4.4)), d.uniform(0.34, 0.68)
            spun(p, "Secondary", (s * 4.6, y, base + 0.45), (x, y, base + 0.05), [(0, r * 1.3), (1, r)], 6)
            icicle(p, (x, y, base + 0.25), L, r, int(y * 10) + s)
    for i, x in enumerate((-3.4, -2.0, -0.6, 0.9, 2.3, 3.5)):
        icicle(p, (x, -21.2 + 0.25 * abs(x), base + 2.6), 2.0 + (i * 7) % 4 * 0.6, 0.5, i)
    cracks(p)
    b.spots["crevasse"] = [[s * 5.0, -3.9, base + 2.6] for s in (-1, 1)]
    b.spots["drips"] = [[s * 6.0, y, base - 2.0] for s in (-1, 1) for y in (-16.4, -9.4, -2.6, 2.6)]
    b.spots["vapor"] = [[s * 4.5, y, base + 1.5] for s in (-1, 1) for y in (-17.0, -4.0, 4.0)]


def mount(p):
    """The mounting plate, held over the ice by two orange booms that come up out of it."""
    p.loft(
        "Hardware",
        FLAT,
        [poly_at(z, box(-5.0 + d, -7.5 + d, 5.0 - d, 3.5 - d, 1.1)) for z, d in ((8.9, 0.25), (9.15, 0), (9.75, 0), (10.0, 0.2))],
    )
    for s in (-1, 1):
        stripes(p, wall(s, 5.02, -2.0, 9.45), 8.4, 0.55, 11, "Gold")
        for y in (-6.0, 2.0):
            pipe(p, "Primary", [(s * 2.0, y, TOP + 1.5), (s * 2.6, y, 6.5), (s * 3.6, y, 9.0)], 0.7, 8, 3)
            spun(p, "Detail", (s * 3.4, y, 8.55), (s * 3.75, y, 9.1), [(0, 0.95), (1, 0.95)], 10)


def build():
    b = Remake("ColossusTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    chassis(p)
    groomer(p, b)
    glacier(p, b)
    mount(p)
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", (0, -Y0, ZC), R), ("roller1", (0, Y0, ZC), R)]
    wheels += [(f"roller{2 + i}", (0, y, ROAD_Z), ROAD_R) for i, y in enumerate(ROAD_YS)]
    end_wheel(b.node("roller0", wheels[0][1], soft=0), True)
    end_wheel(b.node("roller1", wheels[1][1], soft=0), False)
    for name, at, _ in wheels[2:]:
        tyre(b.node(name, at, soft=0))
    chips(p, 80, 3, "Primary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, r in wheels]
    b.shine = dict(
        Primary=(0.3, 0.38),
        Secondary=(0.15, 0.16),
        Gold=(0.6, 0.35),
        Hardware=(0.55, 0.5),
        Detail=(0.85, 0.3),
        Foam=(0, 0.75),
    )
    return b
